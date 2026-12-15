"""Tests for source-backed integration setup."""

import json
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock, patch
from zoneinfo import ZoneInfo

import pytest
from homeassistant.components import frontend
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.util import session_scope
from homeassistant.components.sensor.recorder import compile_statistics
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import UpdateFailed
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_recorder_block_till_done,
)

from custom_components.stromnetz_live.analysis import analyze_prices
from custom_components.stromnetz_live.const import DOMAIN
from custom_components.stromnetz_live.coordinator import StromnetzLiveCoordinator
from custom_components.stromnetz_live.dashboard import (
    DIAGNOSTICS,
    MODULE_URL,
    STORE_KEY,
    URL_PATH,
    async_setup_dashboard,
    async_unload_dashboard,
    dashboard_config,
)
from custom_components.stromnetz_live.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.stromnetz_live.energy_charts_api import (
    EnergyChartsClient,
    EnergyChartsClientError,
)
from custom_components.stromnetz_live.entsoe_api import COUNTRY_KEYS, NEIGHBOR_AREAS
from custom_components.stromnetz_live.models import (
    DataPoint,
    EnergyChartsData,
    ForecastData,
    FrequencyData,
    GenerationData,
    PhysicalFlowsData,
    PhysicalFlowSeries,
    PriceData,
    SourceInfo,
)
from custom_components.stromnetz_live.pending import PENDING_SOURCES, PENDING_VALUES
from custom_components.stromnetz_live.sensor import (
    ANALYSIS_NAMES,
    CARBON_INTENSITY_KEY,
    EXPERIMENTAL_NAMES,
    FLOW_SENSOR_NAMES,
    FORECAST_SENSOR_NAMES,
    MIX_NAMES,
    MIX_SERIES,
    RENEWABLE_LOAD_ANALYSIS_NAMES,
    REQUIRED,
    SENSOR_NAMES,
    CarbonIntensitySensor,
    ExperimentalSensor,
    MixSensor,
    PhysicalFlowSensor,
    RenewableLoadAnalysisSensor,
    StromnetzSensor,
    analysis_attributes,
)
from custom_components.stromnetz_live.weather_api import LocalWeatherData
from custom_components.stromnetz_live.websocket import websocket_prices

pytestmark = pytest.mark.usefixtures("recorder_db_url", "enable_custom_integrations")
SAMPLE_DIR = Path(__file__).parent / "sample_responses"
RETRIEVED_AT = datetime.fromisoformat("2026-12-13T21:40:00+01:00")
NOW = datetime.fromisoformat("2026-12-13T21:47:00+01:00")


@pytest.fixture(autouse=True)
def prevent_http_listener() -> Iterator[None]:
    """Keep frontend integration tests from binding a real HTTP port."""
    with patch(
        "homeassistant.components.http.HomeAssistantHTTP.start", new_callable=AsyncMock
    ):
        yield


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
    client_mock.async_get_forecast_data.return_value = ForecastData(
        country="DE", series={}, errors={"fixture": "not_configured"}
    )
    client_mock.async_get_physical_flows.return_value = PhysicalFlowsData(
        series={},
        source=SourceInfo(
            provider="Energy-Charts.info",
            endpoint="/v2/cbpf",
            retrieved_at=RETRIEVED_AT,
            attribution="Energy-Charts.info",
            license=None,
        ),
        errors={"fixture": "not_configured"},
    )
    return cast(EnergyChartsClient, client_mock), client_mock


