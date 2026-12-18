# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Sensors: status, estimated temperatures, ready time and feeding statistics."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import BottlePilotConfigEntry
from .entity import BottlePilotEntity
from .model import Phase


def _ts(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None


@dataclass(frozen=True, kw_only=True)
class BottleSensorDescription(SensorEntityDescription):
    value: Callable[[dict[str, Any]], Any]
    attrs: Callable[[dict[str, Any]], dict[str, Any]] | None = None
    nursing_only: bool = False


SENSORS: tuple[BottleSensorDescription, ...] = (
    BottleSensorDescription(
        key="status",
        device_class=SensorDeviceClass.ENUM,
        options=[p.value for p in Phase],
        value=lambda d: d["warmer"]["phase"],
        attrs=lambda d: {
            k: d["warmer"].get(k) for k in ("ml", "mode", "progress", "started", "ready_at", "done_at")
        },
    ),
    BottleSensorDescription(
        key="bottle_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value=lambda d: d["warmer"].get("bottle"),
    ),
    BottleSensorDescription(
        key="bath_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value=lambda d: d["warmer"].get("bath"),
    ),
    BottleSensorDescription(
        key="ready_time",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda d: _ts(d["warmer"].get("ready_at") or d["warmer"].get("eta")),
    ),
    BottleSensorDescription(
        key="next_feeding",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda d: _ts((d["stats"]["next"] or {}).get("expected")),
        attrs=lambda d: {
            "window_start": (d["stats"]["next"] or {}).get("start"),
            "window_end": (d["stats"]["next"] or {}).get("end"),
        },
    ),
    BottleSensorDescription(
        key="today_amount",
        native_unit_of_measurement=UnitOfVolume.MILLILITERS,
        state_class=SensorStateClass.TOTAL,
        value=lambda d: d["stats"]["today_ml"],
        attrs=lambda d: {"feedings": d["stats"]["today_count"]},
    ),
    BottleSensorDescription(
        key="next_breast",
        device_class=SensorDeviceClass.ENUM,
        options=["left", "right"],
        nursing_only=True,
        value=lambda d: {"L": "left", "R": "right"}.get(d["stats"].get("next_breast") or ""),
    ),
    BottleSensorDescription(
        key="learned_runs",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value=lambda d: d["learning"]["runs"],
        attrs=lambda d: {
            "bath_probe": d["learning"]["probes"]["bath"],
            "room_probe": d["learning"]["probes"]["room"],
            "power_offset_w": d["learning"]["p_a"],
            "bath_heat_capacity_j_k": d["learning"]["c_bath"],
            "room_loss_w_k": d["learning"]["loss"],
        },
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BottlePilotConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        BottleSensor(coordinator, d)
        for d in SENSORS
        if coordinator.nursing or not d.nursing_only
    )


class BottleSensor(BottlePilotEntity, SensorEntity):
    entity_description: BottleSensorDescription

    def __init__(self, coordinator, description: BottleSensorDescription) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attrs is None:
            return None
        return self.entity_description.attrs(self.coordinator.data)
