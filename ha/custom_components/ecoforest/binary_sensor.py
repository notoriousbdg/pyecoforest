"""Binary sensors for Ecoforest."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import to_int
from .coordinator import EcoforestCapabilities, EcoforestConfigEntry, EcoforestData
from .entity import EcoforestEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class EcoforestBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Ecoforest binary sensor description."""

    value_fn: Callable[[EcoforestData], bool | None]
    exists_fn: Callable[[EcoforestCapabilities], bool] = lambda _: True


def _alarm_active(data: EcoforestData) -> bool | None:
    code = data.alarms.get("get_alarmas")
    return None if code is None else code != "N"


def _valve_on_heating(data: EcoforestData) -> bool | None:
    value = to_int(data.water.get("Ai"))
    return None if value is None else value == 1


BINARY_SENSOR_TYPES: tuple[EcoforestBinarySensorEntityDescription, ...] = (
    EcoforestBinarySensorEntityDescription(
        key="alarm_active",
        translation_key="alarm_active",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=_alarm_active,
    ),
    EcoforestBinarySensorEntityDescription(
        # On = 3-way valve routes water to heating/buffer, off = to the DHW tank
        key="valve_heating",
        translation_key="valve_heating",
        value_fn=_valve_on_heating,
        exists_fn=lambda caps: caps.has_dhw,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        EcoforestBinarySensor(coordinator, description)
        for description in BINARY_SENSOR_TYPES
        if description.exists_fn(coordinator.capabilities)
    )


class EcoforestBinarySensor(EcoforestEntity, BinarySensorEntity):
    """An Ecoforest binary sensor."""

    entity_description: EcoforestBinarySensorEntityDescription

    @property
    def is_on(self) -> bool | None:
        """Return the state."""
        return self.entity_description.value_fn(self.data)
