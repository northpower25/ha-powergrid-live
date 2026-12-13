"""Tests for source-free integration setup."""

from typing import Any

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.stromnetz_live.const import DOMAIN
from custom_components.stromnetz_live.coordinator import StromnetzLiveCoordinator
from custom_components.stromnetz_live.diagnostics import (
    async_get_config_entry_diagnostics,
)

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")


async def test_user_flow_sets_up_without_external_requests(hass: HomeAssistant) -> None:
    """Set up one entry and do not schedule source polling."""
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

    entries = hass.config_entries.async_entries(DOMAIN)
    assert len(entries) == 1
    entry = entries[0]
    await hass.async_block_till_done()

    coordinator = entry.runtime_data
    assert isinstance(coordinator, StromnetzLiveCoordinator)
    assert coordinator.data is None
    assert coordinator.last_update_success
    assert coordinator.update_interval is None
    assert entry.state is ConfigEntryState.LOADED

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
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    diagnostics: dict[str, Any] = await async_get_config_entry_diagnostics(
        hass,
        entry,
    )

    assert diagnostics["external_requests_enabled"] is False
    assert "sensitive-value" not in repr(diagnostics)
    assert "api_key" not in repr(diagnostics)
