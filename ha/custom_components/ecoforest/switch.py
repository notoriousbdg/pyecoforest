"""Switches for Ecoforest."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import EcoforestClient, EcoforestError
from .coordinator import EcoforestCapabilities, EcoforestConfigEntry, EcoforestData
from .entity import EcoforestEntity

PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class EcoforestSwitchEntityDescription(SwitchEntityDescription):
    """Ecoforest switch description."""

    value_fn: Callable[[EcoforestData], bool | None]
    switch_fn: Callable[[EcoforestClient, bool], Awaitable[None]]
    exists_fn: Callable[[EcoforestCapabilities], bool] = lambda _: True


SWITCH_TYPES: tuple[EcoforestSwitchEntityDescription, ...] = (
    EcoforestSwitchEntityDescription(
        # Same key as core so switch.ecoforest keeps its entity ID
        key="status",
        name=None,
        value_fn=lambda data: data.status.get("on_off") == "1",
        switch_fn=lambda client, on: client.set_state(on),
    ),
    EcoforestSwitchEntityDescription(
        key="calendar",
        translation_key="calendar",
        entity_category=EntityCategory.CONFIG,
        value_fn=lambda data: (
            None
            if "calendario_en" not in data.calendar
            else data.calendar["calendario_en"] == "1"
        ),
        switch_fn=lambda client, on: client.set_calendar(on),
        exists_fn=lambda caps: caps.has_calendar,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoforestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Ecoforest switches."""
    coordinator = entry.runtime_data
    async_add_entities(
        EcoforestSwitch(coordinator, description)
        for description in SWITCH_TYPES
        if description.exists_fn(coordinator.capabilities)
    )


class EcoforestSwitch(EcoforestEntity, SwitchEntity):
    """An Ecoforest switch."""

    entity_description: EcoforestSwitchEntityDescription

    @property
    def is_on(self) -> bool | None:
        """Return the switch state."""
        return self.entity_description.value_fn(self.data)

    async def _switch(self, on: bool) -> None:
        try:
            await self.entity_description.switch_fn(self.coordinator.client, on)
        except EcoforestError as err:
            raise HomeAssistantError(f"Failed to switch {self.entity_id}: {err}") from err
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on."""
        await self._switch(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off."""
        await self._switch(False)
