"""Tests for source-backed integration setup."""

import json
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, cast
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.stromnetz_live.const import DOMAIN
from custom_components.stromnetz_live.coordinator import StromnetzLiveCoordinator
from custom_components.stromnetz_live.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.stromnetz_live.energy_charts_api import (
    EnergyChartsClient,
    EnergyChartsClientError,
)
from custom_components.stromnetz_live.models import (
    DataPoint,
    EnergyChartsData,
    FrequencyData,
    GenerationData,
    PriceData,
)
from custom_components.stromnetz_live.sensor import (
    REQUIRED,
    SENSOR_NAMES,
    StromnetzSensor,
)

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")
SAMPLE_DIR = Path(__file__).parent / "sample_responses"
RETRIEVED_AT = datetime.fromisoformat("2026-12-13T21:40:00+01:00")
NOW = datetime.fromisoformat("2026-12-13T21:47:00+01:00")


def _sample_response(name: str) -> dict[str, Any]:
    """Load a checked-in, representative API response."""
    return cast(
        dict[str, Any],
        json.loads((SAMPLE_DIR / name).read_text(encoding="utf-8")),
    )


def _make_data() -> EnergyChartsData:
    """Build normalized models from the documented API fixtures."""
    return EnergyChartsData(
        frequency=FrequencyData.from_response(
            _sample_response("frequency.json"),
            retrieved_at=RETRIEVED_AT,
        ),
        generation=GenerationData.from_response(
            _sample_response("generation.json"),
            retrieved_at=RETRIEVED_AT,
        ),
        load=None,
        price=PriceData.from_response(
            _sample_response("price.json"),
            retrieved_at=RETRIEVED_AT,
            now=NOW,
        ),
        source_status={},
    )


def _mock_api_client() -> tuple[EnergyChartsClient, AsyncMock]:
    """Create an API client double that never performs network requests."""
    client_mock = AsyncMock(spec=EnergyChartsClient)
    client_mock.async_get_frequency_data.return_value = _make_data().frequency
    client_mock.async_get_generation_data.return_value = _make_data().generation
    client_mock.async_get_price_data.return_value = _make_data().price
    return cast(EnergyChartsClient, client_mock), client_mock


async def test_user_flow_sets_up_and_exposes_coordinated_data(
    hass: HomeAssistant,
) -> None:
    """Set up one entry and retain validated data without duplicate entries."""
    api_client, api_mock = _mock_api_client()
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=api_client,
        ),
    ):
        form_result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_USER},
        )
        assert form_result["type"] is FlowResultType.FORM
        result = await hass.config_entries.flow.async_configure(
            form_result["flow_id"],
            user_input={},
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        assert result["data"] == {}
        await hass.async_block_till_done()

        entry = hass.config_entries.async_entries(DOMAIN)[0]
        assert entry.state is ConfigEntryState.LOADED
        data = entry.runtime_data.data
        assert data.frequency is not None
        assert data.generation is not None
        assert data.price is not None
        assert data.frequency.points[-1].value == 50.009
        assert "wind_onshore" in data.generation.series
        assert data.load is not None
        assert data.load.points[-1].value == 43000.0
        assert data.price.current is not None
        assert data.price.next_interval is not None
        assert data.price.current.value == 78.9
        assert data.price.next_interval.value == -3.4
        for key in SENSOR_NAMES:
            assert hass.states.get(f"sensor.stromnetz_live_{key}") is not None
        assert hass.states.get("sensor.stromnetz_live_load_status") is not None
        registry = er.async_get(hass)
        registered_entities = [
            entity
            for entity in registry.entities.values()
            if entity.config_entry_id == entry.entry_id
        ]
        unique_ids = [entity.unique_id for entity in registered_entities]
        assert len(unique_ids) == len(set(unique_ids))
        assert f"{entry.entry_id}_load" in unique_ids
        assert f"{entry.entry_id}_load_status" in unique_ids
        assert len(registered_entities) == len(SENSOR_NAMES) + 8
        api_mock.async_get_frequency_data.assert_awaited_once()
        api_mock.async_get_generation_data.assert_awaited_once()
        api_mock.async_get_price_data.assert_awaited_once()

        duplicate_result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_USER},
        )
        assert duplicate_result["type"] is FlowResultType.ABORT
        assert duplicate_result["reason"] == "already_configured"
        assert await hass.config_entries.async_unload(entry.entry_id)


