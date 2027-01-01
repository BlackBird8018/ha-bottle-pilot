# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Thermal model and control of one warming run (no Home Assistant dependency).

Three nodes: heater plate, water bath and bottle. During operation only the
plug's power reading is needed:

* the heating element doubles as a thermometer: while it heats, its power
  falls with the bath temperature (P = a - b * T_bath);
* when the NUK's own thermostat cuts out although the plug is on, the last
  power reading before the cut-off tells the bath temperature at that moment.
  The knob position is not reproducible (the same mark gave 49 and 63 °C), so
  the cut-off point is learned in every run instead of being configured;
* in between, an energy balance carries the estimate.

The default parameters are a joint fit of the calibration runs of December
2026 with water and a probe in the bottle (60, 90 and 120 ml). Peak and time to
37 °C of all three runs are met within 0.5 K and 20 s. Runs with 30 ml and
fridge-cold bottles are still missing.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field, replace
from enum import StrEnum

WATER_J_PER_ML_K = 4.18


class Mode(StrEnum):
    EXPRESS = "express"
    PRECISE = "precise"


class Phase(StrEnum):
    IDLE = "idle"
    HEATING = "heating"
    EQUALIZING = "equalizing"
    READY = "ready"  # express: take the bottle out
    HOLDING = "holding"  # precise: at target, kept warm
    DONE = "done"


class Event(StrEnum):
    READY = "ready"
    OVERHEAT = "overheat"
    HOLD_END = "hold_end"
    TIMEOUT = "timeout"


@dataclass(frozen=True)
class ThermalParams:
    """Physical parameters (fit of the 60/90/120 ml calibration runs)."""

    c_bath: float = 890.0  # J/K, about 210 g of water
    bottle_c_base: float = 60.0  # J/K, bottle and teat ring
    ua_90ml: float = 1.02  # W/K bath -> bottle at 90 ml
    ua_exponent: float = 0.2  # UA ~ ml^x: the bottle sits deep in the bath anyway
    loss: float = 0.3  # W/K bath -> room
    plate_j: float = 6600.0  # J stored in heater and plate while heating (after-heat)
    plate_tau: float = 30.0  # s
    p_a: float = 130.1  # W, P = a - b * T_bath while heating
    p_b: float = 0.474  # W/K
    p_valid_after: float = 40.0  # s after switching on (inrush)
    p_gain: float = 0.02  # 1/s, how fast the power reading corrects the estimate
    nuk_off_w: float = 5.0  # below this the NUK thermostat is off
    nuk_off_after: float = 15.0  # s

    def bottle_c(self, ml: float) -> float:
        return WATER_J_PER_ML_K * ml + self.bottle_c_base

    def ua(self, ml: float) -> float:
        # contact area grows only a little with the fill height
        return self.ua_90ml * (max(ml, 10.0) / 90.0) ** self.ua_exponent

    def bath_from_power(self, power: float) -> float:
        return (self.p_a - power) / self.p_b

    def power_at(self, bath: float) -> float:
        return max(0.0, self.p_a - self.p_b * bath)


@dataclass(frozen=True)
class RunConfig:
    ml: float = 90.0
    mode: Mode = Mode.PRECISE
    start_bottle: float = 21.0
    start_bath: float = 21.0
    room: float = 21.0
    target: float = 37.5
    ready_band: float = 0.5  # precise: ready from target - band
    precise_margin: float = 0.3  # precise: aim the peak slightly above target
    express_ready: float = 37.0
    express_peak: float = 45.0  # express: bottle would end up here if left in
    overheat: float = 40.0
    hold_s: float = 40 * 60
    knob_cutoff: float = 49.0  # first guess; replaced by the learned value
    max_heat_s: float = 15 * 60
    max_bath: float = 70.0
    pulse_s: float = 20.0
    # the bath keeps rising for 1-2 min after a pulse (plate, probe): wait for it
    pulse_gap_s: float = 150.0
    hold_below: float = 0.5  # K, pulse once the bath incl. plate heat is this far below target
    max_equalize_s: float = 30 * 60  # give up when the bottle is still not ready this long after the cut


