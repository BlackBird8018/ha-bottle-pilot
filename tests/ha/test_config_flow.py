# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.bottle_pilot.const import DOMAIN

from .conftest import PLUG, POWER


async def test_user_flow(hass: HomeAssistant, plug) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"switch_entity": PLUG, "power_entity": POWER, "nursing": False}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {"switch_entity": PLUG, "power_entity": POWER}
    assert result["options"] == {"nursing": False}


async def test_options_flow(hass: HomeAssistant, setup_entry) -> None:
    result = await hass.config_entries.options.async_init(setup_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"switch_entity": PLUG, "power_entity": POWER, "nursing": False, "volumes": "60, 120", "hold_minutes": 10},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert setup_entry.options["nursing"] is False
    assert setup_entry.runtime_data.volumes == [60, 120]
