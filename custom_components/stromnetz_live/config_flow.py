"""Config flow for the Stromnetz Live integration."""

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback

from .const import DOMAIN, INTEGRATION_NAME
from .experimental import DEFAULTS, settings


class StromnetzLiveConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a single, source-free integration instance."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Configure the experimental indicators."""
        return StromnetzLiveOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Create the integration entry without collecting credentials."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title=INTEGRATION_NAME,
                data={},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
        )


class StromnetzLiveOptionsFlow(OptionsFlow):
    """Validate all thresholds and weights together."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                settings(user_input)
            except (TypeError, ValueError):
                errors["base"] = "invalid_indicator_settings"
            else:
                return self.async_create_entry(title="", data=user_input)
        values = user_input if user_input is not None else self.config_entry.options
        schema = vol.Schema(
            {
                vol.Required(key, default=values.get(key, default)): vol.All(
                    vol.Coerce(float), vol.Range(min=-1000000, max=1000000)
                )
                for key, default in DEFAULTS.items()
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
