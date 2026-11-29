"""Base entity for Ecoforest."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import EcoforestCapabilities, EcoforestCoordinator, EcoforestData


class EcoforestEntity(CoordinatorEntity[EcoforestCoordinator]):
    """Common entity setup. Unique IDs match the core integration's format."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: EcoforestCoordinator, description: EntityDescription
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = description
        data = coordinator.data
        serial = data.serial_number
        self._attr_unique_id = f"{serial}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, serial)},
            name=MANUFACTURER,
            manufacturer=MANUFACTURER,
            model=data.stats.get("Me"),
            sw_version=data.stats.get("Vs"),
            serial_number=serial,
        )

    @property
    def data(self) -> EcoforestData:
        """Shortcut to the latest data."""
        return self.coordinator.data

    @property
    def capabilities(self) -> EcoforestCapabilities:
        """Shortcut to the probed capabilities."""
        return self.coordinator.capabilities
