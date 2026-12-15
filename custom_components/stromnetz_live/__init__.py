"""Set up the Stromnetz Live integration."""

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .coordinator import StromnetzLiveConfigEntry, StromnetzLiveCoordinator
from .dashboard import (
    async_restore_dashboard,
    async_setup_dashboard,
    async_unload_dashboard,
)

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]
LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Set up a config entry and perform its first source update."""
    entsoe_enabled = entry.options.get("entsoe_enabled", False)
    entsoe_token = entry.options.get("entsoe_token")
    if entsoe_enabled and (
        not isinstance(entsoe_token, str) or not entsoe_token.strip()
    ):
        raise HomeAssistantError(
            "ENTSO-E flows are enabled but no personal API token is configured"
        )
    coordinator = StromnetzLiveCoordinator(
        hass,
        entsoe_token=entsoe_token if entsoe_enabled else None,
    )
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    try:
        await async_restore_dashboard(hass)
    except HomeAssistantError:
        LOGGER.exception("Could not restore the Stromnetz Live dashboard")
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    try:
        await async_setup_dashboard(hass, entry)
    except HomeAssistantError:
        LOGGER.exception("Could not initialize the Stromnetz Live dashboard")
    return True


async def _async_options_updated(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> None:
    """Apply new calculation parameters to the entities."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Unload the sensor platform."""
    unloaded = await hass.config_entries.async_unload_platforms(
        entry, PLATFORMS
    )
    if unloaded:
        async_unload_dashboard(hass)
    return unloaded


async def async_remove_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> None:
    """Remove a restored panel when an entry is deleted during setup retries."""
    async_unload_dashboard(hass)
