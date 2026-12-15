"""Inactive entities for sources whose adapter contracts are not verified."""

from collections.abc import Mapping
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfTemperature,
)

PENDING_VALUES: dict[str, tuple[str, str, str | None]] = {
    "energy_weather_state": ("Energy Weather Zustand", "global_weather", None),
    "energy_weather_score": ("Energy Weather Score", "global_weather", None),
    "active_energy_weather_events": (
        "Aktive Energy Weather Ereignisse",
        "global_weather",
        None,
    ),
    "local_weather_temperature": (
        "Lokale Temperatur",
        "local_weather",
        UnitOfTemperature.CELSIUS,
    ),
    "local_weather_precipitation": (
        "Lokaler Niederschlag",
        "local_weather",
        "mm",
    ),
    "local_weather_wind_speed": ("Lokale Windgeschwindigkeit", "local_weather", "km/h"),
    "local_weather_wind_direction": (
        "Lokale Windrichtung",
        "local_weather",
        "°",
    ),
    "local_weather_cloud_cover": ("Lokale Bewölkung", "local_weather", PERCENTAGE),
    "local_weather_condition": ("Lokale Wetterlage", "local_weather", None),
    "local_weather_warning_count": ("Lokale Warnungszahl", "local_weather", None),
    "local_weather_highest_warning_level": (
        "Höchste lokale Warnstufe",
        "local_weather",
        None,
    ),
    "gas_storage_fill_level": ("Gasspeicher Füllstand", "agsi", PERCENTAGE),
    "gas_storage_volume": ("Gasspeicher Füllmenge", "agsi", None),
}
PENDING_SOURCES = ("global_weather", "local_weather", "agsi", "smard")
SOURCES = {
    "forecast": "Energy-Charts.info",
    "global_weather": "DWD",
    "local_weather": "DWD",
    "agsi": "GIE AGSI+",
    "smard": "SMARD",
}


def _status(source: str, options: Mapping[str, Any]) -> str:
    country = options.get("country", "DE")
    if source == "global_weather" and country != "DE":
        return "country_not_supported"
    if source == "forecast" and country not in {"DE", "AT", "CH"}:
        return "country_not_supported"
    if source in ("global_weather", "local_weather"):
        if not options.get(f"{source}_enabled", False):
            return "not_configured"
    if source == "agsi" and not options.get("agsi_token"):
        return "not_configured"
    if source == "smard":
        return "not_configured"
    return "validation_required"


class PendingValueSensor(SensorEntity):
    """A missing value, never a fixture or a measurement."""

    _attr_should_poll = False

    def __init__(self, entry_id: str, key: str, options: Mapping[str, Any]) -> None:
        name, self.source, unit = PENDING_VALUES[key]
        self.key = key
        self._pending_status = _status(self.source, options)
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {name}"
        self._attr_native_unit_of_measurement = unit
        if key == "best_green_window":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    @property
    def native_value(self) -> None:
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attributes: dict[str, Any] = {
            "source": None,
            "planned_source": SOURCES[self.source],
            "source_type": "calculation"
            if self.key.startswith("energy_weather") or self.key == "best_green_window"
            else "api",
            "last_update": None,
            "data_age": None,
            "confidence": 0,
            "valid_until": None,
            "measurement_kind": "forecast"
            if self.source == "forecast" and self.key != "best_green_window"
            else (
                "derived"
                if self.key.startswith("energy_weather")
                or self.key == "best_green_window"
                else "measurement"
            ),
            "area": None,
            "status": self._pending_status,
            "diagnostic_reason": (
                "country_not_supported"
                if self._pending_status == "country_not_supported"
                else None
            ),
        }
        if self.key.startswith("energy_weather"):
            attributes.update(
                {
                    "energy_weather_factors": None,
                    "active_warnings": None,
                    "forecast_wind_percent": None,
                    "forecast_solar_percent": None,
                    "renewables_share_forecast": None,
                    "calculation_version": 1,
                    "disclaimer": (
                        "EE weather indicator; not a weather forecast, "
                        "grid assessment or consumption recommendation"
                    ),
                }
            )
        return attributes


class PendingSourceSensor(SensorEntity):
    """Expose the actual inactive source status without any network request."""

    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, entry_id: str, source: str, options: Mapping[str, Any]) -> None:
        self.source = source
        self._pending_status = _status(source, options)
        self._attr_unique_id = f"{entry_id}_{source}_status"
        self._attr_name = f"Stromnetz Live {source} status"

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.source}_status"

    @property
    def native_value(self) -> str:
        return self._pending_status

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "planned_source": SOURCES[self.source],
            "active": False,
            "reason": "adapter_not_implemented_and_source_unverified",
        }
