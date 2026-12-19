# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Learning from the optional bath and room thermometers (no Home Assistant dependency).

Without the probes BottlePilot runs on the plug alone. With a probe in the
bath, every run is checked afterwards against what really happened:

* the power-temperature line of the heater (P = a - b * T_bath): the offset a
  differs a little from device to device and makes the plug-only estimate
  better in later runs, also when the probe is gone;
* the heat capacity of the bath, i.e. how much water is in it. It changes
  with every refill and is the largest uncertainty of the model;
* with a room thermometer as well: the heat loss to the room (a small effect).

Learning is careful: a run only counts if it heated long enough and the model
fits it well, every value is kept within bounds, and a single run moves the
learned value only part of the way.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from statistics import median

from .model import RunConfig, ThermalParams, WarmRun

Sample = tuple[float, float | None, bool, float | None]  # dt, power, plug on, bath

BOUNDS = {"p_a": (115.0, 145.0), "c_bath": (500.0, 1500.0), "loss": (0.05, 1.0)}
C_BATH_GRID = [500.0 + 25.0 * i for i in range(41)]
LOSS_GRID = [round(0.05 * i, 2) for i in range(1, 13)] + [0.8, 1.0]  # fine below 0.6: the hold phase is sensitive
MIN_HEAT_PAIRS = 10  # heating samples with a bath reading for the power line
MIN_BATH_RISE = 8.0  # K, below that the heat capacity is not well defined
MAX_FIT_RMS = 1.5  # K, a worse fit means something else went on: ignore the run
MIN_WEIGHT = 0.3  # weight of a new run once several runs were learned


@dataclass(frozen=True)
class Learned:
    p_a: float | None = None
    c_bath: float | None = None
    loss: float | None = None
    runs: int = 0

    def apply(self, params: ThermalParams) -> ThermalParams:
        changes = {k: v for k, v in self.as_dict().items() if k != "runs" and v is not None}
        return replace(params, **changes)

    def as_dict(self) -> dict:
        return {"p_a": self.p_a, "c_bath": self.c_bath, "loss": self.loss, "runs": self.runs}

    @classmethod
    def from_dict(cls, raw: object) -> Learned:
        if not isinstance(raw, dict):
            return cls()

        def num(key: str) -> float | None:
            v = raw.get(key)
            if not isinstance(v, (int, float)):
                return None
            lo, hi = BOUNDS[key]
            return min(hi, max(lo, float(v)))

        runs = raw.get("runs")
        return cls(num("p_a"), num("c_bath"), num("loss"), runs if isinstance(runs, int) else 0)


def _clamp(key: str, v: float) -> float:
    lo, hi = BOUNDS[key]
    return min(hi, max(lo, v))


def fit_power_line(samples: list[Sample], params: ThermalParams) -> float | None:
    """Offset a of P = a - b * T_bath from heating samples with a bath reading."""
    t, on_since, values = 0.0, None, []
    for dt, power, plug_on, bath in samples:
        t += dt
        if not plug_on:
            on_since = None
            continue
        if on_since is None:
            on_since = t - dt
        if t - on_since >= params.p_valid_after and power is not None and power >= 30 and bath is not None:
            values.append(power + params.p_b * bath)
    if len(values) < MIN_HEAT_PAIRS:
        return None
    return _clamp("p_a", median(values))


def _replay_rms(samples: list[Sample], cfg: RunConfig, params: ThermalParams) -> float:
    """Run the physics with the measured power and compare the bath with the probe."""
    run = WarmRun(cfg, params)
    err, n = 0.0, 0
    for dt, power, plug_on, bath in samples:
        run._physics(dt, power if (plug_on and power is not None) else 0.0)
        if bath is not None:
            err += (run.bath - bath) ** 2
            n += 1
    return (err / n) ** 0.5 if n else float("inf")


def fit_bath(
    samples: list[Sample], cfg: RunConfig, params: ThermalParams, with_room: bool
) -> tuple[float, float | None] | None:
    """Heat capacity of the bath (and the loss, with a room thermometer)."""
    baths = [b for *_, b in samples if b is not None]
    if not baths or max(baths) - baths[0] < MIN_BATH_RISE:
        return None
    cfg = replace(cfg, start_bath=baths[0])
    losses = LOSS_GRID if with_room else [params.loss]
    best: tuple[float, float, float] | None = None
    for c in C_BATH_GRID:
        for loss in losses:
            rms = _replay_rms(samples, cfg, replace(params, c_bath=c, loss=loss))
            if best is None or rms < best[0]:
                best = (rms, c, loss)
    if best is None or best[0] > MAX_FIT_RMS:
        return None
    return best[1], (best[2] if with_room else None)


def learn(
    old: Learned,
    samples: list[Sample],
    cfg: RunConfig,
    params: ThermalParams,
    with_room: bool,
) -> Learned:
    """Fold one finished run into what was learned so far.

    params are the defaults the learned values are applied to; the power
    line is fitted first so that the bath fit already uses it.
    """
    if not any(b is not None for *_, b in samples):
        return old
    current = old.apply(params)
    p_a = fit_power_line(samples, current)
    bath = fit_bath(samples, cfg, replace(current, p_a=p_a) if p_a else current, with_room)
    if p_a is None and bath is None:
        return old
    # the first run moves half the way, later ones less, never below MIN_WEIGHT
    w = max(MIN_WEIGHT, 1.0 / (old.runs + 2))

    def mix(key: str, prev: float | None, new: float | None) -> float | None:
        if new is None:
            return prev
        base = prev if prev is not None else getattr(params, key)
        return round(_clamp(key, base + w * (new - base)), 3)

    return Learned(
        p_a=mix("p_a", old.p_a, p_a),
        c_bath=mix("c_bath", old.c_bath, bath[0] if bath else None),
        loss=mix("loss", old.loss, bath[1] if bath else None),
        runs=old.runs + 1,
    )
