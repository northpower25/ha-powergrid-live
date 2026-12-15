"""Verify price analysis: ranks, windows, gaps, negative prices and DST."""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.stromnetz_live.analysis import analyze_prices
from custom_components.stromnetz_live.models import DataPoint, PriceData, SourceInfo

BERLIN = ZoneInfo("Europe/Berlin")


def _price(
    start: datetime, values: Sequence[float | None], minutes: int = 60
) -> PriceData:
    """None entries become gaps in the series."""
    step = timedelta(minutes=minutes)
    points = tuple(
        DataPoint(start.astimezone(UTC) + i * step, value)
        for i, value in enumerate(values)
        if value is not None
    )
    source = SourceInfo("Energy-Charts", "price", start, "Energy-Charts", None)
    return PriceData(
        "DE-LU",
        "EUR/MWh",
        "Europe/Berlin",
        minutes,
        start,
        points[0],
        None,
        points,
        "",
        source,
    )


def _day(day: int = 1, month: int = 6) -> datetime:
    return datetime(2026, month, day, tzinfo=BERLIN)


def test_rank_min_max_and_diagnostics_in_local_time() -> None:
    values = [30.0 + h for h in range(24)]
    values[5], values[6], values[7] = -5.0, -5.0, 100.0
    price = _price(_day(), values)
    now = datetime(2026, 6, 1, 8, 30, tzinfo=BERLIN)
    result = analyze_prices(price, now, BERLIN)
    assert result.today_min == -5.0
    assert result.today_max == 100.0
    assert result.rank_total == 24
    assert result.current_rank == 1 + sum(v < 38.0 for v in values)
    assert result.price_zone == "DE-LU"
    assert result.source == "Energy-Charts"
    assert result.calculation_time == now
    assert result.valid_until["current_rank"].astimezone(UTC) == datetime(
        2026, 6, 1, 7, 0, tzinfo=UTC
    )
    assert result.valid_until["today_max"].astimezone(UTC) == datetime(
        2026, 6, 1, 22, 0, tzinfo=UTC
    )


def test_day_follows_the_configured_home_assistant_zone() -> None:
    tokyo = ZoneInfo("Asia/Tokyo")
    price = _price(_day(31, 5), [10.0] * 72)
    now = datetime(2026, 6, 1, 12, tzinfo=tokyo)
    result = analyze_prices(price, now, tokyo)
    assert result.calculation_time.utcoffset() == timedelta(hours=9)
    assert result.today_min == 10.0
    assert result.valid_until["today_min"] == datetime(2026, 6, 2, tzinfo=tokyo)
    # Berlin day data alone does not cover the Tokyo day: no statistics.
    partial = analyze_prices(_price(_day(), [10.0] * 24), now, tokyo)
    assert partial.today_min is None


def test_ties_share_the_best_rank() -> None:
    price = _price(_day(), [10.0] * 12 + [5.0, 5.0] + [10.0] * 10)
    result = analyze_prices(price, datetime(2026, 6, 1, 13, 0, tzinfo=BERLIN), BERLIN)
    assert result.current_rank == 1
    result = analyze_prices(price, datetime(2026, 6, 1, 0, 0, tzinfo=BERLIN), BERLIN)
    assert result.current_rank == 3


def test_windows_use_complete_hours_after_now_across_midnight() -> None:
    today = [50.0] * 24
    tomorrow = [40.0] * 24
    tomorrow[2:5] = [-10.0, -20.0, -10.0]
    tomorrow[12] = 300.0
    price = _price(_day(), today + tomorrow)
    now = datetime(2026, 6, 1, 22, 30, tzinfo=BERLIN)
    result = analyze_prices(price, now, BERLIN)
    assert result.next_cheapest_hour is not None
    assert result.next_cheapest_hour.start == datetime(2026, 6, 2, 3, tzinfo=BERLIN)
    assert result.next_cheapest_hour.average == -20.0
    assert result.next_cheapest_3h is not None
    assert result.next_cheapest_3h.start == datetime(2026, 6, 2, 2, tzinfo=BERLIN)
    assert result.next_cheapest_3h.end == datetime(2026, 6, 2, 5, tzinfo=BERLIN)
    assert result.next_cheapest_3h.average == pytest.approx(-13.33)
    assert result.next_expensive_hour is not None
    assert result.next_expensive_hour.start == datetime(2026, 6, 2, 12, tzinfo=BERLIN)
    assert result.current_rank == 1  # all of today's prices tie
    assert result.today_max == 50.0
    assert result.valid_until["next_cheapest_hour"] == datetime(
        2026, 6, 2, 3, tzinfo=BERLIN
    )


def test_hour_ties_choose_earliest_and_15_minute_hours_are_averaged() -> None:
    quarter = [10.0, 20.0, 30.0, 40.0] * 24  # every hour averages 25
    quarter[8:12] = [0.0, 0.0, 0.0, 50.0]  # 08:00 hour averages 12.5
    price = _price(_day(), quarter, minutes=15)
    now = datetime(2026, 6, 1, 0, 0, tzinfo=BERLIN)
    result = analyze_prices(price, now, BERLIN)
    assert result.next_cheapest_hour is not None
    assert result.next_cheapest_hour.start == datetime(2026, 6, 1, 2, tzinfo=BERLIN)
    assert result.next_cheapest_hour.average == 12.5
    assert result.next_expensive_hour is not None
    assert result.next_expensive_hour.start == datetime(2026, 6, 1, 0, tzinfo=BERLIN)
    assert result.rank_total == 96


