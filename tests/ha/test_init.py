# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Setup, entities, warming run, feeding log and websocket."""

from datetime import timedelta

import pytest

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed, async_mock_service

from custom_components.bottle_pilot.const import DOMAIN
from custom_components.bottle_pilot.model import Phase

from .conftest import PLUG, POWER


def _entity_id(hass, entry, platform, key):
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{entry.entry_id}_{key}")
    assert entity_id, f"{platform}.{key} not registered"
    return entity_id


async def test_setup_creates_entities(hass: HomeAssistant, setup_entry) -> None:
    assert setup_entry.state is ConfigEntryState.LOADED
    for platform, key in [
        ("sensor", "status"), ("sensor", "bottle_temperature"), ("sensor", "bath_temperature"),
        ("sensor", "ready_time"), ("sensor", "next_feeding"), ("sensor", "today_amount"),
        ("sensor", "next_breast"), ("select", "volume"), ("select", "mode"),
        ("switch", "fridge"), ("button", "start"), ("button", "stop"),
    ]:
        assert hass.states.get(_entity_id(hass, setup_entry, platform, key))
    assert hass.states.get(_entity_id(hass, setup_entry, "sensor", "status")).state == "idle"


async def test_nursing_off_hides_breast_sensor(hass: HomeAssistant, config_entry, plug) -> None:
    hass.config_entries.async_update_entry(config_entry, options={"nursing": False})
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{config_entry.entry_id}_next_breast") is None
    await hass.services.async_call(DOMAIN, "log_feeding", {"breasts": "LR", "ml": 80}, blocking=True)
    assert config_entry.runtime_data.feedings[0].breasts == ""


