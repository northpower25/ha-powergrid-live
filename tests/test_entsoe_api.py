"""Tests for ENTSO-E physical-flow normalization and request semantics."""

from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any, cast

import pytest
from aiohttp import ClientSession

from custom_components.stromnetz_live.entsoe_api import (
    NEIGHBOR_AREAS,
    EntsoeClient,
    EntsoeResponseError,
    _parse_physical_flow_xml,
)

FLOW_XML = """\
<Publication_MarketDocument>
  <type>A11</type>
  <TimeSeries>
    <in_Domain.mRID>{in_domain}</in_Domain.mRID>
    <out_Domain.mRID>{out_domain}</out_Domain.mRID>
    <quantity_Measure_Unit.name>MAW</quantity_Measure_Unit.name>
    <Period>
      <timeInterval>
        <start>2026-12-14T00:00Z</start>
        <end>2026-12-14T00:45Z</end>
      </timeInterval>
      <resolution>PT15M</resolution>
      <Point><position>1</position><quantity>12.5</quantity></Point>
      <Point><position>3</position><quantity>0</quantity></Point>
    </Period>
  </TimeSeries>
</Publication_MarketDocument>
"""


def _xml(in_domain: str, out_domain: str) -> bytes:
    return FLOW_XML.format(in_domain=in_domain, out_domain=out_domain).encode()


def test_parser_preserves_gaps_and_normalizes_utc_timestamps() -> None:
    points = _parse_physical_flow_xml(
        _xml("DE", "FR"),
        in_domain="DE",
        out_domain="FR",
    )

    assert [point.value for point in points.points] == [12.5, 0]
    assert points.points[0].timestamp == datetime.fromisoformat(
        "2026-12-14T00:00:00+00:00"
    )
    assert points.points[1].timestamp == datetime.fromisoformat(
        "2026-12-14T00:30:00+00:00"
    )
    assert points.resolution.total_seconds() == 900


@pytest.mark.parametrize(
    ("body", "in_domain", "out_domain", "message"),
    [
        (
            _xml("DE", "FR").replace(b"<quantity>12.5", b"<quantity>-12.5"),
            "DE",
            "FR",
            "negative",
        ),
        (
            _xml("DE", "FR").replace(b"<type>A11</type>", b""),
            "DE",
            "FR",
            "document type",
        ),
        (
            _xml("DE", "FR").replace(
                b"<in_Domain.mRID>DE</in_Domain.mRID>", b""
            ),
            "DE",
            "FR",
            "unexpected in-domain",
        ),
        (
            _xml("DE", "FR").replace(b">MAW<", b">MWH<"),
            "DE",
            "FR",
            "unexpected flow unit",
        ),
        (_xml("DE", "FR"), "FR", "DE", "unexpected in-domain"),
        (
            b"<Acknowledgement_MarketDocument />",
            "DE",
            "FR",
            "not a market document",
        ),
    ],
)
def test_parser_rejects_ambiguous_or_invalid_flow_data(
    body: bytes,
    in_domain: str,
    out_domain: str,
    message: str,
) -> None:
    with pytest.raises(EntsoeResponseError, match=message):
        _parse_physical_flow_xml(body, in_domain=in_domain, out_domain=out_domain)


class _Response:
    status = 200

    def __init__(self, body: bytes) -> None:
        self.content = self
        self.body = body

    async def readexactly(self, size: int) -> bytes:
        if len(self.body) < size:
            raise asyncio.IncompleteReadError(self.body, size)
        return self.body[:size]

    async def __aenter__(self) -> _Response:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None


class _Session:
    def __init__(self, failing: tuple[str, str] | None = None) -> None:
        self.calls: list[dict[str, Any]] = []
        self.failing = failing

    def get(self, url: str, *, params: dict[str, str], **kwargs: Any) -> _Response:
        self.calls.append(params)
        if self.failing == (params["in_Domain"], params["out_Domain"]):
            return _Response(b"")
        return _Response(_xml(params["in_Domain"], params["out_Domain"]))


@pytest.mark.asyncio
async def test_client_requests_both_directions_and_aggregates_denmark() -> None:
    session = _Session()
    client = EntsoeClient(
        cast(ClientSession, session),
        "private-token",
        endpoint="https://example.test/api",
    )
    result = await client.async_get_physical_flows(
        now=datetime.fromisoformat("2026-12-14T22:53:00+00:00")
    )

    german_area = "10Y1001A1001A83F"
    france_area = NEIGHBOR_AREAS["fr"][0]
    assert len(session.calls) == 20
    assert {
        (call["in_Domain"], call["out_Domain"])
        for call in session.calls
        if call["in_Domain"] == german_area or call["out_Domain"] == german_area
    } == {
        (german_area, france_area),
        (france_area, german_area),
        *(
            (german_area, area)
            for country_areas in NEIGHBOR_AREAS.values()
            for area in country_areas
        ),
        *(
            (area, german_area)
            for country_areas in NEIGHBOR_AREAS.values()
            for area in country_areas
        ),
    }
    assert all(call["documentType"] == "A11" for call in session.calls)
    assert all(call["securityToken"] == "private-token" for call in session.calls)
    assert result.series["import_dk"].points[0].value == 25
    assert result.series["export_dk"].points[0].value == 25
    assert not result.errors
    assert result.source.license is None


@pytest.mark.asyncio
async def test_client_marks_partial_country_failure_without_zero_fallback() -> None:
    germany = "10Y1001A1001A83F"
    denmark_second_zone = NEIGHBOR_AREAS["dk"][1]
    session = _Session(failing=(denmark_second_zone, germany))
    client = EntsoeClient(
        cast(ClientSession, session),
        "private-token",
        endpoint="https://example.test/api",
    )
    result = await client.async_get_physical_flows(
        now=datetime.fromisoformat("2026-12-14T22:53:00+00:00")
    )

    assert "export_dk" in result.errors
    assert "export_dk" not in result.series
    assert "import_dk" in result.series
