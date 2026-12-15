"""Fixture-based tests for forecast parsing and API query parameters."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import aiohttp
import pytest

from custom_components.stromnetz_live.energy_charts_api import EnergyChartsClient
from custom_components.stromnetz_live.forecast import best_green_window
from custom_components.stromnetz_live.models import (
    ForecastSeriesData,
)

NOW = datetime(2026, 12, 15, 12, tzinfo=UTC)
FIXTURE: dict[str, Any] = {
    "schema_version": "2.0",
    "endpoint": "public_power_forecast",
    "country": "de",
    "unit": "MW",
    "resolution": "PT1H",
    "generated_at": "2026-12-15T11:55:00Z",
    "timezone": "UTC",
    "deprecated": False,
    "available_until": "2026-12-17T00:00:00Z",
    "forecast_type": "day-ahead",
    "substitute": False,
    "license": "CC BY 4.0",
    "series": [{"id": "wind", "unit": "MW"}],
    "data": [
        {"timestamp": "2026-12-15T12:00:00Z", "values": {"wind": 20000}},
        {"timestamp": "2026-12-15T13:00:00Z", "values": {"wind": 21000}},
        {"timestamp": "2026-12-15T14:00:00Z", "values": {"wind": 22000}},
    ],
}


class FixtureResponse:
    def __init__(self, payload: object) -> None:
        self.payload = payload
        self.status = 200
        self.headers: dict[str, str] = {}

    async def __aenter__(self) -> FixtureResponse:
        return self

    async def __aexit__(self, exc_type: object, exc: object, traceback: object) -> None:
        return None

    async def json(self, *, content_type: str | None = None) -> object:
        del content_type
        return self.payload


class FixtureSession:
    def __init__(self, payloads: Mapping[tuple[str, str], object]) -> None:
        self.payloads = dict(payloads)
        self.calls: list[tuple[str, dict[str, str]]] = []

    def get(
        self,
        url: str,
        *,
        params: dict[str, str],
        timeout: aiohttp.ClientTimeout,
        headers: dict[str, str],
    ) -> FixtureResponse:
        del timeout, headers
        self.calls.append((url, params))
        endpoint = url.rsplit("/", 1)[-1]
        production_type = params.get("production_type", "renewables_share")
        return FixtureResponse(self.payloads[(endpoint, production_type)])


def _forecast_fixture(
    field: str, *, endpoint: str = "public_power_forecast"
) -> dict[str, Any]:
    result = deepcopy(FIXTURE)
    result["endpoint"] = endpoint
    result["unit"] = "%" if field == "renewables_share" else "MW"
    result["series"] = [
        {
            "id": "renewable_share_of_load" if field == "renewables_share" else field,
            "unit": result["unit"],
        }
    ]
    series_id = result["series"][0]["id"]
    for row in result["data"]:
        row["values"] = {series_id: 50 if field == "renewables_share" else 10_000}
    return result


def test_forecast_parser_keeps_provider_and_substitution_metadata() -> None:
    fixture = _forecast_fixture("wind")
    parsed = ForecastSeriesData.from_response(
        fixture,
        field="wind",
        country="de",
        retrieved_at=NOW,
    )
    assert parsed.forecast_horizon == "day-ahead"
    assert parsed.resolution == timedelta(hours=1)
    assert parsed.substituted is False
    assert parsed.points[0].value == 10_000

    substituted = deepcopy(fixture)
    substituted["substitute"] = True
    parsed_substituted = ForecastSeriesData.from_response(
        substituted,
        field="wind",
        country="de",
        retrieved_at=NOW,
    )
    assert (
        best_green_window(
            parsed_substituted.points,
            resolution=parsed_substituted.resolution,
            now=NOW,
            substituted=parsed_substituted.substituted,
        )
        is None
    )


@pytest.mark.asyncio
async def test_client_requests_only_forecast_endpoints_and_preserves_partial_data() -> (
    None
):
    series = {
        ("public_power_forecast", "wind"): _forecast_fixture("wind"),
        ("public_power_forecast", "solar"): _forecast_fixture("solar"),
        ("public_power_forecast", "load"): _forecast_fixture("load"),
        ("ren_share_forecast", "renewables_share"): _forecast_fixture(
            "renewables_share", endpoint="ren_share_forecast"
        ),
    }
    session = FixtureSession(series)
    client = EnergyChartsClient(
        cast(aiohttp.ClientSession, session),
        request_interval=timedelta(0),
        max_retries=0,
    )
    data = await client.async_get_forecast_data(country="DE", now=NOW)
    assert set(data.series) == {
        "generation_wind",
        "generation_solar",
        "load",
        "renewables_share",
    }
    assert data.errors == {}
    assert len(session.calls) == 4
    assert all("/v2/" in url for url, _ in session.calls)
    assert all(params["country"] == "de" for _, params in session.calls)
