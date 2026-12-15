"""Asynchronous, rate-limited client for the Energy-Charts v2 API."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable, Mapping
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Final, cast
from zoneinfo import ZoneInfo

import aiohttp

from .models import (
    ForecastData,
    ForecastSeriesData,
    FrequencyData,
    GenerationData,
    PhysicalFlowsData,
    PriceData,
)

LOGGER = logging.getLogger(__name__)
API_BASE_URL: Final = "https://api.energy-charts.info"
COUNTRY: Final = "de"
BIDDING_ZONE: Final = "DE-LU"
GERMAN_TIMEZONE: Final = ZoneInfo("Europe/Berlin")
REQUEST_TIMEOUT: Final = aiohttp.ClientTimeout(total=20)
REQUEST_INTERVAL: Final = timedelta(seconds=31)
MAX_RETRIES: Final = 2
MAX_BACKOFF_SECONDS: Final = 30.0
FREQUENCY_WINDOW: Final = timedelta(minutes=5)

SleepFunction = Callable[[float], Awaitable[None]]
MonotonicFunction = Callable[[], float]


class EnergyChartsClientError(Exception):
    """Base exception for Energy-Charts request failures."""

    def __init__(
        self,
        endpoint: str,
        message: str,
        *,
        status: int | None = None,
    ) -> None:
        """Store structured endpoint and HTTP context."""
        self.endpoint = endpoint
        self.status = status
        super().__init__(f"{endpoint}: {message}")


class EnergyChartsTimeoutError(EnergyChartsClientError):
    """A request exceeded its configured timeout."""


class EnergyChartsConnectionError(EnergyChartsClientError):
    """A request could not be completed due to a transport failure."""


class EnergyChartsHTTPError(EnergyChartsClientError):
    """The API returned an unsuccessful HTTP status."""


class EnergyChartsRateLimitError(EnergyChartsHTTPError):
    """The API rate limit was reached after bounded retries."""

    def __init__(self, endpoint: str, *, retry_after: float | None) -> None:
        """Store the provider's requested retry delay."""
        self.retry_after = retry_after
        detail = "HTTP 429 rate limit exceeded"
        if retry_after is not None:
            detail += f"; retry after {retry_after:g} seconds"
        super().__init__(endpoint, detail, status=429)


class EnergyChartsInvalidResponseError(EnergyChartsClientError):
    """The API returned a response that is not valid JSON."""


