# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Start and stop buttons."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import BottlePilotConfigEntry
from .entity import BottlePilotEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BottlePilotConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([StartButton(coordinator, "start"), StopButton(coordinator, "stop")])


class StartButton(BottlePilotEntity, ButtonEntity):
    async def async_press(self) -> None:
        await self.coordinator.async_start()


class StopButton(BottlePilotEntity, ButtonEntity):
    async def async_press(self) -> None:
        await self.coordinator.async_stop(by_user=True)