async def test_opted_in_bright_sky_weather_sensor_exposes_fresh_values(
    hass: HomeAssistant,
) -> None:
    """Local weather is only registered with explicit opt-in and has provenance."""
    api_client, _ = _mock_api_client()
    now = dt_util.utcnow().astimezone(UTC)
    weather_data = LocalWeatherData.from_responses(
        {
            "weather": [
                {
                    "timestamp": now.isoformat(),
                    "temperature": 8.5,
                    "wind_speed": 12.0,
                    "cloud_cover": 40,
                }
            ]
        },
        {"alerts": []},
        retrieved_at=now,
    )
    weather_client = MagicMock()
    weather_client.async_get_local_weather = AsyncMock(return_value=weather_data)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={},
        options={
            "flow_source": "none",
            "weather_source": "bright_sky",
            "local_weather_enabled": True,
        },
    )
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.stromnetz_live.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.BrightSkyClient",
            return_value=weather_client,
        ),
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

    state = hass.states.get("sensor.stromnetz_live_local_weather_temperature")
    assert state is not None
    assert state.state == "8.5"
    assert state.attributes["source"] == "DWD data via Bright Sky"
    assert state.attributes["measurement_kind"] == "measurement"
    assert state.attributes["confidence"] == 100
    assert "latitude" not in state.attributes
    assert "longitude" not in state.attributes
    weather_client.async_get_local_weather.assert_awaited_once()

    stale_data = LocalWeatherData.from_responses(
        {
            "weather": [
                {
                    "timestamp": (now - timedelta(hours=2)).isoformat(),
                    "temperature": 8.5,
                }
            ]
        },
        {"alerts": []},
        retrieved_at=now,
    )
    weather_client.async_get_local_weather.return_value = stale_data
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    stale_state = hass.states.get("sensor.stromnetz_live_local_weather_temperature")
    assert stale_state is not None
    assert stale_state.state == "unknown"
    assert stale_state.attributes["diagnostic_reason"] == "stale_data"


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
        assert entry.options["flow_source"] == "energy_charts"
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
        assert len(data.price.points) == 3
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
        assert len(registered_entities) == (
            len(SENSOR_NAMES)
            + len(ANALYSIS_NAMES)
            + len(RENEWABLE_LOAD_ANALYSIS_NAMES)
            + 1
            + len(EXPERIMENTAL_NAMES)
            + len(MIX_NAMES)
            + len(FORECAST_SENSOR_NAMES)
            + len(PENDING_VALUES)
            + len(PENDING_SOURCES)
            + len(FLOW_SENSOR_NAMES)
            + 14
        )
        for key in (*EXPERIMENTAL_NAMES, *MIX_NAMES, *RENEWABLE_LOAD_ANALYSIS_NAMES):
            assert hass.states.get(f"sensor.stromnetz_live_{key}") is not None
        calculated = hass.states.get(
            "sensor.stromnetz_live_calculated_renewables_share_load"
        )
        assert calculated is not None and calculated.state == "unknown"
        carbon = hass.states.get(f"sensor.stromnetz_live_{CARBON_INTENSITY_KEY}")
        assert carbon is not None and carbon.state == "unknown"
        panel = hass.data["frontend_panels"][URL_PATH]
        assert panel.sidebar_title == "Stromnetz Live"
        assert panel.config["_panel_custom"]["module_url"] == MODULE_URL
        assert len(panel.config["dashboard"]["views"]) == 11
        views = panel.config["dashboard"]["views"]
        assert [view["path"] for view in views] == [
            "energy-center",
            "mix",
            "frequency",
            "market",
            "flows",
            "status",
            "forecasts",
            "weather",
            "gas-storage",
            "energy-weather",
            "sustainability",
        ]
        assert views[1]["cards"][2]["type"] == "statistics-graph"
        assert views[1]["cards"][2]["days_to_show"] == 7
        assert len(views[5]["cards"][1]["entities"]) == 14
        weather = hass.states.get("sensor.stromnetz_live_energy_weather_state")
        agsi = hass.states.get("sensor.stromnetz_live_agsi_status")
        assert weather is not None and weather.state == "unknown"
        assert agsi is not None and agsi.state == "not_configured"
        await async_setup_dashboard(hass, entry)
        assert hass.data["frontend_panels"][URL_PATH] is panel
        store: Store[dict[str, Any]] = Store(hass, 1, STORE_KEY)
        saved = await Store[dict[str, Any]](hass, 1, STORE_KEY).async_load()
        assert saved is not None
        original = saved["config"]
        migrated = {**original, "title": "Version 2"}
        async_unload_dashboard(hass)
        with (
            patch("custom_components.stromnetz_live.dashboard.DASHBOARD_VERSION", 3),
            patch(
                "custom_components.stromnetz_live.dashboard.dashboard_config",
                return_value=migrated,
            ),
        ):
            await async_setup_dashboard(hass, entry)
        panel = hass.data["frontend_panels"][URL_PATH]
        assert panel.config["dashboard"] == migrated
        saved = await store.async_load()
        assert saved is not None and saved["version"] == 3
        custom = {**migrated, "title": "Mein Dashboard"}
        await store.async_save({**saved, "config": custom})
        async_unload_dashboard(hass)
        with patch("custom_components.stromnetz_live.dashboard.DASHBOARD_VERSION", 4):
            await async_setup_dashboard(hass, entry)
        assert hass.data["frontend_panels"][URL_PATH].config["dashboard"] == custom
        price = data.price
        tomorrow = DataPoint(datetime.fromisoformat("2026-12-14T12:00:00+01:00"), -12)
        outside = DataPoint(datetime.fromisoformat("2026-12-15T12:00:00+01:00"), 10)
        entry.runtime_data.data = replace(
            data, price=replace(price, points=price.points + (tomorrow, outside))
        )
        connection = MagicMock()
        with patch(
            "custom_components.stromnetz_live.websocket.dt_util.utcnow",
            return_value=NOW,
        ):
            websocket_prices(hass, connection, {"id": 1, "entry_id": entry.entry_id})
            await hass.async_block_till_done()
        response = connection.send_result.call_args.args[1]
        assert len(response["points"]) == 4
        assert response["points"][-1]["value"] == -12
        assert response["available"]
        entry.runtime_data.source_status["price"] = replace(
            entry.runtime_data.source_status["price"], available=False
        )
        with patch(
            "custom_components.stromnetz_live.websocket.dt_util.utcnow",
            return_value=NOW,
        ):
            websocket_prices(hass, connection, {"id": 3, "entry_id": entry.entry_id})
            await hass.async_block_till_done()
        assert not connection.send_result.call_args.args[1]["available"]
        with patch(
            "custom_components.stromnetz_live.websocket.dt_util.utcnow",
            return_value=NOW,
        ):
            entry.runtime_data.data = replace(
                data, price=replace(price, points=(tomorrow,) * 3000)
            )
            websocket_prices(hass, connection, {"id": 4, "entry_id": entry.entry_id})
            await hass.async_block_till_done()
            assert len(connection.send_result.call_args.args[1]["points"]) == 3000
            entry.runtime_data.data = replace(
                data, price=replace(price, points=(tomorrow,) * 3001)
            )
            websocket_prices(hass, connection, {"id": 5, "entry_id": entry.entry_id})
            await hass.async_block_till_done()
        connection.send_error.assert_any_call(
            5, "too_many_points", "Price series is too large"
        )
        websocket_prices(hass, connection, {"id": 2, "entry_id": "not-an-entry"})
        await hass.async_block_till_done()
        connection.send_error.assert_any_call(
            2, "not_found", "Integration is not available"
        )
        api_mock.async_get_frequency_data.assert_awaited_once()
        api_mock.async_get_generation_data.assert_awaited_once()
        api_mock.async_get_price_data.assert_awaited_once()
        api_mock.async_get_forecast_data.assert_awaited_once()

        duplicate_result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_USER},
        )
        assert duplicate_result["type"] is FlowResultType.ABORT
        assert duplicate_result["reason"] == "already_configured"
        assert await hass.config_entries.async_unload(entry.entry_id)
        assert URL_PATH not in hass.data["frontend_panels"]
        for source in (
            api_mock.async_get_frequency_data,
            api_mock.async_get_generation_data,
            api_mock.async_get_price_data,
        ):
            source.side_effect = EnergyChartsClientError("source", "offline")
        assert not await hass.config_entries.async_setup(entry.entry_id)
        assert entry.state is ConfigEntryState.SETUP_RETRY
        assert hass.data["frontend_panels"][URL_PATH].config["dashboard"] == custom
        await hass.config_entries.async_remove(entry.entry_id)
        assert URL_PATH not in hass.data["frontend_panels"]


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
    assert diagnostics["generation"]["unit"] == "MW"
    assert diagnostics["generation"]["series"]["fossil_gas"] == {
        "timestamp": "2026-12-13T21:30:00+01:00",
        "value": 5210.8,
    }
    assert set(diagnostics["coordinator"]["sources"]) == {
        "frequency",
        "generation",
        "price",
        "load",
        "forecast",
    }
    assert "sensitive-value" not in repr(diagnostics)
    assert "api_key" not in repr(diagnostics)


