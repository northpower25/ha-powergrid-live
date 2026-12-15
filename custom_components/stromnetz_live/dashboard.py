"""Install and conservatively update the integration-owned sidebar panel."""

from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .coordinator import StromnetzLiveConfigEntry
from .pending import PENDING_SOURCES, PENDING_VALUES
from .sensor import (
    ANALYSIS_NAMES,
    CARBON_INTENSITY_KEY,
    EXPERIMENTAL_NAMES,
    FLOW_SENSOR_NAMES,
    FORECAST_SENSOR_NAMES,
    MIX_NAMES,
    RENEWABLE_LOAD_ANALYSIS_NAMES,
    SENSOR_NAMES,
)
from .websocket import async_register_websocket

LOGGER = logging.getLogger(__name__)
URL_PATH = "stromnetz-live"
ASSET_PATH = "/stromnetz_live_card/stromnetz-live-card.js"
PANEL_ASSET_PATH = "/stromnetz_live_card/stromnetz-live-panel.js"
MODULE_URL = f"{PANEL_ASSET_PATH}?v=7"
DASHBOARD_VERSION = 7
STORE_KEY = f"{DOMAIN}.dashboard"
STATIC_REGISTERED = f"{DOMAIN}_static_registered"
PANEL_REGISTERED = f"{DOMAIN}_panel_registered"
SOURCES = ("frequency", "generation", "load", "price", "forecast")
DIAGNOSTICS = (
    *(f"{source}_{kind}" for source in SOURCES for kind in ("status", "last_success")),
    "coordinator_status",
)


def _fingerprint(config: dict[str, Any]) -> str:
    encoded = json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _entity_ids(
    hass: HomeAssistant, entry_id: str, include_flows: bool = False
) -> dict[str, str]:
    registry = er.async_get(hass)
    result = {}
    keys = (
        *SENSOR_NAMES,
        *ANALYSIS_NAMES,
        *RENEWABLE_LOAD_ANALYSIS_NAMES,
        CARBON_INTENSITY_KEY,
        *PENDING_VALUES,
        *(f"{source}_status" for source in PENDING_SOURCES),
        *EXPERIMENTAL_NAMES,
        *FORECAST_SENSOR_NAMES,
        *MIX_NAMES,
        *DIAGNOSTICS,
        *(("flows_status", "flows_last_success") if include_flows else ()),
        *(FLOW_SENSOR_NAMES if include_flows else ()),
    )
    for key in keys:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry_id}_{key}")
        if entity_id is None:
            raise HomeAssistantError(f"Dashboard entity is not registered: {key}")
        result[key] = entity_id
    entity_id = registry.async_get_entity_id(
        "binary_sensor", DOMAIN, f"{entry_id}_negative_price_window"
    )
    if entity_id is None:
        raise HomeAssistantError(
            "Dashboard entity is not registered: negative_price_window"
        )
    result["negative_price_window"] = entity_id
    return result


def _history(ids: dict[str, str], keys: list[str], hours: float) -> dict[str, Any]:
    return {
        "type": "history-graph",
        "hours_to_show": hours,
        "entities": [ids[key] for key in keys],
    }


def _statistics(ids: dict[str, str], keys: list[str]) -> dict[str, Any]:
    return {
        "type": "statistics-graph",
        "period": "day",
        "days_to_show": 7,
        "stat_types": ["mean"],
        "entities": [ids[key] for key in keys],
    }


