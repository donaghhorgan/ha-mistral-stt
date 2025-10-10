"""
Home Assistant Mistral Speech-to-Text integration.
"""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, PLATFORMS

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Mistral STT component."""
    _LOGGER.debug("Setting up Mistral STT component")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Mistral STT from a config entry."""
    _LOGGER.debug("Setting up Mistral STT config entry: %s", entry.entry_id)
    _LOGGER.debug("Config entry data keys: %s", list(entry.data.keys()))
    _LOGGER.debug("Config entry options keys: %s", list(entry.options.keys()))

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = entry.data

    _LOGGER.debug("Forwarding setup to platforms: %s", PLATFORMS)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _LOGGER.debug("Mistral STT config entry setup completed successfully")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Unloading Mistral STT config entry: %s", entry.entry_id)

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        _LOGGER.debug("Removing config entry data from hass.data")
        hass.data[DOMAIN].pop(entry.entry_id)
        _LOGGER.debug("Mistral STT config entry unloaded successfully")
    else:
        _LOGGER.warning(
            "Failed to unload Mistral STT platforms for entry: %s", entry.entry_id
        )

    return unload_ok
