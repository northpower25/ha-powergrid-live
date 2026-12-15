"""Config flow for the Stromnetz Live integration."""

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import DOMAIN, INTEGRATION_NAME
from .experimental import DEFAULTS, settings


class StromnetzLiveConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a single integration instance with optional ENTSO-E access."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Configure source access and experimental indicators."""
        return StromnetzLiveOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Create the integration entry with optional source credentials."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            flow_source = user_input.get("flow_source")
            if user_input.get("entsoe_enabled", False):
                flow_source = "entsoe"
            elif not isinstance(flow_source, str):
                flow_source = "energy_charts"
            enabled = flow_source == "entsoe"
            token = user_input.get("entsoe_token", "").strip()
            if enabled and not token:
                return self.async_show_form(
                    step_id="user",
                    data_schema=vol.Schema(_source_schema(user_input)),
                    errors={"base": "entsoe_token_required"},
                )
            options = {
                "flow_source": flow_source,
                "entsoe_enabled": enabled,
            }
            if enabled:
                options["entsoe_token"] = token
            options["country"] = user_input.get("country", "DE")
            options["weather_source"] = user_input.get("weather_source", "dwd")
            for key in ("global_weather_enabled", "local_weather_enabled"):
                if user_input.get(key, False):
                    options[key] = True
            agsi_token = user_input.get("agsi_token", "").strip()
            if agsi_token and not user_input.get("agsi_remove_token"):
                options["agsi_token"] = agsi_token
            return self.async_create_entry(
                title=INTEGRATION_NAME, data={}, options=options
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                _source_schema({}, default_flow_source="energy_charts")
            ),
        )


def _source_schema(
    values: Mapping[str, Any], *, default_flow_source: str = "energy_charts"
) -> dict[vol.Marker, Any]:
    """Offer independent opt-ins without exposing stored credentials."""
    return {
        vol.Required(
            "country", default=values.get("country", "DE")
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectOptionDict(value="DE", label="Deutschland"),
                    selector.SelectOptionDict(value="AT", label="Österreich"),
                    selector.SelectOptionDict(value="CH", label="Schweiz"),
                ],
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Required(
            "flow_source",
            default=values.get("flow_source", default_flow_source),
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectOptionDict(value="none", label="Keine"),
                    selector.SelectOptionDict(
                        value="energy_charts", label="Energy-Charts"
                    ),
                    selector.SelectOptionDict(value="entsoe", label="ENTSO-E"),
                ],
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Required(
            "weather_source", default=values.get("weather_source", "dwd")
        ): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectOptionDict(value="dwd", label="DWD direkt"),
                    selector.SelectOptionDict(
                        value="bright_sky", label="Bright Sky (DWD-Daten)"
                    ),
                ],
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Required(
            "entsoe_enabled", default=values.get("entsoe_enabled", False)
        ): bool,
        vol.Optional("entsoe_token"): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
        ),
        vol.Required(
            "global_weather_enabled",
            default=values.get("global_weather_enabled", False),
        ): bool,
        vol.Required(
            "local_weather_enabled", default=values.get("local_weather_enabled", False)
        ): bool,
        vol.Optional("agsi_token"): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
        ),
        vol.Required("agsi_remove_token", default=False): bool,
    }


class StromnetzLiveOptionsFlow(OptionsFlow):
    """Validate indicator settings and optional source credentials."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input.get("entsoe_token", "").strip()
            saved_token = self.config_entry.options.get("entsoe_token", "")
            incoming_source = user_input.get("flow_source")
            saved_source = self.config_entry.options.get("flow_source")
            if not isinstance(saved_source, str):
                saved_source = (
                    "entsoe"
                    if self.config_entry.options.get("entsoe_enabled", False)
                    else "none"
                )
            if incoming_source != saved_source and isinstance(incoming_source, str):
                flow_source = incoming_source
            elif user_input.get("entsoe_enabled", False) != bool(
                self.config_entry.options.get("entsoe_enabled", False)
            ):
                flow_source = (
                    "entsoe" if user_input.get("entsoe_enabled", False) else "none"
                )
            else:
                flow_source = incoming_source or saved_source
            entsoe_enabled = flow_source == "entsoe"
            if flow_source not in {"none", "energy_charts", "entsoe"}:
                errors["base"] = "invalid_flow_source"
            try:
                settings(user_input)
            except (TypeError, ValueError):
                errors["base"] = "invalid_indicator_settings"
            if entsoe_enabled and not (
                token or (isinstance(saved_token, str) and saved_token.strip())
            ):
                errors["base"] = "entsoe_token_required"
            if errors:
                return self.async_show_form(
                    step_id="init",
                    data_schema=self._schema(user_input),
                    errors=errors,
                )
            options = dict(user_input)
            options["flow_source"] = flow_source
            options["entsoe_enabled"] = entsoe_enabled
            if entsoe_enabled:
                options["entsoe_token"] = token or saved_token.strip()
            else:
                options.pop("entsoe_token", None)
            saved_agsi = self.config_entry.options.get("agsi_token", "")
            agsi_token = user_input.get("agsi_token", "").strip()
            options.pop("agsi_remove_token", None)
            if user_input.get("agsi_remove_token"):
                options.pop("agsi_token", None)
            elif agsi_token:
                options["agsi_token"] = agsi_token
            elif isinstance(saved_agsi, str) and saved_agsi:
                options["agsi_token"] = saved_agsi
            else:
                options.pop("agsi_token", None)
            return self.async_create_entry(title="", data=options)
        values = user_input if user_input is not None else self.config_entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=self._schema(values),
            errors=errors,
        )

    @staticmethod
    def _schema(values: Mapping[str, Any]) -> vol.Schema:
        """Build the options form with an explicitly opt-in ENTSO-E token."""
        schema: dict[vol.Marker, Any] = {
            vol.Required(key, default=values.get(key, default)): vol.All(
                vol.Coerce(float), vol.Range(min=-1000000, max=1000000)
            )
            for key, default in DEFAULTS.items()
        }
        default_flow_source = values.get("flow_source")
        if not isinstance(default_flow_source, str):
            default_flow_source = "entsoe" if values.get("entsoe_enabled") else "none"
        schema.update(_source_schema(values, default_flow_source=default_flow_source))
        return vol.Schema(schema)