def dashboard_config(
    ids: dict[str, str], entry_id: str, include_flows: bool = False
) -> dict[str, Any]:
    """Build cards with actual registry IDs, never assumed display names."""

    def card(mode: str) -> dict[str, Any]:
        return {
            "type": "custom:stromnetz-live-card",
            "mode": mode,
            "entities": ids,
            "entry_id": entry_id,
        }

    mix = [
        "renewables_share_generation",
        "wind_share_generation",
        "solar_share_generation",
        "fossil_share_generation",
    ]
    diagnostic_keys = (
        *DIAGNOSTICS,
        *(("flows_status", "flows_last_success") if include_flows else ()),
    )
    views: list[dict[str, Any]] = [
        {
            "title": "Energiezentrale",
            "path": "energy-center",
            "icon": "mdi:lightning-bolt",
            "cards": [card("energy_center")],
        },
        {
            "title": "Übersicht",
            "path": "overview",
            "icon": "mdi:view-dashboard",
            "cards": [
                card("overview"),
                _history(ids, ["load", "generation_total"], 24),
            ],
        },
        {
            "title": "Strommix",
            "path": "mix",
            "icon": "mdi:chart-donut",
            "cards": [card("mix"), _history(ids, mix, 24), _statistics(ids, mix)],
        },
        {
            "title": "Netzfrequenz",
            "path": "frequency",
            "icon": "mdi:sine-wave",
            "cards": [
                card("frequency"),
                _history(ids, ["grid_frequency"], 0.5),
                _history(ids, ["grid_frequency"], 24),
            ],
        },
        {
            "title": "Markt",
            "path": "market",
            "icon": "mdi:currency-eur",
            "cards": [
                card("market"),
                _history(ids, ["day_ahead_price"], 24),
                {
                    "type": "entities",
                    "title": "SMARD (noch nicht aktiv)",
                    "entities": [ids["smard_status"]],
                },
            ],
        },
        {
            "title": "Systemstatus",
            "path": "status",
            "icon": "mdi:heart-pulse",
            "cards": [
                card("status"),
                {
                    "type": "entities",
                    "title": "Diagnose",
                    "entities": [
                        ids["grid_frequency_updated"],
                        *(ids[key] for key in diagnostic_keys),
                    ],
                },
            ],
        },
    ]
    if include_flows:
        views.insert(
            5,
            {
                "title": "Stromflüsse",
                "path": "flows",
                "icon": "mdi:transmission-tower-export",
                "cards": [
                    card("flows"),
                    _history(
                        ids,
                        ["import_total", "export_total", "net_import", "net_export"],
                        24,
                    ),
                    {
                        "type": "entities",
                        "title": "Ausgewählte Nachbarländer",
                        "entities": [
                            ids[key]
                            for key in (
                                "import_fr",
                                "import_nl",
                                "import_be",
                                "export_pl",
                                "export_dk",
                                "export_at",
                                "export_ch",
                            )
                        ],
                    },
                ],
            },
        )
    for title, path, icon, keys in (
        (
            "Prognosen",
            "forecasts",
            "mdi:weather-partly-cloudy",
            (
                "forecast_status",
                "forecast_generation_wind",
                "forecast_generation_solar",
                "forecast_load",
                "forecast_renewables_share",
                "forecast_valid_at",
                "best_green_window",
            ),
        ),
        (
            "Wetter",
            "weather",
            "mdi:weather-cloudy",
            (
                "local_weather_status",
                "local_weather_temperature",
                "local_weather_precipitation",
                "local_weather_wind_speed",
                "local_weather_wind_direction",
                "local_weather_cloud_cover",
                "local_weather_condition",
                "local_weather_warning_count",
                "local_weather_highest_warning_level",
            ),
        ),
        (
            "Gasspeicher",
            "gas-storage",
            "mdi:gas-cylinder",
            ("agsi_status", "gas_storage_fill_level", "gas_storage_volume"),
        ),
    ):
        views.append(
            {
                "title": title,
                "path": path,
                "icon": icon,
                "cards": [
                    {
                        "type": "entities",
                        "title": f"{title} (noch nicht aktiv)",
                        "entities": [ids[key] for key in keys],
                    }
                ],
            }
        )
    views.append(
        {
            "title": "Global Energy Weather",
            "path": "energy-weather",
            "icon": "mdi:weather-lightning-rainy",
            "cards": [
                {
                    "type": "entities",
                    "title": "Energy Weather Context",
                    "entities": [
                        ids["global_weather_status"],
                        ids["energy_weather_state"],
                        ids["energy_weather_score"],
                        ids["active_energy_weather_events"],
                    ],
                },
                _history(
                    ids,
                    ["forecast_generation_wind", "forecast_generation_solar"],
                    24,
                ),
            ],
        }
    )
    sustainability_keys = [
        CARBON_INTENSITY_KEY,
        "calculated_renewables_share_load",
        "renewables_share_load_delta",
    ]
    if include_flows:
        sustainability_keys.append("import_dependency")
    views.append(
        {
            "title": "Nachhaltigkeit",
            "path": "sustainability",
            "icon": "mdi:leaf",
            "cards": [
                {
                    "type": "entities",
                    "title": "Nachhaltigkeitskennzahlen",
                    "entities": [ids[key] for key in sustainability_keys],
                },
                _history(
                    ids,
                    ["carbon_intensity", "calculated_renewables_share_load"],
                    24,
                ),
            ],
        }
    )
    return {"title": "Stromnetz Live", "views": views}