async def test_existing_sidebar_path_is_never_overwritten(hass: HomeAssistant) -> None:
    """Keep an existing panel intact while sensors still load."""
    assert await async_setup_component(hass, "frontend", {})
    frontend.async_register_built_in_panel(
        hass, "custom", frontend_url_path=URL_PATH, sidebar_title="Existing"
    )
    existing = hass.data["frontend_panels"][URL_PATH]
    entry = MockConfigEntry(domain=DOMAIN, title="Stromnetz Live")
    entry.add_to_hass(hass)
    client, _ = _mock_api_client()
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=client,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert hass.data["frontend_panels"][URL_PATH] is existing
        assert hass.states.get("sensor.stromnetz_live_load") is not None
        assert await hass.config_entries.async_unload(entry.entry_id)
        assert hass.data["frontend_panels"][URL_PATH] is existing


async def test_panel_available_when_lovelace_uses_yaml(hass: HomeAssistant) -> None:
    """Do not require Lovelace resource storage or a YAML resource entry."""
    assert await async_setup_component(hass, "frontend", {"lovelace": {"mode": "yaml"}})
    assert hass.data["lovelace"]["mode"] == "yaml"
    entry = MockConfigEntry(domain=DOMAIN, title="Stromnetz Live")
    entry.add_to_hass(hass)
    client, _ = _mock_api_client()
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=client,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        panel = hass.data["frontend_panels"][URL_PATH]
        assert panel.config["_panel_custom"]["module_url"] == MODULE_URL
        assert await hass.config_entries.async_unload(entry.entry_id)


async def test_recorder_compiles_measurements_including_negative_price(
    recorder_mock: Any, hass: HomeAssistant
) -> None:
    """Compile real sensor states with HA's recorder, including negative values."""
    client, mock = _mock_api_client()
    price = _make_data().price
    assert price is not None
    now = datetime.now(UTC)
    generation = _make_data().generation
    assert generation is not None
    sample_time = now - timedelta(minutes=1)
    mock.async_get_generation_data.return_value = replace(
        generation,
        series={key: (DataPoint(sample_time, 1),) for key in REQUIRED},
        renewable_share_generation=(DataPoint(sample_time, 50),),
    )
    current = DataPoint(now - timedelta(minutes=1), 78.9)
    mock.async_get_price_data.return_value = replace(
        price,
        current=current,
        next_interval=DataPoint(current.timestamp + timedelta(minutes=15), -3.4),
    )
    entry = MockConfigEntry(domain=DOMAIN, title="Stromnetz Live")
    entry.add_to_hass(hass)
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=client,
        ),
        patch("custom_components.stromnetz_live.sensor._fresh", return_value=True),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        await async_recorder_block_till_done(hass)

        def compile_now() -> dict[str, Any]:
            with session_scope(hass=hass, read_only=True) as session:
                result = compile_statistics(
                    hass,
                    session,
                    now - timedelta(minutes=1),
                    now + timedelta(minutes=1),
                )
                return {
                    item["meta"]["statistic_id"]: item for item in result.platform_stats
                }

        result = await get_instance(hass).async_add_executor_job(compile_now)
        assert result["sensor.stromnetz_live_grid_frequency"]["meta"]["has_mean"]
        assert result["sensor.stromnetz_live_load"]["meta"]["has_mean"]
        assert "sensor.stromnetz_live_grid_stress_index" not in result
        assert result["sensor.stromnetz_live_gas_generation"]["meta"]["has_mean"]
        assert result["sensor.stromnetz_live_gas_share_generation"]["meta"]["has_mean"]
        assert result["sensor.stromnetz_live_day_ahead_price_next_interval"]["stat"][
            "mean"
        ] == pytest.approx(-3.4)
        assert "sensor.stromnetz_live_price_status" not in result
        assert "sensor.stromnetz_live_price_last_success" not in result
        assert "sensor.stromnetz_live_powergrid_signal" not in result
        assert await hass.config_entries.async_unload(entry.entry_id)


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

    with pytest.raises(UpdateFailed, match="All configured data sources failed"):
        await coordinator._async_update_data()

    assert coordinator.data is not None
    assert coordinator.data.frequency is initial_data.frequency
    assert coordinator.data.generation is initial_data.generation
    assert coordinator.data.price is initial_data.price
    assert all(
        not status.available for status in coordinator.data.source_status.values()
    )
    assert set(coordinator.source_status) == {
        "frequency",
        "generation",
        "price",
        "load",
        "forecast",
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
        expected_metadata = {
            "grid_frequency": ("frequency", "Hz"),
            "grid_frequency_deviation": ("frequency", "Hz"),
            "generation_total": ("power", "MW"),
            "renewables_generation": ("power", "MW"),
            "fossil_generation": ("power", "MW"),
            "load": ("power", "MW"),
            "renewables_share_generation": (None, "%"),
            "renewables_share_load": (None, "%"),
            "wind_share_generation": (None, "%"),
            "solar_share_generation": (None, "%"),
            "fossil_share_generation": (None, "%"),
            "day_ahead_price": (None, "EUR/MWh"),
            "day_ahead_price_next_interval": (None, "EUR/MWh"),
        }
        for key in MIX_SERIES:
            expected_metadata[f"{key}_generation"] = ("power", "MW")
            if key not in ("wind", "solar"):
                expected_metadata[f"{key}_share_generation"] = (None, "%")
        for key, (device_class, unit) in expected_metadata.items():
            state = hass.states.get(f"sensor.stromnetz_live_{key}")
            assert state is not None
            assert state.attributes["state_class"] == "measurement"
            assert state.attributes.get("device_class") == device_class
            assert state.attributes["unit_of_measurement"] == unit
        index = hass.states.get("sensor.stromnetz_live_grid_stress_index")
        assert index is not None
        assert index.attributes["state_class"] == "measurement"
        assert "device_class" not in index.attributes
        assert index.attributes["unit_of_measurement"] == "%"
        for key in (
            "grid_frequency_updated",
            "price_status",
            "price_last_success",
            "coordinator_status",
            "powergrid_signal",
        ):
            state = hass.states.get(f"sensor.stromnetz_live_{key}")
            assert state is not None
            assert "state_class" not in state.attributes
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


async def test_fossil_share_from_live_category_snapshot(hass: HomeAssistant) -> None:
    """Calculate a fossil lower bound from the reported live category snapshot."""
    timestamp = datetime.fromisoformat("2026-12-14T15:45:00+01:00")
    live_values = {
        "hydro_run_of_river": 1685.2,
        "biomass": 4619.5,
        "fossil_brown_coal_lignite": 11093.9,
        "fossil_hard_coal": 6561.8,
        "fossil_oil": 471.7,
        "fossil_coal_derived_gas": 265.3,
        "fossil_gas": 16960.9,
        "geothermal": 13.2,
        "hydro_water_reservoir": 25.6,
        "hydro_pumped_storage": 1091.8,
        "others": 221.9,
        "waste": 1506.0,
        "wind_offshore": 3731.8,
        "wind_onshore": 13150.7,
        "solar": 179.2,
    }
    client, _ = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    data = _make_data()
    assert data.generation is not None
    series = {key: (DataPoint(timestamp, value),) for key, value in live_values.items()}
    live_generation = replace(
        data.generation,
        series=series,
        renewable_share_generation=(DataPoint(timestamp, 39.9),),
    )
    coordinator.data = replace(data, generation=live_generation)

    now = datetime.fromisoformat("2026-12-14T16:00:00+01:00")
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=now,
    ):
        sensor = StromnetzSensor(coordinator, "entry", "fossil_share_generation")
        assert sensor.native_value == 57.41
        assert sensor.extra_state_attributes["classification"] == (
            "confirmed_fossil_lower_bound"
        )
        assert sensor.extra_state_attributes["excluded_ambiguous_series"] == [
            "others",
            "waste",
        ]


