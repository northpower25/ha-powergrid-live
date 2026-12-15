"""Fixture-based tests for Energy-Charts physical border-flow data."""

from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import aiohttp
import pytest

from custom_components.stromnetz_live.energy_charts_api import EnergyChartsClient
from custom_components.stromnetz_live.models import PhysicalFlowsData

NOW = datetime(2026, 12, 15, 12, tzinfo=UTC)
BORDERS = ("at", "be", "ch", "cz", "dk", "fr", "lu", "nl", "pl")
FIXTURE: dict[str, Any] = {
    "schema_version": "2.0",
    "endpoint": "cbpf",
    "country": "de",
    "unit": "GW",
    "resolution": "PT15M",
    "generated_at": "2026-12-15T11:55:00Z",
    "timezone": "Europe/Berlin",
    "deprecated": False,
    "available_until": "2026-12-15T12:15:00Z",
    "license": "CC BY 4.0",
    "attribution": "Energy-Charts.info",
    "series": [
        *({"id": border, "name": border.upper(), "unit": "GW"} for border in BORDERS),
        {"id": "sum", "name": "Sum", "unit": "GW"},
    ],
    "data": [
        {
            "timestamp": "2026-12-15T12:00:00Z",
            "values": {
                **{border: 0.1 for border in BORDERS},
                "fr": -0.05,
                "sum": 0.75,
            },
        }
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
    def __init__(self, payload: object) -> None:
        self.payload = payload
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
        return FixtureResponse(self.payload)


def test_flow_parser_converts_signed_gw_to_mw_without_double_counting_sum() -> None:
    parsed = PhysicalFlowsData.from_energy_charts_response(FIXTURE, retrieved_at=NOW)
    assert parsed.errors == {}
    assert parsed.series["import_at"].points[0].value == 100
    assert parsed.series["export_fr"].points[0].value == 50
    assert parsed.series["import_fr"].points[0].value == 0
    assert parsed.series["import_nl"].points[0].value == 100
    assert parsed.series["import_nl"].resolution == timedelta(minutes=15)
    assert parsed.source.endpoint == "/v2/cbpf"


@pytest.mark.asyncio
async def test_client_uses_only_cbpf_and_country_de() -> None:
    session = FixtureSession(deepcopy(FIXTURE))
    client = EnergyChartsClient(
        cast(aiohttp.ClientSession, session),
        request_interval=timedelta(0),
        max_retries=0,
    )
    flows = await client.async_get_physical_flows(now=NOW)
    url, params = session.calls[0]
    assert url == "https://api.energy-charts.info/v2/cbpf"
    assert params["country"] == "de"
    assert set(flows.series) == {
        *(f"import_{border}" for border in BORDERS),
        *(f"export_{border}" for border in BORDERS),
    }
