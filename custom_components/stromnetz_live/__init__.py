"""Set up the Stromnetz Live integration."""

from homeassistant.core import HomeAssistant

from .coordinator import StromnetzLiveConfigEntry, StromnetzLiveCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Set up a config entry without contacting external services."""
    coordinator = StromnetzLiveCoordinator(hass)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> bool:
    """Unload a config entry that has no platforms or background tasks."""
    return True
