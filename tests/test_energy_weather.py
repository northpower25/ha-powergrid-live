"""Tests for the approved energy-weather model."""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.stromnetz_live.energy_weather import (
    EnergyForecast,
    WeatherWarning,
    calculate_energy_weather,
)

NOW = datetime(2026, 12, 15, 11, tzinfo=UTC)
ZONE = ZoneInfo("Europe/Berlin")


def _forecast(
    wind: float, solar: float, share: float, hours: int
) -> tuple[EnergyForecast, ...]:
    return tuple(
        EnergyForecast(
            NOW + timedelta(hours=i), NOW + timedelta(hours=i + 1), wind, solar, share
        )
        for i in range(hours)
    )


def _calculate(
    forecasts: tuple[EnergyForecast, ...],
    warnings: tuple[WeatherWarning, ...] | None = (),
):
    return calculate_energy_weather(
        forecasts,
        warnings,
        now=NOW,
        timezone=ZONE,
        wind_capacity_mw=100,
        solar_capacity_mw=100,
    )


def test_energy_weather_score_and_wind_priority() -> None:
    result = _calculate(_forecast(60, 50, 70, 1))
    assert result is not None
    assert result.state == "high_wind"
    assert result.score == 80
    assert result.risk_score == 100


def test_dark_doldrum_requires_six_contiguous_hours() -> None:
    assert _calculate(_forecast(20, 5, 20, 5)).state is None
    assert _calculate(_forecast(20, 5, 20, 6)).state == "dark_doldrum"
    with_gap = _forecast(20, 5, 20, 6)
    assert _calculate(with_gap[:3] + with_gap[4:]).state is None


def test_warning_priority_and_unknown_warning_coverage() -> None:
    forecast = _forecast(20, 5, 20, 1)
    assert _calculate(forecast, None) is None
    flood = _calculate(forecast, (WeatherWarning(3, "Flood", "DE-BY"),))
    assert flood is not None and flood.state == "flood_risk"
    wind = _calculate(
        forecast,
        tuple(WeatherWarning(2, "Storm", r) for r in ("DE-BY", "DE-NI", "DE-SH")),
    )
    assert wind is not None and wind.state == "storm_risk"
    multiple = _calculate(
        forecast,
        (
            WeatherWarning(3, "Storm Gusts", "DE-BY"),
            WeatherWarning(3, "Ice", "DE-BY"),
        ),
    )
    assert multiple is not None and multiple.state == "multi_event"
    result = _calculate(forecast, (WeatherWarning(2, "Storm", None),))
    assert result is not None and result.state is None
    with pytest.raises(ValueError):
        _calculate(forecast, (WeatherWarning(5, "Storm", "DE-SH"),))


def test_water_regions_snow_ice_and_unrelated_warnings() -> None:
    forecast = _forecast(30, 20, 50, 1)
    water = tuple(WeatherWarning(2, "Heavy Rain", str(i)) for i in range(5))
    result = _calculate(forecast, water)
    assert result is not None and result.state == "flood_risk"
    result = _calculate(forecast, (WeatherWarning(3, "Heavy Snow", None),))
    assert result is not None and result.state == "snow_risk"
    result = _calculate(forecast, (WeatherWarning(3, "Freezing Rain", None),))
    assert result is not None and result.state == "ice_risk"
    result = _calculate(forecast, (WeatherWarning(3, "Heat", None),))
    assert (
        result is not None
        and result.state is None
        and result.risk_score == 25
        and result.diagnostic_reason == "unclassified_warning_event"
    )


def test_low_solar_state_is_not_reported_at_night() -> None:
    night = datetime(2026, 12, 15, 2, tzinfo=UTC)
    interval = EnergyForecast(night, night + timedelta(hours=1), 30, 5, 50)
    result = calculate_energy_weather(
        (interval,),
        (),
        now=night,
        timezone=ZONE,
        wind_capacity_mw=100,
        solar_capacity_mw=100,
    )
    assert result is not None and result.state == "normal"