def test_missing_intervals_are_never_interpolated() -> None:
    values: list[float | None] = [50.0] * 24
    values[10] = None
    values[14] = -99.0
    price = _price(_day(), values)
    now = datetime(2026, 6, 1, 9, 30, tzinfo=BERLIN)
    result = analyze_prices(price, now, BERLIN)
    assert (result.today_min, result.today_max, result.current_rank) == (None,) * 3
    assert result.valid_until.get("today_min") is None
    assert result.next_cheapest_hour is not None
    assert result.next_cheapest_hour.start == datetime(2026, 6, 1, 14, tzinfo=BERLIN)
    assert result.next_cheapest_3h is not None
    assert result.next_cheapest_3h.start == datetime(2026, 6, 1, 12, tzinfo=BERLIN)
    gap = analyze_prices(price, datetime(2026, 6, 1, 7, tzinfo=BERLIN), BERLIN)
    assert gap.next_cheapest_3h is not None
    assert gap.next_cheapest_3h.start == datetime(2026, 6, 1, 12, tzinfo=BERLIN)

    gap_quarter: list[float | None] = [10.0] * 96
    gap_quarter[9 * 4 + 2] = None
    result = analyze_prices(
        _price(_day(), gap_quarter, minutes=15), now - timedelta(hours=9), BERLIN
    )
    assert result.next_cheapest_hour is not None
    assert result.next_cheapest_hour.start != datetime(2026, 6, 1, 9, tzinfo=BERLIN)
    assert result.current_rank is None


def test_missing_current_interval_disables_current_values_only() -> None:
    price = _price(_day(), [20.0] * 10 + [None] + [20.0] * 13)
    result = analyze_prices(price, datetime(2026, 6, 1, 10, 30, tzinfo=BERLIN), BERLIN)
    assert result.current_negative is None
    assert result.negative_window is None
    assert result.current_rank is None
    assert result.next_cheapest_hour is not None


def test_negative_window_active_upcoming_and_open_ended() -> None:
    values = [20.0] * 24
    values[11:14] = [-1.0, -2.0, -0.5]
    values[20] = -3.0
    price = _price(_day(), values)
    active = analyze_prices(price, datetime(2026, 6, 1, 12, 15, tzinfo=BERLIN), BERLIN)
    assert active.current_negative is True
    window = active.negative_window
    assert window is not None and window.active and not window.open_ended
    assert window.start == datetime(2026, 6, 1, 11, tzinfo=BERLIN)
    assert window.end == datetime(2026, 6, 1, 14, tzinfo=BERLIN)

    upcoming = analyze_prices(price, datetime(2026, 6, 1, 15, tzinfo=BERLIN), BERLIN)
    assert upcoming.current_negative is False
    window = upcoming.negative_window
    assert window is not None and not window.active
    assert window.start == datetime(2026, 6, 1, 20, tzinfo=BERLIN)

    late = analyze_prices(price, datetime(2026, 6, 1, 22, tzinfo=BERLIN), BERLIN)
    assert late.current_negative is False and late.negative_window is None

    tail = _price(_day(), [20.0] * 22 + [-1.0, -1.0])
    result = analyze_prices(tail, datetime(2026, 6, 1, 23, 30, tzinfo=BERLIN), BERLIN)
    assert result.negative_window is not None
    assert result.negative_window.open_ended


def test_negative_window_end_is_unknown_when_followed_by_gap() -> None:
    price = _price(_day(), [20.0, -1.0, None, 20.0])
    result = analyze_prices(price, datetime(2026, 6, 1, 1, 30, tzinfo=BERLIN), BERLIN)
    assert result.negative_window is not None
    assert result.negative_window.open_ended
    assert result.negative_window.end == datetime(2026, 6, 1, 2, tzinfo=BERLIN)


def test_zero_price_is_not_negative() -> None:
    price = _price(_day(), [0.0] * 24)
    result = analyze_prices(price, datetime(2026, 6, 1, 5, tzinfo=BERLIN), BERLIN)
    assert result.current_negative is False and result.negative_window is None


@pytest.mark.parametrize(("month", "day", "hours"), [(3, 29, 23), (10, 25, 25)])
def test_dst_days_use_their_real_length(month: int, day: int, hours: int) -> None:
    start = datetime(2026, month, day, tzinfo=BERLIN)
    price = _price(start, [float(i) for i in range(hours)])
    now = start.astimezone(UTC) + timedelta(hours=hours - 1, minutes=10)
    result = analyze_prices(price, now, BERLIN)
    assert result.rank_total == hours
    assert result.current_rank == hours
    assert result.today_max == hours - 1
    short = _price(start, [float(i) for i in range(hours - 1)])
    assert analyze_prices(short, now - timedelta(hours=1), BERLIN).today_min is None


def test_naive_now_is_rejected() -> None:
    with pytest.raises(ValueError):
        analyze_prices(_price(_day(), [1.0] * 24), datetime(2026, 6, 1, 1), BERLIN)
