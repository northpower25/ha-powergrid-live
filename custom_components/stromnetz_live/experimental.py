"""Versioned experimental indicators, independent of the dashboard."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime, time, timedelta
from math import isfinite
from statistics import median
from zoneinfo import ZoneInfo

from .models import PriceData

MODEL_VERSION = 1
DEFAULTS: dict[str, float] = {
    "signal_green_share": 60,
    "signal_yellow_share": 35,
    "signal_median_factor": 1,
    "load_low_mw": 30000,
    "load_high_mw": 80000,
    "frequency_high_hz": 0.2,
    "price_low": 0,
    "price_high": 200,
    "weight_load": 40,
    "weight_frequency": 30,
    "weight_renewables": 15,
    "weight_price": 15,
    "stress_observation": 25,
    "stress_high": 50,
    "stress_critical": 75,
}


def settings(options: Mapping[str, float]) -> dict[str, float]:
    """Return configured values and reject inconsistent configurations."""
    result = {key: float(options.get(key, value)) for key, value in DEFAULTS.items()}
    if not (
        all(isfinite(value) for value in result.values())
        and 0 <= result["signal_yellow_share"] <= result["signal_green_share"] <= 100
        and 0 <= result["signal_median_factor"] <= 10
        and 0 <= result["load_low_mw"] < result["load_high_mw"]
        and result["frequency_high_hz"] > 0
        and result["price_low"] < result["price_high"]
        and all(
            result[k] >= 0
            for k in (
                "weight_load",
                "weight_frequency",
                "weight_renewables",
                "weight_price",
            )
        )
        and sum(
            result[k]
            for k in (
                "weight_load",
                "weight_frequency",
                "weight_renewables",
                "weight_price",
            )
        )
        > 0
        and 0
        <= result["stress_observation"]
        < result["stress_high"]
        < result["stress_critical"]
        <= 100
    ):
        raise ValueError("Invalid experimental indicator settings")
    return result


def day_median(price: PriceData, now: datetime) -> float | None:
    """Median of a complete local calendar day, including DST days."""
    zone = ZoneInfo(price.timezone)
    date = now.astimezone(zone).date()
    start = datetime.combine(date, time.min, zone).astimezone(UTC)
    end = datetime.combine(date + timedelta(days=1), time.min, zone).astimezone(UTC)
    interval = timedelta(minutes=price.interval_minutes)
    if (end - start) % interval:
        return None
    points = {
        p.timestamp.astimezone(UTC): p.value
        for p in price.points
        if start <= p.timestamp.astimezone(UTC) < end
    }
    count = (end - start) // interval
    if len(points) != count:
        return None
    values = []
    for index in range(count):
        value = points.get(start + index * interval)
        if value is None:
            return None
        values.append(value)
    return float(median(values))


def price_plan(
    price: PriceData, now: datetime
) -> dict[str, dict[str, str | float]] | None:
    """Find complete one-, three- and six-hour windows within the local day."""
    if day_median(price, now) is None or 60 % price.interval_minutes:
        return None
    zone = ZoneInfo(price.timezone)
    date = now.astimezone(zone).date()
    start = datetime.combine(date, time.min, zone).astimezone(UTC)
    end = datetime.combine(date + timedelta(days=1), time.min, zone).astimezone(UTC)
    step = timedelta(minutes=price.interval_minutes)
    points = {p.timestamp.astimezone(UTC): p.value for p in price.points}
    result: dict[str, dict[str, str | float]] = {}
    for hours in (1, 3, 6):
        windows: list[tuple[float, datetime]] = []
        cursor = start
        while cursor + timedelta(hours=hours) <= end:
            count = hours * 60 // price.interval_minutes
            values = [points.get(cursor + index * step) for index in range(count)]
            if all(value is not None for value in values):
                windows.append(
                    (
                        sum(value for value in values if value is not None) / count,
                        cursor,
                    )
                )
            cursor += step
        if not windows:
            return None
        choices = [("cheapest", min(windows))]
        if hours == 1:
            choices.append(
                (
                    "expensive",
                    max(windows, key=lambda item: (item[0], -item[1].timestamp())),
                )
            )
        for label, (average, begin) in choices:
            result[f"{label}_{hours}h"] = {
                "start": begin.astimezone(zone).isoformat(),
                "end": (begin + timedelta(hours=hours)).astimezone(zone).isoformat(),
                "average": round(average, 2),
            }
    return result


def signal(
    renewables: float, price: float, daily_median: float, cfg: Mapping[str, float]
) -> str:
    """Classify the renewable generation share and the current market price."""
    if (
        renewables >= cfg["signal_green_share"]
        and price <= daily_median * cfg["signal_median_factor"]
    ):
        return "GREEN"
    if renewables >= cfg["signal_yellow_share"]:
        return "YELLOW"
    return "RED"


def stress(
    load: float,
    deviation: float,
    renewables: float,
    price: float,
    cfg: Mapping[str, float],
) -> tuple[float, str]:
    """Return an experimental weighted score and its configurable label."""

    def clip(value: float) -> float:
        return min(1.0, max(0.0, value))

    terms = (
        (
            clip(
                (load - cfg["load_low_mw"]) / (cfg["load_high_mw"] - cfg["load_low_mw"])
            ),
            cfg["weight_load"],
        ),
        (clip(abs(deviation) / cfg["frequency_high_hz"]), cfg["weight_frequency"]),
        (clip(1 - renewables / 100), cfg["weight_renewables"]),
        (
            clip((price - cfg["price_low"]) / (cfg["price_high"] - cfg["price_low"])),
            cfg["weight_price"],
        ),
    )
    score = round(
        100
        * sum(value * weight for value, weight in terms)
        / sum(weight for _, weight in terms),
        2,
    )
    status = (
        "critical"
        if score >= cfg["stress_critical"]
        else "stressed"
        if score >= cfg["stress_high"]
        else "observation"
        if score >= cfg["stress_observation"]
        else "normal"
    )
    return score, status
