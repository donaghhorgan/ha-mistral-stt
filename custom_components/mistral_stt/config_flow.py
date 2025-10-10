"""Config flow for Mistral Speech-to-Text integration."""

import logging
from typing import Any

import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import (
    API_MODELS_ENDPOINT,
    AVAILABLE_MODELS,
    CONF_API_KEY,
    CONF_MODEL,
    DEFAULT_MODEL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    INTEGRATION_NAME,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): str,
        vol.Required(CONF_MODEL, default=DEFAULT_MODEL): vol.In(AVAILABLE_MODELS),
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect."""
    api_key = data[CONF_API_KEY]

    # Test the API key with a minimal request
    headers = {"Authorization": f"Bearer {api_key}"}
    timeout = aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT)

    try:
        async with (
            aiohttp.ClientSession() as session,
            session.get(
                API_MODELS_ENDPOINT, headers=headers, timeout=timeout
            ) as response,
        ):
            if response.status == 401:
                raise InvalidAuth
            elif response.status != 200:
                raise CannotConnect
    except aiohttp.ClientError as err:
        _LOGGER.error("Error connecting to Mistral AI API: %s", err)
        raise CannotConnect from err

    return {"title": INTEGRATION_NAME}


class ConfigFlow(config_entries.ConfigFlow):
    """Handle a config flow for Mistral Speech-to-Text."""

    VERSION = 1
    domain = DOMAIN

    @staticmethod
    @config_entries.callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> "OptionsFlow":
        """Create the options flow."""
        return OptionsFlow(config_entry)

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors[CONF_API_KEY] = "invalid_api_key"
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(title=info["title"], data=user_input)

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""


class OptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Mistral Speech-to-Text."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        """Handle the initial step of options flow."""
        errors: dict[str, str] = {}

        if user_input is not None:
            # Update the configuration entry with new options
            return self.async_create_entry(title="", data=user_input)

        # Get current model or use default
        current_model = self.config_entry.options.get(
            CONF_MODEL, self.config_entry.data.get(CONF_MODEL, DEFAULT_MODEL)
        )

        options_schema = vol.Schema(
            {
                vol.Required(CONF_MODEL, default=current_model): vol.In(
                    AVAILABLE_MODELS
                ),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=options_schema,
            errors=errors,
        )
