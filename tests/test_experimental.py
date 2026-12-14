"""Verify versioned experimental calculations and calendar boundaries."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.stromnetz_live.experimental import (
    day_median,
    price_plan,
    settings,
    signal,
    stress,
)
from custom_components.stromnetz_live.models import DataPoint, PriceData, SourceInfo


def _price(date: datetime, count: int) -> PriceData:
    start = date.astimezone(UTC)
    points = tuple(
        DataPoint(start + timedelta(hours=i), float(i - 10)) for i in range(count)
    )
    source = SourceInfo("Energy-Charts", "price", start, "Energy-Charts", None)
    return PriceData(
        "DE-LU",
        "EUR/MWh",
        "Europe/Berlin",
        60,
        start,
        points[0],
        points[1],
        points,
        "",
        source,
    )


@pytest.mark.parametrize(
    ("date", "hours"),
    [
        (datetime(2026, 3, 29, tzinfo=ZoneInfo("Europe/Berlin")), 23),
        (datetime(2026, 10, 25, tzinfo=ZoneInfo("Europe/Berlin")), 25),
        (datetime(2026, 6, 1, tzinfo=ZoneInfo("Europe/Berlin")), 24),
    ],
)
def test_price_day_and_plan_handle_dst_and_gaps(date: datetime, hours: int) -> None:
    price = _price(date, hours)
    assert day_median(price, date) == (hours - 1) / 2 - 10
    plan = price_plan(price, date)
    assert plan is not None
    assert plan["cheapest_1h"]["average"] == -10
    assert plan["expensive_1h"]["average"] == hours - 11
    assert plan["cheapest_3h"]["average"] == -9
    assert plan["cheapest_6h"]["average"] == -7.5
    missing = replace(price, points=price.points[:4] + price.points[5:])
    assert day_median(missing, date) is None
    assert price_plan(missing, date) is None


def test_signal_boundaries_and_options() -> None:
    cfg = settings({})
    assert signal(60, 10, 10, cfg) == "GREEN"
    assert signal(60, 10.01, 10, cfg) == "YELLOW"
    assert signal(35, -20, -10, cfg) == "YELLOW"
    assert signal(34.99, -20, -10, cfg) == "RED"
    cfg = settings({"signal_green_share": 70, "signal_yellow_share": 20})
    assert signal(60, 10, 10, cfg) == "YELLOW"
    with pytest.raises(ValueError):
        settings({"signal_yellow_share": 70, "signal_green_share": 60})
    with pytest.raises(ValueError):
        settings(
            {
                "weight_load": 0,
                "weight_frequency": 0,
                "weight_renewables": 0,
                "weight_price": 0,
            }
        )


def test_price_plan_checks_every_quarter_hour() -> None:
    date = datetime(2026, 6, 1, tzinfo=ZoneInfo("Europe/Berlin"))
    price = _price(date, 24)
    start = date.astimezone(UTC)
    points = tuple(
        DataPoint(
            start + timedelta(minutes=15 * index),
            -10.0 if 1 <= index <= 12 else 100.0,
        )
        for index in range(96)
    )
    plan = price_plan(replace(price, interval_minutes=15, points=points), date)
    assert plan is not None
    assert plan["cheapest_3h"]["average"] == -10
    assert plan["cheapest_3h"]["start"] == "2026-06-01T00:15:00+02:00"


def test_stress_weights_clamping_and_boundaries() -> None:
    cfg = settings({})
    assert stress(30000, 0, 100, 0, cfg) == (0, "normal")
    assert stress(80000, 0.2, 0, 200, cfg) == (100, "critical")
    assert stress(55000, -0.1, 50, 100, cfg) == (50, "stressed")
    assert stress(100000, 1, -1, 1000, cfg) == (100, "critical")
    changed = settings(
        {
            "weight_load": 1,
            "weight_frequency": 0,
            "weight_renewables": 0,
            "weight_price": 0,
        }
    )
    assert stress(55000, 0, 100, 0, changed) == (50, "stressed")
