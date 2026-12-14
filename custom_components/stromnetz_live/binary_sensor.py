"""Binary analysis sensor for negative day-ahead price windows."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import StromnetzLiveConfigEntry, StromnetzLiveCoordinator
from .sensor import NEGATIVE_WINDOW_NAME, analysis_attributes, current_analysis


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StromnetzLiveConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the negative-price-window analysis sensor."""
    async_add_entities([NegativePriceWindow(entry.runtime_data, entry.entry_id)])


class NegativePriceWindow(
    CoordinatorEntity[StromnetzLiveCoordinator], BinarySensorEntity
):
    """On while the current day-ahead interval has a price below zero."""

    def __init__(self, coordinator: StromnetzLiveCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_negative_price_window"
        self._attr_name = f"Stromnetz Live {NEGATIVE_WINDOW_NAME}"

    @property
    def suggested_object_id(self) -> str:
        return "stromnetz_live_negative_price_window"

    @property
    def is_on(self) -> bool | None:
        analysis = current_analysis(self.coordinator)
        return analysis.current_negative if analysis else None

    @property
    def available(self) -> bool:
        return super().available and self.is_on is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        analysis = current_analysis(self.coordinator)
        if analysis is None:
            return {}
        attributes = analysis_attributes(analysis, "negative_window")
        window = analysis.negative_window
        attributes["window_start"] = window.start.isoformat() if window else None
        attributes["window_end"] = window.end.isoformat() if window else None
        attributes["window_open_ended"] = window.open_ended if window else None
        attributes["window_active"] = window.active if window else None
        return attributes
