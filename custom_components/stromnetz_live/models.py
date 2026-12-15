"""Validated data models for the Energy-Charts v2 API."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, TypeAlias
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

if TYPE_CHECKING:
    from .weather_api import LocalWeatherData

JSONValue: TypeAlias = (
    str | int | float | bool | None | list["JSONValue"] | dict[str, "JSONValue"]
)
JSONMapping: TypeAlias = Mapping[str, object]

ENERGY_CHARTS_ATTRIBUTION = "Energy-Charts.info"
PRICE_ATTRIBUTION = "Bundesnetzagentur | SMARD.de"
PRICE_LICENSE = "CC BY 4.0"


class EnergyChartsResponseError(ValueError):
    """A response does not satisfy the Energy-Charts data contract."""

    def __init__(self, endpoint: str, field: str, reason: str) -> None:
        """Store structured response-validation context."""
        self.endpoint = endpoint
        self.field = field
        self.reason = reason
        super().__init__(f"{endpoint}: {field}: {reason}")


class EnergyChartsEmptyResponseError(EnergyChartsResponseError):
    """A valid response contains no usable records."""

    def __init__(self, endpoint: str) -> None:
        """Describe an empty response."""
        super().__init__(endpoint, "data", "response contains no usable values")


@dataclass(frozen=True, slots=True)
class DataPoint:
    """A finite measurement at the start of its reported interval."""

    timestamp: datetime
    value: float


@dataclass(frozen=True, slots=True)
class SourceInfo:
    """Provenance shared by normalized data models."""

    provider: str
    endpoint: str
    retrieved_at: datetime
    attribution: str
    license: str | None


@dataclass(frozen=True, slots=True)
class SourceStatus:
    """Outcome of the most recent attempt to refresh one data source."""

    available: bool
    last_attempt: datetime
    last_success: datetime | None
    last_error: str | None


@dataclass(frozen=True, slots=True)
class PhysicalFlowSeries:
    """A non-interpolated physical-flow curve with its source resolution."""

    points: tuple[DataPoint, ...]
    resolution: timedelta


@dataclass(frozen=True, slots=True)
class PhysicalFlowsData:
    """ENTSO-E physical border flow series, grouped by country and direction."""

    series: Mapping[str, PhysicalFlowSeries]
    source: SourceInfo
    errors: Mapping[str, str]

    @classmethod
    def from_energy_charts_response(
        cls, response: object, *, retrieved_at: datetime
    ) -> PhysicalFlowsData:
        """Normalize signed Energy-Charts GW values into physical MW directions."""
        endpoint = "cbpf"
        envelope = _parse_envelope(response, endpoint)
        if envelope["endpoint"] != endpoint:
            raise EnergyChartsResponseError(
                endpoint,
                "endpoint",
                f"expected {endpoint!r}, received {envelope['endpoint']!r}",
            )
        if _optional_string(envelope, "country", endpoint) != "de":
            raise EnergyChartsResponseError(endpoint, "country", "expected de")
        series_ids, records = _parse_series_data(envelope, endpoint)
        borders = {
            "at": ("at", "austria"),
            "be": ("be", "belgium"),
            "ch": ("ch", "switzerland"),
            "cz": ("cz", "czechia", "czechrepublic"),
            "dk": ("dk", "denmark"),
            "fr": ("fr", "france"),
            "lu": ("lu", "luxembourg"),
            "nl": ("nl", "netherlands"),
            "pl": ("pl", "poland"),
        }
        raw_descriptors = envelope["series"]
        if not isinstance(raw_descriptors, list):
            raise EnergyChartsResponseError(endpoint, "series", "expected a list")
        units = _optional_string(envelope, "unit", endpoint)
        if units != "GW":
            raise EnergyChartsResponseError(endpoint, "unit", "expected GW")
        resolution = _parse_iso_duration(
            _optional_string(envelope, "resolution", endpoint), endpoint
        )
        normalized: dict[str, tuple[DataPoint, ...]] = {}
        errors: dict[str, str] = {}
        seen_borders: set[str] = set()
        for descriptor in raw_descriptors:
            if not isinstance(descriptor, Mapping):
                continue
            series_id = descriptor.get("id")
            if not isinstance(series_id, str):
                continue
            if series_id.casefold() == "sum":
                continue
            unit = descriptor.get("unit", units)
            if unit != "GW":
                raise EnergyChartsResponseError(
                    endpoint,
                    f"series.{series_id}.unit",
                    f"expected GW, received {unit!r}",
                )
            names = (series_id, descriptor.get("name", ""))
            tokens = {
                token.casefold()
                for name in names
                if isinstance(name, str)
                for token in re.findall(r"[a-z]+", name)
            }
            matches = [
                border
                for border, aliases in borders.items()
                if any(alias in tokens for alias in aliases)
            ]
            if len(matches) != 1:
                errors[series_id] = "unknown or ambiguous border identifier"
                continue
            border = matches[0]
            if border in seen_borders:
                errors[border] = "duplicate border series"
                continue
            seen_borders.add(border)
            signed_points = _points_for_series(records, series_id, endpoint)
            normalized[f"import_{border}"] = tuple(
                DataPoint(point.timestamp, max(point.value, 0) * 1000)
                for point in signed_points
            )
            normalized[f"export_{border}"] = tuple(
                DataPoint(point.timestamp, max(-point.value, 0) * 1000)
                for point in signed_points
            )
        for border in borders:
            if border not in seen_borders:
                errors.setdefault(border, "border series is missing")
        timezone = _required_timezone(envelope, endpoint)
        if timezone != "Europe/Berlin":
            raise EnergyChartsResponseError(
                endpoint, "timezone", "expected Europe/Berlin for Germany"
            )
        license_value = _optional_string(envelope, "license", endpoint)
        attribution = _optional_string(envelope, "attribution", endpoint)
        return cls(
            series={
                key: PhysicalFlowSeries(
                    points=points,
                    resolution=resolution,
                )
                for key, points in normalized.items()
            },
            source=SourceInfo(
                provider=attribution or ENERGY_CHARTS_ATTRIBUTION,
                endpoint="/v2/cbpf",
                retrieved_at=_require_aware(retrieved_at, endpoint, "retrieved_at"),
                attribution=attribution or ENERGY_CHARTS_ATTRIBUTION,
                license=license_value,
            ),
            errors=errors,
        )


@dataclass(frozen=True, slots=True)
class EnergyChartsData:
    """Validated observations available to integration consumers."""

    frequency: FrequencyData | None
    generation: GenerationData | None
    load: LoadData | None
    price: PriceData | None
    source_status: Mapping[str, SourceStatus]
    flows: PhysicalFlowsData | None = None
    forecasts: Mapping[str, ForecastSeriesData] | None = None
    forecast_errors: Mapping[str, str] | None = None
    local_weather: LocalWeatherData | None = None


@dataclass(frozen=True, slots=True)
class FrequencyData:
    """Grid-frequency observations for a single measurement region."""

    region: str
    unit: str
    timezone: str
    generated_at: datetime
    points: tuple[DataPoint, ...]
    source: SourceInfo

    @classmethod
    def from_response(
        cls, response: object, *, retrieved_at: datetime
    ) -> FrequencyData:
        """Validate and normalize a frequency v2 response."""
        envelope = _parse_envelope(response, "frequency")
        if envelope["endpoint"] != "frequency":
            raise EnergyChartsResponseError(
                "frequency",
                "endpoint",
                f"expected 'frequency', received {envelope['endpoint']!r}",
            )
        series, records = _parse_series_data(envelope, "frequency")
        if len(series) != 1:
            raise EnergyChartsResponseError(
                "frequency", "series", "expected exactly one frequency series"
            )
        series_id = series[0]
        _validate_series_units(envelope, series, "frequency", "Hz")
        points = _points_for_series(records, series_id, "frequency")
        if not points:
            raise EnergyChartsEmptyResponseError("frequency")

        region = _optional_string(envelope, "region", "frequency") or "DE-Freiburg"
        unit = _optional_string(envelope, "unit", "frequency") or "Hz"
        if unit != "Hz":
            raise EnergyChartsResponseError(
                "frequency", "unit", f"expected Hz, received {unit!r}"
            )
        timezone = _required_timezone(envelope, "frequency")
        generated_at = _required_datetime(envelope, "generated_at", "frequency")
        return cls(
            region=region,
            unit=unit,
            timezone=timezone,
            generated_at=generated_at,
            points=points,
            source=SourceInfo(
                provider=ENERGY_CHARTS_ATTRIBUTION,
                endpoint="/v2/frequency",
                retrieved_at=_require_aware(retrieved_at, "frequency", "retrieved_at"),
                attribution=ENERGY_CHARTS_ATTRIBUTION,
                license=_optional_string(envelope, "license", "frequency"),
            ),
        )


@dataclass(frozen=True, slots=True)
class GenerationData:
    """Observed public electricity generation grouped by API series ID."""

    country: str
    unit: str
    timezone: str
    resolution: str | None
    generated_at: datetime
    series: Mapping[str, tuple[DataPoint, ...]]
    source: SourceInfo
    load: LoadData | None
    load_error: str | None
    renewable_share_generation: tuple[DataPoint, ...]
    renewable_share_error: str | None
    renewable_share_load: tuple[DataPoint, ...] = ()
    renewable_share_load_error: str | None = None
    residual_load: tuple[DataPoint, ...] = ()
    residual_load_error: str | None = None

    @classmethod
    def from_response(
        cls, response: object, *, retrieved_at: datetime
    ) -> GenerationData:
        """Validate and normalize public-power generation observations."""
        endpoint = "public_power"
        envelope = _parse_envelope(response, endpoint)
        if envelope["endpoint"] != endpoint:
            raise EnergyChartsResponseError(
                endpoint,
                "endpoint",
                f"expected {endpoint!r}, received {envelope['endpoint']!r}",
            )
        series_ids, records = _parse_series_data(envelope, endpoint)
        non_generation = {
            "load",
            "residual_load",
            "cross_border_electricity_trading",
            "hydro_pumped_storage_consumption",
            "renewable_share_of_load",
            "renewable_share_of_generation",
        }
        generation_ids = tuple(s for s in series_ids if s not in non_generation)
        _validate_series_units(envelope, generation_ids, endpoint, "MW")
        series = {
            series_id: _points_for_series(records, series_id, endpoint)
            for series_id in generation_ids
        }
        if not any(series.values()):
            raise EnergyChartsEmptyResponseError(endpoint)

        country = _optional_string(envelope, "country", endpoint)
        if country != "de":
            raise EnergyChartsResponseError(endpoint, "country", "expected de")
        unit = _optional_string(envelope, "unit", endpoint)
        if unit != "MW":
            raise EnergyChartsResponseError(
                endpoint, "unit", f"expected MW, received {unit!r}"
            )
        resolution = _optional_string(envelope, "resolution", endpoint)
        timezone = _required_timezone(envelope, endpoint)
        generated_at = _required_datetime(envelope, "generated_at", endpoint)
        source = SourceInfo(
            provider=ENERGY_CHARTS_ATTRIBUTION,
            endpoint="/v2/public_power",
            retrieved_at=_require_aware(retrieved_at, endpoint, "retrieved_at"),
            attribution=ENERGY_CHARTS_ATTRIBUTION,
            license=_optional_string(envelope, "license", endpoint),
        )
        load: LoadData | None = None
        load_error: str | None = None
        try:
            if "load" not in series_ids:
                raise EnergyChartsResponseError(endpoint, "series.load", "missing")
            _validate_series_units(envelope, ("load",), endpoint, "MW")
            points = _points_for_series(records, "load", endpoint)
            if not points:
                raise EnergyChartsResponseError(endpoint, "series.load", "no values")
            load = LoadData(
                country=country,
                unit=unit,
                timezone=timezone,
                resolution=resolution,
                generated_at=generated_at,
                points=points,
                source=source,
            )
        except EnergyChartsResponseError as err:
            load_error = str(err)
        residual_load: tuple[DataPoint, ...] = ()
        residual_load_error: str | None = None
        try:
            if "residual_load" not in series_ids:
                raise EnergyChartsResponseError(
                    endpoint, "series.residual_load", "missing"
                )
            _validate_series_units(envelope, ("residual_load",), endpoint, "MW")
            residual_load = _points_for_series(records, "residual_load", endpoint)
            if not residual_load:
                raise EnergyChartsResponseError(
                    endpoint, "series.residual_load", "no values"
                )
        except EnergyChartsResponseError as err:
            residual_load_error = str(err)
        share: tuple[DataPoint, ...] = ()
        share_error: str | None = None
        share_id = "renewable_share_of_generation"
        if share_id in series_ids:
            try:
                _validate_series_units(envelope, (share_id,), endpoint, "%")
                share = _points_for_series(records, share_id, endpoint)
                if any(point.value < 0 or point.value > 100 for point in share):
                    raise EnergyChartsResponseError(
                        endpoint, f"series.{share_id}", "percentage outside 0-100"
                    )
            except EnergyChartsResponseError as err:
                share = ()
                share_error = str(err)
        load_share: tuple[DataPoint, ...] = ()
        load_share_error: str | None = None
        load_share_id = "renewable_share_of_load"
        try:
            if load_share_id not in series_ids:
                raise EnergyChartsResponseError(
                    endpoint, f"series.{load_share_id}", "missing"
                )
            _validate_series_units(envelope, (load_share_id,), endpoint, "%")
            load_share = _points_for_series(records, load_share_id, endpoint)
            if not load_share:
                raise EnergyChartsResponseError(
                    endpoint, f"series.{load_share_id}", "no values"
                )
            if any(point.value < 0 for point in load_share):
                raise EnergyChartsResponseError(
                    endpoint, f"series.{load_share_id}", "negative percentage"
                )
        except EnergyChartsResponseError as err:
            load_share = ()
            load_share_error = str(err)
        return cls(
            country=country,
            unit=unit,
            timezone=timezone,
            resolution=resolution,
            generated_at=generated_at,
            series=series,
            source=source,
            load=load,
            load_error=load_error,
            renewable_share_generation=share,
            renewable_share_error=share_error,
            renewable_share_load=load_share,
            renewable_share_load_error=load_share_error,
            residual_load=residual_load,
            residual_load_error=residual_load_error,
        )


@dataclass(frozen=True, slots=True)
class LoadData:
    """Observed electricity load, when included as a measured series."""

    country: str
    unit: str
    timezone: str
    resolution: str | None
    generated_at: datetime
    points: tuple[DataPoint, ...]
    source: SourceInfo


@dataclass(frozen=True, slots=True)
class ForecastSeriesData:
    """Validated provider forecast series and its declared temporal metadata."""

    field: str
    country: str
    points: tuple[DataPoint, ...]
    resolution: timedelta
    forecast_created_at: datetime
    forecast_horizon: str
    valid_until: datetime
    substituted: bool | None
    source: SourceInfo

    @classmethod
    def from_response(
        cls,
        response: object,
        *,
        field: str,
        country: str,
        retrieved_at: datetime,
    ) -> ForecastSeriesData:
        """Parse one explicitly requested forecast without promoting measurements."""
        endpoint = (
            "ren_share_forecast"
            if field == "renewables_share"
            else "public_power_forecast"
        )
        envelope = _parse_envelope(response, endpoint)
        if envelope["endpoint"] != endpoint:
            raise EnergyChartsResponseError(
                endpoint,
                "endpoint",
                f"expected {endpoint!r}, received {envelope['endpoint']!r}",
            )
        if _optional_string(envelope, "country", endpoint) != country.lower():
            raise EnergyChartsResponseError(endpoint, "country", "mismatch")
        series_ids, records = _parse_series_data(envelope, endpoint)
        if len(series_ids) != 1:
            raise EnergyChartsResponseError(
                endpoint, "series", "expected exactly one requested series"
            )
        series_id = series_ids[0]
        expected_units = "%" if field == "renewables_share" else "MW"
        _validate_series_units(envelope, series_ids, endpoint, expected_units)
        points = _points_for_series(records, series_id, endpoint)
        if not points or any(point.value < 0 for point in points):
            raise EnergyChartsResponseError(
                endpoint, f"series.{series_id}", "expected non-negative forecast values"
            )
        if field == "renewables_share" and any(point.value > 100 for point in points):
            raise EnergyChartsResponseError(
                endpoint, f"series.{series_id}", "percentage outside 0-100"
            )
        resolution_value = _optional_string(envelope, "resolution", endpoint)
        resolution = _parse_iso_duration(resolution_value, endpoint)
        valid_until = _optional_datetime(envelope, "available_until", endpoint)
        if valid_until is None:
            raise EnergyChartsResponseError(
                endpoint, "available_until", "required for forecast validity"
            )
        horizon = _optional_string(envelope, "forecast_type", endpoint)
        if horizon is None:
            raise EnergyChartsResponseError(
                endpoint, "forecast_type", "required forecast horizon is missing"
            )
        raw_descriptors = envelope["series"]
        if (
            not isinstance(raw_descriptors, list)
            or not raw_descriptors
            or not isinstance(raw_descriptors[0], Mapping)
        ):
            raise EnergyChartsResponseError(
                endpoint, "series", "expected a series descriptor"
            )
        descriptor = raw_descriptors[0]
        substitution = envelope.get("substitute", descriptor.get("substitute"))
        if not isinstance(substitution, bool):
            substitution = None
        generated_at = _required_datetime(envelope, "generated_at", endpoint)
        license_value = _optional_string(envelope, "license", endpoint)
        return cls(
            field=field,
            country=country.upper(),
            points=points,
            resolution=resolution,
            forecast_created_at=generated_at,
            forecast_horizon=horizon,
            valid_until=valid_until,
            substituted=substitution,
            source=SourceInfo(
                provider=ENERGY_CHARTS_ATTRIBUTION,
                endpoint=f"/v2/{endpoint}",
                retrieved_at=_require_aware(retrieved_at, endpoint, "retrieved_at"),
                attribution=ENERGY_CHARTS_ATTRIBUTION,
                license=license_value,
            ),
        )


@dataclass(frozen=True, slots=True)
class ForecastData:
    """Independently validated forecast series and per-series failures."""

    country: str
    series: Mapping[str, ForecastSeriesData]
    errors: Mapping[str, str]


@dataclass(frozen=True, slots=True)
class PriceData:
    """Validated day-ahead price intervals and selected current/next points."""

    bidding_zone: str
    unit: str
    timezone: str
    interval_minutes: int
    generated_at: datetime
    current: DataPoint | None
    next_interval: DataPoint | None
    points: tuple[DataPoint, ...]
    license: str
    source: SourceInfo

    @classmethod
    def from_response(
        cls,
        response: object,
        *,
        retrieved_at: datetime,
        now: datetime,
    ) -> PriceData:
        """Validate price data and select the intervals containing now and next."""
        endpoint = "price"
        envelope = _parse_envelope(response, endpoint)
        if envelope["endpoint"] != endpoint:
            raise EnergyChartsResponseError(
                endpoint,
                "endpoint",
                f"expected {endpoint!r}, received {envelope['endpoint']!r}",
            )
        series_ids, records = _parse_series_data(envelope, endpoint)
        if len(series_ids) != 1:
            raise EnergyChartsResponseError(
                endpoint, "series", "expected exactly one day-ahead price series"
            )
        series_id = series_ids[0]
        _validate_series_units(envelope, series_ids, endpoint, "EUR / MWh")
        points = _points_for_series(records, series_id, endpoint)
        if not points:
            raise EnergyChartsEmptyResponseError(endpoint)

        unit = _optional_string(envelope, "unit", endpoint)
        if unit != "EUR / MWh":
            raise EnergyChartsResponseError(
                endpoint, "unit", f"expected 'EUR / MWh', received {unit!r}"
            )
        bidding_zone = _optional_string(envelope, "bidding_zone", endpoint)
        if bidding_zone != "DE-LU":
            raise EnergyChartsResponseError(
                endpoint, "bidding_zone", "only the DE-LU zone is enabled"
            )
        license_value = _optional_string(envelope, "license", endpoint)
        if (
            license_value is None
            or PRICE_LICENSE.casefold() not in license_value.casefold()
        ):
            raise EnergyChartsResponseError(
                endpoint,
                "license",
                "DE-LU price data must declare CC BY 4.0",
            )

        interval_minutes = envelope.get("interval_minutes")
        if (
            isinstance(interval_minutes, bool)
            or not isinstance(interval_minutes, int)
            or interval_minutes <= 0
        ):
            raise EnergyChartsResponseError(
                endpoint, "interval_minutes", "expected a positive integer"
            )
        timezone = _required_timezone(envelope, endpoint)
        generated_at = _required_datetime(envelope, "generated_at", endpoint)
        now_aware = _require_aware(now, endpoint, "now")
        local_now = now_aware.astimezone(ZoneInfo(timezone))
        interval = timedelta(minutes=interval_minutes)
        current_utc = local_now.astimezone(UTC)
        current = next(
            (
                point
                for point in reversed(points)
                if point.timestamp.astimezone(UTC)
                <= current_utc
                < point.timestamp.astimezone(UTC) + interval
            ),
            None,
        )
        next_interval = next(
            (
                point
                for point in points
                if point.timestamp.astimezone(UTC) > current_utc
            ),
            None,
        )
        return cls(
            bidding_zone=bidding_zone,
            unit=unit,
            timezone=timezone,
            interval_minutes=interval_minutes,
            generated_at=generated_at,
            current=current,
            next_interval=next_interval,
            points=points,
            license=license_value,
            source=SourceInfo(
                provider=ENERGY_CHARTS_ATTRIBUTION,
                endpoint="/v2/price",
                retrieved_at=_require_aware(retrieved_at, endpoint, "retrieved_at"),
                attribution=PRICE_ATTRIBUTION,
                license=license_value,
            ),
        )


def _parse_envelope(response: object, endpoint: str) -> JSONMapping:
    """Validate the shared v2 envelope and its required metadata."""
    if not isinstance(response, Mapping):
        raise EnergyChartsResponseError(endpoint, "response", "expected a JSON object")
    for field in ("schema_version", "endpoint", "generated_at", "timezone"):
        if not isinstance(response.get(field), str) or not response[field]:
            raise EnergyChartsResponseError(
                endpoint, field, "required non-empty string is missing"
            )
    if not str(response["schema_version"]).startswith("2."):
        raise EnergyChartsResponseError(
            endpoint, "schema_version", "expected a v2 response"
        )
    _required_datetime(response, "generated_at", endpoint)
    _required_timezone(response, endpoint)
    available_from = _optional_datetime(response, "available_from", endpoint)
    available_until = _optional_datetime(response, "available_until", endpoint)
    if (
        available_from is not None
        and available_until is not None
        and available_until < available_from
    ):
        raise EnergyChartsResponseError(
            endpoint,
            "available_until",
            "must not precede available_from",
        )
    if response.get("deprecated") is not False:
        raise EnergyChartsResponseError(
            endpoint, "deprecated", "endpoint is deprecated or status is missing"
        )
    return response


def _parse_series_data(
    envelope: JSONMapping, endpoint: str
) -> tuple[tuple[str, ...], tuple[tuple[datetime, Mapping[str, object]], ...]]:
    """Validate series descriptors and chronologically ordered rows."""
    raw_series = envelope.get("series")
    if not isinstance(raw_series, list) or not raw_series:
        raise EnergyChartsResponseError(
            endpoint, "series", "expected a non-empty series list"
        )
    series_ids: list[str] = []
    for index, raw_series_item in enumerate(raw_series):
        if not isinstance(raw_series_item, Mapping):
            raise EnergyChartsResponseError(
                endpoint, f"series[{index}]", "expected a JSON object"
            )
        series_id = raw_series_item.get("id")
        if not isinstance(series_id, str) or not series_id:
            raise EnergyChartsResponseError(
                endpoint, f"series[{index}].id", "expected a non-empty string"
            )
        if series_id in series_ids:
            raise EnergyChartsResponseError(
                endpoint, "series", f"duplicate series id {series_id!r}"
            )
        series_ids.append(series_id)

    raw_data = envelope.get("data")
    if not isinstance(raw_data, list) or not raw_data:
        raise EnergyChartsEmptyResponseError(endpoint)
    rows: list[tuple[datetime, Mapping[str, object]]] = []
    previous_timestamp: datetime | None = None
    for index, raw_row in enumerate(raw_data):
        if not isinstance(raw_row, Mapping):
            raise EnergyChartsResponseError(
                endpoint, f"data[{index}]", "expected a JSON object"
            )
        timestamp = _parse_datetime(
            raw_row.get("timestamp"), endpoint, f"data[{index}].timestamp"
        )
        if previous_timestamp is not None and timestamp <= previous_timestamp:
            raise EnergyChartsResponseError(
                endpoint,
                f"data[{index}].timestamp",
                "timestamps must be strictly increasing",
            )
        previous_timestamp = timestamp
        raw_values = raw_row.get("values")
        if not isinstance(raw_values, Mapping):
            raise EnergyChartsResponseError(
                endpoint, f"data[{index}].values", "expected a JSON object"
            )
        if any(not isinstance(key, str) for key in raw_values):
            raise EnergyChartsResponseError(
                endpoint,
                f"data[{index}].values",
                "series keys must be strings",
            )
        unknown_ids = set(raw_values) - set(series_ids)
        if unknown_ids:
            raise EnergyChartsResponseError(
                endpoint,
                f"data[{index}].values",
                f"contains undeclared series: {', '.join(sorted(unknown_ids))}",
            )
        rows.append((timestamp, raw_values))
    return tuple(series_ids), tuple(rows)


def _points_for_series(
    rows: tuple[tuple[datetime, Mapping[str, object]], ...],
    series_id: str,
    endpoint: str,
) -> tuple[DataPoint, ...]:
    """Collect and validate non-null finite values for a series."""
    points: list[DataPoint] = []
    for index, (timestamp, values) in enumerate(rows):
        value = values.get(series_id)
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise EnergyChartsResponseError(
                endpoint,
                f"data[{index}].values.{series_id}",
                "expected a finite number or null",
            )
        numeric_value = float(value)
        if not math.isfinite(numeric_value):
            raise EnergyChartsResponseError(
                endpoint,
                f"data[{index}].values.{series_id}",
                "value must be finite",
            )
        points.append(DataPoint(timestamp=timestamp, value=numeric_value))
    return tuple(points)


def _required_datetime(mapping: JSONMapping, field: str, endpoint: str) -> datetime:
    """Read a required ISO-8601 timestamp."""
    return _parse_datetime(mapping.get(field), endpoint, field)


def _optional_datetime(
    mapping: JSONMapping, field: str, endpoint: str
) -> datetime | None:
    """Read an optional ISO-8601 timestamp, allowing explicit null."""
    value = mapping.get(field)
    if value is None:
        return None
    return _parse_datetime(value, endpoint, field)


def _parse_datetime(value: object, endpoint: str, field: str) -> datetime:
    """Parse an ISO-8601 timestamp and require an explicit UTC offset."""
    if not isinstance(value, str) or not value:
        raise EnergyChartsResponseError(
            endpoint, field, "expected a non-empty ISO-8601 timestamp"
        )
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as err:
        raise EnergyChartsResponseError(
            endpoint, field, "invalid ISO-8601 timestamp"
        ) from err
    return _require_aware(parsed, endpoint, field)


def _parse_iso_duration(value: str | None, endpoint: str) -> timedelta:
    """Parse fixed ISO-8601 durations without guessing calendar durations."""
    if value is None:
        raise EnergyChartsResponseError(
            endpoint, "resolution", "required fixed resolution is missing"
        )
    match = re.fullmatch(
        r"P(?:(?P<days>\d+)D)?(?:T(?:(?P<hours>\d+)H)?"
        r"(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?)?",
        value,
    )
    if match is None:
        raise EnergyChartsResponseError(
            endpoint, "resolution", "expected a fixed ISO-8601 duration"
        )
    duration = timedelta(
        days=int(match.group("days") or 0),
        hours=int(match.group("hours") or 0),
        minutes=int(match.group("minutes") or 0),
        seconds=int(match.group("seconds") or 0),
    )
    if duration <= timedelta(0):
        raise EnergyChartsResponseError(
            endpoint, "resolution", "duration must be positive"
        )
    return duration


def _require_aware(value: datetime, endpoint: str, field: str) -> datetime:
    """Require a timezone-aware datetime."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise EnergyChartsResponseError(endpoint, field, "timezone offset is required")
    return value


