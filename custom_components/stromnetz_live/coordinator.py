"""Data update coordination for Stromnetz Live."""

from logging import Logger, getLogger
from typing import TypeAlias

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN

LOGGER: Logger = getLogger(__name__)


class StromnetzLiveCoordinator(DataUpdateCoordinator[None]):
    """Prepare a coordinator without polling or external data access."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the source-free coordinator."""
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            update_interval=None,
        )

    async def _async_update_data(self) -> None:
        """Complete local initialization without requesting external data."""
        return None


StromnetzLiveConfigEntry: TypeAlias = ConfigEntry[StromnetzLiveCoordinator]
