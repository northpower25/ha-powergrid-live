"""Analysis of verified, non-substituted forecast intervals."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite

from .models import DataPoint


@dataclass(frozen=True, slots=True)
class GreenWindow:
    """A complete three-hour renewable-load-share forecast."""

    start: datetime
    end: datetime
    average_share: float


def best_green_window(
    points: tuple[DataPoint, ...],
    *,
    resolution: timedelta,
    now: datetime,
    substituted: bool | None,
) -> GreenWindow | None:
    """Find the best complete future window without filling forecast gaps."""
    duration = timedelta(hours=3)
    if now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    if resolution <= timedelta(0) or duration % resolution:
        raise ValueError("resolution must divide three hours exactly")
    # A missing substitution flag cannot establish that the data is a forecast.
    if substituted is not False:
        return None
    if any(
        point.timestamp.utcoffset() is None
        or not isfinite(point.value)
        or point.value < 0
        for point in points
    ):
        raise ValueError("invalid forecast observation")
    ordered = sorted(points, key=lambda point: point.timestamp.astimezone(UTC))
    values = {point.timestamp.astimezone(UTC): point.value for point in ordered}
    if len(values) != len(ordered):
        raise ValueError("duplicate forecast timestamp")
    count = duration // resolution
    current = now.astimezone(UTC)
    candidates: list[tuple[float, datetime]] = []
    for start in sorted(values):
        if start < current:
            continue
        window = [values.get(start + index * resolution) for index in range(count)]
        if any(value is None for value in window):
            continue
        average = sum(value for value in window if value is not None) / count
        candidates.append((average, start))
    if not candidates:
        return None
    average, start = min(candidates, key=lambda item: (-item[0], item[1]))
    return GreenWindow(start=start, end=start + duration, average_share=average)
