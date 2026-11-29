"""Constants for the Ecoforest integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "ecoforest"
MANUFACTURER: Final = "Ecoforest"

POLLING_INTERVAL: Final = timedelta(seconds=30)
URL_CGI: Final = "/recepcion_datos_4.cgi"

# Read operations
OP_STATUS: Final = 1002
OP_STATS: Final = 1020
OP_CALENDAR: Final = 1065
OP_DELTA_T1: Final = 1074
OP_ALARMS: Final = 1079
OP_STOVE_TYPE: Final = 1100
OP_WATER_SCHEME: Final = 1102
OP_WATER_MEASUREMENTS: Final = 1129
OP_WATER_SETPOINTS: Final = 1130

# Write operations (user level only; installer settings are intentionally read-only)
OP_SET_POWER: Final = 1004
OP_SET_STATE: Final = 1013
OP_SET_TEMPERATURE: Final = 1019
OP_SET_CALENDAR: Final = 1066

# Limits used by the stove's own web UI (min_max.js)
MIN_TEMPERATURE: Final = 12.0
MAX_TEMPERATURE: Final = 40.0
TEMPERATURE_STEP: Final = 0.5
MIN_POWER: Final = 1
MAX_POWER: Final = 9

STOVE_TYPE_HYDRO: Final = 1

OPERATION_MODES: Final = {0: "power", 1: "temperature", 2: "emergency"}
OPERATION_MODE_TEMPERATURE: Final = 1

STATE_OFF: Final = "off"
STATE_STARTING: Final = "starting"
STATE_PRE_HEATING: Final = "pre_heating"
STATE_ON: Final = "on"
STATE_SHUTTING_DOWN: Final = "shutting_down"
STATE_STAND_BY: Final = "stand_by"
STATE_ALARM: Final = "alarm"

# Mirrors the icon colouring in the stove's main2.js
STATE_CODES: Final = {
    0: STATE_OFF,
    1: STATE_STARTING,
    2: STATE_STARTING,
    3: STATE_STARTING,
    4: STATE_STARTING,
    10: STATE_STARTING,
    5: STATE_PRE_HEATING,
    6: STATE_PRE_HEATING,
    7: STATE_ON,
    8: STATE_SHUTTING_DOWN,
    9: STATE_SHUTTING_DOWN,
    11: STATE_SHUTTING_DOWN,
    -2: STATE_SHUTTING_DOWN,
    20: STATE_STAND_BY,
    -20: STATE_STAND_BY,
    -3: STATE_ALARM,
    -4: STATE_ALARM,
}
STATES: Final = [
    STATE_OFF,
    STATE_STARTING,
    STATE_PRE_HEATING,
    STATE_ON,
    STATE_SHUTTING_DOWN,
    STATE_STAND_BY,
    STATE_ALARM,
]

ALARM_NONE: Final = "none"
# Not "unknown": HA reserves that state to mean "no value"
ALARM_UNKNOWN: Final = "other"
ALARM_CODES: Final = {
    "A001": "air_depression",
    "A002": "air_depression",
    "A012": "cpu_overheating",
    "A099": "pellets",
}
ALARMS: Final = [ALARM_NONE, "air_depression", "pellets", "cpu_overheating", ALARM_UNKNOWN]

FUELS: Final = {0: "olive_stone", 1: "almond_shells", 2: "pellets"}

# Hydraulic schemes (tipo_agua), from the stove's v_agua.js
SCHEMES_DHW: Final = {5, 7, 13, 15, 21, 29, 53, 61}
SCHEMES_DHW_TWO_SENSORS: Final = {5, 7, 21, 53}
SCHEMES_BUFFER: Final = {17, 21, 29, 49, 53, 61}
SCHEMES_BUFFER_TWO_SENSORS: Final = {17, 21, 29}