async def test_diagnostics_do_not_include_config_entry_data(
    hass: HomeAssistant,
) -> None:
    """Keep arbitrary config data out of diagnostic output."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Stromnetz Live",
        data={"api_key": "sensitive-value"},
    )
    entry.add_to_hass(hass)
    api_client, _ = _mock_api_client()
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=api_client,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    assert diagnostics["external_requests_enabled"] is True
    assert diagnostics["load"]["unit"] == "MW"
    assert diagnostics["load"]["data_timestamp"] == "2026-12-13T21:30:00+01:00"
    assert set(diagnostics["coordinator"]["sources"]) == {
        "frequency",
        "generation",
        "price",
        "load",
    }
    assert "sensitive-value" not in repr(diagnostics)
    assert "api_key" not in repr(diagnostics)


async def test_partial_source_failure_preserves_successful_and_previous_data(
    hass: HomeAssistant,
) -> None:
    """Keep good values while source statuses reflect the latest attempts."""
    api_client, api_mock = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, api_client)
    initial_data = await coordinator._async_update_data()
    coordinator.data = initial_data

    replacement_generation = _make_data().generation
    api_mock.async_get_generation_data.return_value = replacement_generation
    api_mock.async_get_frequency_data.side_effect = EnergyChartsClientError(
        "frequency", "temporary failure"
    )
    api_mock.async_get_price_data.side_effect = EnergyChartsClientError(
        "price", "temporary failure"
    )
    updated_data = await coordinator._async_update_data()

    assert updated_data.frequency is initial_data.frequency
    assert updated_data.generation is replacement_generation
    assert updated_data.price is initial_data.price
    assert not updated_data.source_status["frequency"].available
    assert updated_data.source_status["frequency"].last_success is not None
    assert updated_data.source_status["frequency"].last_error is not None
    assert updated_data.source_status["generation"].available
    assert not updated_data.source_status["price"].available


async def test_coordinator_fails_only_when_all_sources_fail(
    hass: HomeAssistant,
) -> None:
    """Retain data and publish failed statuses when every source is unavailable."""
    api_client, api_mock = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, api_client)
    initial_data = await coordinator._async_update_data()
    coordinator.data = initial_data
    for source in (
        api_mock.async_get_frequency_data,
        api_mock.async_get_generation_data,
        api_mock.async_get_price_data,
    ):
        source.side_effect = EnergyChartsClientError("source", "offline")

    with pytest.raises(UpdateFailed, match="All Energy-Charts sources failed"):
        await coordinator._async_update_data()

    assert coordinator.data is not None
    assert coordinator.data.frequency is initial_data.frequency
    assert coordinator.data.generation is initial_data.generation
    assert coordinator.data.price is initial_data.price
    assert all(
        not status.available
        for status in coordinator.data.source_status.values()
    )
    assert set(coordinator.source_status) == {
        "frequency", "generation", "price", "load"
    }
    assert all(not status.available for status in coordinator.source_status.values())


async def test_sensor_platform_exposes_live_states_and_unloads(
    hass: HomeAssistant,
) -> None:
    """Verify HA states, units, timestamps and unloading with a controlled clock."""
    client, mock = _mock_api_client()
    initial = _make_data()
    assert initial.frequency is not None
    mock.async_get_frequency_data.return_value = replace(
        initial.frequency,
        points=(DataPoint(NOW - timedelta(minutes=1), 50.009),),
    )
    entry = MockConfigEntry(domain=DOMAIN, title="Stromnetz Live")
    entry.add_to_hass(hass)
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=client,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        load = hass.states.get("sensor.stromnetz_live_load")
        frequency = hass.states.get("sensor.stromnetz_live_grid_frequency")
        price = hass.states.get("sensor.stromnetz_live_day_ahead_price_next_interval")
        assert load is not None and load.state == "43000.0"
        assert load.attributes["unit_of_measurement"] == "MW"
        assert load.attributes["data_timestamp"] == "2026-12-13T21:30:00+01:00"
        assert frequency is not None and frequency.state == "50.009"
        assert price is not None and price.state == "-3.4"
        status = hass.states.get("sensor.stromnetz_live_load_status")
        assert status is not None and status.state == "ok"
        assert await hass.config_entries.async_unload(entry.entry_id)
        unloaded = hass.states.get("sensor.stromnetz_live_load")
        assert unloaded is None or unloaded.state == "unavailable"


async def test_load_failure_retains_last_value_and_recovers(
    hass: HomeAssistant,
) -> None:
    """Keep the last load separately when a new payload has no load."""
    client, mock = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    initial = await coordinator._async_update_data()
    coordinator.data = initial
    assert initial.generation is not None
    mock.async_get_generation_data.return_value = replace(
        initial.generation, load=None, load_error="missing load"
    )
    degraded = await coordinator._async_update_data()
    assert degraded.load is initial.load
    assert degraded.source_status["generation"].available
    assert not degraded.source_status["load"].available
    coordinator.data = degraded
    mock.async_get_generation_data.return_value = initial.generation
    recovered = await coordinator._async_update_data()
    assert recovered.source_status["load"].available
    assert recovered.source_status["load"].last_error is None


async def test_sensor_values_and_safety_guards(hass: HomeAssistant) -> None:
    """Compute only simultaneous, complete data and invalidate expired values."""
    client, _ = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    data = _make_data()
    assert data.generation is not None
    assert data.frequency is not None
    timestamp = datetime.fromisoformat("2026-12-13T21:30:00+01:00")
    values: dict[str, tuple[DataPoint, ...]] = {
        key: (DataPoint(timestamp, 1.0),) for key in REQUIRED
    }
    values["waste"] = (DataPoint(timestamp, 0),)
    values["others"] = (DataPoint(timestamp, 0),)
    data = replace(
        data,
        generation=replace(data.generation, series=values),
        frequency=replace(
            data.frequency, points=(DataPoint(NOW - timedelta(minutes=2), 50.009),)
        ),
    )
    assert data.generation is not None
    data = replace(data, load=data.generation.load)
    coordinator.data = data
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        def value(key: str) -> float | datetime | None:
            return StromnetzSensor(coordinator, "entry", key).native_value

        assert value("grid_frequency") == 50.009
        assert value("grid_frequency_deviation") == 0.009
        assert value("grid_frequency_updated") == NOW - timedelta(minutes=2)
        assert value("load") == 43000
        assert value("day_ahead_price") == 78.9
        assert value("day_ahead_price_next_interval") == -3.4
        assert value("generation_total") == 13
        assert value("wind_share_generation") == 15.38
        assert value("solar_share_generation") == 7.69
        assert value("renewables_share_generation") == 51
        assert value("fossil_share_generation") == 38.46

        values["waste"] = (DataPoint(timestamp, 1),)
        assert value("fossil_share_generation") is None
        assert value("renewables_share_generation") == 51
        assert value("wind_share_generation") is not None
        values["unexpected"] = (DataPoint(timestamp, 1),)
        assert value("generation_total") is None
        del values["unexpected"]
        values["waste_renewable"] = (DataPoint(timestamp, 1),)
        assert value("generation_total") is None
        del values["waste_renewable"]
        values["solar"] = ()
        assert value("generation_total") is None
        assert data.price is not None and data.price.next_interval is not None
        coordinator.data = replace(
            data,
            price=replace(
                data.price,
                next_interval=replace(
                    data.price.next_interval,
                    timestamp=(
                        data.price.next_interval.timestamp + timedelta(minutes=15)
                    ),
                ),
            ),
        )
        assert value("day_ahead_price_next_interval") is None

    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=datetime.fromisoformat("2026-12-14T03:00:00+01:00"),
    ):
        assert StromnetzSensor(coordinator, "entry", "load").native_value is None
        sensor = StromnetzSensor(coordinator, "entry", "day_ahead_price")
        assert sensor.native_value is None
