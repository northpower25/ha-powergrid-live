"""Client for ENTSO-E Transparency Platform physical-flow data."""

from __future__ import annotations

import asyncio
import math
import re
import xml.etree.ElementTree as ET
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Final

import aiohttp

from .models import DataPoint, PhysicalFlowsData, PhysicalFlowSeries, SourceInfo

API_URL: Final = "https://web-api.tp.entsoe.eu/api"
GERMANY_DOMAIN: Final = "10Y1001A1001A83F"
REQUEST_TIMEOUT: Final = aiohttp.ClientTimeout(total=20)
MAX_RESPONSE_BYTES: Final = 2_000_000
MAX_CONCURRENT_REQUESTS: Final = 4
REQUEST_WINDOW: Final = timedelta(hours=24)
FLOW_MAX_AGE: Final = timedelta(hours=3)
ATTRIBUTION: Final = "ENTSO-E Transparency Platform"

# Area identifiers from the ENTSO-E Transparency Platform area list.
# Denmark has two bidding zones; both are included in its country total.
NEIGHBOR_AREAS: Final[Mapping[str, tuple[str, ...]]] = {
    "at": ("10YAT-APG------L",),
    "be": ("10YBE----------2",),
    "ch": ("10YCH-SWISSGRIDZ",),
    "cz": ("10YCZ-CEPS-----N",),
    "dk": ("10YDK-1--------W", "10YDK-2--------M"),
    "fr": ("10YFR-RTE------C",),
    "lu": ("10YLU-CEGEDEL-NQ",),
    "nl": ("10YNL----------L",),
    "pl": ("10YPL-AREA-----S",),
}
COUNTRY_KEYS: Final = tuple(NEIGHBOR_AREAS)
RESOLUTION_PATTERN: Final = re.compile(
    r"^PT(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?$"
)


class EntsoeClientError(Exception):
    """A physical-flow API request failed without exposing credentials."""

    def __init__(self, message: str, *, status: int | None = None) -> None:
        self.status = status
        super().__init__(message)


class EntsoeResponseError(ValueError):
    """An ENTSO-E XML response did not match the physical-flow contract."""