@dataclass
class WarmRun:
    """State of one run. Call tick() regularly with the plug readings."""

    cfg: RunConfig
    params: ThermalParams = field(default_factory=ThermalParams)
    t: float = 0.0
    phase: Phase = Phase.HEATING
    bath: float = 0.0
    bottle: float = 0.0
    plate: float = 0.0  # J currently stored in the plate
    want_on: bool = True
    on_since: float | None = None
    low_power_since: float | None = None
    nuk_cut: bool = False
    last_heat_power: float | None = None
    learned_cutoff: float | None = None  # bath temperature at the NUK cut-off
    cut_at: float | None = None
    ready_at: float | None = None
    last_pulse: float | None = None
    pulse_until: float | None = None
    sent: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        if not self.bath:
            self.bath = self.cfg.start_bath
        if not self.bottle:
            self.bottle = self.cfg.start_bottle

    # ---- physics -------------------------------------------------------
    def _physics(self, dt: float, heater_w: float) -> None:
        """Advance the three nodes by dt seconds with heater_w electrical power."""
        p = self.params
        c_bottle = p.bottle_c(self.cfg.ml)
        ua = p.ua(self.cfg.ml)
        steps = max(1, math.ceil(dt / 5.0))
        h = dt / steps
        for _ in range(steps):
            to_bath = 0.0
            if heater_w > 0:
                # charge the plate first, the rest goes into the bath
                charge = min(max(p.plate_j - self.plate, 0.0), heater_w * h)
                self.plate += charge
                to_bath += heater_w * h - charge
            elif self.plate > 0:
                release = self.plate * (1 - math.exp(-h / p.plate_tau))
                if self.plate < 1:
                    release = self.plate
                self.plate -= release
                to_bath += release
            q_bottle = ua * (self.bath - self.bottle) * h
            q_loss = p.loss * (self.bath - self.cfg.room) * h
            self.bath += (to_bath - q_bottle - q_loss) / p.c_bath
            self.bottle += q_bottle / c_bottle

    # ---- prediction ----------------------------------------------------
    def predicted_peak(self, horizon: float = 30 * 60) -> float:
        """Highest bottle temperature if the heater stays off from now on."""
        sim = copy.deepcopy(self)
        peak = sim.bottle
        step = 5.0
        for _ in range(int(horizon / step)):
            sim._physics(step, 0.0)
            if sim.bottle > peak:
                peak = sim.bottle
            elif sim.bath <= sim.bottle + 0.05:
                break
        return peak

    def eta(self, horizon: float = 45 * 60) -> float | None:
        """Seconds until the bottle reaches its ready temperature (simulated)."""
        if self.phase in (Phase.READY, Phase.HOLDING, Phase.DONE):
            return 0.0
        sim = copy.deepcopy(self)
        sim.sent = set()
        step = 5.0
        for i in range(int(horizon / step)):
            if sim.bottle >= sim.ready_temperature:
                return i * step
            heater = 0.0
            if sim.phase == Phase.EQUALIZING:
                sim._top_up()
            if (sim.phase == Phase.HEATING or sim.want_on) and sim.bath < sim.cutoff:
                heater = sim.params.power_at(sim.bath)
            sim._physics(step, heater)
            sim.t += step
            if sim.phase == Phase.HEATING and i % 6 == 5 and sim._should_cut():
                sim._cut()
        return None

    @property
    def cutoff(self) -> float:
        """Bath temperature at which the NUK thermostat cuts out."""
        if self.learned_cutoff is not None:
            return self.learned_cutoff
        return self.cfg.knob_cutoff

    @property
    def ready_temperature(self) -> float:
        if self.cfg.mode == Mode.EXPRESS:
            return self.cfg.express_ready
        return self.cfg.target - self.cfg.ready_band

    @property
    def progress(self) -> float:
        span = self.ready_temperature - self.cfg.start_bottle
        if span <= 0:
            return 1.0
        return min(1.0, max(0.0, (self.bottle - self.cfg.start_bottle) / span))

    def _should_cut(self) -> bool:
        goal = (
            self.cfg.express_peak
            if self.cfg.mode == Mode.EXPRESS
            else self.cfg.target + self.cfg.precise_margin
        )
        return self.predicted_peak() >= goal

    # ---- control -------------------------------------------------------
    def tick(
        self,
        dt: float,
        power: float | None,
        plug_on: bool,
        bath_measured: float | None = None,
    ) -> list[Event]:
        """Advance by dt seconds. Returns new events; read want_on afterwards."""
        p, cfg = self.params, self.cfg
        events: list[Event] = []
        heater = power if (plug_on and power is not None) else 0.0
        self._physics(dt, heater)
        self.t += dt

        if plug_on and self.on_since is None:
            self.on_since = self.t - dt
        elif not plug_on:
            self.on_since = None
            self.low_power_since = None

        # corrections from measurements
        if bath_measured is not None:
            self.bath = bath_measured
        elif plug_on and power is not None and self.on_since is not None:
            heating_for = self.t - self.on_since
            if power >= 30 and heating_for >= p.p_valid_after:
                measured = p.bath_from_power(power)
                k = min(1.0, p.p_gain * dt)
                self.bath += k * (measured - self.bath)
                self.last_heat_power = power
                self.low_power_since = None
            elif power < p.nuk_off_w and heating_for >= p.p_valid_after:
                if self.low_power_since is None:
                    self.low_power_since = self.t
                elif self.t - self.low_power_since >= p.nuk_off_after and not self.nuk_cut:
                    # NUK thermostat cut out: the last power reading tells
                    # the bath temperature at the cut-off point
                    self.nuk_cut = True
                    if self.last_heat_power is not None:
                        self.learned_cutoff = p.bath_from_power(self.last_heat_power)
                    self.bath = max(self.bath, self.cutoff)

        if self.phase == Phase.HEATING:
            if self._should_cut() or self.nuk_cut:
                self._cut()
            elif self.t >= cfg.max_heat_s or self.bath >= cfg.max_bath:
                self._cut()
                events.append(self._once(Event.TIMEOUT))
        elif self.phase == Phase.EQUALIZING:
            if self.bottle >= self.ready_temperature:
                self.ready_at = self.t
                self.phase = Phase.READY if cfg.mode == Mode.EXPRESS else Phase.HOLDING
                events.append(self._once(Event.READY))
            elif self.cut_at is not None and self.t - self.cut_at >= cfg.max_equalize_s:
                self.phase = Phase.DONE
                events.append(self._once(Event.TIMEOUT))
            else:
                self._top_up()
        elif self.phase == Phase.READY:
            if self.bottle >= cfg.overheat:
                events.append(self._once(Event.OVERHEAT))
            if self.t - (self.ready_at or self.t) >= cfg.hold_s:
                self.phase = Phase.DONE
                events.append(self._once(Event.HOLD_END))
        elif self.phase == Phase.HOLDING:
            self._hold()
            if self.t - (self.ready_at or self.t) >= cfg.hold_s:
                self.phase = Phase.DONE
                self.want_on = False
                events.append(self._once(Event.HOLD_END))

        if self.phase in (Phase.READY, Phase.DONE):
            self.want_on = False
        return [e for e in events if e is not None]

    def set_mode(self, mode: Mode) -> list[Event]:
        """Switch the mode during a run, keeping everything measured so far.

        Precise -> Express (the baby is already crying): a run still heating
        just heats on to the higher express goal; a run already equalizing
        switches the heater on again unless the NUK thermostat has cut out; a
        bottle already being kept warm is ready to take out right away.
        Express -> Precise: a bottle ready to take out is kept warm instead.
        """
        if mode == self.cfg.mode or self.phase == Phase.DONE:
            return []
        self.cfg = replace(self.cfg, mode=mode)
        events: list[Event | None] = []
        if mode == Mode.EXPRESS:
            if self.phase in (Phase.HOLDING, Phase.EQUALIZING) and self.bottle >= self.ready_temperature:
                self.phase = Phase.READY
                self.ready_at = self.ready_at if self.ready_at is not None else self.t
                self.pulse_until = None
                self.want_on = False
                events.append(self._once(Event.READY))
            elif self.phase == Phase.HOLDING:
                # kept warm just below 37 °C: carry on as express
                self.phase = Phase.EQUALIZING
                self.ready_at = None
                self.pulse_until = None
            if self.phase == Phase.EQUALIZING and not self.nuk_cut and not self._should_cut():
                self.phase = Phase.HEATING
                self.cut_at = None
                self.pulse_until = None
                self.want_on = True
        elif self.phase == Phase.READY:
            self.phase = Phase.HOLDING
        return [e for e in events if e is not None]

    def _cut(self) -> None:
        self.want_on = False
        self.cut_at = self.t
        self.phase = Phase.EQUALIZING

    def _pulse_running(self) -> bool:
        """Keep a running heating pulse going, or switch the heater off."""
        if self.pulse_until is not None and self.t < self.pulse_until:
            return True
        self.pulse_until = None
        self.want_on = False
        return False

    def _start_pulse(self) -> None:
        self.want_on = True
        self.last_pulse = self.t
        self.pulse_until = self.t + self.cfg.pulse_s

    def _top_up(self) -> None:
        """Heat a little more when the remaining warmth will not make the bottle ready.

        The heater is cut on a prediction. If that was too optimistic the bath
        cools down below the bottle and the bottle never gets ready (1.1.2027:
        bottle stuck at 37.1 °C with 37.5 °C needed, heater off for good).
        """
        if self._pulse_running() or Event.TIMEOUT.value in self.sent:
            return
        since = max(self.cut_at or 0.0, self.last_pulse or 0.0)
        if (
            self.t - since >= self.cfg.pulse_gap_s
            and self.bath < self.cfg.max_bath
            and self.predicted_peak() < self.ready_temperature + 0.1
        ):
            self._start_pulse()

    def _hold(self) -> None:
        """Short heating pulses keep the bath around the target.

        The heat of a pulse reaches the bath only over the next one to two
        minutes, so the heat still stored in the plate counts as bath heat
        already; otherwise a second pulse follows too early (seen in the runs of
        December 19: bath up to 43 °C, bottle up to 40 °C).
        """
        cfg = self.cfg
        if self._pulse_running():
            return
        gap_ok = self.last_pulse is None or self.t - self.last_pulse >= cfg.pulse_gap_s
        bath = self.bath + self.plate / self.params.c_bath
        if gap_ok and bath < cfg.target - cfg.hold_below and self.bottle < cfg.target:
            self._start_pulse()

    def _once(self, event: Event) -> Event | None:
        # "ready" means something else per mode (take out / kept warm): one push each
        key = f"{event.value}:{self.cfg.mode.value}" if event == Event.READY else event.value
        if key in self.sent:
            return None
        self.sent.add(key)
        return event


