"""Sensors for Ecoforest."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from . import alarms
from .api import to_float, to_int
from .const import (
    ALARM_CODES,
    ALARM_NONE,
    ALARM_UNKNOWN,
    ALARMS,
    FUELS,
    OPERATION_MODES,
    STATE_CODES,
    STATES,
)
from .coordinator import EcoforestCapabilities, EcoforestConfigEntry, EcoforestData
from .entity import EcoforestEntity

PARALLEL_UPDATES = 0


def stove_state(data: EcoforestData) -> str | None:
    """Map the numeric estado to a state name."""
    code = to_int(data.status.get("estado"))
    return None if code is None else STATE_CODES.get(code)


def alarm_state(data: EcoforestData) -> str | None:
    """Map the alarm code to an alarm name."""
    code = data.alarms.get("get_alarmas")
    if code is None:
        return None
    if code == "N":
        return ALARM_NONE
    return ALARM_CODES.get(code, ALARM_UNKNOWN)


def alarm_code(data: EcoforestData) -> str | None:
    """Return the raw alarm code, e.g. A008, or none."""
    code = data.alarms.get("get_alarmas")
    if code is None:
        return None
    return code.strip().upper() if alarms.is_alarm(code) else ALARM_NONE


def alarm_description(data: EcoforestData) -> str | None:
    """Describe the active alarm in plain English."""
    code = data.alarms.get("get_alarmas")
    return None if code is None else alarms.describe(code)


@dataclass(frozen=True, kw_only=True)
class EcoforestSensorEntityDescription(SensorEntityDescription):
    """Ecoforest sensor description."""

    value_fn: Callable[[EcoforestData], StateType]
    exists_fn: Callable[[EcoforestCapabilities], bool] = lambda _: True
    hydro_translation_key: str | None = None


def _stat(key: str, convert=to_float) -> Callable[[EcoforestData], StateType]:
    return lambda data: convert(data.stats.get(key))


def _status(key: str, convert=to_float) -> Callable[[EcoforestData], StateType]:
    return lambda data: convert(data.status.get(key))


def _water(key: str) -> Callable[[EcoforestData], StateType]:
    return lambda data: to_float(data.water.get(key))


def _water_set(key: str) -> Callable[[EcoforestData], StateType]:
    return lambda data: to_float(data.water_setpoints.get(key))


def _has_stat(key: str) -> Callable[[EcoforestCapabilities], bool]:
    return lambda caps: key in caps.stats_keys


def _hydro_stat(key: str) -> Callable[[EcoforestCapabilities], bool]:
    return lambda caps: caps.is_hydro and key in caps.stats_keys


def _enum(mapping: dict[int, str], value: str | None) -> str | None:
    code = to_int(value)
    return None if code is None else mapping.get(code)


def _temperature(key: str, **kwargs) -> dict:
    return {
        "key": key,
        "native_unit_of_measurement": UnitOfTemperature.CELSIUS,
        "device_class": SensorDeviceClass.TEMPERATURE,
        "state_class": SensorStateClass.MEASUREMENT,
        **kwargs,
    }


SENSOR_TYPES: tuple[EcoforestSensorEntityDescription, ...] = (
    # Entities also provided by the core integration (keys unchanged)
    EcoforestSensorEntityDescription(
        **_temperature("temperature"),
        value_fn=_status("temperatura"),
    ),
    EcoforestSensorEntityDescription(
        key="status",
        translation_key="status",
        device_class=SensorDeviceClass.ENUM,
        options=STATES,
        value_fn=stove_state,
    ),
    EcoforestSensorEntityDescription(
        key="alarm",
        translation_key="alarm",
        device_class=SensorDeviceClass.ENUM,
        options=ALARMS,
        value_fn=alarm_state,
    ),
    EcoforestSensorEntityDescription(
        key="alarm_code",
        translation_key="alarm_code",
        value_fn=alarm_code,
    ),
    EcoforestSensorEntityDescription(
        key="alarm_description",
        translation_key="alarm_description",
        value_fn=alarm_description,
    ),
    EcoforestSensorEntityDescription(
        **_temperature("cpu_temperature", translation_key="cpu_temperature"),
        entity_registry_enabled_default=False,
        value_fn=_stat("Tp"),
        exists_fn=_has_stat("Tp"),
    ),
    EcoforestSensorEntityDescription(
        **_temperature("gas_temperature", translation_key="gas_temperature"),
        entity_registry_enabled_default=False,
        value_fn=_stat("Th"),
        exists_fn=_has_stat("Th"),
    ),
    EcoforestSensorEntityDescription(
        **_temperature("ntc_temperature", translation_key="ntc_temperature"),
        hydro_translation_key="supply_water_temperature",
        entity_registry_enabled_default=False,
        value_fn=_stat("Tn"),
        exists_fn=_has_stat("Tn"),
    ),
    EcoforestSensorEntityDescription(
        key="depression",
        translation_key="depression",
        native_unit_of_measurement=UnitOfPressure.PA,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_stat("Da", to_int),
        exists_fn=_has_stat("Da"),
    ),
    EcoforestSensorEntityDescription(
        key="working_hours",
        translation_key="working_hours",
        native_unit_of_measurement=UnitOfTime.HOURS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_stat("Nh", to_int),
        exists_fn=_has_stat("Nh"),
    ),
    EcoforestSensorEntityDescription(
        key="ignitions",
        translation_key="ignitions",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_stat("Ne", to_int),
        exists_fn=_has_stat("Ne"),
    ),
    EcoforestSensorEntityDescription(
        key="live_pulse",
        translation_key="live_pulse",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_stat("Pn"),
        exists_fn=_has_stat("Pn"),
    ),
    EcoforestSensorEntityDescription(
        key="pulse_offset",
        translation_key="pulse_offset",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_stat("Pf"),
        exists_fn=_has_stat("Pf"),
    ),
    EcoforestSensorEntityDescription(
        key="extractor",
        translation_key="extractor",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_stat("Ex"),
        exists_fn=_has_stat("Ex"),
    ),
    EcoforestSensorEntityDescription(
        key="convecto_air_flow",
        translation_key="convector_air_flow",
        hydro_translation_key="pump_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_stat("Co"),
        exists_fn=_has_stat("Co"),
    ),
    # Additional data available on all models
    EcoforestSensorEntityDescription(
        **_temperature("outdoor_temperature", translation_key="outdoor_temperature"),
        entity_registry_enabled_default=False,
        value_fn=_status("temperatura_ext"),
        exists_fn=lambda caps: "temperatura_ext" in caps.status_keys,
    ),
    EcoforestSensorEntityDescription(
        key="operation_mode",
        translation_key="operation_mode",
        device_class=SensorDeviceClass.ENUM,
        options=list(OPERATION_MODES.values()),
        value_fn=lambda data: _enum(OPERATION_MODES, data.status.get("modo_operacion")),
        exists_fn=lambda caps: "modo_operacion" in caps.status_keys,
    ),
    EcoforestSensorEntityDescription(
        key="fuel",
        translation_key="fuel",
        device_class=SensorDeviceClass.ENUM,
        options=list(FUELS.values()),
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: _enum(FUELS, data.stats.get("Fu")),
        exists_fn=_has_stat("Fu"),
    ),
    EcoforestSensorEntityDescription(
        key="control_mode",
        translation_key="control_mode",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.stats.get("pC"),
        exists_fn=_has_stat("pC"),
    ),
    EcoforestSensorEntityDescription(
        key="air_level",
        translation_key="air_level",
        native_unit_of_measurement=UnitOfPressure.PA,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=_stat("Dp"),
        exists_fn=_has_stat("Dp"),
    ),
    # Hydro (boiler) models
    EcoforestSensorEntityDescription(
        key="water_pressure",
        translation_key="water_pressure",
        native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_stat("Pa"),
        exists_fn=_hydro_stat("Pa"),
    ),
    EcoforestSensorEntityDescription(
        **_temperature("return_temperature", translation_key="return_temperature"),
        value_fn=_stat("Rt"),
        exists_fn=_hydro_stat("Rt"),
    ),
    EcoforestSensorEntityDescription(
        **_temperature("flow_temperature", translation_key="flow_temperature"),
        value_fn=_water("Aa"),
        exists_fn=lambda caps: caps.is_hydro,
    ),
    EcoforestSensorEntityDescription(
        key="pump_power",
        translation_key="pump_power",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_water("Ag"),
        exists_fn=lambda caps: caps.is_hydro,
    ),
    # Hydro installer settings (read only)
    EcoforestSensorEntityDescription(
        **_temperature(
            "heating_flow_setpoint",
            translation_key="heating_flow_setpoint",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        value_fn=_water_set("Bk"),
        exists_fn=lambda caps: caps.is_hydro,
    ),
    EcoforestSensorEntityDescription(
        **_temperature(
            "safety_temperature",
            translation_key="safety_temperature",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        value_fn=_water_set("Bi"),
        exists_fn=lambda caps: caps.is_hydro,
    ),
    EcoforestSensorEntityDescription(
        **_temperature(
            "zone_setpoint",
            translation_key="zone_setpoint",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        entity_registry_enabled_default=False,
        value_fn=_water_set("Be"),
        exists_fn=lambda caps: caps.is_hydro,
    ),
    EcoforestSensorEntityDescription(
        key="hysteresis",
        translation_key="hysteresis",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: to_float(data.delta_t1.get("delta_T1")),
        exists_fn=lambda caps: caps.is_hydro,
    ),
    # Domestic hot water tank
    EcoforestSensorEntityDescription(
        **_temperature("dhw_temperature", translation_key="dhw_temperature"),
        value_fn=_water("Ac"),
        exists_fn=lambda caps: caps.has_dhw,
    ),
    EcoforestSensorEntityDescription(
        **_temperature("dhw_temperature_2", translation_key="dhw_temperature_2"),
        value_fn=_water("Ad"),
        exists_fn=lambda caps: caps.has_dhw_second_sensor,
    ),
    EcoforestSensorEntityDescription(
        **_temperature(
            "dhw_setpoint",
            translation_key="dhw_setpoint",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        value_fn=_water_set("Ba"),
        exists_fn=lambda caps: caps.has_dhw,
    ),
    # Buffer tank
    EcoforestSensorEntityDescription(
        **_temperature("buffer_temperature", translation_key="buffer_temperature"),
        value_fn=_water("Ae"),
        exists_fn=lambda caps: caps.has_buffer,
    ),
    EcoforestSensorEntityDescription(
        **_temperature("buffer_temperature_2", translation_key="buffer_temperature_2"),
        value_fn=_water("Ah"),
        exists_fn=lambda caps: caps.has_buffer_second_sensor,
    ),
    EcoforestSensorEntityDescription(
        **_temperature(
            "buffer_setpoint",
            translation_key="buffer_setpoint",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        value_fn=_water_set("Bf"),
        exists_fn=lambda caps: caps.has_buffer,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest sensors."""
    coordinator = entry.runtime_data
    caps = coordinator.capabilities
    async_add_entities(
        EcoforestSensor(
            coordinator,
            replace(description, translation_key=description.hydro_translation_key)
            if caps.is_hydro and description.hydro_translation_key
            else description,
        )
        for description in SENSOR_TYPES
        if description.exists_fn(caps)
    )


class EcoforestSensor(EcoforestEntity, SensorEntity):
    """An Ecoforest sensor."""

    entity_description: EcoforestSensorEntityDescription

    @property
    def native_value(self) -> StateType:
        """Return the sensor value."""
        return self.entity_description.value_fn(self.data)

    @property
    def extra_state_attributes(self) -> dict[str, object] | None:
        """Expose raw codes and the manual's suggested fixes."""
        key = self.entity_description.key
        if key in ("alarm", "alarm_description"):
            code = self.data.alarms.get("get_alarmas")
            attrs: dict[str, object] = {
                "code": code.strip() if alarms.is_alarm(code) else None
            }
            if key == "alarm_description":
                attrs["solutions"] = alarms.solutions(code)
            return attrs
        if key == "status":
            # Keep the stove's raw estado so unmapped values can be identified
            return {"raw_state": self.data.status.get("estado")}
        return None