async def _async_register_panel(hass: HomeAssistant, config: dict[str, Any]) -> None:
    """Register or refresh only the panel owned by this integration."""
    if not hass.data.get(STATIC_REGISTERED):
        asset_dir = Path(__file__).parent / "www" / "stromnetz_live_card"
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    ASSET_PATH,
                    str(asset_dir / "stromnetz-live-card.js"),
                    cache_headers=False,
                ),
                StaticPathConfig(
                    PANEL_ASSET_PATH,
                    str(asset_dir / "stromnetz-live-panel.js"),
                    cache_headers=False,
                ),
            ]
        )
        hass.data[STATIC_REGISTERED] = True
    async_register_websocket(hass)
    panels = hass.data.get(frontend.DATA_PANELS, {})
    existing = panels.get(URL_PATH)
    owned = hass.data.get(PANEL_REGISTERED)
    if existing is not None:
        same_config = bool(
            existing.config and existing.config.get("dashboard") == config
        )
        if existing is not owned:
            raise HomeAssistantError(f"Sidebar path {URL_PATH} is already in use")
        if same_config:
            return
        frontend.async_remove_panel(hass, URL_PATH)
        hass.data.pop(PANEL_REGISTERED, None)
    try:
        await panel_custom.async_register_panel(
            hass,
            frontend_url_path=URL_PATH,
            webcomponent_name="stromnetz-live-panel",
            sidebar_title="Stromnetz Live",
            sidebar_icon="mdi:transmission-tower",
            module_url=MODULE_URL,
            config={"dashboard": config},
            require_admin=False,
        )
    except ValueError as err:
        raise HomeAssistantError(f"Unable to register panel {URL_PATH}") from err
    hass.data[PANEL_REGISTERED] = hass.data[frontend.DATA_PANELS][URL_PATH]


async def async_restore_dashboard(hass: HomeAssistant) -> None:
    """Restore a previously installed panel even if the first API refresh fails."""
    store: Store[dict[str, Any]] = Store(hass, 1, STORE_KEY)
    saved = await store.async_load()
    if not saved:
        return
    config = saved.get("config")
    if not isinstance(config, dict) or not isinstance(config.get("views"), list):
        raise HomeAssistantError("Stored dashboard configuration is invalid")
    await _async_register_panel(hass, config)


async def async_setup_dashboard(
    hass: HomeAssistant, entry: StromnetzLiveConfigEntry
) -> None:
    """Create or migrate the integration-owned panel."""
    store: Store[dict[str, Any]] = Store(hass, 1, STORE_KEY)
    saved = await store.async_load()
    include_flows = entry.runtime_data.flow_source is not None
    config = dashboard_config(
        _entity_ids(hass, entry.entry_id, include_flows),
        entry.entry_id,
        include_flows,
    )
    if saved and (
        not isinstance(saved.get("config"), dict)
        or _fingerprint(saved["config"]) != saved.get("fingerprint")
    ):
        if not isinstance(saved.get("config"), dict):
            raise HomeAssistantError("Stored dashboard configuration is invalid")
        LOGGER.warning("Dashboard was customized; automatic migration skipped")
        config = saved["config"]
    elif (
        not saved
        or saved.get("version") != DASHBOARD_VERSION
        or saved["config"] != config
    ):
        await store.async_save(
            {
                "version": DASHBOARD_VERSION,
                "fingerprint": _fingerprint(config),
                "config": config,
            }
        )
    await _async_register_panel(hass, config)


def async_unload_dashboard(hass: HomeAssistant) -> None:
    """Remove only our own sidebar registration; retain the configuration."""
    owned = hass.data.pop(PANEL_REGISTERED, None)
    if owned and hass.data.get(frontend.DATA_PANELS, {}).get(URL_PATH) is owned:
        frontend.async_remove_panel(hass, URL_PATH)
