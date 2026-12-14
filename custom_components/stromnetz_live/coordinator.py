"""Data update coordination for Stromnetz Live."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import replace
from datetime import datetime, timedelta
from logging import Logger, getLogger
from typing import TypeAlias, TypeVar

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .energy_charts_api import EnergyChartsClient, EnergyChartsClientError
from .models import (
    EnergyChartsData,
    EnergyChartsResponseError,
    SourceStatus,
)

LOGGER: Logger = getLogger(__name__)
UPDATE_INTERVAL = timedelta(minutes=5)
T = TypeVar("T")
SourceFetch: TypeAlias = Callable[..., Awaitable[T]]
SourceError: TypeAlias = EnergyChartsClientError | EnergyChartsResponseError


class StromnetzLiveCoordinator(DataUpdateCoordinator[EnergyChartsData]):
    """Fetch and provide validated Energy-Charts observations."""

    def __init__(
        self, hass: HomeAssistant, client: EnergyChartsClient | None = None
    ) -> None:
        """Initialize a coordinator using Home Assistant's shared HTTP session."""
        self.client = client or EnergyChartsClient(async_get_clientsession(hass))
        self.source_status: dict[str, SourceStatus] = {}
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )

    async def _async_update_data(self) -> EnergyChartsData:
        """Update sources independently and retain each source's last good data."""
        request_time = dt_util.now()
        (frequency, frequency_error), (generation, generation_error), (
            price,
            price_error,
        ) = await asyncio.gather(
            _async_fetch_source(
                self.client.async_get_frequency_data, request_time
            ),
            _async_fetch_source(
                self.client.async_get_generation_data, request_time
            ),
            _async_fetch_source(self.client.async_get_price_data, request_time),
        )

        errors: dict[str, SourceError | None] = {
            "frequency": frequency_error,
            "generation": generation_error,
            "price": price_error,
        }
        previous_data = self.data
        succeeded = False
        for source, error in errors.items():
            succeeded |= error is None
            previous_status = self.source_status.get(source)
            self.source_status[source] = SourceStatus(
                available=error is None,
                last_attempt=request_time,
                last_success=(
                    request_time
                    if error is None
                    else previous_status.last_success
                    if previous_status
                    else None
                ),
                last_error=str(error) if error is not None else None,
            )

        previous_load_status = self.source_status.get("load")
        load_error = (
            str(generation_error) if generation_error is not None
            else generation.load_error if generation is not None
            else "No public power data"
        )
        load_ok = generation is not None and generation.load is not None
        self.source_status["load"] = SourceStatus(
            available=load_ok,
            last_attempt=request_time,
            last_success=(
                request_time if load_ok
                else previous_load_status.last_success if previous_load_status else None
            ),
            last_error=load_error,
        )
        if not succeeded:
            failures = "; ".join(
                f"{source}: {error}"
                for source, error in errors.items()
                if error is not None
            )
            if previous_data is not None:
                self.data = replace(
                    previous_data,
                    source_status=dict(self.source_status),
                )
            raise UpdateFailed(f"All Energy-Charts sources failed: {failures}")

        return EnergyChartsData(
            frequency=(
                frequency
                if frequency is not None
                else previous_data.frequency if previous_data else None
            ),
            generation=(
                generation
                if generation is not None
                else previous_data.generation if previous_data else None
            ),
            load=(
                generation.load if load_ok and generation is not None
                else previous_data.load if previous_data else None
            ),
            price=(
                price
                if price is not None
                else previous_data.price if previous_data else None
            ),
            source_status=dict(self.source_status),
        )


async def _async_fetch_source(
    fetch: SourceFetch[T], now: datetime
) -> tuple[T | None, SourceError | None]:
    """Capture a source-specific failure without cancelling sibling requests."""
    try:
        return await fetch(now=now), None
    except (EnergyChartsClientError, EnergyChartsResponseError) as err:
        return None, err


StromnetzLiveConfigEntry: TypeAlias = ConfigEntry[StromnetzLiveCoordinator]
