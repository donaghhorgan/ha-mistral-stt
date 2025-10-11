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
    model = data.get(CONF_MODEL, DEFAULT_MODEL)

    _LOGGER.debug("Validating API key and model: %s", model)
    _LOGGER.debug("API key length: %d characters", len(api_key))

    # Test the API key with a minimal request
    headers = {"Authorization": f"Bearer {api_key}"}
    timeout = aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT)

    try:
        _LOGGER.debug("Testing API connection to: %s", API_MODELS_ENDPOINT)
        async with (
            aiohttp.ClientSession() as session,
            session.get(
                API_MODELS_ENDPOINT, headers=headers, timeout=timeout
            ) as response,
        ):
            _LOGGER.debug("API validation response status: %d", response.status)
            if response.status == 401:
                _LOGGER.warning("API key validation failed: Unauthorized")
                raise InvalidAuth
            elif response.status != 200:
                response_text = await response.text()
                _LOGGER.warning(
                    "API validation failed with status %d: %s",
                    response.status,
                    response_text,
                )
                raise CannotConnect
            else:
                _LOGGER.debug("API key validation successful")
    except aiohttp.ClientError as err:
        _LOGGER.error("Error connecting to Mistral AI API: %s", err)
        _LOGGER.debug("Full connection error details", exc_info=True)
        raise CannotConnect from err

    _LOGGER.debug("Input validation completed successfully")
    return {"title": INTEGRATION_NAME}


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):  # type: ignore[call-arg]
    """Handle a config flow for Mistral Speech-to-Text."""

    VERSION = 1

    @staticmethod
    @config_entries.callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> "OptionsFlow":
        """Create the options flow."""
        return OptionsFlow(config_entry)

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        """Handle the initial step."""
        _LOGGER.debug("Starting config flow user step")
        errors: dict[str, str] = {}
        if user_input is not None:
            _LOGGER.debug("Processing user input for config flow")
            try:
                info = await validate_input(self.hass, user_input)
            except CannotConnect:
                _LOGGER.warning("Config flow validation failed: Cannot connect")
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                _LOGGER.warning("Config flow validation failed: Invalid API key")
                errors[CONF_API_KEY] = "invalid_api_key"
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Unexpected exception during config flow validation")
                errors["base"] = "unknown"
            else:
                _LOGGER.debug("Config flow validation successful, creating entry")
                return self.async_create_entry(title=info["title"], data=user_input)

        _LOGGER.debug("Showing config flow form with errors: %s", errors)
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
        _LOGGER.debug("Initialized options flow for entry: %s", config_entry.entry_id)

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        """Handle the initial step of options flow."""
        _LOGGER.debug("Starting options flow init step")
        errors: dict[str, str] = {}

        if user_input is not None:
            _LOGGER.debug("Processing user input for options flow: %s", user_input)
            # Update the configuration entry with new options
            return self.async_create_entry(title="", data=user_input)

        # Get current model or use default
        current_model = self.config_entry.options.get(
            CONF_MODEL, self.config_entry.data.get(CONF_MODEL, DEFAULT_MODEL)
        )
        _LOGGER.debug("Current model in options flow: %s", current_model)

        options_schema = vol.Schema(
            {
                vol.Required(CONF_MODEL, default=current_model): vol.In(
                    AVAILABLE_MODELS
                ),
            }
        )

        _LOGGER.debug("Showing options flow form")
        return self.async_show_form(
            step_id="init",
            data_schema=options_schema,
            errors=errors,
        )
