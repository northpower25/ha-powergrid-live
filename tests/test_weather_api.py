"""Fixture-based tests for Bright Sky local-weather parsing."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import cast

import aiohttp
import pytest

from custom_components.stromnetz_live import weather_api
from custom_components.stromnetz_live.weather_api import (
    BrightSkyClient,
    BrightSkyClientError,
    BrightSkyResponseError,
    LocalWeatherData,
)

NOW = datetime(2026, 12, 15, 12, tzinfo=UTC)
WEATHER = {
    "weather": [
        {
            "timestamp": "2026-12-15T11:50:00Z",
            "temperature": 8.5,
            "precipitation": 0.1,
            "wind_speed": 14.4,
            "wind_direction": 270,
            "cloud_cover": 65,
            "condition": "rain",
        }
    ]
}
ALERTS = {
    "alerts": [
        {"id": "warning-1", "level": 3},
        {"id": "warning-2", "severity": "severe"},
    ]
}


def test_current_weather_values_and_declared_warning_levels() -> None:
    data = LocalWeatherData.from_responses(WEATHER, ALERTS, retrieved_at=NOW)
    assert data.temperature == 8.5
    assert data.precipitation == 0.1
    assert data.wind_speed == 14.4
    assert data.wind_direction == 270
    assert data.cloud_cover == 65
    assert data.condition == "rain"
    assert data.warning_count == 2
    assert data.highest_warning_level == 3
    assert data.source.attribution == "DWD data via Bright Sky"


def test_missing_values_are_not_replaced_and_unknown_warning_levels_fail() -> None:
    data = LocalWeatherData.from_responses(
        {"weather": [{"timestamp": "2026-12-15T11:50:00Z"}]},
        {"alerts": []},
        retrieved_at=NOW,
    )
    assert data.temperature is None
    assert data.wind_speed is None
    assert data.warning_count == 0
    assert data.highest_warning_level is None
    with pytest.raises(BrightSkyResponseError, match="DWD level"):
        LocalWeatherData.from_responses(
            WEATHER,
            {"alerts": [{"level": 5}]},
            retrieved_at=NOW,
        )


def test_future_observations_are_rejected() -> None:
    future = {
        "weather": [{"timestamp": "2026-12-15T12:01:00Z"}],
    }
    with pytest.raises(BrightSkyResponseError, match="future"):
        LocalWeatherData.from_responses(future, {"alerts": []}, retrieved_at=NOW)


class _Response:
    def __init__(self, payload: object, status: int = 200) -> None:
        self.payload = payload
        self.status = status

    async def __aenter__(self) -> _Response:
        return self

    async def __aexit__(self, *_args: object) -> None:
        return None

    async def json(self, *, content_type: str | None = None) -> object:
        return self.payload


class _Session:
    def __init__(self, *, status: int = 200) -> None:
        self.status = status
        self.requests: list[tuple[str, dict[str, str]]] = []

    def get(self, url: str, *, params: dict[str, str], **_kwargs: object) -> _Response:
        self.requests.append((url, params))
        payload = WEATHER if url.endswith("/current_weather") else ALERTS
        return _Response(payload, self.status)


@pytest.mark.asyncio
async def test_client_sends_opted_in_location_and_hides_coordinates_on_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(weather_api, "REQUEST_INTERVAL", timedelta(0))
    session = _Session()
    client = BrightSkyClient(
        cast(aiohttp.ClientSession, session),
        52.52,
        13.405,
        base_url="https://example.test",
    )
    data = await client.async_get_local_weather(now=NOW)
    assert data.temperature == 8.5
    assert len(session.requests) == 2
    assert all(
        params == {"lat": "52.52000", "lon": "13.40500"}
        for _, params in session.requests
    )

    failed = BrightSkyClient(
        cast(aiohttp.ClientSession, _Session(status=503)), 52.52, 13.405
    )
    with pytest.raises(BrightSkyClientError) as error:
        await failed.async_get_local_weather(now=NOW)
    assert "52.52" not in str(error.value)
    assert "13.405" not in str(error.value)


def test_client_rejects_invalid_coordinates() -> None:
    with pytest.raises(ValueError, match="latitude"):
        BrightSkyClient(cast(aiohttp.ClientSession, _Session()), 91, 0)