@dataclass(frozen=True)
class Leftover:
    """Bath, bottle and plate as a run left them, to start the next run from."""

    bath: float
    bottle: float
    plate: float
    ml: float

    def cooled(self, seconds: float, room: float, params: ThermalParams) -> Leftover:
        """The same water after resting `seconds` with the heater off.

        The model cools the bath with c_bath / loss (about an hour). Measured
        cooling is a little faster in the first minutes (open hot water), so this
        errs on the warm side: the next run then heats a little less, never more.
        """
        run = WarmRun(
            RunConfig(ml=self.ml, start_bath=self.bath, start_bottle=self.bottle, room=room), params
        )
        run.plate = self.plate
        run._physics(max(0.0, min(seconds, 12 * 3600.0)), 0.0)
        return Leftover(run.bath, run.bottle, run.plate, self.ml)

    def matters(self, room: float) -> bool:
        """Still noticeably warmer than the room (otherwise start from scratch)."""
        return self.bath - room >= LEFTOVER_MIN_K or self.bottle - room >= LEFTOVER_MIN_K


LEFTOVER_MIN_K = 0.5


def nuk_power(bath: float, knob_cutoff: float, params: ThermalParams) -> float:
    """What the plug would read for a given bath temperature (for simulations)."""
    return params.power_at(bath) if bath < knob_cutoff else 0.0
