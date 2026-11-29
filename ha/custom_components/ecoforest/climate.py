"""Thermostat for Ecoforest."""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_TEMPERATURE,
    ClimateEntity,
    ClimateEntityDescription,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import EcoforestError, to_float, to_int
from .const import (
    MAX_TEMPERATURE,
    MIN_TEMPERATURE,
    OPERATION_MODE_TEMPERATURE,
    STATE_OFF,
    STATE_ON,
    STATE_PRE_HEATING,
    STATE_STAND_BY,
    STATE_STARTING,
    TEMPERATURE_STEP,
)
from .coordinator import EcoforestConfigEntry
from .entity import EcoforestEntity
from .sensor import stove_state

PARALLEL_UPDATES = 1

HVAC_ACTIONS = {
    STATE_OFF: HVACAction.OFF,
    STATE_STARTING: HVACAction.HEATING,
    STATE_PRE_HEATING: HVACAction.HEATING,
    STATE_ON: HVACAction.HEATING,
    STATE_STAND_BY: HVACAction.IDLE,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Ecoforest thermostat."""
    async_add_entities(
        [EcoforestClimate(entry.runtime_data, ClimateEntityDescription(key="climate"))]
    )


class EcoforestClimate(EcoforestEntity, ClimateEntity):
    """Room thermostat. Heat/off uses the same command as the on/off switch."""

    _attr_name = None
    _attr_hvac_modes = [HVACMode.HEAT, HVACMode.OFF]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_min_temp = MIN_TEMPERATURE
    _attr_max_temp = MAX_TEMPERATURE
    _attr_target_temperature_step = TEMPERATURE_STEP

    @property
    def hvac_mode(self) -> HVACMode:
        """Return heat when the stove is switched on."""
        return HVACMode.HEAT if self.data.status.get("on_off") == "1" else HVACMode.OFF

    @property
    def hvac_action(self) -> HVACAction | None:
        """Return what the stove is doing."""
        state = stove_state(self.data)
        if state is None:
            return None
        return HVAC_ACTIONS.get(state, HVACAction.OFF)

    @property
    def current_temperature(self) -> float | None:
        """Return the room temperature."""
        return to_float(self.data.status.get("temperatura"))

    @property
    def target_temperature(self) -> float | None:
        """Return the room setpoint."""
        return to_float(self.data.status.get("consigna_temperatura"))

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the room setpoint."""
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is None:
            return
        if to_int(self.data.status.get("modo_operacion")) != OPERATION_MODE_TEMPERATURE:
            raise ServiceValidationError(
                "The stove is not in temperature mode, so it ignores the room setpoint"
            )
        temperature = round(float(temperature) / TEMPERATURE_STEP) * TEMPERATURE_STEP
        if not MIN_TEMPERATURE <= temperature <= MAX_TEMPERATURE:
            raise ServiceValidationError(
                f"Temperature must be between {MIN_TEMPERATURE} and {MAX_TEMPERATURE}"
            )
        try:
            await self.coordinator.client.set_temperature(temperature)
        except EcoforestError as err:
            raise HomeAssistantError(f"Failed to set temperature: {err}") from err
        await self.coordinator.async_request_refresh()

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Turn the stove on or off."""
        try:
            await self.coordinator.client.set_state(hvac_mode == HVACMode.HEAT)
        except EcoforestError as err:
            raise HomeAssistantError(f"Failed to switch stove: {err}") from err
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        """Turn on."""
        await self.async_set_hvac_mode(HVACMode.HEAT)

    async def async_turn_off(self) -> None:
        """Turn off."""
        await self.async_set_hvac_mode(HVACMode.OFF)