async def test_renewable_load_share_uses_its_own_timestamp(hass: HomeAssistant) -> None:
    client, _ = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    data = _make_data()
    assert data.generation is not None
    timestamp = NOW - timedelta(minutes=15)
    coordinator.data = replace(
        data,
        generation=replace(
            data.generation,
            series={},
            renewable_share_load=(DataPoint(timestamp, 112.5),),
        ),
    )
    sensor = StromnetzSensor(coordinator, "entry", "renewables_share_load")
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        assert sensor.native_value == 112.5
        assert sensor.extra_state_attributes["data_timestamp"] == timestamp.isoformat()
        assert sensor.extra_state_attributes["source"] == "Energy-Charts.info"
        assert sensor.extra_state_attributes["data_age"] == 900
        assert (
            sensor.extra_state_attributes["valid_until"]
            == (timestamp + timedelta(hours=3)).isoformat()
        )
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=timestamp + timedelta(hours=3, seconds=1),
    ):
        assert sensor.native_value is None
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=timestamp - timedelta(seconds=1),
    ):
        assert sensor.native_value is None


async def test_calculated_renewable_share_and_delta(hass: HomeAssistant) -> None:
    client, _ = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    data = _make_data()
    assert data.generation is not None
    assert data.generation.load is not None
    timestamp = NOW - timedelta(minutes=7)
    series = {key: (DataPoint(timestamp, 10.0),) for key in REQUIRED}
    generation = replace(
        data.generation,
        series=series,
        renewable_share_generation=(DataPoint(timestamp, 50.0),),
        renewable_share_load=(DataPoint(timestamp, 55.0),),
    )
    load = replace(data.generation.load, points=(DataPoint(timestamp, 50.0),))
    coordinator.data = replace(data, generation=generation, load=load)
    sensor = RenewableLoadAnalysisSensor(
        coordinator, "entry", "calculated_renewables_share_load"
    )
    delta = RenewableLoadAnalysisSensor(
        coordinator, "entry", "renewables_share_load_delta"
    )
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        assert sensor.native_value == 150
        assert delta.native_value == 95
        assert sensor.extra_state_attributes["confidence"] == 75
        assert sensor.extra_state_attributes["measurement_kind"] == "derived"
        assert sensor.extra_state_attributes["source_type"] == "calculation"
        assert sensor.extra_state_attributes["renewable_generation_method"] == (
            "provider_generation_share"
        )
        assert (
            sensor.extra_state_attributes["valid_until"]
            == (timestamp + timedelta(minutes=40)).isoformat()
        )
        coordinator.data = replace(
            data, generation=replace(generation, renewable_share_load=()), load=load
        )
        assert sensor.native_value == 150
        assert delta.native_value is None
        coordinator.data = replace(
            data,
            generation=generation,
            load=replace(load, points=(DataPoint(timestamp, 0),)),
        )
        assert sensor.native_value is None
        coordinator.data = replace(
            data,
            generation=generation,
            load=replace(
                load, points=(DataPoint(timestamp - timedelta(minutes=15), 50),)
            ),
        )
        assert sensor.native_value is None
        coordinator.data = replace(
            data,
            generation=replace(generation, renewable_share_generation=()),
            load=load,
        )
        assert sensor.native_value is None
        assert sensor.extra_state_attributes["confidence"] == 0

    coordinator.data = replace(data, generation=generation, load=load)
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=timestamp + timedelta(minutes=40, seconds=1),
    ):
        assert sensor.native_value is None


