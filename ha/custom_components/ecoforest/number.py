"""Numbers for Ecoforest."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import EcoforestError, to_int
from .const import MAX_POWER, MIN_POWER
from .coordinator import EcoforestConfigEntry
from .entity import EcoforestEntity

PARALLEL_UPDATES = 1

POWER_LEVEL = NumberEntityDescription(
    key="power_level",
    translation_key="power_level",
    native_min_value=MIN_POWER,
    native_max_value=MAX_POWER,
    native_step=1,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest numbers."""
    async_add_entities([EcoforestPowerLevel(entry.runtime_data, POWER_LEVEL)])


class EcoforestPowerLevel(EcoforestEntity, NumberEntity):
    """Power level (used in power mode)."""

    @property
    def native_value(self) -> float | None:
        """Return the power level."""
        return to_int(self.data.status.get("consigna_potencia"))

    async def async_set_native_value(self, value: float) -> None:
        """Set the power level."""
        try:
            await self.coordinator.client.set_power(int(value))
        except EcoforestError as err:
            raise HomeAssistantError(f"Failed to set power level: {err}") from err
        await self.coordinator.async_request_refresh()