async def test_warming_run_switches_plug(hass: HomeAssistant, setup_entry, plug) -> None:
    notify = async_mock_service(hass, "notify", "mobile_app_phone")
    await hass.services.async_call(DOMAIN, "start", {"volume": 90, "mode": "express"}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get(PLUG).state == "on"
    status = _entity_id(hass, setup_entry, "sensor", "status")
    assert hass.states.get(status).state == "heating"

    coordinator = setup_entry.runtime_data
    run = coordinator.run
    now = dt_util.utcnow()
    # feed the power the real warmer would draw until the controller cuts
    for i in range(1, 400):
        if hass.states.get(PLUG).state == "on":
            hass.states.async_set(POWER, str(round(run.params.power_at(run.bath), 1)))
        coordinator._last_mono -= 5  # pretend 5 s passed
        async_fire_time_changed(hass, now + timedelta(seconds=5 * i))
        await hass.async_block_till_done()
        if coordinator.run is None or coordinator.run.phase.value == "ready":
            break
    assert coordinator.run is not None and coordinator.run.phase.value == "ready"
    assert hass.states.get(PLUG).state == "off"
    assert notify and notify[0].data["title"] == "Take the bottle out"

    await hass.services.async_call(DOMAIN, "stop", {}, blocking=True)
    assert coordinator.run is None
    assert hass.states.get(status).state == "idle"


async def test_feeding_log_crud(hass: HomeAssistant, setup_entry) -> None:
    res = await hass.services.async_call(
        DOMAIN, "log_feeding", {"breasts": "rl", "ml": 70}, blocking=True, return_response=True
    )
    fid = res["id"]
    coordinator = setup_entry.runtime_data
    assert coordinator.feedings[0].breasts == "RL"
    assert hass.states.get(_entity_id(hass, setup_entry, "sensor", "today_amount")).state == "70"
    assert hass.states.get(_entity_id(hass, setup_entry, "sensor", "next_breast")).state == "left"
    await hass.services.async_call(DOMAIN, "update_feeding", {"id": fid, "ml": 90}, blocking=True)
    assert coordinator.feedings[0].ml == 90
    await hass.services.async_call(DOMAIN, "delete_feeding", {"id": fid}, blocking=True)
    assert coordinator.feedings == []


async def test_websocket_subscribe(hass: HomeAssistant, setup_entry, hass_ws_client) -> None:
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/subscribe"})
    assert (await client.receive_json())["success"]
    event = (await client.receive_json())["event"]
    assert event["volumes"] == [30, 60, 90, 120]
    assert event["warmer"]["phase"] == "idle"
    await hass.services.async_call(DOMAIN, "log_feeding", {"ml": 60}, blocking=True)
    event = (await client.receive_json())["event"]
    assert event["log"][0]["ml"] == 60


async def test_restart_during_run_switches_off(hass: HomeAssistant, config_entry, plug, hass_storage) -> None:
    hass_storage[f"{DOMAIN}.{config_entry.entry_id}"] = {
        "version": 1, "key": f"{DOMAIN}.{config_entry.entry_id}", "data": {"running": True, "feedings": []},
    }
    hass.states.async_set(PLUG, "on")
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(PLUG).state == "off"


async def test_plug_switched_on_by_hand_is_taken_over(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    coordinator._last_cmd = 0.0  # no own command recently
    await hass.services.async_call(DOMAIN, "set_preferences", {"volume": 60, "mode": "precise"}, blocking=True)
    hass.states.async_set(PLUG, "on")
    hass.states.async_set(POWER, "110", {"unit_of_measurement": "W"})
    await hass.async_block_till_done()

    run = coordinator.run
    assert run is not None and coordinator.manual
    snap = coordinator.snapshot()["warmer"]
    assert snap["manual"] is True and snap["ml"] == 60 and snap["mode"] == "precise"
    assert snap["started"] is not None

    # the user picks the real amount afterwards: the run is recalculated
    now = dt_util.utcnow()
    for i in range(1, 7):
        coordinator._last_mono -= 5
        async_fire_time_changed(hass, now + timedelta(seconds=5 * i))
        await hass.async_block_till_done()
    eta_60 = coordinator._eta_s
    await hass.services.async_call(DOMAIN, "set_preferences", {"volume": 120, "mode": "express"}, blocking=True)
    assert coordinator.run.cfg.ml == 120 and coordinator.run.cfg.mode == "express"
    assert coordinator.run.t == pytest.approx(run.t)
    assert coordinator.manual and coordinator._eta_s != eta_60

    # switched off by hand: the run ends
    hass.states.async_set(PLUG, "off")
    coordinator._last_cmd = 0.0
    coordinator._last_mono -= 30
    async_fire_time_changed(hass, now + timedelta(seconds=60))
    await hass.async_block_till_done()
    assert coordinator.run is None and not coordinator.manual


async def test_own_start_is_not_taken_over_twice(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    await hass.services.async_call(DOMAIN, "start", {"volume": 90}, blocking=True)
    await hass.async_block_till_done()
    assert coordinator.run is not None and not coordinator.manual


async def _heat_until(hass, coordinator, phase: str) -> None:
    now = dt_util.utcnow()
    for i in range(1, 400):
        run = coordinator.run
        if run is None or run.phase.value == phase:
            return
        if hass.states.get(PLUG).state == "on":
            hass.states.async_set(POWER, str(round(run.params.power_at(run.bath), 1)))
        coordinator._last_mono -= 5
        async_fire_time_changed(hass, now + timedelta(seconds=5 * i))
        await hass.async_block_till_done()


async def test_taken_out_suggests_feeding(hass: HomeAssistant, setup_entry, plug) -> None:
    notify = async_mock_service(hass, "notify", "mobile_app_phone")
    coordinator = setup_entry.runtime_data
    await hass.services.async_call(DOMAIN, "start", {"volume": 90, "mode": "express"}, blocking=True)
    await _heat_until(hass, coordinator, "ready")
    await hass.services.async_call(DOMAIN, "stop", {}, blocking=True)
    sug = coordinator.snapshot()["suggestion"]
    assert sug is not None and sug["ml"] == 90
    assert not any(c.data["title"] == "Log feeding?" for c in notify)  # ended in the app: no push

    # the push action "Log" logs it
    hass.bus.async_fire("mobile_app_notification_action", {"action": "BOTTLE_PILOT_LOG"})
    await hass.async_block_till_done()
    assert coordinator.feedings[-1].ml == 90
    assert coordinator.snapshot()["suggestion"] is None


async def test_plug_off_by_hand_suggests_with_push(hass: HomeAssistant, setup_entry, plug) -> None:
    notify = async_mock_service(hass, "notify", "mobile_app_phone")
    coordinator = setup_entry.runtime_data
    await hass.services.async_call(DOMAIN, "start", {"volume": 60, "mode": "precise"}, blocking=True)
    coordinator.run.bottle = 36.5  # nearly warm
    hass.states.async_set(PLUG, "off")
    coordinator._last_cmd = 0.0
    coordinator._last_mono -= 5
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=5))
    await hass.async_block_till_done()
    assert coordinator.run is None
    assert coordinator.snapshot()["suggestion"]["ml"] == 60
    assert notify[-1].data["title"] == "Log feeding?"

    await hass.services.async_call(DOMAIN, "dismiss_suggestion", {}, blocking=True)
    assert coordinator.snapshot()["suggestion"] is None


async def test_cancel_early_suggests_nothing(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    await hass.services.async_call(DOMAIN, "start", {"volume": 90}, blocking=True)
    await hass.services.async_call(DOMAIN, "stop", {}, blocking=True)
    assert coordinator.snapshot()["suggestion"] is None


async def test_suggestion_time_on_5_minute_grid(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    await hass.services.async_call(DOMAIN, "start", {"volume": 90}, blocking=True)
    coordinator.run.bottle = 37.0
    # within the hour, so the suggestion has not expired yet
    at = dt_util.utcnow().replace(minute=22, second=40, microsecond=0)
    await coordinator.async_stop(by_user=True, at=at)
    t = coordinator.suggestion[0]
    assert (t.hour, t.minute, t.second) == (at.hour, 25, 0)


async def test_reset_learning_button(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    coordinator.learned = coordinator.learned.__class__(c_bath=1000.0, runs=3)
    assert coordinator.params.c_bath == 1000.0
    assert coordinator.snapshot()["learning"]["runs"] == 3
    await hass.services.async_call(
        "button", "press", {"entity_id": "button.bottle_warmer_reset_learned_values"}, blocking=True
    )
    assert coordinator.learned.runs == 0
    assert coordinator.params.c_bath == 890.0


async def test_switch_to_express_after_cut_does_not_stop(hass: HomeAssistant, setup_entry, plug) -> None:
    """Precise had already switched the plug off; Express wants heat again."""
    coordinator = setup_entry.runtime_data
    await hass.services.async_call(DOMAIN, "start", {"volume": 90, "mode": "precise"}, blocking=True)
    run = coordinator.run
    run.phase = Phase.EQUALIZING
    run.want_on = False
    run.bath, run.bottle = 40.0, 30.0
    await coordinator._async_plug(False)
    plug.clear()
    coordinator._last_cmd = 0.0  # our last command is long ago

    await hass.services.async_call(DOMAIN, "set_preferences", {"mode": "express"}, blocking=True)
    assert coordinator.run is run and run.cfg.mode == "express"
    assert run.phase == Phase.HEATING and run.want_on
    assert [c.service for c in plug] == ["turn_on"]

    # the next tick must not take this for a plug switched off by hand
    coordinator._last_mono -= 5
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=5))
    await hass.async_block_till_done()
    assert coordinator.run is run


async def _warm_run_then_stop(hass, coordinator) -> None:
    await hass.services.async_call(DOMAIN, "start", {"volume": 90, "mode": "precise"}, blocking=True)
    run = coordinator.run
    run.bath, run.bottle, run.plate = 43.0, 35.0, 0.0  # as if it had warmed for a while
    await hass.services.async_call(DOMAIN, "stop", {}, blocking=True)
    assert coordinator.run is None


async def test_restart_new_bottle_keeps_warm_bath(hass: HomeAssistant, setup_entry, plug, hass_storage) -> None:
    coordinator = setup_entry.runtime_data
    await _warm_run_then_stop(hass, coordinator)
    question = coordinator.snapshot()["leftover"]
    assert question and question["bottle"] > 34 and question["bath"] > 42
    assert hass_storage[f"{DOMAIN}.{setup_entry.entry_id}"]["data"]["prefs"]["leftover"]["bath"] == 43.0

    await hass.services.async_call(DOMAIN, "start", {"bottle": "new"}, blocking=True)
    cfg = coordinator.run.cfg
    assert cfg.start_bath > 42  # the water is still warm
    assert cfg.start_bottle == cfg.room  # but the bottle is a new one
    assert coordinator.snapshot()["leftover"] is None  # no question during a run


async def test_restart_same_bottle_and_without_answer(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    await _warm_run_then_stop(hass, coordinator)
    await hass.services.async_call(DOMAIN, "start", {"bottle": "same"}, blocking=True)
    assert coordinator.run.cfg.start_bottle > 34
    await _warm_run_then_stop(hass, coordinator)
    await hass.services.async_call(DOMAIN, "start", {}, blocking=True)  # button, automation
    assert coordinator.run.cfg.start_bottle > 34  # never heat a warm bottle as if it were cold


async def test_leftover_fades_back_to_room(hass: HomeAssistant, setup_entry, plug) -> None:
    coordinator = setup_entry.runtime_data
    await _warm_run_then_stop(hass, coordinator)
    coordinator.leftover_at -= timedelta(hours=7)
    assert coordinator.snapshot()["leftover"] is None
    await hass.services.async_call(DOMAIN, "start", {}, blocking=True)
    cfg = coordinator.run.cfg
    assert cfg.start_bath == cfg.room and cfg.start_bottle == cfg.room


async def test_bottle_starts_at_bath_probe_temperature(hass: HomeAssistant, setup_entry, plug) -> None:
    """A bottle not from the fridge has been waiting in the bath, not in the room."""
    coordinator = setup_entry.runtime_data
    coordinator._start_probe = None
    coordinator.fridge = False
    coordinator._start_bottle = None
    assert coordinator._run_config(room=22.8, bath=20.3).start_bottle == 22.8  # no probe
    coordinator._start_probe = 20.3
    assert coordinator._run_config(room=22.8, bath=20.3).start_bottle == 20.3
    coordinator.fridge = True
    assert coordinator._run_config(room=22.8, bath=20.3).start_bottle < 10


async def test_older_weeks_are_totals_and_load_on_demand(hass: HomeAssistant, setup_entry, hass_ws_client) -> None:
    coordinator = setup_entry.runtime_data
    old = dt_util.utcnow() - timedelta(days=20)
    feeding_id = await coordinator.async_log_feeding(old, "", 90)
    await coordinator.async_log_feeding(None, "", 60)
    snapshot = coordinator.snapshot()
    assert [e["ml"] for e in snapshot["log"]] == [60]
    (week,) = snapshot["weeks"]
    assert (week["ml"], week["count"]) == (90, 1)

    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/log", "start": week["start"], "end": week["end"]})
    answer = await client.receive_json()
    assert answer["success"] and [e["id"] for e in answer["result"]] == [feeding_id]

    await coordinator.async_update_feeding(feeding_id, ml=100)
    assert coordinator.snapshot()["weeks"][0]["ml"] == 100
    await coordinator.async_delete_feeding(feeding_id)
    assert coordinator.snapshot()["weeks"] == []