def _required_timezone(mapping: JSONMapping, endpoint: str) -> str:
    """Validate an IANA timezone from the response envelope."""
    timezone = mapping.get("timezone")
    if not isinstance(timezone, str) or not timezone:
        raise EnergyChartsResponseError(
            endpoint, "timezone", "required timezone is missing"
        )
    try:
        ZoneInfo(timezone)
    except ZoneInfoNotFoundError as err:
        raise EnergyChartsResponseError(
            endpoint, "timezone", f"unknown IANA timezone {timezone!r}"
        ) from err
    return timezone


def _optional_string(mapping: JSONMapping, field: str, endpoint: str) -> str | None:
    """Read an optional string without accepting invalid non-string values."""
    value = mapping.get(field)
    if value is None:
        return None
    if not isinstance(value, str):
        raise EnergyChartsResponseError(endpoint, field, "expected a string")
    return value


def _validate_series_units(
    envelope: JSONMapping,
    series_ids: tuple[str, ...],
    endpoint: str,
    expected_unit: str,
) -> None:
    """Ensure every series uses the expected envelope or override unit."""
    descriptors = envelope["series"]
    if not isinstance(descriptors, list):
        raise EnergyChartsResponseError(endpoint, "series", "expected a list")
    for descriptor in descriptors:
        if not isinstance(descriptor, Mapping):
            continue
        series_id = descriptor.get("id")
        unit = descriptor.get("unit", envelope.get("unit"))
        if series_id in series_ids and unit is not None and unit != expected_unit:
            raise EnergyChartsResponseError(
                endpoint,
                f"series.{series_id}.unit",
                f"expected {expected_unit!r}, received {unit!r}",
            )
