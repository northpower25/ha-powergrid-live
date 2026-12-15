"""Tests for simultaneous physical border flows."""

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.stromnetz_live.models import DataPoint
from custom_components.stromnetz_live.power_flow import summarize_physical_flows


def test_flow_dependency_requires_all_borders_and_matching_load() -> None:
    now = datetime(2026, 12, 15, 12, tzinfo=UTC)
    flows = {"FR": DataPoint(now, 300), "NL": DataPoint(now, -100)}

    def calculate(data: dict[str, DataPoint], load: DataPoint):
        return summarize_physical_flows(
            data,
            required_borders={"FR", "NL"},
            load=load,
            now=now,
            max_age=timedelta(minutes=15),
        )

    result = calculate(flows, DataPoint(now, 1000))
    assert result is not None
    assert (result.import_mw, result.export_mw, result.net_import_mw) == (300, 100, 200)
    assert result.import_dependency == 20
    assert calculate({"FR": flows["FR"]}, DataPoint(now, 1000)) is None
    assert calculate(flows, DataPoint(now - timedelta(minutes=15), 1000)) is None


def test_flow_dependency_rejects_negative_load_and_future_snapshot() -> None:
    now = datetime(2026, 12, 15, 12, tzinfo=UTC)
    flow = {"FR": DataPoint(now, -300)}
    result = summarize_physical_flows(
        flow,
        required_borders={"FR"},
        load=DataPoint(now, 1000),
        now=now,
        max_age=timedelta(minutes=15),
    )
    assert result is not None and result.import_dependency == 0
    assert (
        summarize_physical_flows(
            flow,
            required_borders={"FR"},
            load=DataPoint(now, 0),
            now=now,
            max_age=timedelta(minutes=15),
        )
        is None
    )
    assert (
        summarize_physical_flows(
            flow,
            required_borders={"FR"},
            load=DataPoint(now, 1000),
            now=now - timedelta(seconds=1),
            max_age=timedelta(minutes=15),
        )
        is None
    )
    with pytest.raises(ValueError):
        summarize_physical_flows(
            flow,
            required_borders=set(),
            load=DataPoint(now, 1000),
            now=now,
            max_age=timedelta(minutes=15),
        )