async def test_carbon_intensity_classifies_and_excludes_unknown(
    hass: HomeAssistant,
) -> None:
    client, _ = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    data = _make_data()
    assert data.generation is not None
    timestamp = NOW - timedelta(minutes=1)
    series = {key: (DataPoint(timestamp, 0),) for key in REQUIRED}
    series["nuclear"] = (DataPoint(timestamp, 0),)
    series.update(
        wind_onshore=(DataPoint(timestamp, 49),),
        fossil_gas=(DataPoint(timestamp, 50),),
        waste=(DataPoint(timestamp, 1),),
    )
    generation = replace(data.generation, series=series)
    coordinator.data = replace(data, generation=generation)
    sensor = CarbonIntensitySensor(coordinator, "entry")
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        assert sensor.native_value == pytest.approx((49 * 12 + 50 * 490) / 99, abs=0.01)
        attrs = sensor.extra_state_attributes
        assert attrs["classified_generation_mw"] == 99
        assert attrs["unmapped_generation_mw"] == 1
        assert attrs["unmapped_generation_share"] == 1
        assert attrs["calculation_method"] == "classified_generation_only"
        assert attrs["confidence"] == 50
        assert attrs["imports_included"] is False
        assert attrs["diagnostic_reason"] is None

        # Two individually sub-1% categories exceed the sum threshold.
        series["waste"] = (DataPoint(timestamp, 0.6),)
        series["others"] = (DataPoint(timestamp, 0.6),)
        coordinator.data = replace(data, generation=replace(generation, series=series))
        assert sensor.native_value is None
        attrs = sensor.extra_state_attributes
        assert attrs["unmapped_generation_share"] > 1
        assert attrs["confidence"] == 0
        assert attrs["diagnostic_reason"] == "unmapped_generation_categories"
        assert attrs["valid_until"] is None

        series["waste"] = (DataPoint(timestamp, 0),)
        series["others"] = (DataPoint(timestamp, 0),)
        coordinator.data = replace(data, generation=replace(generation, series=series))
        assert sensor.native_value is not None
        series["nuclear"] = (DataPoint(timestamp, 200),)
        coordinator.data = replace(data, generation=replace(generation, series=series))
        assert sensor.native_value is None
        assert (
            sensor.extra_state_attributes["diagnostic_reason"]
            == "unmapped_generation_categories"
        )
        series["nuclear"] = (DataPoint(timestamp, 0),)
        coordinator.data = replace(data, generation=replace(generation, series=series))

    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=timestamp + timedelta(minutes=40, seconds=1),
    ):
        assert sensor.native_value is None
        assert sensor.extra_state_attributes["diagnostic_reason"] == "stale_generation"
        assert sensor.extra_state_attributes["confidence"] == 0

    without_nuclear = {key: value for key, value in series.items() if key != "nuclear"}
    coordinator.data = replace(
        data, generation=replace(generation, series=without_nuclear)
    )
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        assert sensor.native_value is None
        assert sensor.extra_state_attributes["confidence"] == 0

    coordinator.data = replace(
        data,
        generation=replace(generation, series={"wind_onshore": series["wind_onshore"]}),
    )
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        assert sensor.native_value is None
        assert sensor.extra_state_attributes["confidence"] == 0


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
        assert value("renewables_generation") == 6.63
        assert value("fossil_generation") == 5
        assert value("fossil_share_generation") == 38.46

        assert data.generation is not None
        coordinator.data = replace(
            data,
            generation=replace(data.generation, renewable_share_generation=()),
        )
        assert value("renewables_generation") == 7
        values["waste"] = (DataPoint(timestamp, 1),)
        assert value("renewables_generation") is None
        coordinator.data = data
        values["waste"] = (DataPoint(timestamp, 1),)
        values["others"] = (DataPoint(timestamp, 1),)
        assert value("fossil_share_generation") == 33.33
        assert value("fossil_generation") == 5
        assert value("renewables_generation") == 7.65
        fossil = StromnetzSensor(coordinator, "entry", "fossil_share_generation")
        assert fossil.extra_state_attributes["classification"] == (
            "confirmed_fossil_lower_bound"
        )
        assert fossil.extra_state_attributes["excluded_ambiguous_series"] == [
            "others",
            "waste",
        ]
        assert value("renewables_share_generation") == 51
        assert value("wind_share_generation") is not None
        values["unexpected"] = (DataPoint(timestamp, 1),)
        assert value("generation_total") is None
        assert value("fossil_share_generation") is None
        assert value("fossil_generation") is None
        assert value("renewables_generation") is None
        del values["unexpected"]
        values["waste_renewable"] = (DataPoint(timestamp, 1),)
        assert value("generation_total") is None
        assert value("fossil_share_generation") is None
        assert value("renewables_generation") is None
        del values["waste_renewable"]
        del values["fossil_gas"]
        assert value("fossil_share_generation") is None
        values["fossil_gas"] = (DataPoint(timestamp - timedelta(minutes=15), 1),)
        assert value("fossil_share_generation") is None
        values["fossil_gas"] = (DataPoint(timestamp, -1),)
        assert value("fossil_share_generation") is None
        values["fossil_gas"] = (DataPoint(timestamp, 1),)
        values["solar"] = ()
        assert value("generation_total") is None
        values["solar"] = (DataPoint(timestamp, 1),)
        for key in values:
            values[key] = (DataPoint(timestamp, 0),)
        assert value("fossil_share_generation") is None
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


