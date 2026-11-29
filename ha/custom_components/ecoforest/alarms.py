"""Plain-text descriptions of Ecoforest alarm codes.

Transcribed from the "Alarms" table in Ecoforest's WiFi display electronics
manual (docs/manuals/20210716_Manual_electronica_WiFI_display_2016_rev._2021.pdf,
section 6, English pp. 62-65, cross-checked against the Spanish table on
pp. 30-33). No Home Assistant imports, so it can be tested on its own.
"""

from __future__ import annotations

NO_ALARM = "No alarm"

_MIN_PROBE = [
    "Boiler installation badly sized.",
    "Boiler working at low power levels.",
    "NTC sensor disconnected.",
    "NTC sensor badly placed in its sleeve.",
]
_MAX_PROBE = [
    "Air in the circuit.",
    "Too little of the generated heat is being used.",
    "Used too intensively.",
    "NTC sensor short-circuited.",
]
_BURN_POT_OPEN = [
    "Burn pot base open or badly closed.",
    "Sensor dirty or broken.",
    "Motor broken.",
    "Cable or connector disconnected.",
]
_ASH_DRAWER_OPEN = [
    "Ash drawer full: do the maintenance.",
    "Sensor broken.",
    "Peripheral board fault.",
    "Wiring or connector disconnected or loose.",
]
_MODBUS = [
    "Connection cable disconnected.",
    "Cable broken: replace it (technical service).",
]
_ZONE_FLOW_MAX = _MAX_PROBE
_ZONE_FLOW_MIN = [
    "Boiler installation badly sized.",
    "Boiler working at low power levels.",
    "NTC sensor disconnected or damaged.",
]
_ZONE_ROOM_MAX = [
    "The room is too warm.",
    "Disable the room sensor.",
    "Raise the working temperature.",
]
_ZONE_ROOM_MIN = [
    "The room is too cold.",
    "Disable the room sensor.",
    "Lower the working temperature.",
]

