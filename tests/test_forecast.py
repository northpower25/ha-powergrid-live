"""Tests for forecast-only green-window analysis."""

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.stromnetz_live.forecast import best_green_window
from custom_components.stromnetz_live.models import DataPoint


def test_green_window_uses_future_complete_intervals_and_earliest_tie() -> None:
    start = datetime(2026, 12, 15, 12, tzinfo=UTC)
    points = tuple(
        DataPoint(start + timedelta(hours=index), value)
        for index, value in enumerate((99, 40, 50, 60, 40, 50, 60))
    )
    result = best_green_window(
        points,
        resolution=timedelta(hours=1),
        now=start + timedelta(minutes=1),
        substituted=False,
    )
    assert result is not None
    assert result.start == start + timedelta(hours=1)
    assert result.end == start + timedelta(hours=4)
    assert result.average_share == 50


def test_green_window_refuses_gaps_and_unverified_substitution() -> None:
    start = datetime(2026, 12, 15, 12, tzinfo=UTC)
    points = tuple(
        DataPoint(start + timedelta(minutes=15 * index), 50)
        for index in range(12)
        if index != 5
    )

    def calculate(data: tuple[DataPoint, ...], substituted: bool | None):
        return best_green_window(
            data, resolution=timedelta(minutes=15), now=start, substituted=substituted
        )

    assert calculate(points, False) is None
    complete = tuple(
        DataPoint(start + timedelta(minutes=15 * index), 50) for index in range(12)
    )
    assert calculate(complete, True) is None
    assert calculate(complete, None) is None
    assert calculate(complete, False) is not None


def test_green_window_rejects_bad_time_axis() -> None:
    now = datetime(2026, 12, 15, 12, tzinfo=UTC)
    with pytest.raises(ValueError, match="duplicate"):
        best_green_window(
            (DataPoint(now, 10), DataPoint(now, 20)),
            resolution=timedelta(hours=1),
            now=now,
            substituted=False,
        )
    with pytest.raises(ValueError, match="resolution"):
        best_green_window(
            (),
            resolution=timedelta(minutes=40),
            now=now,
            substituted=False,
        )