async def test_experimental_sensors_reject_missing_and_stale_inputs(
    hass: HomeAssistant,
) -> None:
    """Derived sensors reuse source freshness checks and expose their model."""
    client, _ = _mock_api_client()
    coordinator = StromnetzLiveCoordinator(hass, client)
    data = _make_data()
    assert data.generation and data.frequency and data.price
    timestamp = datetime.fromisoformat("2026-12-13T21:30:00+01:00")
    series = {key: (DataPoint(timestamp, 1.0),) for key in REQUIRED}
    generation = replace(
        data.generation,
        series=series,
        renewable_share_generation=(DataPoint(timestamp, 51),),
    )
    day_start = datetime.fromisoformat("2026-12-13T00:00:00+01:00")
    points = tuple(DataPoint(day_start + timedelta(hours=i), 100.0) for i in range(24))
    price = replace(
        data.price,
        interval_minutes=60,
        current=points[21],
        next_interval=points[22],
        points=points,
    )
    coordinator.data = replace(
        data,
        generation=generation,
        load=generation.load,
        price=price,
        frequency=replace(
            data.frequency, points=(DataPoint(NOW - timedelta(minutes=2), 50.01),)
        ),
    )
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow", return_value=NOW
    ):
        traffic = ExperimentalSensor(coordinator, "entry", "powergrid_signal", {})
        index = ExperimentalSensor(coordinator, "entry", "grid_stress_index", {})
        gas = MixSensor(coordinator, "entry", "gas", False)
        water = MixSensor(coordinator, "entry", "hydro", True)
        wind = MixSensor(coordinator, "entry", "wind", False)
        nuclear = MixSensor(coordinator, "entry", "nuclear", False)
        assert traffic.native_value == "YELLOW"
        assert index.native_value is None
        assert gas.native_value == 1
        assert wind.native_value == 2
        assert nuclear.native_value is None
        assert water.native_value == round(200 / len(series), 2)
        assert traffic.extra_state_attributes["calculation_model"] == "experimental"
        assert index.extra_state_attributes["calculation_version"] == 2
        assert (
            index.extra_state_attributes["diagnostic_reason"]
            == "missing_required_input"
        )
        coordinator.data = replace(
            coordinator.data, price=replace(price, points=points[:-1])
        )
        assert traffic.native_value is None
        assert index.native_value is None
        coordinator.data = replace(coordinator.data, frequency=None)
        assert index.native_value is None
        series.pop("fossil_gas")
        assert gas.native_value is None
        series["wind_onshore"] = (DataPoint(timestamp - timedelta(minutes=15), 1),)
        assert wind.native_value is None
        assert MixSensor(coordinator, "entry", "biomass", False).native_value == 1
        assert water.native_value is None


async def test_indicator_options_validate_in_ha(hass: HomeAssistant) -> None:
    """The options flow rejects conflicting values and stores accepted settings."""
    from custom_components.stromnetz_live.experimental import DEFAULTS

    entry = MockConfigEntry(domain=DOMAIN, data={})
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    values = {**DEFAULTS, "signal_yellow_share": 75, "signal_green_share": 60}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["errors"] is not None
    assert result["errors"]["base"] == "invalid_indicator_settings"
    values["signal_yellow_share"] = 20
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["signal_yellow_share"] == 20


async def test_user_flow_accepts_entsoe_token_and_applies_it(
    hass: HomeAssistant,
) -> None:
    """Setup rejects an empty token and passes an accepted token to ENTSO-E."""
    from custom_components.stromnetz_live.experimental import DEFAULTS

    api_client, _ = _mock_api_client()
    entsoe = AsyncMock()
    entsoe.async_get_physical_flows.return_value = PhysicalFlowsData(
        series={},
        source=SourceInfo(
            provider="ENTSO-E",
            endpoint="/api?documentType=A11",
            retrieved_at=NOW,
            attribution="ENTSO-E",
            license=None,
        ),
        errors={},
    )
    with (
        patch(
            "custom_components.stromnetz_live.coordinator.async_get_clientsession",
            return_value=None,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EnergyChartsClient",
            return_value=api_client,
        ),
        patch(
            "custom_components.stromnetz_live.coordinator.EntsoeClient",
            return_value=entsoe,
        ) as entsoe_class,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], user_input={"entsoe_enabled": True, "entsoe_token": " "}
        )
        assert result["type"] is FlowResultType.FORM
        assert result["errors"] is not None
        assert result["errors"]["base"] == "entsoe_token_required"
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={"entsoe_enabled": True, "entsoe_token": "  first-token  "},
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
        entry = hass.config_entries.async_entries(DOMAIN)[0]
        assert entry.state is ConfigEntryState.LOADED
        assert entry.options["entsoe_token"] == "first-token"
        entsoe_class.assert_called_with(None, "first-token")
        entsoe.async_get_physical_flows.assert_awaited()
        assert hass.states.get("sensor.stromnetz_live_import_fr") is not None
        result = await hass.config_entries.options.async_init(entry.entry_id)
        result = await hass.config_entries.options.async_configure(
            result["flow_id"],
            user_input={
                **DEFAULTS,
                "entsoe_enabled": True,
                "entsoe_token": "second-token",
            },
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
        entsoe_class.assert_called_with(None, "second-token")
        assert await hass.config_entries.async_unload(entry.entry_id)


async def test_entsoe_options_require_and_store_opt_in_token(
    hass: HomeAssistant,
) -> None:
    """ENTSO-E access is explicit and credentials are normalized on save."""
    from custom_components.stromnetz_live.experimental import DEFAULTS

    entry = MockConfigEntry(domain=DOMAIN, data={})
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    values: dict[str, Any] = {
        **DEFAULTS,
        "entsoe_enabled": True,
        "entsoe_token": "",
    }
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] is not None
    assert result["errors"]["base"] == "entsoe_token_required"

    values["entsoe_token"] = "  personal-token  "
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["entsoe_enabled"] is True
    assert entry.options["entsoe_token"] == "personal-token"

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["data_schema"] is not None
    assert "personal-token" not in repr(result["data_schema"].schema)
    values.pop("entsoe_token")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["entsoe_token"] == "personal-token"

    result = await hass.config_entries.options.async_init(entry.entry_id)
    values["entsoe_token"] = "  replacement-token  "
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["entsoe_token"] == "replacement-token"

    values["entsoe_enabled"] = False
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["entsoe_enabled"] is False
    assert "entsoe_token" not in entry.options


