"""Data update coordinator for Ecoforest."""

from __future__ import annotations

from dataclasses import dataclass, field
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import EcoforestAuthError, EcoforestClient, EcoforestError, to_int
from .const import (
    DOMAIN,
    OP_ALARMS,
    OP_CALENDAR,
    OP_DELTA_T1,
    OP_STATS,
    OP_STATUS,
    OP_STOVE_TYPE,
    OP_WATER_MEASUREMENTS,
    OP_WATER_SCHEME,
    OP_WATER_SETPOINTS,
    POLLING_INTERVAL,
    SCHEMES_BUFFER,
    SCHEMES_BUFFER_TWO_SENSORS,
    SCHEMES_DHW,
    SCHEMES_DHW_TWO_SENSORS,
    STOVE_TYPE_HYDRO,
)

_LOGGER = logging.getLogger(__name__)

type EcoforestConfigEntry = ConfigEntry[EcoforestCoordinator]


@dataclass
class EcoforestCapabilities:
    """What this particular stove supports, probed once at setup."""

    is_hydro: bool = False
    scheme: int | None = None
    has_calendar: bool = False
    status_keys: frozenset[str] = frozenset()
    stats_keys: frozenset[str] = frozenset()

    @property
    def has_dhw(self) -> bool:
        """Scheme includes a domestic hot water tank."""
        return self.scheme in SCHEMES_DHW

    @property
    def has_dhw_second_sensor(self) -> bool:
        """Scheme uses two DHW tank sensors."""
        return self.scheme in SCHEMES_DHW_TWO_SENSORS

    @property
    def has_buffer(self) -> bool:
        """Scheme includes a buffer tank."""
        return self.scheme in SCHEMES_BUFFER

    @property
    def has_buffer_second_sensor(self) -> bool:
        """Scheme uses two buffer tank sensors."""
        return self.scheme in SCHEMES_BUFFER_TWO_SENSORS


@dataclass
class EcoforestData:
    """Latest values read from the stove."""

    status: dict[str, str]
    stats: dict[str, str]
    alarms: dict[str, str]
    calendar: dict[str, str] = field(default_factory=dict)
    water: dict[str, str] = field(default_factory=dict)
    water_setpoints: dict[str, str] = field(default_factory=dict)
    delta_t1: dict[str, str] = field(default_factory=dict)

    @property
    def serial_number(self) -> str:
        """Serial number."""
        return self.stats.get("Ns", "")


class EcoforestCoordinator(DataUpdateCoordinator[EcoforestData]):
    """Poll the stove."""

    config_entry: EcoforestConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: EcoforestConfigEntry, client: EcoforestClient
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=POLLING_INTERVAL,
        )
        self.client = client
        self.capabilities = EcoforestCapabilities()

    async def _optional(self, op: int) -> dict[str, str] | None:
        """Read an op that not every model supports."""
        try:
            return await self.client.request(op)
        except EcoforestAuthError:
            raise
        except EcoforestError as err:
            _LOGGER.debug("Optional operation %s failed: %s", op, err)
            return None

    async def _async_setup(self) -> None:
        """Probe what this stove supports."""
        try:
            status = await self.client.request(OP_STATUS)
            stats = await self.client.request(OP_STATS)
            stove_type = await self._optional(OP_STOVE_TYPE)
            calendar = await self._optional(OP_CALENDAR)
            caps = EcoforestCapabilities(
                is_hydro=(
                    stove_type is not None
                    and to_int(stove_type.get("tipoestufa")) == STOVE_TYPE_HYDRO
                ),
                has_calendar=calendar is not None and "calendario_en" in calendar,
                status_keys=frozenset(status),
                stats_keys=frozenset(stats),
            )
            if caps.is_hydro and (scheme := await self._optional(OP_WATER_SCHEME)):
                caps.scheme = to_int(scheme.get("tipo_agua"))
        except EcoforestAuthError as err:
            raise ConfigEntryAuthFailed from err
        except EcoforestError as err:
            raise UpdateFailed(f"Error probing stove: {err}") from err

        _LOGGER.debug("Ecoforest capabilities: %s", caps)
        self.capabilities = caps

    async def _async_update_data(self) -> EcoforestData:
        """Fetch all supported data."""
        caps = self.capabilities
        try:
            data = EcoforestData(
                status=await self.client.request(OP_STATUS),
                stats=await self.client.request(OP_STATS),
                alarms=await self._optional(OP_ALARMS) or {},
            )
            if caps.has_calendar:
                data.calendar = await self._optional(OP_CALENDAR) or {}
            if caps.is_hydro:
                data.water = await self._optional(OP_WATER_MEASUREMENTS) or {}
                data.water_setpoints = await self._optional(OP_WATER_SETPOINTS) or {}
                data.delta_t1 = await self._optional(OP_DELTA_T1) or {}
        except EcoforestAuthError as err:
            raise ConfigEntryAuthFailed from err
        except EcoforestError as err:
            raise UpdateFailed(f"Error communicating with stove: {err}") from err
        return data
