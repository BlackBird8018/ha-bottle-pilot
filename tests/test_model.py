# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Closed-loop simulations: the controller only sees the plug's power."""

import pytest

from conftest import model as m


def simulate(cfg, minutes=40, plant_params=None):
    plant = m.WarmRun(cfg, plant_params or m.ThermalParams())
    ctl = m.WarmRun(cfg)
    plug = True
    events = []
    peak = plant.bottle
    for k in range(int(minutes * 60 / 5)):
        power = m.nuk_power(plant.bath, cfg.knob_cutoff, plant.params) if plug else 0.0
        plant._physics(5, power)
        for e in ctl.tick(5, power, plug):
            events.append((k * 5, e, plant.bottle))
        plug = ctl.want_on
        peak = max(peak, plant.bottle)
        if ctl.phase == m.Phase.DONE:
            break
    return ctl, plant, events, peak


@pytest.mark.parametrize("ml", [30, 60, 90, 120])
@pytest.mark.parametrize("start", [6.0, 21.0])
def test_precise_stays_in_band(ml, start):
    cfg = m.RunConfig(ml=ml, mode=m.Mode.PRECISE, start_bottle=start, start_bath=21, room=21)
    ctl, plant, events, peak = simulate(cfg)
    kinds = [e for _, e, _ in events]
    assert kinds[0] == m.Event.READY
    assert m.Event.HOLD_END in kinds
    assert 36.5 <= events[0][2] <= 38.0
    assert peak <= 38.6
    assert ctl.phase == m.Phase.DONE
    assert ctl.want_on is False


def test_precise_reference_run_90ml():
    """Reference run 17.12.: NUK alone overshot to ~41.5 °C; BottlePilot cuts earlier."""
    cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, start_bottle=21.7, start_bath=21.1, room=21.7)
    ctl, _, events, peak = simulate(cfg)
    assert ctl.cut_at is not None and ctl.cut_at < 4.5 * 60  # NUK alone heated 4.5 min
    assert peak < 39.0


def test_express_is_faster_and_warns():
    base = dict(ml=90, start_bottle=21.0, start_bath=21.0, room=21.0)
    _, _, ev_p, _ = simulate(m.RunConfig(mode=m.Mode.PRECISE, **base))
    _, _, ev_e, _ = simulate(m.RunConfig(mode=m.Mode.EXPRESS, **base))
    assert ev_e[0][1] == m.Event.READY
    assert ev_e[0][0] < ev_p[0][0]
    assert m.Event.OVERHEAT in [e for _, e, _ in ev_e]


def test_estimate_robust_to_wrong_start_bath():
    """Bath estimate converges from the power reading even if the start guess is off."""
    cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, start_bottle=21, start_bath=21, room=21)
    plant_cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, start_bottle=21, start_bath=25, room=21)
    plant = m.WarmRun(plant_cfg)
    ctl = m.WarmRun(cfg)
    plug = True
    for _ in range(int(150 / 5)):
        power = m.nuk_power(plant.bath, cfg.knob_cutoff, plant.params) if plug else 0.0
        plant._physics(5, power)
        ctl.tick(5, power, plug)
        plug = ctl.want_on
    assert abs(ctl.bath - plant.bath) < abs(25 - 21)


def test_nuk_cutoff_is_reference_point():
    cfg = m.RunConfig(ml=90, mode=m.Mode.EXPRESS, express_peak=60, knob_cutoff=49)
    ctl = m.WarmRun(cfg)
    for _ in range(12):
        ctl.tick(5, 100.0, True)
    for _ in range(5):
        ctl.tick(5, 0.0, True)  # NUK thermostat off while the plug is on
    assert ctl.nuk_cut
    # learned from the last power reading, not taken from the configured knob value
    assert ctl.learned_cutoff == pytest.approx(ctl.params.bath_from_power(100.0))
    assert ctl.bath > 60  # set to the learned cut-off, then shares heat with the bottle
    assert ctl.phase == m.Phase.EQUALIZING
    assert ctl.want_on is False


def test_timeout_switches_off():
    cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, max_heat_s=60)
    ctl = m.WarmRun(cfg)
    events = []
    for _ in range(20):
        events += ctl.tick(5, 0.5, True)  # no heating at all (e.g. no water)
    assert m.Event.TIMEOUT in events or ctl.nuk_cut
    assert ctl.want_on is False


def test_eta_is_plausible():
    cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, start_bottle=21, start_bath=21, room=21)
    eta = m.WarmRun(cfg).eta()
    assert eta is not None and 8 * 60 <= eta <= 16 * 60


# Calibration runs of 18 December 2026 (water, probe in the bottle, NUK regulating
# alone): plug power every 10 s from switching on, start temperatures and the
# measured bottle peak and time to 37 °C.
CALIBRATION = {
    60: {
        "bottle": 21.6, "bath": 25.3, "room": 21.5,
        "peak": 51.1, "t37": 363, "power": [
        211.7, 131.3, 121.1, 119.7, 119.0, 118.0, 117.2, 116.6, 115.8, 115.1, 114.4,
        113.8, 113.1, 112.6, 111.8, 111.1, 110.6, 110.0, 109.7, 108.8, 108.3, 107.6,
        106.9, 106.6, 106.0, 105.3, 104.9, 104.3, 103.9, 103.2, 102.8, 102.3, 101.9,
        101.1, 100.6, 100.4]},
    90: {
        "bottle": 21.7, "bath": 20.9, "room": 21.7,
        "peak": 41.0, "t37": 520, "power": [
        333.7, 145.4, 124.1, 120.2, 119.0, 117.8, 116.6, 115.6, 114.4, 113.7, 112.5,
        111.9, 111.4, 111.0, 110.6, 110.1, 109.6, 109.6, 109.2, 109.0, 109.0, 108.5,
        108.2, 107.9, 107.6, 107.0, 106.4]},
    120: {
        "bottle": 23.1, "bath": 23.4, "room": 21.5,
        "peak": 38.9, "t37": 687, "power": [
        198.0, 131.0, 120.9, 118.9, 119.1, 118.1, 116.5, 115.1, 113.9, 112.7, 111.7,
        110.9, 110.6, 110.3, 109.9, 109.3, 109.4, 109.3, 108.8, 108.7, 108.1, 107.9,
        107.6, 107.0]},
}


@pytest.mark.parametrize("ml", sorted(CALIBRATION))
def test_model_matches_calibration_runs(ml):
    run = CALIBRATION[ml]
    cfg = m.RunConfig(ml=ml, start_bottle=run["bottle"], start_bath=run["bath"], room=run["room"])
    plant = m.WarmRun(cfg)
    peak, t37 = plant.bottle, None
    for k in range(int(20 * 60 / 5)):
        i = k // 2
        plant._physics(5, run["power"][i] if i < len(run["power"]) else 0.0)
        peak = max(peak, plant.bottle)
        if t37 is None and plant.bottle >= 37:
            t37 = (k + 1) * 5
    assert peak == pytest.approx(run["peak"], abs=0.8)
    assert t37 == pytest.approx(run["t37"], abs=45)