async def test_inactive_weather_options_and_agsi_key(
    hass: HomeAssistant,
) -> None:
    """Opt-ins and a stored key never activate the unverified sources."""
    from custom_components.stromnetz_live.experimental import DEFAULTS
    from custom_components.stromnetz_live.pending import PendingSourceSensor

    entry = MockConfigEntry(domain=DOMAIN, data={})
    entry.add_to_hass(hass)
    values: dict[str, Any] = {
        **DEFAULTS,
        "global_weather_enabled": True,
        "local_weather_enabled": False,
        "agsi_token": "  private-key  ",
    }
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["agsi_token"] == "private-key"
    global_weather = PendingSourceSensor("entry", "global_weather", entry.options)
    local_weather = PendingSourceSensor("entry", "local_weather", entry.options)
    assert global_weather.native_value == "validation_required"
    assert local_weather.native_value == "not_configured"
    source = PendingSourceSensor("entry", "agsi", entry.options)
    assert source.native_value == "validation_required"
    assert source.extra_state_attributes["active"] is False
    assert "private-key" not in str(source.extra_state_attributes)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["data_schema"] is not None
    assert "private-key" not in repr(result["data_schema"].schema)
    values.pop("agsi_token")
    values["agsi_remove_token"] = True
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=values
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert "agsi_token" not in entry.options


async def test_physical_flow_sensors_use_complete_common_intervals(
    hass: HomeAssistant,
) -> None:
    """Totals include every neighbour and dependency uses the same interval."""
    data = _make_data()
    timestamp = NOW.astimezone(UTC) - timedelta(minutes=15)
    assert data.generation is not None and data.generation.load is not None
    flow_series = {
        f"{direction}_{country}": PhysicalFlowSeries(
            points=(DataPoint(timestamp, value),),
            resolution=timedelta(minutes=15),
        )
        for country in COUNTRY_KEYS
        for direction, value in (("import", 100), ("export", 20))
    }
    load = replace(data.generation.load, points=(DataPoint(timestamp, 1000),))
    flows = PhysicalFlowsData(
        series=flow_series,
        source=SourceInfo(
            "ENTSO-E Transparency Platform",
            "/api?documentType=A11",
            NOW,
            "ENTSO-E Transparency Platform",
            None,
        ),
        errors={},
    )
    coordinator = MagicMock()
    coordinator.data = replace(data, load=load, flows=flows)
    with patch(
        "custom_components.stromnetz_live.sensor.dt_util.utcnow",
        return_value=NOW,
    ):
        sensors = {
            key: PhysicalFlowSensor(coordinator, "entry", key)
            for key in FLOW_SENSOR_NAMES
        }
        assert sensors["import_total"].native_value == 900
        assert sensors["export_total"].native_value == 180
        assert sensors["net_import"].native_value == 720
        assert sensors["net_export"].native_value == 0
        assert sensors["import_dependency"].native_value == 72
        assert sensors["import_fr"].native_value == 100
        attributes = sensors["import_total"].extra_state_attributes
        assert attributes["source_type"] == "api"
        assert attributes["measurement_kind"] == "derived"
        assert attributes["flow_type"] == "physical"
        assert attributes["interval_seconds"] == 900
        assert sensors["import_fr"].extra_state_attributes["measurement_kind"] == (
            "measurement"
        )
        assert len(attributes["areas"]) == sum(map(len, NEIGHBOR_AREAS.values()))

        incomplete = dict(flow_series)
        incomplete.pop("export_lu")
        coordinator.data = replace(
            coordinator.data, flows=replace(flows, series=incomplete)
        )
        assert sensors["import_total"].native_value is None
        assert sensors["import_fr"].native_value == 100
        coordinator.data = replace(
            coordinator.data,
            load=replace(
                load,
                points=(DataPoint(timestamp + timedelta(minutes=15), 1000),),
            ),
        )
        assert sensors["import_dependency"].native_value is None


def test_dashboard_has_an_opt_in_physical_flows_view() -> None:
    """The flows view uses registered entities and is absent when not enabled."""
    ids = {
        key: f"sensor.stromnetz_live_{key}"
        for key in (
            *SENSOR_NAMES,
            *ANALYSIS_NAMES,
            *EXPERIMENTAL_NAMES,
            *FORECAST_SENSOR_NAMES,
            *MIX_NAMES,
            *RENEWABLE_LOAD_ANALYSIS_NAMES,
            *DIAGNOSTICS,
            *PENDING_VALUES,
            CARBON_INTENSITY_KEY,
            *(f"{source}_status" for source in PENDING_SOURCES),
            *FLOW_SENSOR_NAMES,
            "flows_status",
            "flows_last_success",
            "negative_price_window",
        )
    }
    disabled = dashboard_config(ids, "entry")
    enabled = dashboard_config(ids, "entry", include_flows=True)
    assert all(view["path"] != "flows" for view in disabled["views"])
    assert all(view["path"] != "overview" for view in enabled["views"])
    assert disabled["views"][0]["cards"][1]["entities"] == [
        ids["load"],
        ids["generation_total"],
    ]
    assert enabled["views"][0]["cards"][1]["entities"] == [
        ids["load"],
        ids["generation_total"],
        ids["import_total"],
        ids["export_total"],
    ]
    flows = next(view for view in enabled["views"] if view["path"] == "flows")
    assert flows["title"] == "Stromflüsse"
    assert len(flows["cards"][1]["entities"]) == 4


