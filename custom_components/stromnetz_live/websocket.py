"""Expose the bounded day-ahead series to authenticated HA dashboard clients."""

from datetime import timedelta
from typing import Any
from zoneinfo import ZoneInfo

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import StromnetzLiveCoordinator
from .experimental import MODEL_VERSION, price_plan

REGISTERED = f"{DOMAIN}_websocket_registered"
MAX_POINTS = 3000


@websocket_api.websocket_command(
    {"type": f"{DOMAIN}/prices", vol.Required("entry_id"): cv.string}
)
@websocket_api.async_response
async def websocket_prices(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return only today/tomorrow, retaining explicit source freshness."""
    entry = hass.config_entries.async_get_entry(msg["entry_id"])
    if (
        entry is None
        or entry.domain != DOMAIN
        or entry.state
        not in (
            ConfigEntryState.LOADED,
            ConfigEntryState.SETUP_IN_PROGRESS,
        )
        or not isinstance(
            getattr(entry, "runtime_data", None), StromnetzLiveCoordinator
        )
    ):
        connection.send_error(msg["id"], "not_found", "Integration is not available")
        return
    coordinator = entry.runtime_data
    price = coordinator.data.price if coordinator.data else None
    if price is None:
        connection.send_error(msg["id"], "not_available", "No price data available")
        return
    zone = ZoneInfo(price.timezone)
    today = dt_util.utcnow().astimezone(zone).date()
    tomorrow = today + timedelta(days=1)
    status = coordinator.source_status.get("price")
    points = [
        {"timestamp": point.timestamp.isoformat(), "value": point.value}
        for point in price.points
        if today <= point.timestamp.astimezone(zone).date() <= tomorrow
    ]
    if len(points) > MAX_POINTS:
        connection.send_error(msg["id"], "too_many_points", "Price series is too large")
        return
    connection.send_result(
        msg["id"],
        {
            "unit": price.unit,
            "timezone": price.timezone,
            "retrieved_at": price.source.retrieved_at.isoformat(),
            "source": price.source.attribution,
            "available": bool(status and status.available),
            "interval_minutes": price.interval_minutes,
            "planner": price_plan(price, dt_util.utcnow()),
            "calculation_model": "experimental",
            "version": MODEL_VERSION,
            "points": points,
        },
    )


def async_register_websocket(hass: HomeAssistant) -> None:
    """Register once per HA process."""
    if not hass.data.get(REGISTERED):
        websocket_api.async_register_command(hass, websocket_prices)
        hass.data[REGISTERED] = True
