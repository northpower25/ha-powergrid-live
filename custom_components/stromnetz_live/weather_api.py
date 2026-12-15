"""Fixture-testable Bright Sky current-weather and warning client."""

from __future__ import annotations

import asyncio
import json
import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final, cast

import aiohttp

from .models import SourceInfo

API_BASE_URL: Final = "https://api.brightsky.dev"
REQUEST_TIMEOUT: Final = aiohttp.ClientTimeout(total=20)
REQUEST_INTERVAL: Final = timedelta(seconds=2)
MAX_WEATHER_AGE: Final = timedelta(minutes=90)


class BrightSkyClientError(Exception):
    """A Bright Sky request failed without including private coordinates."""


class BrightSkyResponseError(ValueError):
    """A Bright Sky payload did not satisfy the supported response contract."""


@dataclass(frozen=True, slots=True)
class LocalWeatherData:
    """Provider observations; unsupported/missing values remain unavailable."""

    timestamp: datetime
    temperature: float | None
    precipitation: float | None
    wind_speed: float | None
    wind_direction: float | None
    cloud_cover: float | None
    condition: str | None
    warning_count: int
    highest_warning_level: int | None
    source: SourceInfo

    @classmethod
    def from_responses(
        cls,
        weather_response: object,
        alerts_response: object,
        *,
        retrieved_at: datetime,
    ) -> LocalWeatherData:
        """Validate current observations and preserve only declared DWD levels."""
        weather = _mapping(weather_response, "current_weather")
        records = weather.get("weather")
        if not isinstance(records, list) or not records:
            raise BrightSkyResponseError("current_weather.weather is empty")
        candidates = [
            record
            for record in records
            if isinstance(record, Mapping) and isinstance(record.get("timestamp"), str)
        ]
        if not candidates:
            raise BrightSkyResponseError("current_weather has no timestamped record")
        selected = max(
            candidates,
            key=lambda record: _timestamp(record["timestamp"], "weather.timestamp"),
        )
        timestamp = _timestamp(selected["timestamp"], "weather.timestamp")
        if timestamp > retrieved_at.astimezone(UTC):
            raise BrightSkyResponseError("weather timestamp is in the future")
        temperature = _optional_number(selected, "temperature")
        precipitation = _optional_number(selected, "precipitation")
        wind_speed = _optional_number(selected, "wind_speed")
        wind_direction = _optional_number(selected, "wind_direction")
        cloud_cover = _optional_number(selected, "cloud_cover")
        condition = selected.get("condition")
        if condition is not None and (
            not isinstance(condition, str)
            or condition
            not in {"dry", "fog", "rain", "sleet", "snow", "hail", "thunderstorm"}
        ):
            raise BrightSkyResponseError("weather.condition is unsupported")
        if cloud_cover is not None and not 0 <= cloud_cover <= 100:
            raise BrightSkyResponseError("weather.cloud_cover is outside 0-100")
        if wind_direction is not None and not 0 <= wind_direction <= 360:
            raise BrightSkyResponseError("weather.wind_direction is outside 0-360")
        if any(
            value is not None and value < 0 for value in (precipitation, wind_speed)
        ):
            raise BrightSkyResponseError("weather contains a negative quantity")

        alerts = _mapping(alerts_response, "alerts")
        raw_alerts = alerts.get("alerts")
        if not isinstance(raw_alerts, list):
            raise BrightSkyResponseError("alerts.alerts is missing")
        levels: list[int] = []
        for index, alert in enumerate(raw_alerts):
            if not isinstance(alert, Mapping):
                raise BrightSkyResponseError(f"alerts.alerts[{index}] is invalid")
            level = alert.get("level")
            if level is None:
                continue
            if (
                isinstance(level, bool)
                or not isinstance(level, int)
                or level not in range(1, 5)
            ):
                raise BrightSkyResponseError(
                    f"alerts.alerts[{index}].level is not a DWD level from 1 to 4"
                )
            levels.append(level)
        return cls(
            timestamp=timestamp,
            temperature=temperature,
            precipitation=precipitation,
            wind_speed=wind_speed,
            wind_direction=wind_direction,
            cloud_cover=cloud_cover,
            condition=condition,
            warning_count=len(raw_alerts),
            highest_warning_level=max(levels) if levels else None,
            source=SourceInfo(
                provider="Bright Sky / DWD",
                endpoint="/current_weather + /alerts",
                retrieved_at=retrieved_at.astimezone(UTC),
                attribution="DWD data via Bright Sky",
                license=None,
            ),
        )


class BrightSkyClient:
    """Fetch opted-in local weather using Home Assistant's configured location."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        latitude: float,
        longitude: float,
        *,
        base_url: str = API_BASE_URL,
    ) -> None:
        if not math.isfinite(latitude) or not -90 <= latitude <= 90:
            raise ValueError("latitude must be between -90 and 90")
        if not math.isfinite(longitude) or not -180 <= longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")
        self._session = session
        self._latitude = latitude
        self._longitude = longitude
        self._base_url = base_url.rstrip("/")
        self._lock = asyncio.Lock()
        self._last_request: float | None = None

    async def async_get_local_weather(self, *, now: datetime) -> LocalWeatherData:
        """Fetch current weather and active alerts with explicit coordinates."""
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("now must be timezone-aware")
        params = {
            "lat": f"{self._latitude:.5f}",
            "lon": f"{self._longitude:.5f}",
        }
        weather, alerts = await asyncio.gather(
            self._async_get_json("/current_weather", params=params),
            self._async_get_json("/alerts", params=params),
        )
        return LocalWeatherData.from_responses(
            weather,
            alerts,
            retrieved_at=now,
        )

    async def _async_get_json(
        self, endpoint: str, *, params: Mapping[str, str]
    ) -> object:
        """Make a bounded GET and never include coordinates in error text."""
        async with self._lock:
            if self._last_request is not None:
                delay = REQUEST_INTERVAL.total_seconds() - (
                    asyncio.get_running_loop().time() - self._last_request
                )
                if delay > 0:
                    await asyncio.sleep(delay)
            self._last_request = asyncio.get_running_loop().time()
        try:
            async with self._session.get(
                f"{self._base_url}{endpoint}",
                params=dict(params),
                timeout=REQUEST_TIMEOUT,
                headers={"Accept": "application/json"},
            ) as response:
                if response.status >= 400:
                    raise BrightSkyClientError(f"{endpoint}: HTTP {response.status}")
                try:
                    return cast(object, await response.json(content_type=None))
                except (json.JSONDecodeError, UnicodeDecodeError) as err:
                    raise BrightSkyClientError(
                        f"{endpoint}: response is not valid JSON"
                    ) from err
        except BrightSkyClientError:
            raise
        except (aiohttp.ClientError, TimeoutError) as err:
            raise BrightSkyClientError(f"{endpoint}: request failed") from err


def _mapping(response: object, endpoint: str) -> Mapping[str, object]:
    if not isinstance(response, Mapping):
        raise BrightSkyResponseError(f"{endpoint} response is not an object")
    return response


def _timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise BrightSkyResponseError(f"{field} is not an ISO timestamp")
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as err:
        raise BrightSkyResponseError(f"{field} is not an ISO timestamp") from err
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise BrightSkyResponseError(f"{field} has no UTC offset")
    return timestamp.astimezone(UTC)


def _optional_number(record: Mapping[str, object], key: str) -> float | None:
    value = record.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BrightSkyResponseError(f"weather.{key} is not numeric")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise BrightSkyResponseError(f"weather.{key} is not finite")
    return numeric


__all__ = ["MAX_WEATHER_AGE"]
