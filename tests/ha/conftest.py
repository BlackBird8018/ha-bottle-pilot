# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Fixtures for tests in a real Home Assistant instance."""

from __future__ import annotations

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.core import HomeAssistant, ServiceCall  # noqa: E402
from pytest_homeassistant_custom_component.common import MockConfigEntry  # noqa: E402

from custom_components.bottle_pilot.const import DOMAIN  # noqa: E402

PLUG = "light.steckdose"  # light: the switch component of BottlePilot itself would replace mocked switch services
POWER = "sensor.steckdose_power"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def plug(hass: HomeAssistant) -> list[ServiceCall]:
    """A fake plug: switch services set its state."""
    calls: list[ServiceCall] = []
    hass.states.async_set(PLUG, "off")
    hass.states.async_set(POWER, "0", {"unit_of_measurement": "W"})

    async def _on(call: ServiceCall) -> None:
        calls.append(call)
        hass.states.async_set(PLUG, "on")

    async def _off(call: ServiceCall) -> None:
        calls.append(call)
        hass.states.async_set(PLUG, "off")
        hass.states.async_set(POWER, "0", {"unit_of_measurement": "W"})

    hass.services.async_register("light", "turn_on", _on)
    hass.services.async_register("light", "turn_off", _off)
    return calls


@pytest.fixture
def config_entry(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="BottlePilot",
        data={"switch_entity": PLUG, "power_entity": POWER},
        options={"nursing": True, "notify_targets": ["notify.mobile_app_phone"]},
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
async def setup_entry(hass: HomeAssistant, config_entry: MockConfigEntry, plug) -> MockConfigEntry:
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry
