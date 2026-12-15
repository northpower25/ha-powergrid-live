"""MVP sensors for Energy-Charts observations."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfFrequency, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .analysis import PriceAnalysis, PriceWindow, analyze_prices
from .coordinator import (
    UPDATE_INTERVAL,
    StromnetzLiveConfigEntry,
    StromnetzLiveCoordinator,
)
from .entsoe_api import COUNTRY_KEYS, FLOW_MAX_AGE, GERMANY_DOMAIN, NEIGHBOR_AREAS
from .experimental import MODEL_VERSION, day_median, settings, signal, stress
from .models import (
    DataPoint,
    FrequencyData,
    GenerationData,
    LoadData,
    PhysicalFlowsData,
    PriceData,
)
from .pending import (
    PENDING_SOURCES,
    PENDING_VALUES,
    PendingSourceSensor,
    PendingValueSensor,
)
from .quality import confidence

FREQUENCY_MAX_AGE = timedelta(minutes=10)
POWER_MAX_AGE = timedelta(hours=3)

RENEWABLE = frozenset(
    {
        "hydro_run_of_river",
        "biomass",
        "geothermal",
        "hydro_water_reservoir",
        "wind_offshore",
        "wind_onshore",
        "solar",
        "others_renewable",
        "waste_renewable",
    }
)
FOSSIL = frozenset(
    {
        "fossil_brown_coal_lignite",
        "fossil_hard_coal",
        "fossil_oil",
        "fossil_coal_derived_gas",
        "fossil_gas",
    }
)
OTHER = frozenset(
    {
        "hydro_pumped_storage",
        "nuclear",
        "others",
        "waste",
        "others_conventional",
        "waste_non_renewable",
    }
)
REQUIRED = frozenset(
    {
        "hydro_run_of_river",
        "biomass",
        "geothermal",
        "hydro_water_reservoir",
        "wind_offshore",
        "wind_onshore",
        "solar",
        "fossil_brown_coal_lignite",
        "fossil_hard_coal",
        "fossil_oil",
        "fossil_coal_derived_gas",
        "fossil_gas",
        "hydro_pumped_storage",
        "others",
        "waste",
    }
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StromnetzLiveConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create measurement and source-diagnostic sensors."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [
        StromnetzSensor(coordinator, entry.entry_id, key) for key in SENSOR_NAMES
    ]
    entities.extend(
        ExperimentalSensor(coordinator, entry.entry_id, key, entry.options)
        for key in EXPERIMENTAL_NAMES
    )
    entities.extend(
        AnalysisSensor(coordinator, entry.entry_id, key) for key in ANALYSIS_NAMES
    )
    entities.extend(
        RenewableLoadAnalysisSensor(coordinator, entry.entry_id, key)
        for key in RENEWABLE_LOAD_ANALYSIS_NAMES
    )
    entities.append(CarbonIntensitySensor(coordinator, entry.entry_id))
    entities.extend(
        PendingValueSensor(entry.entry_id, key, entry.options) for key in PENDING_VALUES
    )
    entities.extend(
        PendingSourceSensor(entry.entry_id, source, entry.options)
        for source in PENDING_SOURCES
    )
    entities.extend(
        MixSensor(coordinator, entry.entry_id, key, share)
        for key in MIX_SERIES
        for share in (False, True)
    )
    entities.extend(
        SourceDiagnostic(coordinator, entry.entry_id, source, kind)
        for source in (
            "frequency",
            "generation",
            "load",
            "price",
            *(("flows",) if coordinator.entsoe_client is not None else ()),
        )
        for kind in ("status", "last_success")
    )
    if coordinator.entsoe_client is not None:
        entities.extend(
            PhysicalFlowSensor(coordinator, entry.entry_id, key)
            for key in FLOW_SENSOR_NAMES
        )
    entities.append(CoordinatorDiagnostic(coordinator, entry.entry_id))
    async_add_entities(entities)


SENSOR_NAMES = {
    "grid_frequency": "Netzfrequenz",
    "grid_frequency_deviation": "Netzfrequenz Abweichung",
    "grid_frequency_updated": "Netzfrequenz Messzeit",
    "generation_total": "Erzeugung Gesamt",
    "renewables_share_generation": "Erneuerbare Anteil Erzeugung",
    "renewables_share_load": "Erneuerbare Anteil Last",
    "wind_share_generation": "Wind Anteil Erzeugung",
    "solar_share_generation": "Solar Anteil Erzeugung",
    "fossil_share_generation": "Eindeutig fossiler Anteil Erzeugung (Untergrenze)",
    "load": "Last",
    "day_ahead_price": "Day Ahead Preis",
    "day_ahead_price_next_interval": "Day Ahead Preis Nächstes Intervall",
}

EXPERIMENTAL_NAMES = {
    "powergrid_signal": "Stromampel (experimentell)",
    "grid_stress_index": "Experimental Grid Stress Index",
}

ANALYSIS_NAMES = {
    "price_current_rank": "Preis Rang aktuell",
    "price_today_min": "Preis Tagesminimum",
    "price_today_max": "Preis Tagesmaximum",
    "price_next_cheapest_hour": "Preis Nächste günstigste Stunde",
    "price_next_cheapest_3h_start": "Preis Nächste günstigste 3 Stunden Start",
    "price_next_expensive_hour": "Preis Nächste teuerste Stunde",
}
RENEWABLE_LOAD_ANALYSIS_NAMES = {
    "calculated_renewables_share_load": "Berechneter EE-Anteil an der Last",
    "renewables_share_load_delta": "EE-Lastanteil Differenz zum Anbieter",
}
CARBON_INTENSITY_KEY = "carbon_intensity"
CARBON_FACTORS = {
    "wind_onshore": 12,
    "wind_offshore": 12,
    "solar": 45,
    "hydro_run_of_river": 4,
    "hydro_water_reservoir": 4,
    "biomass": 230,
    "fossil_gas": 490,
    "fossil_hard_coal": 820,
    "fossil_brown_coal_lignite": 1100,
}
NEGATIVE_WINDOW_NAME = "Negatives Preisfenster"

MIX_SERIES = {
    "gas": ("Gas", ("fossil_gas",)),
    "lignite": ("Braunkohle", ("fossil_brown_coal_lignite",)),
    "hard_coal": ("Steinkohle", ("fossil_hard_coal",)),
    "biomass": ("Biomasse", ("biomass",)),
    "hydro": ("Wasser", ("hydro_run_of_river", "hydro_water_reservoir")),
    "pumped_storage": ("Pumpspeicher", ("hydro_pumped_storage",)),
    "other": ("Sonstige", ("others",)),
}

MIX_NAMES = {
    f"{key}_{'share_generation' if share else 'generation'}": name
    for key, (name, _) in MIX_SERIES.items()
    for share in (False, True)
}

FLOW_SENSOR_NAMES = {
    "import_total": "Physikalischer Gesamtimport",
    "export_total": "Physikalischer Gesamtexport",
    "net_import": "Physikalischer Nettoimport",
    "net_export": "Physikalischer Nettoexport",
    "import_dependency": "Importabhängigkeit",
    "import_fr": "Physikalischer Import aus Frankreich",
    "import_nl": "Physikalischer Import aus den Niederlanden",
    "import_be": "Physikalischer Import aus Belgien",
    "export_pl": "Physikalischer Export nach Polen",
    "export_dk": "Physikalischer Export nach Dänemark",
    "export_at": "Physikalischer Export nach Österreich",
    "export_ch": "Physikalischer Export in die Schweiz",
}

FLOW_COUNTRY_SENSORS = {
    "import_fr": ("import", "fr"),
    "import_nl": ("import", "nl"),
    "import_be": ("import", "be"),
    "export_pl": ("export", "pl"),
    "export_dk": ("export", "dk"),
    "export_at": ("export", "at"),
    "export_ch": ("export", "ch"),
}


def _fresh(timestamp: datetime, now: datetime, max_age: timedelta) -> bool:
    return timedelta(0) <= now - timestamp <= max_age


def _generation_values(data: GenerationData, now: datetime) -> dict[str, float] | None:
    """Use only a complete, classified set of simultaneous production series."""
    ids = set(data.series)
    if not REQUIRED <= ids or not ids <= RENEWABLE | FOSSIL | OTHER:
        return None
    if "waste" in ids and ids & {"waste_renewable", "waste_non_renewable"}:
        return None
    if "others" in ids and ids & {"others_renewable", "others_conventional"}:
        return None
    if any(not points for points in data.series.values()):
        return None
    timestamp = max(points[-1].timestamp for points in data.series.values())
    if not _fresh(timestamp, now, POWER_MAX_AGE):
        return None
    if any(points[-1].timestamp != timestamp for points in data.series.values()):
        return None
    values = {key: points[-1].value for key, points in data.series.items()}
    if any(value < 0 for value in values.values()):
        return None
    return values


def _common_flow_snapshot(
    data: PhysicalFlowsData, now: datetime
) -> tuple[datetime, dict[str, float]] | None:
    """Return all-country imports and exports at one complete interval."""
    keys = tuple(
        f"{direction}_{country}"
        for country in COUNTRY_KEYS
        for direction in ("import", "export")
    )
    if any(key not in data.series or not data.series[key].points for key in keys):
        return None
    if len({data.series[key].resolution for key in keys}) != 1:
        return None
    timestamps = {
        point.timestamp for point in data.series[keys[0]].points
    }
    for key in keys[1:]:
        timestamps.intersection_update(
            point.timestamp for point in data.series[key].points
        )
    valid_timestamps = [
        timestamp
        for timestamp in timestamps
        if timedelta(0) <= now - timestamp <= FLOW_MAX_AGE
    ]
    if not valid_timestamps:
        return None
    timestamp = max(valid_timestamps)
    values = {
        key: next(
            point.value
            for point in data.series[key].points
            if point.timestamp == timestamp
        )
        for key in keys
    }
    if any(value < 0 for value in values.values()):
        return None
    return timestamp, values


def _latest_country_flow(
    data: PhysicalFlowsData,
    direction: str,
    country: str,
    now: datetime,
) -> DataPoint | None:
    """Return the latest fresh observation for a country-level border sum."""
    curve = data.series.get(f"{direction}_{country}")
    return (
        curve.points[-1]
        if curve
        and curve.points
        and curve.points[-1].value >= 0
        and _fresh(curve.points[-1].timestamp, now, FLOW_MAX_AGE)
        else None
    )


class StromnetzSensor(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Expose one value without presenting stale observations as current."""

    _attr_has_entity_name = False

    def __init__(
        self, coordinator: StromnetzLiveCoordinator, entry_id: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self.key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {SENSOR_NAMES[key]}"
        if key == "grid_frequency_updated":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        elif key.startswith("grid_frequency"):
            self._attr_native_unit_of_measurement = UnitOfFrequency.HERTZ
            self._attr_device_class = SensorDeviceClass.FREQUENCY
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif key in ("load", "generation_total"):
            self._attr_native_unit_of_measurement = UnitOfPower.MEGA_WATT
            self._attr_device_class = SensorDeviceClass.POWER
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif "share_generation" in key or key == "renewables_share_load":
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_state_class = SensorStateClass.MEASUREMENT
        else:
            self._attr_native_unit_of_measurement = "EUR/MWh"
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    @property
    def native_value(self) -> float | datetime | None:
        data = self.coordinator.data
        if data is None:
            return None
        now = dt_util.utcnow()
        if self.key.startswith("grid_frequency"):
            if data.frequency is None or not data.frequency.points:
                return None
            point = data.frequency.points[-1]
            if self.key == "grid_frequency_updated":
                return point.timestamp
            if not _fresh(point.timestamp, now, FREQUENCY_MAX_AGE):
                return None
            return (
                point.value
                if self.key == "grid_frequency"
                else round(point.value - 50, 6)
            )
        if self.key == "load":
            if data.load is None or not data.load.points:
                return None
            point = data.load.points[-1]
            return point.value if _fresh(point.timestamp, now, POWER_MAX_AGE) else None
        if self.key.startswith("day_ahead_price"):
            if data.price is None:
                return None
            price = data.price
            interval = timedelta(minutes=price.interval_minutes)
            current = price.current
            next_point = price.next_interval
            if (
                current is None
                or not current.timestamp <= now < current.timestamp + interval
            ):
                return None
            if self.key == "day_ahead_price":
                return current.value
            if (
                next_point is None
                or next_point.timestamp != current.timestamp + interval
            ):
                return None
            return next_point.value
        if data.generation is None:
            return None
        if self.key == "renewables_share_load":
            share = data.generation.renewable_share_load
            if not share or not _fresh(share[-1].timestamp, now, POWER_MAX_AGE):
                return None
            return share[-1].value
        values = _generation_values(data.generation, now)
        if values is None:
            return None
        total = sum(values.values())
        if self.key == "generation_total":
            return round(total, 3)
        if total <= 0:
            return None
        if self.key == "renewables_share_generation":
            share = data.generation.renewable_share_generation
            timestamp = next(iter(data.generation.series.values()))[-1].timestamp
            if share and share[-1].timestamp == timestamp:
                return share[-1].value
            if values.get("waste", 0) or values.get("others", 0):
                return None
            selected = RENEWABLE
        elif self.key == "fossil_share_generation":
            selected = FOSSIL
        elif self.key == "wind_share_generation":
            selected = frozenset({"wind_onshore", "wind_offshore"})
        else:
            selected = frozenset({"solar"})
        return round(sum(values.get(key, 0) for key in selected) * 100 / total, 2)

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        if data is None:
            return {}
        model: FrequencyData | GenerationData | LoadData | PriceData | None
        if self.key.startswith("grid_frequency"):
            model = data.frequency
            points = model.points if model else ()
        elif self.key == "load":
            model = data.load
            points = model.points if model else ()
        elif self.key.startswith("day_ahead_price"):
            model = data.price
            points = ()
        else:
            model = data.generation
            points = (
                model.renewable_share_load
                if model and self.key == "renewables_share_load"
                else ()
            )
        if model is None:
            return {}
        attributes: dict[str, Any] = {
            "source": model.source.attribution,
            "source_endpoint": model.source.endpoint,
            "retrieved_at": model.source.retrieved_at.isoformat(),
        }
        if points:
            attributes["data_timestamp"] = points[-1].timestamp.isoformat()
        if self.key == "renewables_share_load" and isinstance(model, GenerationData):
            attributes["source_type"] = "api"
            attributes["source_license"] = model.source.license
            attributes["last_update"] = model.source.retrieved_at.isoformat()
            if points:
                age = (dt_util.utcnow() - points[-1].timestamp).total_seconds()
                attributes["data_age"] = age if age >= 0 else None
                attributes["valid_until"] = (
                    points[-1].timestamp + POWER_MAX_AGE
                ).isoformat()
        if (
            isinstance(model, GenerationData)
            and model.series
            and self.key != "renewables_share_load"
        ):
            timestamps = [p[-1].timestamp for p in model.series.values() if p]
            if timestamps:
                attributes["data_timestamp"] = max(timestamps).isoformat()
            if self.key == "fossil_share_generation":
                attributes["classification"] = "confirmed_fossil_lower_bound"
                attributes["included_series"] = sorted(FOSSIL)
                attributes["excluded_ambiguous_series"] = sorted(
                    set(model.series)
                    & {
                        "others",
                        "waste",
                        "others_conventional",
                        "waste_non_renewable",
                    }
                )
        if isinstance(model, PriceData):
            point = (
                model.next_interval
                if self.key == "day_ahead_price_next_interval"
                else model.current
            )
            if point:
                attributes["data_timestamp"] = point.timestamp.isoformat()
        return attributes


class CarbonIntensitySensor(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Intensity of classified domestic public generation, excluding imports."""

    _attr_name = "Stromnetz Live CO₂-Intensität klassifizierte Erzeugung"
    _attr_native_unit_of_measurement = "gCO2eq/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self, coordinator: StromnetzLiveCoordinator, entry_id: str
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_{CARBON_INTENSITY_KEY}"

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{CARBON_INTENSITY_KEY}"

    def _calculate(self) -> tuple[float | None, dict[str, Any]]:
        attrs: dict[str, Any] = {
            "source": "Energy-Charts.info",
            "source_type": "calculation",
            "measurement_kind": "derived",
            "area": "DE",
            "last_update": None,
            "data_age": None,
            "valid_until": None,
            "confidence": 0,
            "calculation_method": "classified_generation_only",
            "imports_included": False,
            "classified_generation_mw": None,
            "unmapped_generation_mw": None,
            "unmapped_generation_share": None,
            "diagnostic_reason": "missing_or_invalid_generation",
        }
        data = self.coordinator.data
        if data is None or data.generation is None:
            return None, attrs
        generation = data.generation
        now = dt_util.utcnow()
        values = _generation_values(generation, now)
        if values is None or "nuclear" not in values:
            return None, attrs
        timestamp = next(iter(generation.series.values()))[-1].timestamp
        classified = sum(
            value for key, value in values.items() if key in CARBON_FACTORS
        )
        unmapped = sum(
            value for key, value in values.items() if key not in CARBON_FACTORS
        )
        total = classified + unmapped
        attrs.update(
            {
                "source": generation.source.provider,
                "last_update": generation.source.retrieved_at.isoformat(),
                "data_timestamp": timestamp.isoformat(),
                "data_age": (now - timestamp).total_seconds(),
                "classified_generation_mw": classified,
                "unmapped_generation_mw": unmapped,
                "unmapped_generation_share": (
                    unmapped / total * 100 if total > 0 else None
                ),
            }
        )
        if total <= 0:
            attrs["diagnostic_reason"] = "no_classified_generation"
            return None, attrs
        if unmapped > total * 0.01:
            attrs["diagnostic_reason"] = "unmapped_generation_categories"
            return None, attrs
        quality = confidence(now - timestamp, UPDATE_INTERVAL, complete=True)
        if quality == 0:
            attrs["diagnostic_reason"] = "stale_generation"
            return None, attrs
        attrs["confidence"] = min(quality, 50)
        attrs["diagnostic_reason"] = None
        attrs["valid_until"] = (timestamp + 8 * UPDATE_INTERVAL).isoformat()
        value = sum(
            value * CARBON_FACTORS[key]
            for key, value in values.items()
            if key in CARBON_FACTORS
        ) / classified
        return round(value, 2), attrs

    @property
    def native_value(self) -> float | None:
        return self._calculate()[0]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self._calculate()[1]


class RenewableLoadAnalysisSensor(
    CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity
):
    """Compare a calculated renewable load share with the provider's value."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self, coordinator: StromnetzLiveCoordinator, entry_id: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self.key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {RENEWABLE_LOAD_ANALYSIS_NAMES[key]}"

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    def _result(self) -> tuple[float, datetime, int, float, float, float] | None:
        data = self.coordinator.data
        if data is None or data.generation is None or data.load is None:
            return None
        generation = data.generation
        now = dt_util.utcnow()
        values = _generation_values(generation, now)
        if values is None or not generation.renewable_share_generation:
            return None
        if not data.load.points:
            return None
        timestamp = next(iter(generation.series.values()))[-1].timestamp
        generation_share = generation.renewable_share_generation[-1]
        load = data.load.points[-1]
        if generation_share.timestamp != timestamp or load.timestamp != timestamp:
            return None
        if load.value <= 0 or not 0 <= generation_share.value <= 100:
            return None
        age = now - timestamp
        if age < timedelta(0):
            return None
        quality = confidence(age, UPDATE_INTERVAL, complete=True)
        if quality == 0:
            return None
        total = sum(values.values())
        calculated = total * generation_share.value / load.value
        if self.key == "renewables_share_load_delta":
            provider = generation.renewable_share_load
            if not provider or provider[-1].timestamp != timestamp:
                return None
            calculated -= provider[-1].value
        return calculated, timestamp, quality, total, generation_share.value, load.value

    @property
    def native_value(self) -> float | None:
        result = self._result()
        return round(result[0], 2) if result is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        result = self._result()
        attributes: dict[str, Any] = {
            "source": "Energy-Charts.info",
            "source_type": "calculation",
            "measurement_kind": "derived",
            "area": "DE",
            "last_update": None,
            "data_age": None,
            "valid_until": None,
            "renewable_generation_method": "provider_generation_share",
            "calculation_formula": (
                "calculated_renewables_share_load - provider_renewables_share_load"
                if self.key == "renewables_share_load_delta"
                else "renewable_generation / load * 100"
            ),
            "confidence": result[2] if result else 0,
        }
        if result is not None and data is not None and data.generation and data.load:
            _, timestamp, _, total, generation_share, load = result
            attributes.update(
                {
                    "data_timestamp": timestamp.isoformat(),
                    "last_update": min(
                        data.generation.source.retrieved_at,
                        data.load.source.retrieved_at,
                    ).isoformat(),
                    "data_age": (dt_util.utcnow() - timestamp).total_seconds(),
                    "valid_until": (timestamp + 8 * UPDATE_INTERVAL).isoformat(),
                    "generation_total": total,
                    "renewables_share_generation": generation_share,
                    "load": load,
                }
            )
            if self.key == "renewables_share_load_delta":
                attributes["provider_renewables_share_load"] = (
                    data.generation.renewable_share_load[-1].value
                )
        return attributes


class PhysicalFlowSensor(
    CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity
):
    """Expose ENTSO-E physical flows without mixing commercial schedules."""

    _attr_native_unit_of_measurement: str | None = UnitOfPower.MEGA_WATT
    _attr_device_class: SensorDeviceClass | None = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self, coordinator: StromnetzLiveCoordinator, entry_id: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self.key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {FLOW_SENSOR_NAMES[key]}"
        if key == "import_dependency":
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_device_class = None

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    def _flow_timestamp(self) -> datetime | None:
        coordinator_data = self.coordinator.data
        if coordinator_data is None or coordinator_data.flows is None:
            return None
        direction, country = FLOW_COUNTRY_SENSORS.get(self.key, ("", ""))
        if direction:
            point = _latest_country_flow(
                coordinator_data.flows, direction, country, dt_util.utcnow()
            )
            return point.timestamp if point is not None else None
        snapshot = _common_flow_snapshot(coordinator_data.flows, dt_util.utcnow())
        return snapshot[0] if snapshot is not None else None

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        if data is None or data.flows is None:
            return None
        now = dt_util.utcnow()
        if self.key in FLOW_COUNTRY_SENSORS:
            point = _latest_country_flow(
                data.flows, *FLOW_COUNTRY_SENSORS[self.key], now
            )
            return round(point.value, 3) if point is not None else None

        snapshot = _common_flow_snapshot(data.flows, now)
        if snapshot is None:
            return None
        timestamp, values = snapshot
        imports = sum(values[f"import_{country}"] for country in COUNTRY_KEYS)
        exports = sum(values[f"export_{country}"] for country in COUNTRY_KEYS)
        if self.key == "import_total":
            return round(imports, 3)
        if self.key == "export_total":
            return round(exports, 3)
        if self.key == "net_import":
            return round(max(imports - exports, 0), 3)
        if self.key == "net_export":
            return round(max(exports - imports, 0), 3)

        load = data.load
        if load is None:
            return None
        load_point = next(
            (point for point in load.points if point.timestamp == timestamp), None
        )
        if load_point is None or not _fresh(load_point.timestamp, now, POWER_MAX_AGE):
            return None
        net_import = max(imports - exports, 0)
        if load_point.value <= 0:
            return None
        return round(net_import * 100 / load_point.value, 2)

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        if data is None or data.flows is None:
            return {}
        country_data = FLOW_COUNTRY_SENSORS.get(self.key)
        measurement_kind = (
            "measurement"
            if country_data is not None
            and len(NEIGHBOR_AREAS[country_data[1]]) == 1
            else "derived"
        )
        timestamp = self._flow_timestamp()
        if timestamp is None:
            attributes: dict[str, Any] = {
                "source": data.flows.source.attribution,
                "source_type": "api",
                "source_endpoint": data.flows.source.endpoint,
                "last_update": data.flows.source.retrieved_at.isoformat(),
                "data_age": None,
                "confidence": None,
                "measurement_kind": measurement_kind,
                "flow_type": "physical",
                "valid_until": None,
                "unavailable_reason": "No fresh complete interval",
            }
            if self.key == "import_dependency":
                attributes["calculation"] = (
                    "max(import_total - export_total, 0) / load * 100"
                )
            return attributes
        age = dt_util.utcnow().astimezone(UTC) - timestamp.astimezone(UTC)
        areas = (
            NEIGHBOR_AREAS[country_data[1]]
            if country_data is not None
            else tuple(
                area
                for country_areas in NEIGHBOR_AREAS.values()
                for area in country_areas
            )
        )
        attributes = {
            "source": data.flows.source.attribution,
            "source_type": "api",
            "source_endpoint": data.flows.source.endpoint,
            "last_update": data.flows.source.retrieved_at.isoformat(),
            "data_age": age.total_seconds() if age >= timedelta(0) else None,
            "confidence": None,
            "measurement_kind": measurement_kind,
            "flow_type": "physical",
            "germany_domain": GERMANY_DOMAIN,
            "interval_seconds": int(
                data.flows.series[
                    f"{FLOW_COUNTRY_SENSORS[self.key][0]}_"
                    f"{FLOW_COUNTRY_SENSORS[self.key][1]}"
                ].resolution.total_seconds()
            )
            if self.key in FLOW_COUNTRY_SENSORS
            else int(
                next(iter(data.flows.series.values())).resolution.total_seconds()
            ),
            "source_license": data.flows.source.license,
            "data_timestamp": timestamp.isoformat(),
            "valid_until": (timestamp + FLOW_MAX_AGE).isoformat(),
            "areas": list(areas),
        }
        calculations = {
            "import_total": "sum(import_<country>) for all adjacent areas",
            "export_total": "sum(export_<country>) for all adjacent areas",
            "net_import": "max(import_total - export_total, 0)",
            "net_export": "max(export_total - import_total, 0)",
            "import_dependency": "max(import_total - export_total, 0) / load * 100",
        }
        if calculation := calculations.get(self.key):
            attributes["calculation"] = calculation
        if self.key == "import_dependency":
            load_point = (
                next(
                    (
                        point
                        for point in data.load.points
                        if point.timestamp == timestamp
                    ),
                    None,
                )
                if data.load is not None
                else None
            )
            attributes["load_source"] = (
                data.load.source.attribution if data.load is not None else None
            )
            attributes["load_source_endpoint"] = (
                data.load.source.endpoint if data.load is not None else None
            )
            attributes["load_data_timestamp"] = (
                load_point.timestamp.isoformat() if load_point is not None else None
            )
            if self.native_value is None:
                attributes["unavailable_reason"] = (
                    "A fresh positive load value for the same interval is required"
                )
        return attributes


class SourceDiagnostic(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Expose the last source outcome and successful retrieval timestamp."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: StromnetzLiveCoordinator,
        entry_id: str,
        source: str,
        kind: str,
    ) -> None:
        super().__init__(coordinator)
        self.source = source
        self.kind = kind
        key = f"{source}_{kind}"
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {source} {kind}"
        if kind == "last_success":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.source}_{self.kind}"

    @property
    def available(self) -> bool:
        return self.source in self.coordinator.source_status

    @property
    def native_value(self) -> str | datetime | None:
        status = self.coordinator.source_status.get(self.source)
        if status is None:
            return None
        if self.kind == "last_success":
            return status.last_success
        return "ok" if status.available else "error"


class CoordinatorDiagnostic(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Expose the real coordinator result even after a failed update."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_name = "Stromnetz Live Coordinator Status"
    _attr_suggested_object_id = "stromnetz_live_coordinator_status"

    def __init__(self, coordinator: StromnetzLiveCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_coordinator_status"

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> str:
        return "ok" if self.coordinator.last_update_success else "error"


class ExperimentalSensor(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Expose versioned, explicitly non-official composite indicators."""

    def __init__(
        self,
        coordinator: StromnetzLiveCoordinator,
        entry_id: str,
        key: str,
        options: Mapping[str, Any],
    ) -> None:
        super().__init__(coordinator)
        self.key = key
        self.cfg = settings(options)
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {EXPERIMENTAL_NAMES[key]}"
        self.inputs = {
            item: StromnetzSensor(coordinator, entry_id, item)
            for item in (
                "renewables_share_generation",
                "day_ahead_price",
                "load",
                "grid_frequency_deviation",
            )
        }
        if key == "grid_stress_index":
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    def _result(self) -> tuple[str | float, str | None] | None:
        data = self.coordinator.data
        if data is None:
            return None
        share = self.inputs["renewables_share_generation"].native_value
        price = self.inputs["day_ahead_price"].native_value
        if not isinstance(share, float | int) or not isinstance(price, float | int):
            return None
        if not 0 <= share <= 100:
            return None
        if self.key == "powergrid_signal":
            if data.price is None:
                return None
            median = day_median(data.price, dt_util.utcnow())
            if median is None:
                return None
            return signal(share, price, median, self.cfg), None
        load = self.inputs["load"].native_value
        deviation = self.inputs["grid_frequency_deviation"].native_value
        if not isinstance(load, float | int) or not isinstance(deviation, float | int):
            return None
        return stress(load, deviation, share, price, self.cfg)

    @property
    def native_value(self) -> str | float | None:
        result = self._result()
        return result[0] if result else None

    @property
    def available(self) -> bool:
        return super().available and self._result() is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        result = self._result()
        return {
            "calculation_model": "experimental",
            "version": MODEL_VERSION,
            "status": result[1] if result else None,
            "parameters": self.cfg,
            "disclaimer": "Not a grid security or grid operator assessment",
        }


class MixSensor(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Expose a measured production series or its share of total generation."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: StromnetzLiveCoordinator,
        entry_id: str,
        category: str,
        share: bool,
    ) -> None:
        super().__init__(coordinator)
        name, self.series = MIX_SERIES[category]
        self.share = share
        key = f"{category}_{'share_generation' if share else 'generation'}"
        self.key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {name} {'Anteil' if share else 'Erzeugung'}"
        self._attr_native_unit_of_measurement = (
            PERCENTAGE if share else UnitOfPower.MEGA_WATT
        )
        if not share:
            self._attr_device_class = SensorDeviceClass.POWER

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        if data is None or data.generation is None:
            return None
        generation = data.generation
        points = [generation.series.get(key, ()) for key in self.series]
        if any(not series for series in points):
            return None
        timestamp = points[0][-1].timestamp
        if (
            not _fresh(timestamp, dt_util.utcnow(), POWER_MAX_AGE)
            or any(series[-1].timestamp != timestamp for series in points)
            or any(series[-1].value < 0 for series in points)
        ):
            return None
        value = sum(series[-1].value for series in points)
        if self.share:
            values = _generation_values(generation, dt_util.utcnow())
            if values is None:
                return None
            total = sum(values.values())
            return round(value * 100 / total, 2) if total > 0 else None
        return round(value, 3)

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attributes: dict[str, Any] = {
            "calculation_model": "experimental",
            "version": MODEL_VERSION,
            "included_series": list(self.series),
        }
        data = self.coordinator.data
        if data and data.generation:
            generation = data.generation
            attributes["source"] = generation.source.attribution
            attributes["retrieved_at"] = generation.source.retrieved_at.isoformat()
            points = generation.series.get(self.series[0], ())
            if points:
                attributes["data_timestamp"] = points[-1].timestamp.isoformat()
        return attributes


def current_analysis(coordinator: StromnetzLiveCoordinator) -> PriceAnalysis | None:
    """Analyse the retained Energy-Charts price series in HA local time."""
    data = coordinator.data
    if data is None or data.price is None:
        return None
    return analyze_prices(data.price, dt_util.utcnow(), dt_util.get_default_time_zone())


def analysis_attributes(
    analysis: PriceAnalysis, key: str, window: PriceWindow | None = None
) -> dict[str, Any]:
    """Diagnostic attributes shared by all analysis entities."""
    valid_until = analysis.valid_until.get(key)
    age = (
        analysis.calculation_time.astimezone(UTC)
        - analysis.last_update.astimezone(UTC)
    ).total_seconds()
    attributes: dict[str, Any] = {
        "source": analysis.source,
        "source_type": "api",
        "source_endpoint": analysis.source_endpoint,
        "last_update": analysis.last_update.isoformat(),
        "data_age": age if age >= 0 else None,
        "confidence": None,
        "measurement_kind": "derived",
        "calculation_time": analysis.calculation_time.isoformat(),
        "valid_until": valid_until.isoformat() if valid_until else None,
        "price_zone": analysis.price_zone,
        "input_generated_at": analysis.generated_at.isoformat(),
        "input_interval_minutes": analysis.interval_minutes,
        "input_start": (
            analysis.input_start.isoformat() if analysis.input_start else None
        ),
        "input_end": analysis.input_end.isoformat() if analysis.input_end else None,
        "input_count": analysis.input_count,
        "input_unit": analysis.unit,
    }
    if window is not None:
        attributes.update(
            window_start=window.start.isoformat(),
            window_end=window.end.isoformat(),
            average_price=window.average,
            unit=analysis.unit,
        )
    return attributes


class AnalysisSensor(CoordinatorEntity[StromnetzLiveCoordinator], SensorEntity):
    """Analysis value derived from the day-ahead series; never a recommendation."""

    def __init__(
        self, coordinator: StromnetzLiveCoordinator, entry_id: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self.key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = f"Stromnetz Live {ANALYSIS_NAMES[key]}"
        if key in ("price_today_min", "price_today_max"):
            self._attr_native_unit_of_measurement = "EUR/MWh"
        elif key != "price_current_rank":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def suggested_object_id(self) -> str:
        return f"stromnetz_live_{self.key}"

    def _window(self, analysis: PriceAnalysis) -> PriceWindow | None:
        return {
            "price_next_cheapest_hour": analysis.next_cheapest_hour,
            "price_next_cheapest_3h_start": analysis.next_cheapest_3h,
            "price_next_expensive_hour": analysis.next_expensive_hour,
        }.get(self.key)

    def _value(self, analysis: PriceAnalysis) -> int | float | datetime | None:
        if self.key == "price_current_rank":
            return analysis.current_rank
        if self.key == "price_today_min":
            return analysis.today_min
        if self.key == "price_today_max":
            return analysis.today_max
        window = self._window(analysis)
        return window.start if window else None

    @property
    def native_value(self) -> int | float | datetime | None:
        analysis = current_analysis(self.coordinator)
        return self._value(analysis) if analysis else None

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        analysis = current_analysis(self.coordinator)
        if analysis is None:
            return {}
        attributes = analysis_attributes(
            analysis,
            self.key.removeprefix("price_").removesuffix("_start"),
            self._window(analysis),
        )
        if self.key == "price_current_rank":
            attributes["rank_total"] = analysis.rank_total
            attributes["rank_order"] = "1 = cheapest interval of the local day"
        return attributes