# code -> (description, possible causes / solutions)
ALARMS: dict[str, tuple[str, list[str]]] = {
    "A000": (
        "Unplugged while an alarm was active",
        ["Don't unplug the stove to clear an alarm; use the keypad."],
    ),
    "A001": (
        "Low air intake depression",
        ["Clean the stove.", "Door open.", "Dirty exhaust pipe."],
    ),
    "A002": ("High air intake depression", ["Too much air in the installation."]),
    "A003": ("Minimum exhaust gas temperature", ["The stove ran out of pellets."]),
    "A004": (
        "Maximum exhaust gas temperature",
        [
            "The maximum working temperature was exceeded.",
            "Dirty stove.",
            "Used too intensively.",
        ],
    ),
    "A005": (
        "Minimum NTC (water) temperature",
        [
            "Boiler installation badly sized.",
            "Boiler working at low power levels.",
            "NTC sensor disconnected.",
        ],
    ),
    "A006": ("Maximum NTC (water) temperature", _MAX_PROBE),
    "A007": (
        "Minimum water pressure",
        [
            "Refill the heating circuit.",
            "Pressure switch disconnected.",
            "Pressure switch broken.",
        ],
    ),
    "A008": (
        "Maximum water pressure",
        [
            "Lower the working pressure to between 1.2 and 1.5 bar.",
            "Fit a bigger expansion vessel.",
            "Air in the circuit.",
        ],
    ),
    "A009": ("Minimum room temperature", _ZONE_ROOM_MIN),
    "A010": ("Maximum room temperature", _ZONE_ROOM_MAX),
    "A011": ("Minimum CPU temperature", ["CPU temperature below the minimum."]),
    "A012": (
        "Maximum CPU temperature",
        [
            "Dirty stove.",
            "Dirty or broken convector fan.",
            "Exhaust pipe badly installed.",
        ],
    ),
    "A013": ("Motor current below the minimum", ["Check the motor connections."]),
    "A014": ("Motor current above the maximum", ["Check the motors for a short circuit."]),
    "A015": (
        "Air intake depression too low",
        [
            "Below the minimum depression needed to run.",
            "Dirty stove.",
            "Dirty exhaust pipe.",
            "Fire door or ash pan badly closed.",
            "Cleaning hatch left open.",
        ],
    ),
    "A016": (
        "Maximum exhaust gas temperature warning",
        ["The exhaust reached its safety temperature; the pellet feed is reduced."],
    ),
    "A017": (
        "Maximum NTC (water) temperature warning",
        [
            "The fuel feed is reduced because the convection chamber or the "
            "water flow is too hot."
        ],
    ),
    "A018": (
        "Extractor at 100% but can't reach the minimum depression",
        ["Stove/boiler dirty.", "Maintenance needed."],
    ),
    "A019": (
        "Exhaust extractor at 100%",
        ["Stove/boiler dirty.", "Maintenance needed."],
    ),
    "A020": ("Probe error", ["Sensors swapped."]),
    "A021": ("Minimum outdoor probe temperature", ["Temperature below -25 °C."]),
    "A022": ("Maximum outdoor probe temperature", ["Temperature above 55 °C."]),
    "A023": (
        "Minimum return probe temperature",
        [
            "NTC sensor disconnected.",
            "Peripheral board damaged.",
            "Loose contact in the MODBUS cable.",
        ],
    ),
    "A024": (
        "Maximum return probe temperature",
        [
            "Return NTC swapped with the flow NTC.",
            "NTC sensor short-circuited.",
            "Problem in the installation's hydraulic circuit.",
            "Loose contact in the MODBUS cable.",
        ],
    ),
    "A025": ("Minimum temperature, hot water tank probe 1", _MIN_PROBE),
    "A026": ("Maximum temperature, hot water tank probe 1", _MAX_PROBE),
    "A027": ("Minimum temperature, hot water tank probe 2", _MIN_PROBE),
    "A028": ("Maximum temperature, hot water tank probe 2", _MAX_PROBE),
    "A029": ("Minimum temperature, buffer tank probe 1", _MIN_PROBE),
    "A030": ("Maximum temperature, buffer tank probe 1", _MAX_PROBE),
    "A031": ("Minimum temperature, buffer tank probe 2", _MIN_PROBE),
    "A032": ("Maximum temperature, buffer tank probe 2", _MAX_PROBE),
    "A033": ("Burn pot open during the cleaning phase", _BURN_POT_OPEN),
    "A034": ("Burn pot open during the hardware test", _BURN_POT_OPEN),
    "A035": ("Burn pot open during operation", _BURN_POT_OPEN),
    "A036": ("Ash drawer open during the hardware test", _ASH_DRAWER_OPEN),
    "A037": ("Ash drawer open during operation", _ASH_DRAWER_OPEN),
    "A038": ("Ash drawer open during operation (stove off)", _ASH_DRAWER_OPEN),
    "A039": (
        "Burn pot cleaning failed (open/close not detected after 3 tries)",
        [
            "Doors or ash drawer cover badly closed.",
            "Burn pot base open or badly closed.",
            "Sensor broken.",
            "Peripheral board fault.",
            "Wiring or connector disconnected or loose.",
            "Motor broken.",
        ],
    ),
    "A040": ("MODBUS RS485 communication error between CPU and peripherals", _MODBUS),
    "A041": (
        "Zoning peripheral 2 fault",
        ["Zone 2 fault.", "MODBUS cable fault."],
    ),
    "A042": (
        "Zoning peripheral 3 fault",
        ["Zone 3 fault.", "MODBUS cable fault."],
    ),
    "A045": ("MODBUS RS485 communication error between CPU and peripherals", _MODBUS),
    "A051": (
        "Pneumatic silo without pellets",
        [
            "The external silo has no pellets.",
            "Check the feed pipe.",
            "Pneumatic silo lid open.",
        ],
    ),
    "A052": (
        "Hopper silo sensor 1 without pellets",
        ["Sensor broken or badly calibrated.", "Out of pellets."],
    ),
    "A053": (
        "Hopper silo sensor without pellets",
        ["Out of pellets.", "External silo auger jammed."],
    ),
    "A054": (
        "Silo control (3 sensors)",
        ["One of the sensors is broken.", "Out of pellets."],
    ),
    "A055": (
        "Burn pot cleaning",
        [
            "The burn pot is doing its scheduled cleaning.",
            "Cleaning finished; waiting for demand.",
        ],
    ),
    "A099": (
        "Out of pellets: can't reach the minimum exhaust temperature (80 °C)",
        [
            "Refill the hopper.",
            "Gear motor stopped.",
            "The safety thermostat has tripped.",
        ],
    ),
    "A101": ("Maximum flow temperature in zone 1", _ZONE_FLOW_MAX),
    "A102": ("Maximum flow temperature in zone 2", _ZONE_FLOW_MAX),
    "A103": ("Maximum flow temperature in zone 3", _ZONE_FLOW_MAX),
    "A104": ("Minimum flow temperature in zone 1", _ZONE_FLOW_MIN),
    "A105": ("Minimum flow temperature in zone 2", _ZONE_FLOW_MIN),
    "A106": ("Minimum flow temperature in zone 3", _ZONE_FLOW_MIN),
    "A107": ("Maximum room temperature in zone 1", _ZONE_ROOM_MAX),
    "A108": ("Maximum room temperature in zone 2", _ZONE_ROOM_MAX),
    "A109": ("Maximum room temperature in zone 3", _ZONE_ROOM_MAX),
    "A110": ("Minimum room temperature in zone 1", _ZONE_ROOM_MIN),
    "A111": ("Minimum room temperature in zone 2", _ZONE_ROOM_MIN),
    "A112": ("Minimum room temperature in zone 3", _ZONE_ROOM_MIN),
}


def is_alarm(code: str | None) -> bool:
    """Return True if the stove's get_alarmas value is a real alarm."""
    return code is not None and code.strip() not in ("", "N")


def describe(code: str | None) -> str:
    """Return a plain-text description for a get_alarmas value."""
    if not is_alarm(code):
        return NO_ALARM
    code = code.strip().upper()
    if code in ALARMS:
        return ALARMS[code][0]
    return f"Unknown alarm ({code})"


def solutions(code: str | None) -> list[str]:
    """Return the manual's possible causes/solutions for a code (may be empty)."""
    if not is_alarm(code):
        return []
    entry = ALARMS.get(code.strip().upper())
    return list(entry[1]) if entry else []
