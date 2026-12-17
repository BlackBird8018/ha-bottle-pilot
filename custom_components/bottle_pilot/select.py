# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Selects for the amount and the mode of the next run."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import BottlePilotConfigEntry
from .entity import BottlePilotEntity
from .model import Mode


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BottlePilotConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([VolumeSelect(coordinator, "volume"), ModeSelect(coordinator, "mode")])


class VolumeSelect(BottlePilotEntity, SelectEntity):
    _attr_icon = "mdi:cup-water"

    @property
    def options(self) -> list[str]:
        return [str(v) for v in self.coordinator.volumes]

    @property
    def current_option(self) -> str:
        return str(self.coordinator.volume)

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_preferences(volume=int(option))


class ModeSelect(BottlePilotEntity, SelectEntity):
    _attr_options = [m.value for m in Mode]

    @property
    def current_option(self) -> str:
        return self.coordinator.mode.value

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_preferences(mode=option)
