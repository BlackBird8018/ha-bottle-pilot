# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Thermal model and control of one warming run (no Home Assistant dependency).

Three nodes: heater plate, water bath and bottle. During operation only the
plug's power reading is needed:

* the heating element doubles as a thermometer: while it heats, its power
  falls with the bath temperature (P = a - b * T_bath);
* when the NUK's own thermostat cuts out although the plug is on, the bath is
  at the known cut-off temperature of the knob setting;
* in between, an energy balance carries the estimate.

The default parameters come from the reference measurements of December 2026
(90 ml, knob on "Babyflasche"). They are preliminary until the calibration
runs with 30/60/120 ml and fridge-cold bottles are done.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field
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
    """Physical parameters (preliminary, from the 90 ml reference run)."""

    c_bath: float = 1000.0  # J/K, about 240 g of water
    bottle_c_base: float = 60.0  # J/K, bottle and teat ring
    ua_90ml: float = 1.15  # W/K bath -> bottle at 90 ml (tau ~ 380 s)
    loss: float = 0.1  # W/K bath -> room
    plate_j: float = 1500.0  # J stored in the plate while heating (after-heat)
    plate_tau: float = 40.0  # s
    p_a: float = 130.1  # W, P = a - b * T_bath while heating
    p_b: float = 0.474  # W/K
    p_valid_after: float = 40.0  # s after switching on (inrush)
    p_gain: float = 0.02  # 1/s, how fast the power reading corrects the estimate
    nuk_off_w: float = 5.0  # below this the NUK thermostat is off
    nuk_off_after: float = 15.0  # s

    def bottle_c(self, ml: float) -> float:
        return WATER_J_PER_ML_K * ml + self.bottle_c_base

    def ua(self, ml: float) -> float:
        # contact area grows with the fill height; scaled from the 90 ml run
        return self.ua_90ml * (max(ml, 10.0) / 90.0) ** (2.0 / 3.0)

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
    hold_s: float = 20 * 60
    knob_cutoff: float = 49.0
    max_heat_s: float = 15 * 60
    max_bath: float = 70.0
    pulse_s: float = 20.0
    pulse_gap_s: float = 60.0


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
            if sim.phase == Phase.HEATING and sim.bath < sim.cfg.knob_cutoff:
                heater = sim.params.power_at(sim.bath)
            sim._physics(step, heater)
            sim.t += step
            if sim.phase == Phase.HEATING and i % 6 == 5 and sim._should_cut():
                sim.phase = Phase.EQUALIZING
        return None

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
                self.low_power_since = None
            elif power < p.nuk_off_w and heating_for >= p.p_valid_after:
                if self.low_power_since is None:
                    self.low_power_since = self.t
                elif self.t - self.low_power_since >= p.nuk_off_after and not self.nuk_cut:
                    # NUK thermostat cut out: bath is at the knob's cut-off point
                    self.nuk_cut = True
                    self.bath = max(self.bath, cfg.knob_cutoff)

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

        if self.phase in (Phase.EQUALIZING, Phase.READY, Phase.DONE):
            self.want_on = False
        return [e for e in events if e is not None]

    def _cut(self) -> None:
        self.want_on = False
        self.cut_at = self.t
        self.phase = Phase.EQUALIZING

    def _hold(self) -> None:
        """Short heating pulses keep the bath just above the target."""
        cfg = self.cfg
        if self.pulse_until is not None:
            if self.t >= self.pulse_until:
                self.pulse_until = None
                self.want_on = False
            return
        self.want_on = False
        gap_ok = self.last_pulse is None or self.t - self.last_pulse >= cfg.pulse_gap_s
        if gap_ok and self.bath < cfg.target + 0.2 and self.bottle < cfg.target:
            self.want_on = True
            self.last_pulse = self.t
            self.pulse_until = self.t + cfg.pulse_s

    def _once(self, event: Event) -> Event | None:
        if event.value in self.sent:
            return None
        self.sent.add(event.value)
        return event


def nuk_power(bath: float, knob_cutoff: float, params: ThermalParams) -> float:
    """What the plug would read for a given bath temperature (for simulations)."""
    return params.power_at(bath) if bath < knob_cutoff else 0.0
