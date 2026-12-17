# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Switch "from the fridge" for the next run."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import BottlePilotConfigEntry
from .entity import BottlePilotEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BottlePilotConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([FridgeSwitch(entry.runtime_data, "fridge")])


class FridgeSwitch(BottlePilotEntity, SwitchEntity):
    @property
    def is_on(self) -> bool:
        return self.coordinator.fridge

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_preferences(fridge=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_preferences(fridge=False)
