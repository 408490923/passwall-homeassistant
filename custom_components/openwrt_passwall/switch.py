"""Switch platform for OpenWRT Passwall integration."""
import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import OpenWRTPasswallCoordinator
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up OpenWRT Passwall switch from a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    
    async_add_entities([OpenWRTPasswallSwitch(coordinator)], True)


class OpenWRTPasswallSwitch(SwitchEntity):
    """Representation of an OpenWRT Passwall switch."""
    
    def __init__(self, coordinator: OpenWRTPasswallCoordinator) -> None:
        """Initialize the switch."""
        self.coordinator = coordinator
        self._attr_name = "Passwall"
        self._attr_unique_id = f"{coordinator.host}_passwall"
        self._attr_has_entity_name = True
    
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        success = await self.coordinator.async_turn_on()
        if success:
            self._attr_is_on = True
            self.async_write_ha_state()
    
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        success = await self.coordinator.async_turn_off()
        if success:
            self._attr_is_on = False
            self.async_write_ha_state()
    
    async def async_update(self) -> None:
        """Update the switch status."""
        is_on = await self.coordinator.async_get_status()
        self._attr_is_on = is_on
    
    @property
    def device_info(self) -> dict[str, Any]:
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self.coordinator.host)},
            "name": f"OpenWRT ({self.coordinator.host})",
            "manufacturer": "OpenWRT",
            "model": "Passwall",
        }