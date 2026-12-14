"""Pure analysis of day-ahead price series. Values only, never recommendations."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, time, timedelta, tzinfo
from math import isfinite
from typing import Any

from .models import PriceData

HOUR = timedelta(hours=1)


@dataclass(frozen=True, slots=True)
class PriceWindow:
    """A run of complete, consecutive hours with its mean price."""

    start: datetime
    end: datetime
    average: float


@dataclass(frozen=True, slots=True)
class NegativeWindow:
    """Consecutive negative-price intervals; end is the end of the last known one."""

    start: datetime
    end: datetime
    active: bool
    open_ended: bool


@dataclass(frozen=True, slots=True)
class PriceAnalysis:
    """Analysis values in Home Assistant local time; None means not computable."""

    calculation_time: datetime
    source: str
    price_zone: str
    unit: str
    source_endpoint: str
    last_update: datetime
    generated_at: datetime
    interval_minutes: int
    input_start: datetime | None
    input_end: datetime | None
    input_count: int
    current_rank: int | None = None
    rank_total: int | None = None
    today_min: float | None = None
    today_max: float | None = None
    next_cheapest_hour: PriceWindow | None = None
    next_cheapest_3h: PriceWindow | None = None
    next_expensive_hour: PriceWindow | None = None
    negative_window: NegativeWindow | None = None
    current_negative: bool | None = None
    valid_until: dict[str, datetime] = field(default_factory=dict)


def _hour_windows(
    points: dict[datetime, float], interval: timedelta, zone: tzinfo
) -> list[PriceWindow]:
    """Complete hours (UTC instants) starting on a local full hour; gaps are skipped."""
    if HOUR % interval:
        return []
    steps = HOUR // interval
    windows = []
    for start in sorted(points):
        local = start.astimezone(zone)
        if local.minute or local.second or local.microsecond:
            continue
        values = [points.get(start + index * interval) for index in range(steps)]
        if any(value is None for value in values):
            continue
        windows.append(PriceWindow(start, start + HOUR, sum(values) / steps))  # type: ignore[arg-type]
    return windows


def _runs(hours: list[PriceWindow], length: int) -> list[PriceWindow]:
    """Windows of `length` back-to-back hours; gaps break a run."""
    runs = []
    for index in range(len(hours) - length + 1):
        chunk = hours[index : index + length]
        if all(a.end == b.start for a, b in zip(chunk, chunk[1:], strict=False)):
            average = sum(h.average for h in chunk) / length
            runs.append(PriceWindow(chunk[0].start, chunk[-1].end, average))
    return runs


def _cheap(window: PriceWindow) -> tuple[float, datetime]:
    return window.average, window.start


def _expensive(window: PriceWindow) -> tuple[float, datetime]:
    return -window.average, window.start


def _negative_window(
    points: dict[datetime, float], interval: timedelta, now: datetime, zone: tzinfo
) -> NegativeWindow | None:
    """The running negative-price window, else the next one that starts later."""
    run: list[datetime] = []
    runs: list[list[datetime]] = []
    for start in sorted(points):
        if points[start] < 0 and (not run or start == run[-1] + interval):
            run.append(start)
            continue
        if run:
            runs.append(run)
        run = [start] if points[start] < 0 else []
    if run:
        runs.append(run)
    for candidate in runs:
        end = candidate[-1] + interval
        if end > now:
            return NegativeWindow(
                candidate[0].astimezone(zone),
                end.astimezone(zone),
                candidate[0] <= now,
                end not in points,
            )
    return None


def _day_values(
    points: dict[datetime, float], interval: timedelta, now: datetime, zone: tzinfo
) -> dict[datetime, float] | None:
    """All intervals of the local day (DST-aware), or None if any is missing."""
    local_date = now.astimezone(zone).date()
    start = datetime.combine(local_date, time.min, zone).astimezone(UTC)
    end = datetime.combine(local_date + timedelta(days=1), time.min, zone).astimezone(
        UTC
    )
    if (end - start) % interval:
        return None
    values = {}
    for index in range((end - start) // interval):
        timestamp = start + index * interval
        if timestamp not in points:
            return None
        values[timestamp] = points[timestamp]
    return values


def analyze_prices(price: PriceData, now: datetime, zone: tzinfo) -> PriceAnalysis:
    """Derive rank, extrema, price windows and the negative-price window.

    Statistics of the local calendar day require every interval of that day.
    Window searches use all published, gap-free hours starting at or after now.
    """
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    now = now.astimezone(UTC)
    interval = timedelta(minutes=price.interval_minutes)
    points = {
        p.timestamp.astimezone(UTC): p.value
        for p in price.points
        if isfinite(p.value)
    }
    values: dict[str, Any] = {}
    valid: dict[str, datetime] = {}
    current = next((s for s in points if s <= now < s + interval), None)

    day = _day_values(points, interval, now, zone)
    if day is not None:
        end_of_day = max(day) + interval
        values["today_min"] = min(day.values())
        values["today_max"] = max(day.values())
        valid["today_min"] = valid["today_max"] = end_of_day.astimezone(zone)
        if current is not None and current in day:
            values["current_rank"] = 1 + sum(v < day[current] for v in day.values())
            values["rank_total"] = len(day)
            valid["current_rank"] = (current + interval).astimezone(zone)

    hours = [w for w in _hour_windows(points, interval, zone) if w.start >= now]
    for key, window in (
        ("next_cheapest_hour", min(hours, key=_cheap, default=None)),
        ("next_cheapest_3h", min(_runs(hours, 3), key=_cheap, default=None)),
        ("next_expensive_hour", min(hours, key=_expensive, default=None)),
    ):
        if window is not None:
            values[key] = PriceWindow(
                window.start.astimezone(zone),
                window.end.astimezone(zone),
                round(window.average, 2),
            )
            valid[key] = window.start.astimezone(zone)

    if current is not None:
        values["current_negative"] = points[current] < 0
        values["negative_window"] = _negative_window(points, interval, now, zone)
        valid["negative_window"] = (current + interval).astimezone(zone)

    return PriceAnalysis(
        calculation_time=now.astimezone(zone),
        source=price.source.attribution,
        price_zone=price.bidding_zone,
        unit=price.unit,
        source_endpoint=price.source.endpoint,
        last_update=price.source.retrieved_at,
        generated_at=price.generated_at,
        interval_minutes=price.interval_minutes,
        input_start=min(points).astimezone(zone) if points else None,
        input_end=(max(points) + interval).astimezone(zone) if points else None,
        input_count=len(points),
        valid_until=valid,
        **values,
    )
