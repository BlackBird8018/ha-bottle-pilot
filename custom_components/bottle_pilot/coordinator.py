# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Coordinator: runs the warmer, keeps the feeding log and builds the UI state."""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, Event as HassEvent, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    BOTTLE_SAME,
    ACTION_LOG,
    ACTION_START,
    ACTION_STOP,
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
    LOG_KEEP_DAYS,
    MAX_HOLD_MINUTES,
    STORAGE_VERSION,
    MAX_ADOPT_AGE,
    OWN_SWITCH_GRACE,
    SUGGEST_MIN_PROGRESS,
    SUGGESTION_TTL,
    TICK,
)
from .feeding import OPEN_DAYS, Feeding, between, clean_breasts, older_weeks, predict_next, summary
from .learning import Learned, learn
from .model import Event, Leftover, Mode, Phase, RunConfig, ThermalParams, WarmRun
from .texts import text

_LOGGER = logging.getLogger(__name__)

type BottlePilotConfigEntry = ConfigEntry[BottlePilotCoordinator]

LEFTOVER_MAX_AGE = timedelta(hours=6)  # long back at room temperature by then
ASK_BOTTLE_ABOVE_ROOM = 2.0  # K, a bottle this much warmer than the room is worth asking about
PLUG_LOST_AFTER = 30.0  # s without a usable plug reading -> stop
EXTERNAL_OFF_AFTER = 10.0  # s after our last command
ETA_EVERY = 30.0  # s


def parse_volumes(value: str | None) -> list[int]:
    out: list[int] = []
    for part in (value or DEFAULT_VOLUMES).replace(";", ",").split(","):
        try:
            v = int(float(part.strip()))
        except ValueError:
            continue
        if 10 <= v <= 300 and v not in out:
            out.append(v)
    return sorted(out) or [30, 60, 90, 120]


def _float_state(hass: HomeAssistant, entity_id: str | None) -> float | None:
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
        return None
    try:
        return float(state.state)
    except ValueError:
        return None


def _round_5min(t: datetime) -> datetime:
    """Round to the 5-minute grid of the time wheel in the UI."""
    step = 300
    secs = round(t.timestamp() / step) * step
    return datetime.fromtimestamp(secs, tz=t.tzinfo or dt_util.UTC)


class BottlePilotCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Owns the warming run and the feeding log."""

    config_entry: BottlePilotConfigEntry

    def __init__(self, hass: HomeAssistant, entry: BottlePilotConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN)
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}"
        )
        self.feedings: list[Feeding] = []
        self._weeks: tuple[date, list[dict[str, Any]]] | None = None  # cache for the card
        self.volume: int = 90
        self.mode: Mode = Mode.PRECISE
        self.fridge: bool = False
        # bath temperature at the NUK cut-off, learned from the power reading
        self.learned_cutoff: float | None = None
        # model parameters learned from the optional bath and room thermometers
        self.learned = Learned()
        self.run: WarmRun | None = None
        self.last_phase: Phase = Phase.IDLE
        self._run_started: datetime | None = None
        self._last_mono: float | None = None
        self._last_cmd: float = 0.0
        self._plug_lost_since: float | None = None
        self._eta_s: float | None = None
        self._eta_at: float = 0.0
        self._unsub_tick: CALLBACK_TYPE | None = None
        self._prewarm_sent_for: str | None = None
        # set when the plug was switched on by hand and BottlePilot took over
        self.manual: bool = False
        # plug readings of the current run, replayed when its settings change
        self._samples: list[tuple[float, float | None, bool, float | None]] = []
        # feeding offered for the log after the bottle was taken out: (time, ml)
        self.suggestion: tuple[datetime, int] | None = None
        # bath, bottle and plate as the last run left them, and when
        self.leftover: Leftover | None = None
        self.leftover_at: datetime | None = None
        # where the current run started from, kept when its settings change
        self._start_bottle: float | None = None  # None: a new bottle
        # bath probe at the start: the temperature of a bottle waiting in the bath
        self._start_probe: float | None = None
        self._start_plate: float = 0.0

    # ---- configuration -------------------------------------------------
    @property
    def conf(self) -> dict[str, Any]:
        return {**self.config_entry.data, **self.config_entry.options}

    @property
    def nursing(self) -> bool:
        return bool(self.conf.get(CONF_NURSING, True))

    @property
    def volumes(self) -> list[int]:
        return parse_volumes(self.conf.get(CONF_VOLUMES))

    @property
    def params(self) -> ThermalParams:
        return self.learned.apply(ThermalParams())

    @property
    def probes(self) -> dict[str, bool]:
        conf = self.conf
        return {
            "bath": bool(conf.get(CONF_BATH_TEMPERATURE)),
            "room": bool(conf.get(CONF_ROOM_TEMPERATURE)),
        }

    @property
    def language(self) -> str:
        return self.hass.config.language

    # ---- storage -------------------------------------------------------
    async def async_load(self) -> None:
        stored = await self._store.async_load() or {}
        for raw in stored.get("feedings", []):
            t = dt_util.parse_datetime(raw.get("time", ""))
            if t is None:
                continue
            self.feedings.append(
                Feeding(raw["id"], t, clean_breasts(raw.get("breasts")), int(raw.get("ml", 0)))
            )
        prefs = stored.get("prefs", {})
        self.volume = int(prefs.get("volume", 90))
        try:
            self.mode = Mode(prefs.get("mode", Mode.PRECISE))
        except ValueError:
            self.mode = Mode.PRECISE
        self.fridge = bool(prefs.get("fridge", False))
        cutoff = prefs.get("cutoff")
        self.learned_cutoff = float(cutoff) if isinstance(cutoff, (int, float)) else None
        self.learned = Learned.from_dict(prefs.get("learned"))
        self._load_leftover(prefs.get("leftover"))
        if self.volume not in self.volumes:
            self.volume = self.volumes[min(2, len(self.volumes) - 1)]
        if stored.get("running"):
            # HA restarted during a run: never leave the heater on unattended
            await self._async_plug(False)
            await self._async_notify("restart_title", "restart")
            await self._async_save()

    def _dump(self) -> dict[str, Any]:
        return {
            "feedings": [f.as_dict() for f in sorted(self.feedings, key=lambda f: f.time)],
            "prefs": {
                "volume": self.volume,
                "mode": self.mode.value,
                "fridge": self.fridge,
                "cutoff": self.learned_cutoff,
                "learned": self.learned.as_dict(),
                "leftover": self._dump_leftover(),
            },
            "running": self.run is not None,
        }

    def _load_leftover(self, raw: object) -> None:
        if not isinstance(raw, dict):
            return
        at = dt_util.parse_datetime(str(raw.get("at", "")))
        try:
            leftover = Leftover(
                float(raw["bath"]), float(raw["bottle"]), float(raw["plate"]), float(raw["ml"])
            )
        except (KeyError, TypeError, ValueError):
            return
        if at is not None:
            self.leftover, self.leftover_at = leftover, at

    def _dump_leftover(self) -> dict[str, Any] | None:
        if self.leftover is None or self.leftover_at is None:
            return None
        lo = self.leftover
        return {
            "bath": round(lo.bath, 2), "bottle": round(lo.bottle, 2), "plate": round(lo.plate, 1),
            "ml": lo.ml, "at": self.leftover_at.isoformat(),
        }

    async def _async_save(self) -> None:
        self._weeks = None  # entries may have changed
        await self._store.async_save(self._dump())

    async def _async_update_data(self) -> dict[str, Any]:
        return self.snapshot()

    @callback
    def _push(self) -> None:
        self.async_set_updated_data(self.snapshot())

    async def async_shutdown(self) -> None:
        self._stop_ticking()
        await super().async_shutdown()

    # ---- plug ----------------------------------------------------------
    def _plug_state(self) -> tuple[bool | None, float | None]:
        state = self.hass.states.get(self.conf[CONF_SWITCH])
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            plug_on = None
        else:
            plug_on = state.state == STATE_ON
        return plug_on, _float_state(self.hass, self.conf[CONF_POWER])

    async def _async_plug(self, on: bool) -> None:
        entity_id = self.conf[CONF_SWITCH]
        domain = entity_id.split(".", 1)[0]
        self._last_cmd = time.monotonic()
        try:
            await self.hass.services.async_call(
                domain, "turn_on" if on else "turn_off", {"entity_id": entity_id}, blocking=True
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not switch %s: %s", entity_id, err)

    # ---- preferences ---------------------------------------------------
    async def async_set_preferences(
        self, volume: int | None = None, mode: str | None = None, fridge: bool | None = None
    ) -> None:
        if volume is not None:
            self.volume = int(volume)
        if mode is not None:
            self.mode = Mode(mode)
        if fridge is not None:
            self.fridge = bool(fridge)
        run = self.run
        if run is not None and (volume, mode, fridge) != (None, None, None):
            if (volume, fridge) != (None, None):
                self._rebuild_run()
            # a mode change keeps the run and what was measured; only the goal changes
            events = self.run.set_mode(self.mode)
            self._eta_s = self.run.eta()
            self._eta_at = time.monotonic()
            self.last_phase = self.run.phase
            # the new settings may want the heater back on (or off): switch now,
            # so the next tick does not take the plug state for a manual stop
            plug_on, _ = self._plug_state()
            if plug_on is not None and self.run.want_on != plug_on:
                await self._async_plug(self.run.want_on)
            for event in events:
                await self._async_event(event, self.run)
        await self._async_save()
        self._push()

    # ---- warming -------------------------------------------------------
    def _room(self) -> float:
        conf = self.conf
        room = _float_state(self.hass, conf.get(CONF_ROOM_TEMPERATURE))
        return room if room is not None else float(conf.get(CONF_ROOM_DEFAULT, DEFAULT_ROOM))

    def _leftover_now(self, room: float) -> Leftover | None:
        """What is left of the last run's warmth, or None once it is back at room temperature."""
        lo, at = self.leftover, self.leftover_at
        if lo is None or at is None:
            return None
        age = (dt_util.utcnow() - at).total_seconds()
        if age < 0 or age > LEFTOVER_MAX_AGE.total_seconds():
            return None
        lo = lo.cooled(age, room, self.params)
        return lo if lo.matters(room) else None

    def _run_config(
        self, room: float | None = None, bath: float | None = None, bottle: float | None = None
    ) -> RunConfig:
        conf = self.conf
        if room is None:
            room = self._room()
        if bath is None:
            bath = _float_state(self.hass, conf.get(CONF_BATH_TEMPERATURE))
        if bottle is not None:
            start_bottle = bottle  # the same bottle as in the last run, still warm
        elif self.fridge:
            start_bottle = float(conf.get(CONF_FRIDGE_TEMPERATURE, DEFAULT_FRIDGE))
        elif self._start_probe is not None:
            start_bottle = self._start_probe  # it has been waiting in the water bath
        else:
            start_bottle = room
        hold = min(MAX_HOLD_MINUTES, int(conf.get(CONF_HOLD_MINUTES, DEFAULT_HOLD_MINUTES)))
        return RunConfig(
            ml=float(self.volume),
            mode=self.mode,
            start_bottle=start_bottle,
            start_bath=bath if bath is not None else room,
            room=room,
            target=float(conf.get(CONF_TARGET, DEFAULT_TARGET)),
            express_peak=float(conf.get(CONF_EXPRESS_PEAK, DEFAULT_EXPRESS_PEAK)),
            hold_s=hold * 60.0,
            knob_cutoff=(
                self.learned_cutoff
                if self.learned_cutoff is not None
                else float(conf.get(CONF_KNOB_CUTOFF, DEFAULT_KNOB_CUTOFF))
            ),
        )

    def _begin(self, started: datetime, same_bottle: bool | None = None) -> None:
        """Start a run, from the warmth the last run left if it is not gone yet.

        The bath probe wins over the estimate. Whether the bottle is the one
        from the last run only the user knows: the card asks. Without an answer
        (button, automation, plug switched on by hand) it is taken as the same
        bottle, so a warm bottle is never heated as if it were cold; with
        "from the fridge" switched on it is a new one.

        With a bath probe a bottle that is not from the fridge is taken to be as
        warm as the bath: it usually waits in the water for the start. Only a
        bottle the user calls new, put into a still warm bath, is at room
        temperature.
        """
        room = self._room()
        bath = _float_state(self.hass, self.conf.get(CONF_BATH_TEMPERATURE))
        leftover = self._leftover_now(room)
        self._start_bottle, self._start_plate = None, 0.0
        self._start_probe = None if same_bottle is False else bath
        if leftover is not None:
            if bath is None:
                bath = leftover.bath
                self._start_plate = leftover.plate
            if (same_bottle if same_bottle is not None else not self.fridge):
                # the probe also corrects how far the bottle has cooled down with the bath
                self._start_bottle = leftover.bottle + (bath - leftover.bath)
        self.leftover = self.leftover_at = None  # used up; the new run leaves its own
        self.run = WarmRun(self._run_config(room, bath, self._start_bottle), self.params)
        self.run.plate = self._start_plate
        self.last_phase = Phase.HEATING
        self._run_started = started
        self._samples = []
        self._last_mono = time.monotonic()
        self._plug_lost_since = None

    async def _async_running(self) -> None:
        assert self.run is not None
        self._eta_s = self.run.eta()
        self._eta_at = time.monotonic()
        await self._async_save()
        self._stop_ticking()
        self._unsub_tick = async_track_time_interval(self.hass, self._async_tick, TICK)
        self._push()

    async def async_start(
        self,
        volume: int | None = None,
        mode: str | None = None,
        fridge: bool | None = None,
        bottle: str | None = None,
    ) -> None:
        if self.run is not None:
            return
        await self.async_set_preferences(volume, mode, fridge)
        plug_on, _ = self._plug_state()
        if plug_on is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="plug_unavailable"
            )
        self.manual = False
        self.suggestion = None
        self._begin(dt_util.utcnow(), None if bottle is None else bottle == BOTTLE_SAME)
        await self._async_plug(True)
        await self._async_running()

    @callback
    def async_watch_plug(self) -> CALLBACK_TYPE:
        """Take over runs started by switching the plug on by hand."""

        @callback
        def _changed(event: HassEvent[EventStateChangedData]) -> None:
            old, new = event.data["old_state"], event.data["new_state"]
            if old is None or new is None or old.state != "off" or new.state != STATE_ON:
                return
            if self.run is not None or time.monotonic() - self._last_cmd < OWN_SWITCH_GRACE:
                return
            self.hass.async_create_task(self.async_adopt(new.last_changed))

        return async_track_state_change_event(self.hass, [self.conf[CONF_SWITCH]], _changed)

    async def async_adopt(self, since: datetime) -> None:
        """Treat a plug switched on by hand as a run with the current settings."""
        plug_on, _ = self._plug_state()
        if self.run is not None or not plug_on:
            return
        elapsed = (dt_util.utcnow() - since).total_seconds()
        if elapsed > MAX_ADOPT_AGE.total_seconds():
            return
        self.manual = True
        self.suggestion = None
        self._begin(since)
        # catch up on the seconds before we noticed, with the power the heater draws
        run = self.run
        step = TICK.total_seconds()
        while elapsed > 0.5 and run.phase == Phase.HEATING:
            dt = min(step, elapsed)
            sample = (dt, run.params.power_at(run.bath), True, None)
            self._samples.append(sample)
            run.tick(*sample)
            elapsed -= dt
        await self._async_running()

    def _rebuild_run(self) -> None:
        """Settings of a running run changed: replay its readings with the new settings."""
        old = self.run
        if old is None:
            return
        # replay with the mode the readings were taken in; set_mode switches afterwards
        cfg = replace(
            self._run_config(room=old.cfg.room, bath=old.cfg.start_bath, bottle=self._start_bottle),
            mode=old.cfg.mode,
        )
        run = WarmRun(cfg, self.params)
        run.plate = self._start_plate
        for sample in self._samples:
            run.tick(*sample)
        run.sent |= old.sent  # never repeat a notification
        self.run = run
        self.last_phase = run.phase
        self._eta_s = run.eta()
        self._eta_at = time.monotonic()

    async def _async_learn(self, samples: list, cfg: RunConfig) -> None:
        """Compare the finished run with the bath probe and refine the model."""
        before = self.learned
        learned = await self.hass.async_add_executor_job(
            learn, before, samples, cfg, ThermalParams(), self.probes["room"]
        )
        if learned == before or self.learned != before:
            return  # nothing learned, or reset in the meantime
        _LOGGER.debug("Learned from run: %s", learned)
        self.learned = learned
        await self._async_save()
        self._push()

    async def async_reset_learning(self) -> None:
        self.learned = Learned()
        await self._async_save()
        self._push()

    def _stop_ticking(self) -> None:
        if self._unsub_tick:
            self._unsub_tick()
            self._unsub_tick = None

    async def async_stop(
        self,
        final_phase: Phase = Phase.IDLE,
        *,
        by_user: bool = False,
        at: datetime | None = None,
        notify: bool = False,
    ) -> None:
        """End the run. Ended by the user after warming: offer the feeding for the log."""
        run = self.run
        if run is not None and run.learned_cutoff is not None:
            self.learned_cutoff = round(run.learned_cutoff, 1)
        if run is not None:
            # the next run within the next hours starts from this warmth
            self.leftover = Leftover(run.bath, run.bottle, run.plate, run.cfg.ml)
            self.leftover_at = dt_util.utcnow()
        if run is not None and any(b is not None for *_, b in self._samples):
            self.hass.async_create_task(
                self._async_learn(list(self._samples), run.cfg)
            )
        if by_user and run is not None and (
            run.phase in (Phase.EQUALIZING, Phase.READY, Phase.HOLDING)
            or run.progress >= SUGGEST_MIN_PROGRESS
        ):
            self.suggestion = (_round_5min(at or dt_util.utcnow()), int(run.cfg.ml))
            if notify:
                local = dt_util.as_local(self.suggestion[0])
                await self._async_notify(
                    "suggest_title", "suggest", (ACTION_LOG, "action_log"),
                    ml=self.suggestion[1], time=local.strftime("%H:%M"),
                )
        self._stop_ticking()
        self.run = None
        self.manual = False
        self._samples = []
        self.last_phase = final_phase
        self._eta_s = None
        await self._async_plug(False)
        await self._async_save()
        self._push()

    async def _async_tick(self, _now: datetime) -> None:
        run = self.run
        if run is None:
            return
        mono = time.monotonic()
        dt = mono - (self._last_mono or mono)
        self._last_mono = mono
        plug_on, power = self._plug_state()

        if plug_on is None or (plug_on and power is None):
            self._plug_lost_since = self._plug_lost_since or mono
            if mono - self._plug_lost_since >= PLUG_LOST_AFTER:
                await self._async_notify("error_title", "error")
                await self.async_stop()
            return
        self._plug_lost_since = None

        # switched off by hand while we wanted heat: treat as stop
        if run.want_on and not plug_on and mono - self._last_cmd > EXTERNAL_OFF_AFTER:
            state = self.hass.states.get(self.conf[CONF_SWITCH])
            await self.async_stop(by_user=True, at=state.last_changed if state else None, notify=True)
            return

        bath = _float_state(self.hass, self.conf.get(CONF_BATH_TEMPERATURE))
        sample = (dt, power, plug_on, bath)
        self._samples.append(sample)
        events = run.tick(*sample)
        if run.want_on != plug_on:
            await self._async_plug(run.want_on)
        if mono - self._eta_at >= ETA_EVERY:
            self._eta_s = run.eta()
            self._eta_at = mono
        for event in events:
            await self._async_event(event, run)
        if run.phase == Phase.DONE:
            await self.async_stop(Phase.DONE)
            return
        self._push()

    async def _async_event(self, event: Event, run: WarmRun) -> None:
        temp = f"{run.bottle:.0f}"
        ml = int(run.cfg.ml)
        if event == Event.READY and run.cfg.mode == Mode.EXPRESS:
            await self._async_notify(
                "ready_express_title", "ready_express", (ACTION_STOP, "action_taken_out"),
                ml=ml, temp=temp,
            )
        elif event == Event.READY:
            await self._async_notify(
                "ready_precise_title", "ready_precise", (ACTION_STOP, "action_taken_out"),
                ml=ml, temp=temp, hold=int(run.cfg.hold_s / 60),
            )
        elif event == Event.OVERHEAT:
            await self._async_notify(
                "overheat_title", "overheat", (ACTION_STOP, "action_taken_out"), temp=temp
            )
        elif event == Event.HOLD_END:
            await self._async_notify("hold_end_title", "hold_end")
        elif event == Event.TIMEOUT:
            await self._async_notify("timeout_title", "timeout")
        self.hass.bus.async_fire(f"{DOMAIN}_event", {"event": event.value, "bottle": round(run.bottle, 1)})

    # ---- notifications -------------------------------------------------
    async def _async_notify(
        self,
        title_key: str,
        message_key: str,
        action: tuple[str, str] | None = None,
        **kwargs: Any,
    ) -> None:
        targets = self.conf.get(CONF_NOTIFY_TARGETS) or []
        if not targets:
            return
        lang = self.language
        data: dict[str, Any] = {"tag": DOMAIN, "group": DOMAIN}
        if action:
            data["actions"] = [{"action": action[0], "title": text(lang, action[1])}]
        payload = {
            "title": text(lang, title_key),
            "message": text(lang, message_key, **kwargs),
            "data": data,
        }
        for target in targets:
            service = target.split(".", 1)[-1]
            try:
                await self.hass.services.async_call("notify", service, payload)
            except HomeAssistantError as err:
                _LOGGER.warning("Notification via %s failed: %s", target, err)

    async def async_check_prewarm(self, now: datetime) -> None:
        minutes = int(self.conf.get(CONF_PREWARM_MINUTES, DEFAULT_PREWARM_MINUTES))
        if minutes <= 0 or self.run is not None or not self.feedings:
            return
        pred = predict_next(self.feedings, now, dt_util.get_default_time_zone())
        last = max(self.feedings, key=lambda f: f.time)
        if pred is None or self._prewarm_sent_for == last.id:
            return
        if pred.start - timedelta(minutes=minutes) <= now < pred.end:
            self._prewarm_sent_for = last.id
            local = dt_util.as_local(pred.expected)
            await self._async_notify(
                "prewarm_title", "prewarm", (ACTION_START, "action_start"),
                time=local.strftime("%H:%M"),
            )

    # ---- feeding log ---------------------------------------------------
    def _parse_time(self, value: Any) -> datetime:
        if value is None:
            return dt_util.utcnow()
        if isinstance(value, datetime):
            t = value
        else:
            t = dt_util.parse_datetime(str(value))
            if t is None:
                raise ServiceValidationError(
                    translation_domain=DOMAIN, translation_key="invalid_time"
                )
        if t.tzinfo is None:
            t = t.replace(tzinfo=dt_util.get_default_time_zone())
        return dt_util.as_utc(t)

    async def async_log_feeding(
        self, time_: Any = None, breasts: str | None = None, ml: int = 0
    ) -> str:
        feeding = Feeding(
            uuid.uuid4().hex,
            self._parse_time(time_),
            clean_breasts(breasts) if self.nursing else "",
            max(0, int(ml)),
        )
        self.feedings.append(feeding)
        self.suggestion = None  # logged one way or another
        self._trim()
        await self._async_save()
        self._push()
        return feeding.id

    async def async_accept_suggestion(self) -> None:
        if (sug := self._suggestion()) is not None:
            await self.async_log_feeding(sug[0].isoformat(), "", sug[1])

    async def async_dismiss_suggestion(self) -> None:
        self.suggestion = None
        self._push()

    def _suggestion(self) -> tuple[datetime, int] | None:
        if self.suggestion and dt_util.utcnow() - self.suggestion[0] > SUGGESTION_TTL:
            self.suggestion = None
        return self.suggestion

    def _find(self, feeding_id: str) -> int:
        for i, f in enumerate(self.feedings):
            if f.id == feeding_id:
                return i
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="feeding_not_found"
        )

    async def async_update_feeding(
        self,
        feeding_id: str,
        time_: Any = None,
        breasts: str | None = None,
        ml: int | None = None,
    ) -> None:
        i = self._find(feeding_id)
        old = self.feedings[i]
        self.feedings[i] = Feeding(
            old.id,
            self._parse_time(time_) if time_ is not None else old.time,
            clean_breasts(breasts) if breasts is not None else old.breasts,
            max(0, int(ml)) if ml is not None else old.ml,
        )
        await self._async_save()
        self._push()

    async def async_delete_feeding(self, feeding_id: str) -> None:
        del self.feedings[self._find(feeding_id)]
        await self._async_save()
        self._push()

    def _trim(self) -> None:
        since = dt_util.utcnow() - timedelta(days=LOG_KEEP_DAYS)
        self.feedings = [f for f in self.feedings if f.time >= since]

    def log_between(self, first: date, last: date) -> list[dict[str, Any]]:
        """Entries of some days for the card, which only gets the last days by itself."""
        tz = dt_util.get_default_time_zone()
        return [f.as_dict() for f in between(self.feedings, first, last, tz)]

    def _older_weeks(self, today: date) -> list[dict[str, Any]]:
        if self._weeks is None or self._weeks[0] != today:
            self._weeks = (today, older_weeks(self.feedings, today, dt_util.get_default_time_zone()))
        return self._weeks[1]

    # ---- UI state ------------------------------------------------------
    def _at(self, seconds: float | None) -> str | None:
        if seconds is None or self._run_started is None:
            return None
        return (self._run_started + timedelta(seconds=seconds)).isoformat()

    def _leftover_question(self) -> dict[str, float] | None:
        room = self._room()
        lo = self._leftover_now(room)
        if lo is None or lo.bottle - room < ASK_BOTTLE_ABOVE_ROOM:
            return None
        return {"bottle": round(lo.bottle, 1), "bath": round(lo.bath, 1)}

    def snapshot(self) -> dict[str, Any]:
        now = dt_util.utcnow()
        tz = dt_util.get_default_time_zone()
        plug_on, power = self._plug_state()
        run = self.run
        warmer: dict[str, Any] = {
            "running": run is not None,
            "phase": run.phase.value if run else self.last_phase.value,
            "power": power,
            "plug_available": plug_on is not None,
        }
        if run is not None:
            warmer.update(
                ml=int(run.cfg.ml),
                mode=run.cfg.mode.value,
                manual=self.manual,
                bottle=round(run.bottle, 1),
                bath=round(run.bath, 1),
                progress=round(run.progress, 3),
                target=run.ready_temperature,
                started=self._run_started.isoformat() if self._run_started else None,
                eta=self._at(run.t + self._eta_s) if self._eta_s is not None else None,
                ready_at=self._at(run.ready_at),
                done_at=self._at(run.ready_at + run.cfg.hold_s) if run.ready_at is not None else None,
            )
        today = now.astimezone(tz).date()
        return {
            "nursing": self.nursing,
            "volumes": self.volumes,
            "volume": self.volume,
            "mode": self.mode.value,
            "fridge": self.fridge,
            "warmer": warmer,
            # still warm from the last run: the card asks whether it is the same bottle
            "leftover": self._leftover_question() if run is None else None,
            "learning": {"probes": self.probes, **self.learned.as_dict()},
            "suggestion": (
                {"time": sug[0].isoformat(), "ml": sug[1]} if (sug := self._suggestion()) else None
            ),
            # today and the open days one by one, older weeks as totals (loaded when opened)
            "log": self.log_between(today - timedelta(days=OPEN_DAYS), date.max),
            "weeks": self._older_weeks(today),
            "stats": summary(self.feedings, now, tz, self.nursing),
        }
