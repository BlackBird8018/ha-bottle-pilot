# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""UI configuration flow."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_BATH_TEMPERATURE,
    CONF_EXPRESS_PEAK,
    CONF_FRIDGE_TEMPERATURE,
    CONF_HOLD_MINUTES,
    CONF_KNOB_CUTOFF,
    CONF_NOTIFY_TARGETS,
    CONF_NURSING,
    CONF_POWER,
    CONF_PREWARM_MINUTES,
    CONF_ROOM_DEFAULT,
    CONF_ROOM_TEMPERATURE,
    CONF_SWITCH,
    CONF_TARGET,
    CONF_VOLUMES,
    DEFAULT_EXPRESS_PEAK,
    DEFAULT_FRIDGE,
    DEFAULT_HOLD_MINUTES,
    DEFAULT_KNOB_CUTOFF,
    DEFAULT_PREWARM_MINUTES,
    DEFAULT_ROOM,
    DEFAULT_TARGET,
    DEFAULT_VOLUMES,
    DOMAIN,
    MAX_HOLD_MINUTES,
)

ENTITY_KEYS = (CONF_SWITCH, CONF_POWER, CONF_BATH_TEMPERATURE, CONF_ROOM_TEMPERATURE)


def _num(min_: float, max_: float, step: float, unit: str | None = None):
    config = selector.NumberSelectorConfig(
        min=min_, max=max_, step=step, mode=selector.NumberSelectorMode.BOX
    )
    if unit:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _entity_schema(with_optional: bool) -> dict:
    schema: dict = {
        vol.Required(CONF_SWITCH): selector.EntitySelector(
            selector.EntitySelectorConfig(domain=["switch", "light", "input_boolean"])
        ),
        vol.Required(CONF_POWER): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor", device_class="power")
        ),
    }
    if with_optional:
        temp = selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor", device_class="temperature")
        )
        schema[vol.Optional(CONF_BATH_TEMPERATURE)] = temp
        schema[vol.Optional(CONF_ROOM_TEMPERATURE)] = temp
    return schema


class BottlePilotConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_SWITCH])
            self._abort_if_unique_id_configured()
            options = {CONF_NURSING: user_input.pop(CONF_NURSING, True)}
            return self.async_create_entry(title="BottlePilot", data=user_input, options=options)
        schema = vol.Schema(
            {
                **_entity_schema(False),
                vol.Optional(CONF_NURSING, default=True): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> BottlePilotOptionsFlow:
        return BottlePilotOptionsFlow()


class BottlePilotOptionsFlow(OptionsFlow):
    """Entities, feeding log, temperatures and notifications."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            data = {k: v for k, v in user_input.items() if k in ENTITY_KEYS}
            options = {k: v for k, v in user_input.items() if k not in ENTITY_KEYS}
            self.hass.config_entries.async_update_entry(self.config_entry, data=data)
            return self.async_create_entry(data=options)

        notify_services = sorted(
            f"notify.{name}"
            for name in self.hass.services.async_services_for_domain("notify")
            if name not in ("send_message", "persistent_notification", "notify")
        )
        schema = vol.Schema(
            {
                **_entity_schema(True),
                vol.Optional(CONF_NURSING, default=True): selector.BooleanSelector(),
                vol.Optional(CONF_VOLUMES, default=DEFAULT_VOLUMES): selector.TextSelector(),
                vol.Optional(CONF_NOTIFY_TARGETS, default=[]): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=notify_services,
                        multiple=True,
                        custom_value=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(CONF_PREWARM_MINUTES, default=DEFAULT_PREWARM_MINUTES): _num(
                    0, 60, 5, "min"
                ),
                vol.Optional(CONF_TARGET, default=DEFAULT_TARGET): _num(35, 40, 0.5, "°C"),
                vol.Optional(CONF_HOLD_MINUTES, default=DEFAULT_HOLD_MINUTES): _num(
                    0, MAX_HOLD_MINUTES, 1, "min"
                ),
                vol.Optional(CONF_EXPRESS_PEAK, default=DEFAULT_EXPRESS_PEAK): _num(
                    38, 55, 0.5, "°C"
                ),
                vol.Optional(CONF_ROOM_DEFAULT, default=DEFAULT_ROOM): _num(10, 35, 0.5, "°C"),
                vol.Optional(CONF_FRIDGE_TEMPERATURE, default=DEFAULT_FRIDGE): _num(
                    0, 15, 0.5, "°C"
                ),
                vol.Optional(CONF_KNOB_CUTOFF, default=DEFAULT_KNOB_CUTOFF): _num(
                    35, 80, 0.5, "°C"
                ),
            }
        )
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(schema, current),
        )
