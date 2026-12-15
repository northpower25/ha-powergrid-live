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
            "sources": (
                {
                    source: {
                        "available": status.available,
                        "last_attempt": status.last_attempt.isoformat(),
                        "last_success": (
                            status.last_success.isoformat()
                            if status.last_success is not None
                            else None
                        ),
                        "last_error": status.last_error,
                    }
                    for source, status in coordinator.source_status.items()
                }
                if coordinator is not None
                else {}
            ),
        },
        "load": (
            {
                "data_timestamp": (
                    coordinator.data.load.points[-1].timestamp.isoformat()
                ),
                "retrieved_at": coordinator.data.load.source.retrieved_at.isoformat(),
                "endpoint": coordinator.data.load.source.endpoint,
                "unit": coordinator.data.load.unit,
                "country": coordinator.data.load.country,
            }
            if coordinator is not None
            and coordinator.data is not None
            and coordinator.data.load is not None
            and coordinator.data.load.points
            else None
        ),
        "generation": (
            {
                "retrieved_at": (
                    coordinator.data.generation.source.retrieved_at.isoformat()
                ),
                "generated_at": coordinator.data.generation.generated_at.isoformat(),
                "unit": coordinator.data.generation.unit,
                "series": {
                    series_id: (
                        {
                            "timestamp": points[-1].timestamp.isoformat(),
                            "value": points[-1].value,
                        }
                        if points
                        else None
                    )
                    for series_id, points in coordinator.data.generation.series.items()
                },
            }
            if coordinator is not None
            and coordinator.data is not None
            and coordinator.data.generation is not None
            else None
        ),
        "renewable_share_error": (
            coordinator.data.generation.renewable_share_error
            if coordinator is not None
            and coordinator.data is not None
            and coordinator.data.generation is not None
            else None
        ),
        "renewable_share_load_error": (
            coordinator.data.generation.renewable_share_load_error
            if coordinator is not None
            and coordinator.data is not None
            and coordinator.data.generation is not None
            else None
        ),
        "physical_flows": (
            {
                "source": coordinator.data.flows.source.attribution,
                "endpoint": coordinator.data.flows.source.endpoint,
                "retrieved_at": coordinator.data.flows.source.retrieved_at.isoformat(),
                "errors": dict(coordinator.data.flows.errors),
                "series": {
                    key: (
                        {
                            "timestamp": curve.points[-1].timestamp.isoformat(),
                            "value": curve.points[-1].value,
                            "interval_seconds": int(curve.resolution.total_seconds()),
                        }
                        if curve.points
                        else None
                    )
                    for key, curve in coordinator.data.flows.series.items()
                },
            }
            if coordinator is not None
            and coordinator.data is not None
            and coordinator.data.flows is not None
            else None
        ),
        "external_requests_enabled": True,
    }