class EntsoeClient:
    """Fetch physical flows from ENTSO-E without logging the security token."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        token: str,
        *,
        endpoint: str = API_URL,
    ) -> None:
        if not token.strip():
            raise ValueError("ENTSO-E security token must not be empty")
        self._session = session
        self._token = token.strip()
        self._endpoint = endpoint
        self._semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async def async_get_physical_flows(
        self, *, now: datetime | None = None
    ) -> PhysicalFlowsData:
        """Fetch both physical directions for every German neighbouring area."""
        request_time = _require_aware_now(now).astimezone(UTC)
        end = request_time.replace(
            minute=request_time.minute - request_time.minute % 15,
            second=0,
            microsecond=0,
        )
        start = end - REQUEST_WINDOW
        period_start = start.strftime("%Y%m%d%H%M")
        period_end = end.strftime("%Y%m%d%H%M")
        requests = [
            (f"{direction}_{country}", area, direction)
            for country, areas in NEIGHBOR_AREAS.items()
            for direction in ("import", "export")
            for area in areas
        ]
        results = await asyncio.gather(
            *(
                self._async_fetch_area(
                    country_key=country_key,
                    area=area,
                    direction=direction,
                    period_start=period_start,
                    period_end=period_end,
                )
                for country_key, area, direction in requests
            ),
            return_exceptions=True,
        )

        retrieved_at = datetime.now(UTC)
        grouped: dict[str, list[PhysicalFlowSeries]] = {}
        errors: dict[str, str] = {}
        for (country_key, area, _), result in zip(requests, results, strict=True):
            if isinstance(result, asyncio.CancelledError):
                raise result
            if isinstance(result, Exception):
                errors[country_key] = _safe_error(result)
                continue
            if isinstance(result, BaseException):
                raise result
            grouped.setdefault(country_key, []).append(result)

        series: dict[str, PhysicalFlowSeries] = {}
        for key, area_series in grouped.items():
            if key in errors:
                continue
            common = {
                point.timestamp for point in area_series[0].points
            }
            for curve in area_series[1:]:
                common.intersection_update(point.timestamp for point in curve.points)
            if not common:
                errors[key] = "No common intervals for all areas in this country"
                continue
            values = [
                sum(
                    next(
                        point.value
                        for point in curve.points
                        if point.timestamp == stamp
                    )
                    for curve in area_series
                )
                for stamp in sorted(common)
            ]
            resolutions = {curve.resolution for curve in area_series}
            if len(resolutions) != 1:
                errors[key] = "Mismatched intervals across areas in this country"
                continue
            series[key] = PhysicalFlowSeries(
                points=tuple(
                    DataPoint(timestamp=stamp, value=value)
                    for stamp, value in zip(sorted(common), values, strict=True)
                ),
                resolution=next(iter(resolutions)),
            )

        if not series:
            details = "; ".join(f"{key}: {value}" for key, value in errors.items())
            raise EntsoeClientError(
                f"All ENTSO-E physical-flow requests failed: {details}"
            )
        return PhysicalFlowsData(
            series=series,
            source=SourceInfo(
                provider=ATTRIBUTION,
                endpoint="/api?documentType=A11",
                retrieved_at=retrieved_at,
                attribution=ATTRIBUTION,
                license=None,
            ),
            errors=errors,
        )

    async def _async_fetch_area(
        self,
        *,
        country_key: str,
        area: str,
        direction: str,
        period_start: str,
        period_end: str,
    ) -> PhysicalFlowSeries:
        """Fetch one directed border series, with no credential-bearing logs."""
        if direction == "import":
            in_domain, out_domain = GERMANY_DOMAIN, area
        else:
            in_domain, out_domain = area, GERMANY_DOMAIN
        params = {
            "securityToken": self._token,
            "documentType": "A11",
            "in_Domain": in_domain,
            "out_Domain": out_domain,
            "periodStart": period_start,
            "periodEnd": period_end,
        }
        try:
            async with self._semaphore:
                async with self._session.get(
                    self._endpoint,
                    params=params,
                    timeout=REQUEST_TIMEOUT,
                    headers={"Accept": "application/xml"},
                ) as response:
                    if response.status != 200:
                        raise EntsoeClientError(
                            f"ENTSO-E request failed with HTTP {response.status}",
                            status=response.status,
                        )
                    try:
                        body = await response.content.readexactly(
                            MAX_RESPONSE_BYTES + 1
                        )
                    except asyncio.IncompleteReadError as err:
                        body = err.partial
        except TimeoutError as err:
            raise EntsoeClientError("ENTSO-E request timed out") from err
        except aiohttp.ClientError as err:
            raise EntsoeClientError("ENTSO-E connection failed") from err

        if len(body) > MAX_RESPONSE_BYTES:
            raise EntsoeResponseError("ENTSO-E response exceeds the size limit")
        points = _parse_physical_flow_xml(
            body,
            in_domain=in_domain,
            out_domain=out_domain,
        )
        if not points.points:
            raise EntsoeResponseError("ENTSO-E response contains no flow values")
        return points


def _parse_physical_flow_xml(
    body: bytes, *, in_domain: str, out_domain: str
) -> PhysicalFlowSeries:
    """Validate a directional A11 document and retain explicit gaps."""
    try:
        root = ET.fromstring(body)
    except ET.ParseError as err:
        raise EntsoeResponseError("ENTSO-E returned invalid XML") from err
    if _local_name(root.tag) not in {"Publication_MarketDocument", "GL_MarketDocument"}:
        raise EntsoeResponseError("ENTSO-E response is not a market document")

    document_type = _child_text(root, "type")
    if document_type != "A11":
        raise EntsoeResponseError("ENTSO-E document type is not A11")
    points: dict[datetime, float] = {}
    resolutions: set[timedelta] = set()
    periods: list[ET.Element] = []
    for series in _children(root, "TimeSeries"):
        if _child_text(series, "in_Domain.mRID") != in_domain:
            raise EntsoeResponseError("ENTSO-E response has an unexpected in-domain")
        if _child_text(series, "out_Domain.mRID") != out_domain:
            raise EntsoeResponseError("ENTSO-E response has an unexpected out-domain")
        if _child_text(series, "quantity_Measure_Unit.name") != "MAW":
            raise EntsoeResponseError("ENTSO-E response has an unexpected flow unit")
        periods.extend(_children(series, "Period"))

    for period in periods:
        start_text = _first_descendant_text(period, "start")
        end_text = _first_descendant_text(period, "end")
        resolution_text = _first_descendant_text(period, "resolution")
        if start_text is None or end_text is None or resolution_text is None:
            raise EntsoeResponseError("ENTSO-E period is missing time metadata")
        start = _parse_timestamp(start_text)
        end = _parse_timestamp(end_text)
        step = _parse_resolution(resolution_text)
        resolutions.add(step)
        if end <= start:
            raise EntsoeResponseError("ENTSO-E period end must follow its start")
        for point in _children(period, "Point"):
            position_text = _child_text(point, "position")
            quantity_text = _child_text(point, "quantity")
            if position_text is None or quantity_text is None:
                raise EntsoeResponseError("ENTSO-E point is incomplete")
            try:
                position = int(position_text)
                quantity = float(quantity_text)
            except ValueError as err:
                raise EntsoeResponseError("ENTSO-E point is not numeric") from err
            timestamp = start + (position - 1) * step
            if position < 1 or timestamp >= end or not math.isfinite(quantity):
                raise EntsoeResponseError("ENTSO-E point is outside its period")
            if quantity < 0:
                raise EntsoeResponseError("ENTSO-E physical flow is negative")
            if timestamp in points:
                raise EntsoeResponseError("ENTSO-E response has duplicate intervals")
            points[timestamp] = quantity
    if len(resolutions) != 1:
        raise EntsoeResponseError("ENTSO-E periods have mismatched resolutions")
    return PhysicalFlowSeries(
        points=tuple(
            DataPoint(timestamp=timestamp, value=value)
            for timestamp, value in sorted(points.items())
        ),
        resolution=next(iter(resolutions)),
    )


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _children(parent: ET.Element, name: str) -> list[ET.Element]:
    return [child for child in parent if _local_name(child.tag) == name]


def _descendants(parent: ET.Element, name: str) -> list[ET.Element]:
    return [node for node in parent.iter() if _local_name(node.tag) == name]


def _child_text(parent: ET.Element, name: str) -> str | None:
    matches = _children(parent, name)
    if not matches or matches[0].text is None:
        return None
    return matches[0].text.strip()


def _first_descendant_text(parent: ET.Element, name: str) -> str | None:
    matches = _descendants(parent, name)
    if not matches or matches[0].text is None:
        return None
    return matches[0].text.strip()


def _parse_timestamp(value: str) -> datetime:
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as err:
        raise EntsoeResponseError("ENTSO-E timestamp is invalid") from err
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise EntsoeResponseError("ENTSO-E timestamp must include a timezone")
    return timestamp.astimezone(UTC)


def _parse_resolution(value: str) -> timedelta:
    match = RESOLUTION_PATTERN.fullmatch(value)
    if match is None:
        raise EntsoeResponseError("ENTSO-E resolution is unsupported")
    duration = timedelta(
        hours=int(match["hours"] or 0),
        minutes=int(match["minutes"] or 0),
    )
    if duration <= timedelta(0):
        raise EntsoeResponseError("ENTSO-E resolution must be positive")
    return duration


def _require_aware_now(now: datetime | None) -> datetime:
    if now is None:
        return datetime.now(UTC)
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    return now


def _safe_error(error: BaseException) -> str:
    if isinstance(error, EntsoeClientError | EntsoeResponseError):
        return str(error)
    return "Unexpected ENTSO-E response failure"
