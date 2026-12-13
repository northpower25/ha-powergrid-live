"""Diagnostics for the Stromnetz Live integration."""

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import StromnetzLiveConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> dict[str, Any]:
    """Return non-sensitive setup status without configuration data."""
    coordinator = entry.runtime_data
    return {
        "entry": {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "version": entry.version,
            "minor_version": entry.minor_version,
        },
        "coordinator": {
            "initialized": coordinator is not None,
            "last_update_success": (
                coordinator.last_update_success if coordinator is not None else None
            ),
        },
        "external_requests_enabled": False,
    }