def test_dashboard_has_approved_views_and_responsive_breakpoints() -> None:
    """Keep approved view routes and mobile/tablet-friendly layout rules."""
    ids = {
        key: f"sensor.stromnetz_live_{key}"
        for key in (
            *SENSOR_NAMES,
            *ANALYSIS_NAMES,
            *EXPERIMENTAL_NAMES,
            *FORECAST_SENSOR_NAMES,
            *MIX_NAMES,
            *RENEWABLE_LOAD_ANALYSIS_NAMES,
            *DIAGNOSTICS,
            *PENDING_VALUES,
            CARBON_INTENSITY_KEY,
            *(f"{source}_status" for source in PENDING_SOURCES),
            *FLOW_SENSOR_NAMES,
            "flows_status",
            "flows_last_success",
            "negative_price_window",
        )
    }
    config = dashboard_config(ids, "entry", include_flows=True)
    paths = {view["path"] for view in config["views"]}
    assert {
        "flows",
        "forecasts",
        "sustainability",
        "weather",
        "energy-weather",
    } <= paths

    assets = Path(__file__).parents[1] / "custom_components/stromnetz_live/www"
    panel_css = (assets / "stromnetz_live_card/stromnetz-live-panel.js").read_text()
    card_css = (assets / "stromnetz_live_card/stromnetz-live-card.js").read_text()
    assert "repeat(auto-fit,minmax(min(100%,360px),1fr))" in panel_css
    assert "@media (max-width:500px)" in panel_css
    assert "@media (max-width:400px)" in card_css


async def test_analysis_entities_expose_values_and_diagnostics(
    hass: HomeAssistant,
) -> None:
    """Analysis sensors use the full-day price series, local time and no advice."""
    client, mock = _mock_api_client()
    assert mock.async_get_price_data.return_value is not None
    base = mock.async_get_price_data.return_value
    start = datetime(2026, 12, 13, tzinfo=ZoneInfo("Europe/Berlin"))
    values = [50.0] * 96
    values[4 * 22 : 4 * 23] = [-2.0] * 4
    values[4 * 3 : 4 * 6] = [10.0] * 12
    values[4 * 12 : 4 * 13] = [200.0] * 4
    points = tuple(
        DataPoint(start + timedelta(minutes=15 * i), v) for i, v in enumerate(values)
    )
    mock.async_get_price_data.return_value = replace(
        base,
        interval_minutes=15,
        current=points[0],
        next_interval=points[1],
        points=points,
        source=replace(
            base.source,
            retrieved_at=datetime(
                2026, 12, 13, 1, 50, tzinfo=ZoneInfo("Europe/Berlin")
            ),
        ),
    )
    await hass.config.async_set_time_zone("Europe/Berlin")
    entry = MockConfigEntry(domain=DOMAIN, title="Stromnetz Live")
    entry.add_to_hass(hass)
    now = datetime(2026, 12, 13, 2, 50, tzinfo=ZoneInfo("Europe/Berlin"))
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
            "custom_components.stromnetz_live.sensor.dt_util.utcnow",
            return_value=now,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        rank = hass.states.get("sensor.stromnetz_live_price_current_rank")
        assert rank is not None and rank.state == "17"
        assert rank.attributes["rank_total"] == 96
        low = hass.states.get("sensor.stromnetz_live_price_today_min")
        high = hass.states.get("sensor.stromnetz_live_price_today_max")
        assert low is not None and low.state == "-2.0"
        assert high is not None and high.state == "200.0"
        expensive = hass.states.get("sensor.stromnetz_live_price_next_expensive_hour")
        assert expensive is not None
        assert expensive.attributes["device_class"] == "timestamp"
        assert expensive.attributes["window_start"] is not None
        window = hass.states.get("binary_sensor.stromnetz_live_negative_price_window")
        assert window is not None and window.state == "off"
        assert window.attributes["window_start"].startswith("2026-12-13T22:00:00+01:00")
        for key in ANALYSIS_NAMES:
            state = hass.states.get(f"sensor.stromnetz_live_{key}")
            assert state is not None
            for attribute in (
                "source",
                "source_type",
                "last_update",
                "data_age",
                "confidence",
                "measurement_kind",
                "calculation_time",
                "valid_until",
                "price_zone",
                "input_start",
                "input_end",
                "input_count",
                "input_interval_minutes",
            ):
                assert attribute in state.attributes
            assert state.attributes["price_zone"] == "DE-LU"
            assert state.attributes["source_type"] == "api"
            assert state.attributes["measurement_kind"] == "derived"
            assert state.attributes["data_age"] == 3600
            assert state.attributes["confidence"] is None
            assert state.attributes["input_count"] == 96
            assert state.attributes["input_interval_minutes"] == 15
        assert window.attributes["last_update"] == rank.attributes["last_update"]
        assert window.attributes["source_type"] == "api"
        assert window.attributes["measurement_kind"] == "derived"
        assert window.attributes["data_age"] == 3600
        assert window.attributes["confidence"] is None
        assert "recommendation" not in str(rank.attributes).lower()


def test_analysis_data_age_uses_elapsed_time_and_rejects_future_timestamp() -> None:
    """DST transitions and clock skew must not produce misleading age values."""
    price = _make_data().price
    assert price is not None
    zone = ZoneInfo("Europe/Berlin")
    now = datetime(2026, 3, 29, 3, 30, tzinfo=zone)
    price = replace(
        price, source=replace(price.source, retrieved_at=now - timedelta(hours=2))
    )
    analysis = analyze_prices(price, now, zone)
    assert analysis_attributes(analysis, "current_rank")["data_age"] == 3600
    price = replace(
        price, source=replace(price.source, retrieved_at=now + timedelta(minutes=1))
    )
    analysis = analyze_prices(price, now, zone)
    assert analysis_attributes(analysis, "current_rank")["data_age"] is None
