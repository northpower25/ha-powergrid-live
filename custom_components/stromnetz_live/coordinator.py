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
from .entsoe_api import EntsoeClient, EntsoeClientError, EntsoeResponseError
from .models import (
    EnergyChartsData,
    EnergyChartsResponseError,
    SourceStatus,
)
from .weather_api import (
    BrightSkyClient,
    BrightSkyClientError,
    BrightSkyResponseError,
)

LOGGER: Logger = getLogger(__name__)
UPDATE_INTERVAL = timedelta(minutes=5)
T = TypeVar("T")
SourceFetch: TypeAlias = Callable[..., Awaitable[T]]
SourceError: TypeAlias = (
    EnergyChartsClientError
    | EnergyChartsResponseError
    | EntsoeClientError
    | EntsoeResponseError
    | BrightSkyClientError
    | BrightSkyResponseError
)


class StromnetzLiveCoordinator(DataUpdateCoordinator[EnergyChartsData]):
    """Fetch and provide validated Energy-Charts observations."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: EnergyChartsClient | None = None,
        *,
        entsoe_token: str | None = None,
        entsoe_client: EntsoeClient | None = None,
        country: str = "DE",
        flow_source: str | None = None,
        local_weather_client: BrightSkyClient | None = None,
    ) -> None:
        """Initialize a coordinator using Home Assistant's shared HTTP session."""
        self.client = (
            client
            if client is not None
            else EnergyChartsClient(async_get_clientsession(hass))
        )
        self.flow_source = flow_source or (
            "entsoe" if entsoe_client is not None or entsoe_token else None
        )
        self.entsoe_client = entsoe_client
        if self.flow_source == "entsoe" and self.entsoe_client is None and entsoe_token:
            self.entsoe_client = EntsoeClient(
                async_get_clientsession(hass), entsoe_token
            )
        self.country = country.upper()
        self.local_weather_client = local_weather_client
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
        (
            (frequency, frequency_error),
            (generation, generation_error),
            (
                price,
                price_error,
            ),
            (flows, flows_error),
        ) = await asyncio.gather(
            _async_fetch_source(self.client.async_get_frequency_data, request_time),
            _async_fetch_source(self.client.async_get_generation_data, request_time),
            _async_fetch_source(self.client.async_get_price_data, request_time),
            _async_fetch_source(
                self.entsoe_client.async_get_physical_flows, request_time
            )
            if self.flow_source == "entsoe" and self.entsoe_client is not None
            else _async_fetch_source(self.client.async_get_physical_flows, request_time)
            if self.flow_source == "energy_charts"
            else _async_no_source(),
        )
        forecasts, forecast_error = await _async_fetch_source(
            lambda *, now: self.client.async_get_forecast_data(
                country=self.country, now=now
            ),
            request_time,
        )
        local_weather, local_weather_error = (
            await _async_fetch_source(
                self.local_weather_client.async_get_local_weather,
                request_time,
            )
            if self.local_weather_client is not None
            else await _async_no_source()
        )

        errors: dict[str, SourceError | None] = {
            "frequency": frequency_error,
            "generation": generation_error,
            "price": price_error,
        }
        if self.flow_source is not None:
            errors["flows"] = flows_error
        previous_data = self.data
        succeeded = False
        for source, error in errors.items():
            if source == "flows":
                continue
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

        if self.flow_source is not None:
            previous_flow_status = self.source_status.get("flows")
            flow_complete = flows is not None and not flows.errors
            self.source_status["flows"] = SourceStatus(
                available=flow_complete,
                last_attempt=request_time,
                last_success=(
                    request_time
                    if flows is not None
                    else previous_flow_status.last_success
                    if previous_flow_status
                    else None
                ),
                last_error=(
                    "; ".join(f"{key}: {value}" for key, value in flows.errors.items())
                    if flows is not None and flows.errors
                    else str(flows_error)
                    if flows_error is not None
                    else None
                ),
            )
            succeeded |= flow_complete

        forecast_complete = (
            forecasts is not None
            and not forecasts.errors
            and {
                "generation_wind",
                "generation_solar",
                "load",
                "renewables_share",
            }
            <= set(forecasts.series)
        )
        previous_forecast_status = self.source_status.get("forecast")
        forecast_errors = (
            forecasts.errors
            if forecasts is not None
            else {"forecast": str(forecast_error)}
            if forecast_error is not None
            else {}
        )
        self.source_status["forecast"] = SourceStatus(
            available=forecast_complete,
            last_attempt=request_time,
            last_success=(
                request_time
                if forecasts is not None and forecasts.series
                else previous_forecast_status.last_success
                if previous_forecast_status
                else None
            ),
            last_error=(
                "; ".join(f"{key}: {value}" for key, value in forecast_errors.items())
                if forecast_errors
                else None
            ),
        )
        if self.local_weather_client is not None:
            previous_weather_status = self.source_status.get("local_weather")
            self.source_status["local_weather"] = SourceStatus(
                available=local_weather is not None,
                last_attempt=request_time,
                last_success=(
                    request_time
                    if local_weather is not None
                    else previous_weather_status.last_success
                    if previous_weather_status
                    else None
                ),
                last_error=(
                    str(local_weather_error)
                    if local_weather_error is not None
                    else None
                ),
            )

        previous_load_status = self.source_status.get("load")
        load_error = (
            str(generation_error)
            if generation_error is not None
            else generation.load_error
            if generation is not None
            else "No public power data"
        )
        load_ok = generation is not None and generation.load is not None
        self.source_status["load"] = SourceStatus(
            available=load_ok,
            last_attempt=request_time,
            last_success=(
                request_time
                if load_ok
                else previous_load_status.last_success
                if previous_load_status
                else None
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
            raise UpdateFailed(f"All configured data sources failed: {failures}")

        return EnergyChartsData(
            frequency=(
                frequency
                if frequency is not None
                else previous_data.frequency
                if previous_data
                else None
            ),
            generation=(
                generation
                if generation is not None
                else previous_data.generation
                if previous_data
                else None
            ),
            load=(
                generation.load
                if load_ok and generation is not None
                else previous_data.load
                if previous_data
                else None
            ),
            price=(
                price
                if price is not None
                else previous_data.price
                if previous_data
                else None
            ),
            source_status=dict(self.source_status),
            flows=(
                flows
                if flows is not None
                else previous_data.flows
                if previous_data
                else None
            ),
            forecasts=(
                forecasts.series
                if forecasts is not None and forecasts.series
                else previous_data.forecasts
                if previous_data
                else None
            ),
            forecast_errors=forecast_errors,
            local_weather=(
                local_weather
                if local_weather is not None
                else previous_data.local_weather
                if previous_data
                else None
            ),
        )


async def _async_fetch_source(
    fetch: SourceFetch[T], now: datetime
) -> tuple[T | None, SourceError | None]:
    """Capture a source-specific failure without cancelling sibling requests."""
    try:
        return await fetch(now=now), None
    except (EnergyChartsClientError, EnergyChartsResponseError) as err:
        return None, err
    except (EntsoeClientError, EntsoeResponseError) as err:
        return None, err
    except (BrightSkyClientError, BrightSkyResponseError) as err:
        return None, err


async def _async_no_source() -> tuple[None, None]:
    """Keep the coordinator update shape stable when ENTSO-E is not enabled."""
    return None, None


StromnetzLiveConfigEntry: TypeAlias = ConfigEntry[StromnetzLiveCoordinator]
