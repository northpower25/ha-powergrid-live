"""Tests for Energy-Charts response validation and HTTP behavior."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, cast

import aiohttp
import pytest

from custom_components.stromnetz_live.energy_charts_api import (
    EnergyChartsClient,
    EnergyChartsHTTPError,
    EnergyChartsInvalidResponseError,
    EnergyChartsRateLimitError,
    EnergyChartsTimeoutError,
)
from custom_components.stromnetz_live.models import (
    EnergyChartsEmptyResponseError,
    EnergyChartsResponseError,
    FrequencyData,
    GenerationData,
    PriceData,
)

SAMPLE_DIR = Path(__file__).parent / "sample_responses"
RETRIEVED_AT = datetime.fromisoformat("2026-12-13T21:40:00+01:00")
NOW = datetime.fromisoformat("2026-12-13T21:47:00+01:00")


def _sample_response(name: str) -> dict[str, Any]:
    """Load a checked-in, representative API response."""
    return cast(
        dict[str, Any],
        json.loads((SAMPLE_DIR / name).read_text(encoding="utf-8")),
    )


class FakeResponse:
    """Minimal asynchronous response for deterministic HTTP tests."""

    def __init__(
        self,
        *,
        status: int = 200,
        payload: object = None,
        headers: dict[str, str] | None = None,
        invalid_json: bool = False,
    ) -> None:
        self.status = status
        self.headers = headers or {}
        self.payload = payload
        self.invalid_json = invalid_json

    async def __aenter__(self) -> FakeResponse:
        return self

    async def __aexit__(
        self, exc_type: object, exc: object, traceback: object
    ) -> None:
        return None

    async def json(self, *, content_type: str | None = None) -> object:
        if self.invalid_json:
            raise json.JSONDecodeError("invalid json", "!", 0)
        return self.payload


class FakeSession:
    """Return queued responses and record calls without opening a socket."""

    def __init__(self, responses: list[FakeResponse | Exception]) -> None:
        self.responses = list(responses)
        self.urls: list[str] = []
        self.params: list[dict[str, str]] = []

    def get(
        self,
        url: str,
        *,
        params: dict[str, str],
        timeout: aiohttp.ClientTimeout,
        headers: dict[str, str],
    ) -> FakeResponse:
        del timeout, headers
        self.urls.append(url)
        self.params.append(params)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


async def _no_sleep(delay: float) -> None:
    """Avoid real waits while checking retry behavior."""
    del delay


def _client(session: FakeSession, *, max_retries: int = 0) -> EnergyChartsClient:
    """Build a client with deterministic network timing."""
    return EnergyChartsClient(
        cast(aiohttp.ClientSession, session),
        base_url="http://energy-charts.test",
        request_interval=timedelta(0),
        max_retries=max_retries,
        sleep=_no_sleep,
    )


async def test_successful_endpoint_responses_are_normalized() -> None:
    """Parse frequency, generation, optional load and current/next prices."""
    frequency_raw = _sample_response("frequency.json")
    generation_raw = _sample_response("generation.json")
    price_raw = _sample_response("price.json")
    session = FakeSession(
        [
            FakeResponse(payload=frequency_raw),
            FakeResponse(payload=generation_raw),
            FakeResponse(payload=price_raw),
        ]
    )
    client = _client(session)

    frequency = await client.async_get_frequency_data(now=NOW)
    generation = await client.async_get_generation_data(now=NOW)
    price = await client.async_get_price_data(now=NOW)

    assert isinstance(frequency, FrequencyData)
    assert frequency.region == "DE-Freiburg"
    assert frequency.points[-1].value == 50.009
    assert isinstance(generation, GenerationData)
    assert generation.series["wind_onshore"][-1].value == 8510.0
    assert generation.load is not None
    assert generation.load.points[-1].value == 43000.0
    assert generation.renewable_share_generation[-1].value == 51
    assert "load" not in generation.series
    assert "renewable_share_of_generation" not in generation.series
    assert isinstance(price, PriceData)
    assert price.current is not None and price.current.value == 78.9
    assert price.next_interval is not None and price.next_interval.value == -3.4
    assert session.urls == [
        "http://energy-charts.test/v2/frequency",
        "http://energy-charts.test/v2/public_power",
        "http://energy-charts.test/v2/price",
    ]
    assert session.params[0]["region"] == "DE-Freiburg"
    assert session.params[1]["country"] == "de"
    assert session.params[2]["bzn"] == "DE-LU"


async def test_missing_or_invalid_load_does_not_discard_generation() -> None:
    """Report a bad load series independently of valid generation."""
    for mode in ("missing", "null", "unit", "nan"):
        response = _sample_response("generation.json")
        if mode == "missing":
            response["series"] = [s for s in response["series"] if s["id"] != "load"]
            for row in response["data"]:
                del row["values"]["load"]
        elif mode == "null":
            for row in response["data"]:
                row["values"]["load"] = None
        elif mode == "unit":
            next(s for s in response["series"] if s["id"] == "load")["unit"] = "MWh"
        else:
            response["data"][0]["values"]["load"] = float("nan")
        result = GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)
        assert result.series["wind_onshore"]
        assert result.load is None
        assert result.load_error


async def test_load_zero_is_valid_but_missing_unit_or_wrong_country_is_not() -> None:
    """Do not confuse zero with missing values or guess units and region."""
    response = _sample_response("generation.json")
    response["data"][-1]["values"]["load"] = 0
    result = GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)
    assert result.load is not None
    assert result.load.points[-1].value == 0
    response["country"] = "fr"
    with pytest.raises(EnergyChartsResponseError, match="country"):
        GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)
    response["country"] = "de"
    response["unit"] = None
    with pytest.raises(EnergyChartsResponseError, match="unit"):
        GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)


async def test_invalid_renewable_share_is_reported_without_losing_power() -> None:
    """Keep independent series if a percentage has an invalid unit or value."""
    for mode in ("unit", "range"):
        response = _sample_response("generation.json")
        if mode == "unit":
            response["series"][-1]["unit"] = "MW"
        else:
            response["data"][-1]["values"]["renewable_share_of_generation"] = 101
        generation = GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)
        assert generation.load is not None
        assert generation.series["solar"]
        assert not generation.renewable_share_generation
        assert generation.renewable_share_error


async def test_renewable_load_share_preserves_values_above_100() -> None:
    response = _sample_response("generation.json")
    response["series"].append(
        {
            "id": "renewable_share_of_load",
            "name": "Renewable share of load",
            "unit": "%",
        }
    )
    response["data"][0]["values"]["renewable_share_of_load"] = 0
    response["data"][1]["values"]["renewable_share_of_load"] = 112.5
    generation = GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)
    assert [point.value for point in generation.renewable_share_load] == [0, 112.5]
    assert "renewable_share_of_load" not in generation.series
    assert generation.renewable_share_load_error is None

    missing = GenerationData.from_response(
        _sample_response("generation.json"), retrieved_at=RETRIEVED_AT
    )
    assert not missing.renewable_share_load
    assert missing.renewable_share_load_error

    for mode in ("unit", "negative", "nan"):
        invalid = _sample_response("generation.json")
        invalid["series"].append(
            {
                "id": "renewable_share_of_load",
                "name": "Renewable share of load",
                "unit": "MW" if mode == "unit" else "%",
            }
        )
        invalid["data"][1]["values"]["renewable_share_of_load"] = (
            -1 if mode == "negative" else float("nan") if mode == "nan" else 10
        )
        generation = GenerationData.from_response(invalid, retrieved_at=RETRIEVED_AT)
        assert not generation.renewable_share_load
        assert generation.renewable_share_load_error
        assert generation.series["solar"]
        assert generation.load is not None


async def test_timeout_is_reported_structurally() -> None:
    """Do not leak raw timeout details to consumers."""
    session = FakeSession([TimeoutError()])
    with pytest.raises(EnergyChartsTimeoutError) as error:
        await _client(session).async_get_frequency_data(now=NOW)

    assert error.value.endpoint == "v2/frequency"
    assert error.value.status is None


async def test_http_error_is_reported_without_retry_for_client_errors() -> None:
    """Expose HTTP error status and avoid retrying permanent client errors."""
    session = FakeSession([FakeResponse(status=400)])
    with pytest.raises(EnergyChartsHTTPError) as error:
        await _client(session).async_get_frequency_data(now=NOW)

    assert error.value.status == 400
    assert len(session.urls) == 1


async def test_rate_limit_retry_honors_retry_after() -> None:
    """Retry a 429 response only after its requested delay."""
    session = FakeSession(
        [
            FakeResponse(status=429, headers={"Retry-After": "0"}),
            FakeResponse(payload=_sample_response("frequency.json")),
        ]
    )
    client = _client(session, max_retries=1)

    result = await client.async_get_frequency_data(now=NOW)

    assert result.points
    assert len(session.urls) == 2


async def test_rate_limit_after_retries_has_structured_exception() -> None:
    """Stop after the configured bounded retry count."""
    session = FakeSession(
        [
            FakeResponse(status=429, headers={"Retry-After": "7"}),
            FakeResponse(status=429, headers={"Retry-After": "9"}),
        ]
    )
    with pytest.raises(EnergyChartsRateLimitError) as error:
        await _client(session, max_retries=1).async_get_frequency_data(now=NOW)

    assert error.value.retry_after == 9
    assert error.value.status == 429
    assert len(session.urls) == 2


async def test_invalid_json_is_reported() -> None:
    """Reject non-JSON success responses."""
    session = FakeSession([FakeResponse(invalid_json=True)])
    with pytest.raises(EnergyChartsInvalidResponseError):
        await _client(session).async_get_frequency_data(now=NOW)


async def test_empty_response_is_rejected() -> None:
    """Treat empty records as missing data, not a successful empty model."""
    response = _sample_response("frequency.json")
    response["data"] = []

    with pytest.raises(EnergyChartsEmptyResponseError):
        FrequencyData.from_response(response, retrieved_at=RETRIEVED_AT)


async def test_invalid_timestamp_and_non_finite_values_are_rejected() -> None:
    """Validate timestamps and numeric values before exposing data."""
    response = _sample_response("frequency.json")
    response["data"][0]["timestamp"] = "not-a-timestamp"
    with pytest.raises(EnergyChartsResponseError) as timestamp_error:
        FrequencyData.from_response(response, retrieved_at=RETRIEVED_AT)
    assert timestamp_error.value.field == "data[0].timestamp"

    response = _sample_response("generation.json")
    response["data"][0]["values"]["wind_onshore"] = float("nan")
    with pytest.raises(EnergyChartsResponseError) as value_error:
        GenerationData.from_response(response, retrieved_at=RETRIEVED_AT)
    assert value_error.value.field == "data[0].values.wind_onshore"


async def test_price_requires_allowed_zone_license_and_price_series() -> None:
    """Reject prices without the MVP's explicit DE-LU license."""
    response = _sample_response("price.json")
    response["license"] = "restricted"

    with pytest.raises(EnergyChartsResponseError) as error:
        PriceData.from_response(
            response,
            retrieved_at=RETRIEVED_AT,
            now=NOW,
        )
    assert error.value.field == "license"
