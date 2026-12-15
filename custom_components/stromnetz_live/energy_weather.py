"""Fixture-testable energy-weather indicator; no weather data is fetched here."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite
from zoneinfo import ZoneInfo

DE_INSTALLED_CAPACITY_MW = {
    "wind_onshore": 72_800,
    "wind_offshore": 11_800,
    "solar": 122_700,
}
INSTALLED_CAPACITY_SOURCE = "User-provided reference values; not dynamically updated"


@dataclass(frozen=True, slots=True)
class EnergyForecast:
    """Forecast quantities for one half-open interval."""

    start: datetime
    end: datetime
    wind_mw: float
    solar_mw: float
    renewable_share: float


@dataclass(frozen=True, slots=True)
class WeatherWarning:
    """Active warning with validated category and region/state identifier."""

    level: int
    event: str
    region: str | None


@dataclass(frozen=True, slots=True)
class EnergyWeather:
    """Calculated indicator; state can be unknown with a valid score."""

    state: str | None
    score: int
    wind_percent: float
    solar_percent: float
    renewable_share: float
    risk_score: int
    active_events: tuple[str, ...]
    diagnostic_reason: str | None


WARNING_EVENTS = {
    "storm": "wind",
    "storm gusts": "wind",
    "severe storm gusts": "wind",
    "hurricane gusts": "wind",
    "hurricane winds": "wind",
    "heavy rain": "water",
    "continuous rain": "water",
    "flood": "water",
    "snow": "snow",
    "heavy snow": "snow",
    "ice": "ice",
    "freezing rain": "ice",
    "freezing conditions": "ice",
}


def _interpolate(value: float, points: tuple[tuple[float, float], ...]) -> float:
    if value <= points[0][0]:
        return points[0][1]
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if value <= x2:
            return y1 + (value - x1) * (y2 - y1) / (x2 - x1)
    return points[-1][1]


def calculate_energy_weather(
    forecasts: tuple[EnergyForecast, ...],
    warnings: tuple[WeatherWarning, ...] | None,
    *,
    now: datetime,
    timezone: ZoneInfo,
    wind_capacity_mw: float,
    solar_capacity_mw: float,
) -> EnergyWeather | None:
    """Apply approved thresholds without assuming missing values or warnings."""
    if (
        now.utcoffset() is None
        or not isfinite(wind_capacity_mw)
        or not isfinite(solar_capacity_mw)
        or wind_capacity_mw <= 0
        or solar_capacity_mw <= 0
    ):
        raise ValueError("invalid timestamp or installed capacity")
    if warnings is None:
        return None
    if any(warning.level not in (1, 2, 3, 4) for warning in warnings):
        raise ValueError("invalid DWD warning level")
    categories = {
        warning.event.casefold(): WARNING_EVENTS.get(warning.event.casefold())
        for warning in warnings
    }
    if any(
        interval.start.utcoffset() is None
        or interval.end.utcoffset() is None
        or interval.start.astimezone(UTC) >= interval.end.astimezone(UTC)
        or any(
            not isfinite(value) or value < 0
            for value in (interval.wind_mw, interval.solar_mw, interval.renewable_share)
        )
        for interval in forecasts
    ):
        raise ValueError("invalid forecast interval")
    ordered = sorted(forecasts, key=lambda interval: interval.start.astimezone(UTC))
    if any(
        left.end.astimezone(UTC) > right.start.astimezone(UTC)
        for left, right in zip(ordered, ordered[1:])
    ):
        raise ValueError("overlapping forecast intervals")
    current_time = now.astimezone(UTC)
    current = next(
        (
            interval
            for interval in ordered
            if interval.start.astimezone(UTC)
            <= current_time
            < interval.end.astimezone(UTC)
        ),
        None,
    )
    if current is None:
        return None
    wind = current.wind_mw / wind_capacity_mw * 100
    solar = current.solar_mw / solar_capacity_mw * 100
    risk = 100 - 25 * max((warning.level for warning in warnings), default=0)
    wind_score = _interpolate(wind, ((0, 0), (20, 25), (40, 50), (60, 75), (80, 100)))
    solar_score = _interpolate(solar, ((0, 0), (10, 25), (25, 50), (50, 75), (75, 100)))
    score = round(0.4 * wind_score + 0.4 * solar_score + 0.2 * risk)

    wind_warnings = [
        w for w in warnings if categories[w.event.casefold()] == "wind" and w.level >= 2
    ]
    water_warnings = [
        w
        for w in warnings
        if categories[w.event.casefold()] == "water" and w.level >= 2
    ]
    wind_regions = {w.region for w in wind_warnings if w.region is not None}
    water_regions = {w.region for w in water_warnings if w.region is not None}
    storm = any(w.level >= 3 for w in wind_warnings) or len(wind_regions) >= 3
    flood = any(w.level >= 3 for w in water_warnings) or len(water_regions) >= 5
    snow = any(
        categories[w.event.casefold()] == "snow" and w.level >= 3 for w in warnings
    )
    ice = any(
        categories[w.event.casefold()] == "ice" and w.level >= 3 for w in warnings
    )
    unclassified = any(category is None for category in categories.values())
    unknown_risk = (not storm and any(w.region is None for w in wind_warnings)) or (
        not flood and any(w.region is None for w in water_warnings)
    )
    high_wind = wind >= 60
    solar_high = solar >= 50
    local_hour = now.astimezone(timezone).hour
    solar_low = solar < 10 and 8 <= local_hour < 16

    dark: bool | None = False
    if current.renewable_share < 25 and wind < 25 and solar < 10:
        cursor = current_time
        target = cursor + timedelta(hours=6)
        dark = None
        for interval in ordered:
            if interval.end.astimezone(UTC) <= cursor:
                continue
            if interval.start.astimezone(UTC) > cursor:
                break
            if (
                interval.renewable_share >= 25
                or interval.wind_mw / wind_capacity_mw >= 0.25
                or interval.solar_mw / solar_capacity_mw >= 0.10
            ):
                dark = False
                break
            cursor = interval.end.astimezone(UTC)
            if cursor >= target:
                dark = True
                break
    if sum((storm, flood, snow, ice)) >= 2:
        state = "multi_event"
    elif unclassified:
        state = None
    elif unknown_risk:
        state = None
    elif storm:
        state = "storm_risk"
    elif flood:
        state = "flood_risk"
    elif snow:
        state = "snow_risk"
    elif ice:
        state = "ice_risk"
    elif dark:
        state = "dark_doldrum"
    elif dark is None:
        state = None
    elif high_wind:
        state = "high_wind"
    elif solar_high:
        state = "solar_high"
    elif solar_low:
        state = "solar_low"
    else:
        state = "normal"
    active_events = tuple(
        event
        for event, active in (
            ("storm_risk", storm),
            ("flood_risk", flood),
            ("snow_risk", snow),
            ("ice_risk", ice),
            ("dark_doldrum", dark is True),
            ("high_wind", high_wind),
            ("solar_high", solar_high),
            ("solar_low", solar_low),
        )
        if active
    )
    if sum((storm, flood, snow, ice)) >= 2:
        active_events = ("multi_event", *active_events)
    if not active_events and state == "normal":
        active_events = ("normal",)
    return EnergyWeather(
        state=state,
        score=score,
        wind_percent=wind,
        solar_percent=solar,
        renewable_share=current.renewable_share,
        risk_score=risk,
        active_events=active_events,
        diagnostic_reason=("unclassified_warning_event" if unclassified else None),
    )
