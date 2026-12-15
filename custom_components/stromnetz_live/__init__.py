"""Set up the Stromnetz Live integration."""

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .coordinator import StromnetzLiveConfigEntry, StromnetzLiveCoordinator
from .dashboard import (
    async_restore_dashboard,
    async_setup_dashboard,
    async_unload_dashboard,
)
from .weather_api import BrightSkyClient

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]
LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Set up a config entry and perform its first source update."""
    entsoe_enabled = entry.options.get("entsoe_enabled", False)
    entsoe_token = entry.options.get("entsoe_token")
    flow_source = entry.options.get("flow_source")
    if not isinstance(flow_source, str):
        flow_source = "entsoe" if entsoe_enabled else None
    if flow_source == "none":
        flow_source = None
    if flow_source not in {None, "energy_charts", "entsoe"}:
        raise HomeAssistantError("Unsupported physical-flow source")
    weather_source = entry.options.get("weather_source", "dwd")
    if weather_source not in {"dwd", "bright_sky"}:
        raise HomeAssistantError("Unsupported weather source")
    local_weather_client = (
        BrightSkyClient(
            async_get_clientsession(hass),
            hass.config.latitude,
            hass.config.longitude,
        )
        if entry.options.get("local_weather_enabled", False)
        and weather_source == "bright_sky"
        else None
    )
    if flow_source == "entsoe" and (
        not isinstance(entsoe_token, str) or not entsoe_token.strip()
    ):
        raise HomeAssistantError(
            "ENTSO-E flows are enabled but no personal API token is configured"
        )
    coordinator = StromnetzLiveCoordinator(
        hass,
        entsoe_token=(
            entsoe_token
            if flow_source == "entsoe" and isinstance(entsoe_token, str)
            else None
        ),
        country=str(entry.options.get("country", "DE")).upper(),
        flow_source=flow_source,
        local_weather_client=local_weather_client,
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
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        async_unload_dashboard(hass)
    return unloaded


async def async_remove_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> None:
    """Remove a restored panel when an entry is deleted during setup retries."""
    async_unload_dashboard(hass)
