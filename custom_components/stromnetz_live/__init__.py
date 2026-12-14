"""Set up the Stromnetz Live integration."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import StromnetzLiveConfigEntry, StromnetzLiveCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Set up a config entry and perform its first source update."""
    coordinator = StromnetzLiveCoordinator(hass)
    entry.runtime_data = coordinator
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Unload the sensor platform."""
    return await hass.config_entries.async_unload_platforms(entry, [Platform.SENSOR])
