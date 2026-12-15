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
            enabled = user_input.get("entsoe_enabled", False)
            token = user_input.get("entsoe_token", "").strip()
            if enabled and not token:
                return self.async_show_form(
                    step_id="user",
                    data_schema=vol.Schema(_source_schema(user_input)),
                    errors={"base": "entsoe_token_required"},
                )
            options = {"entsoe_enabled": True, "entsoe_token": token} if enabled else {}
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
            data_schema=vol.Schema(_source_schema({})),
        )


def _source_schema(values: Mapping[str, Any]) -> dict[vol.Marker, Any]:
    """Offer independent opt-ins without exposing stored credentials."""
    return {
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
            try:
                settings(user_input)
            except (TypeError, ValueError):
                errors["base"] = "invalid_indicator_settings"
            if user_input.get("entsoe_enabled") and not (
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
            if options.get("entsoe_enabled"):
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
        schema.update(_source_schema(values))
        return vol.Schema(schema)