class EnergyChartsClient:
    """Fetch and validate Energy-Charts observations without blocking HA."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        *,
        base_url: str = API_BASE_URL,
        timeout: aiohttp.ClientTimeout = REQUEST_TIMEOUT,
        request_interval: timedelta = REQUEST_INTERVAL,
        max_retries: int = MAX_RETRIES,
        sleep: SleepFunction = asyncio.sleep,
        monotonic: MonotonicFunction = time.monotonic,
    ) -> None:
        """Create a client using Home Assistant's shared aiohttp session."""
        if max_retries < 0:
            raise ValueError("max_retries must not be negative")
        if request_interval < timedelta(0):
            raise ValueError("request_interval must not be negative")
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._request_interval = request_interval.total_seconds()
        self._max_retries = max_retries
        self._sleep = sleep
        self._monotonic = monotonic
        self._endpoint_locks: dict[str, asyncio.Lock] = {}
        self._next_allowed: dict[str, float] = {}

    async def async_get_frequency_data(
        self, *, now: datetime | None = None
    ) -> FrequencyData:
        """Fetch the recent measured frequency at the published DE-Freiburg site."""
        request_time = _require_aware_now(now)
        end = request_time.astimezone(UTC).replace(microsecond=0)
        start = (end - FREQUENCY_WINDOW).replace(microsecond=0)
        response = await self._async_get_json(
            "/v2/frequency",
            params={
                "region": "DE-Freiburg",
                "start": start.isoformat(),
                "end": end.isoformat(),
            },
        )
        return FrequencyData.from_response(
            response,
            retrieved_at=datetime.now(UTC),
        )

    async def async_get_generation_data(
        self, *, now: datetime | None = None
    ) -> GenerationData:
        """Fetch German public generation and load in one request."""
        request_time = _require_aware_now(now).astimezone(GERMAN_TIMEZONE)
        local_date = request_time.date()
        response = await self._async_get_json(
            "/v2/public_power",
            params={
                "country": COUNTRY,
                "start": (local_date - timedelta(days=1)).isoformat(),
                "end": local_date.isoformat(),
            },
        )
        return GenerationData.from_response(
            response,
            retrieved_at=datetime.now(UTC),
        )

    async def async_get_price_data(self, *, now: datetime | None = None) -> PriceData:
        """Fetch current and next DE-LU day-ahead price intervals."""
        request_time = _require_aware_now(now).astimezone(GERMAN_TIMEZONE)
        local_date = request_time.date()
        response = await self._async_get_json(
            "/v2/price",
            params={
                "bzn": BIDDING_ZONE,
                "start": local_date.isoformat(),
                "end": (local_date + timedelta(days=1)).isoformat(),
            },
        )
        return PriceData.from_response(
            response,
            retrieved_at=datetime.now(UTC),
            now=request_time,
        )

    async def async_get_forecast_data(
        self, *, country: str, now: datetime | None = None
    ) -> ForecastData:
        """Fetch day-ahead forecast series without substituting measurements."""
        normalized_country = country.strip().lower()
        if normalized_country not in {"de", "at", "ch"}:
            return ForecastData(
                country=country.upper(),
                series={},
                errors={"country": "country_not_supported"},
            )
        request_time = _require_aware_now(now).astimezone(GERMAN_TIMEZONE)
        start = request_time.date().isoformat()
        end = (request_time.date() + timedelta(days=2)).isoformat()
        specs = (
            ("generation_wind", "/v2/public_power_forecast", "wind", "day-ahead"),
            ("generation_solar", "/v2/public_power_forecast", "solar", "day-ahead"),
            ("load", "/v2/public_power_forecast", "load", "day-ahead"),
            ("renewables_share", "/v2/ren_share_forecast", None, "day-ahead"),
        )

        async def fetch(
            field: str,
            endpoint: str,
            production_type: str | None,
            forecast_type: str,
        ) -> ForecastSeriesData:
            params = {
                "country": normalized_country,
                "forecast_type": forecast_type,
                "start": start,
                "end": end,
            }
            if production_type is not None:
                params["production_type"] = production_type
            response = await self._async_get_json(endpoint, params=params)
            return ForecastSeriesData.from_response(
                response,
                field=(
                    "renewables_share"
                    if field == "renewables_share"
                    else field.removeprefix("generation_")
                    if field.startswith("generation_")
                    else field
                ),
                country=normalized_country,
                retrieved_at=datetime.now(UTC),
            )

        results = await asyncio.gather(
            *(
                fetch(field, endpoint, production_type, forecast_type)
                for field, endpoint, production_type, forecast_type in specs
            ),
            return_exceptions=True,
        )
        series: dict[str, ForecastSeriesData] = {}
        errors: dict[str, str] = {}
        for (field, _, _, _), result in zip(specs, results, strict=True):
            if isinstance(result, ForecastSeriesData):
                series[field] = result
            elif isinstance(result, Exception):
                errors[field] = str(result)
            elif isinstance(result, BaseException):
                raise result
        return ForecastData(
            country=normalized_country.upper(), series=series, errors=errors
        )

    async def async_get_physical_flows(
        self, *, now: datetime | None = None
    ) -> PhysicalFlowsData:
        """Fetch signed physical border flows for Germany from Energy-Charts."""
        request_time = _require_aware_now(now).astimezone(GERMAN_TIMEZONE)
        end = request_time.date()
        start = end - timedelta(days=1)
        response = await self._async_get_json(
            "/v2/cbpf",
            params={
                "country": "de",
                "start": start.isoformat(),
                "end": end.isoformat(),
            },
        )
        return PhysicalFlowsData.from_energy_charts_response(
            response,
            retrieved_at=datetime.now(UTC),
        )

    async def _async_get_json(
        self, endpoint: str, *, params: Mapping[str, str]
    ) -> object:
        """Request JSON with endpoint-specific throttling and bounded retries."""
        path = endpoint.lstrip("/")
        url = f"{self._base_url}/{path}"
        for attempt in range(self._max_retries + 1):
            await self._async_wait_for_endpoint(path)
            try:
                async with self._session.get(
                    url,
                    params=params,
                    timeout=self._timeout,
                    headers={"Accept": "application/json"},
                ) as response:
                    if response.status == 429:
                        retry_after = _parse_retry_after(
                            response.headers.get("Retry-After")
                        )
                        if attempt == self._max_retries:
                            raise EnergyChartsRateLimitError(
                                path, retry_after=retry_after
                            )
                        delay = max(
                            retry_after or 0.0,
                            _backoff_seconds(attempt),
                        )
                        self._set_endpoint_delay(path, delay)
                        LOGGER.warning(
                            "Energy-Charts rate limit reached for %s; "
                            "retrying after %.1f seconds",
                            path,
                            delay,
                        )
                        continue

                    if response.status >= 500 and attempt < self._max_retries:
                        delay = _backoff_seconds(attempt)
                        self._set_endpoint_delay(path, delay)
                        LOGGER.warning(
                            "Energy-Charts server error for %s (HTTP %s); retrying",
                            path,
                            response.status,
                        )
                        continue
                    if response.status >= 400:
                        raise EnergyChartsHTTPError(
                            path,
                            f"request failed with HTTP {response.status}",
                            status=response.status,
                        )
                    try:
                        return cast(object, await response.json(content_type=None))
                    except (json.JSONDecodeError, UnicodeDecodeError) as err:
                        raise EnergyChartsInvalidResponseError(
                            path, "response body is not valid JSON"
                        ) from err
            except TimeoutError as err:
                if attempt == self._max_retries:
                    raise EnergyChartsTimeoutError(path, "request timed out") from err
                self._set_endpoint_delay(path, _backoff_seconds(attempt))
                LOGGER.debug("Energy-Charts request timed out for %s; retrying", path)
            except aiohttp.ClientError as err:
                if attempt == self._max_retries:
                    raise EnergyChartsConnectionError(
                        path, "request failed due to a connection error"
                    ) from err
                self._set_endpoint_delay(path, _backoff_seconds(attempt))
                LOGGER.debug("Energy-Charts connection error for %s; retrying", path)
        raise EnergyChartsClientError(path, "request retries exhausted")

    async def _async_wait_for_endpoint(self, path: str) -> None:
        """Serialize calls to an endpoint and enforce its minimum request spacing."""
        lock = self._endpoint_locks.setdefault(path, asyncio.Lock())
        async with lock:
            now = self._monotonic()
            deadline = max(
                self._next_allowed.get(path, now),
                self._last_request_deadline(path),
            )
            delay = deadline - now
            if delay > 0:
                await self._sleep(delay)
            self._next_allowed[path] = self._monotonic() + self._request_interval

    def _last_request_deadline(self, path: str) -> float:
        """Return the endpoint's ordinary minimum-spacing deadline."""
        return self._next_allowed.get(path, self._monotonic())

    def _set_endpoint_delay(self, path: str, delay: float) -> None:
        """Extend the endpoint's next request deadline."""
        self._next_allowed[path] = max(
            self._next_allowed.get(path, self._monotonic()),
            self._monotonic() + delay,
        )


def _backoff_seconds(attempt: int) -> float:
    """Return bounded exponential backoff for a retry."""
    return float(min(2**attempt, MAX_BACKOFF_SECONDS))


def _parse_retry_after(value: str | None) -> float | None:
    """Parse Retry-After as seconds or an HTTP date."""
    if value is None:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            retry_at = cast(datetime, parsedate_to_datetime(value))
        except (TypeError, ValueError, OverflowError):
            return None
        if retry_at.tzinfo is None:
            return None
        remaining = (retry_at - datetime.now(retry_at.tzinfo)).total_seconds()
        return max(0.0, float(remaining))


def _require_aware_now(now: datetime | None) -> datetime:
    """Return an aware reference time for API parameter generation."""
    request_time = now or datetime.now(UTC)
    if request_time.tzinfo is None or request_time.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    return request_time
