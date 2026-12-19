# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Closed-loop simulations: the controller only sees the plug's power."""

import pytest

from conftest import model as m


def simulate(cfg, minutes=60, plant_params=None):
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


def run_until(cfg, until, switch=None, at=None, minutes=60):
    """Closed loop; optionally switch the mode at `at` seconds."""
    plant = m.WarmRun(cfg)
    ctl = m.WarmRun(cfg)
    plug, events, peak = True, [], plant.bottle
    for k in range(int(minutes * 60 / 5)):
        if switch is not None and k * 5 == at:
            events += [(k * 5, e) for e in ctl.set_mode(switch)]
            plug = ctl.want_on
        power = m.nuk_power(plant.bath, cfg.knob_cutoff, plant.params) if plug else 0.0
        plant._physics(5, power)
        events += [(k * 5, e) for e in ctl.tick(5, power, plug)]
        plug = ctl.want_on
        peak = max(peak, plant.bottle)
        if until(ctl, k * 5):
            break
    return ctl, plant, events, peak


BASE = dict(ml=90, start_bottle=21.0, start_bath=21.0, room=21.0)


def ready_time(events):
    return next(t for t, e in events if e == m.Event.READY)


def test_switch_to_express_while_heating_is_faster():
    _, _, ev_p, _ = run_until(m.RunConfig(mode=m.Mode.PRECISE, **BASE), lambda c, t: c.ready_at is not None)
    ctl, _, ev_s, _ = run_until(
        m.RunConfig(mode=m.Mode.PRECISE, **BASE), lambda c, t: c.ready_at is not None,
        switch=m.Mode.EXPRESS, at=60,
    )
    assert ctl.cfg.mode == m.Mode.EXPRESS
    assert ctl.phase == m.Phase.READY
    assert ready_time(ev_s) < ready_time(ev_p)


def test_switch_to_express_after_precise_cut_heats_again():
    cfg = m.RunConfig(mode=m.Mode.PRECISE, **BASE)
    probe, *_ = run_until(cfg, lambda c, t: c.phase == m.Phase.EQUALIZING)
    cut = int(probe.t)
    _, _, ev_p, _ = run_until(cfg, lambda c, t: c.ready_at is not None)
    ctl, _, ev_s, _ = run_until(
        cfg, lambda c, t: c.ready_at is not None, switch=m.Mode.EXPRESS, at=cut + 30
    )
    assert ctl.cut_at > cut  # heater was switched on again
    assert ready_time(ev_s) < ready_time(ev_p)
    assert [e for _, e in ev_s].count(m.Event.READY) == 1


def test_switch_to_express_while_kept_warm_says_take_out():
    cfg = m.RunConfig(mode=m.Mode.PRECISE, **BASE)
    probe, *_ = run_until(cfg, lambda c, t: c.ready_at is not None)
    at = int(probe.t) + 60
    ctl, _, ev, _ = run_until(cfg, lambda c, t: t >= at + 5, switch=m.Mode.EXPRESS, at=at)
    # one push for "ready" (precise), one for "take out" (express)
    assert [e for _, e in ev].count(m.Event.READY) == 2
    assert ctl.phase == m.Phase.READY
    assert ctl.want_on is False


def test_switch_back_to_precise_keeps_warm():
    cfg = m.RunConfig(mode=m.Mode.EXPRESS, **BASE)
    ctl, *_ = run_until(cfg, lambda c, t: c.phase == m.Phase.READY)
    assert ctl.set_mode(m.Mode.PRECISE) == []
    assert ctl.phase == m.Phase.HOLDING


def _hold_pulses(ctl_cfg, plant_params, minutes=60):
    """Closed loop with a bath probe that lags like the real one (about 20 s)."""
    plant = m.WarmRun(ctl_cfg, plant_params)
    ctl = m.WarmRun(ctl_cfg, plant_params)
    plug, probe, starts, bottles = True, ctl_cfg.start_bath, [], []
    for k in range(int(minutes * 60 / 5)):
        power = m.nuk_power(plant.bath, ctl_cfg.knob_cutoff, plant.params) if plug else 0.0
        plant._physics(5, power)
        probe += (plant.bath - probe) * 0.22
        ctl.tick(5, power, plug, round(probe, 1))
        if ctl.want_on and not plug and ctl.phase == m.Phase.HOLDING:
            starts.append(k * 5)
        plug = ctl.want_on
        if starts:  # after the first pulse: the overshoot of heating up is not the hold's
            bottles.append(plant.bottle)
        if ctl.phase == m.Phase.DONE:
            break
    return starts, bottles


@pytest.mark.parametrize("ml", [30, 90])
def test_hold_waits_for_the_plate_heat(ml):
    """19.12.: two pulses 60 s apart drove the bath to 43 °C and the bottle to about 40 °C."""
    cfg = m.RunConfig(ml=ml, mode=m.Mode.PRECISE, start_bottle=22, start_bath=22, room=22, target=38)
    plant = m.ThermalParams(p_a=130.4, c_bath=760, loss=0.2, plate_tau=60)
    starts, bottles = _hold_pulses(cfg, plant)
    assert starts, "keeping warm needs pulses"
    assert all(b - a >= cfg.pulse_gap_s for a, b in zip(starts, starts[1:]))
    assert max(bottles) <= 39.0
    assert min(bottles) >= 37.3


def test_leftover_cools_like_the_measured_night():
    """19.12. 04:20-06:00: the bath cooled with a time constant of about 55-60 min.

    That was without the bottle; with the bottle left in the model cools more
    slowly. The estimate may err warm (the next run heats less), never cold.
    """
    params = m.ThermalParams(c_bath=760, loss=0.2)
    lo = m.Leftover(bath=33.1, bottle=33.1, plate=0.0, ml=90)
    later = lo.cooled(100 * 60, room=23.1, params=params)
    assert 24.7 <= later.bath <= 27.5  # measured 24.7 after 100 min
    assert later.matters(23.1)
    assert not lo.cooled(6 * 3600, room=23.1, params=params).matters(23.1)


def _restart(leftover_known):
    """Plant still warm from a run that was just stopped; the controller only sees the plug."""
    true = m.ThermalParams(p_a=130.4, c_bath=760, loss=0.2)
    cfg_plant = m.RunConfig(ml=90, start_bath=43.0, start_bottle=33.0, room=22)
    plant = m.WarmRun(cfg_plant, true)
    if leftover_known:
        cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, start_bath=43.0, start_bottle=33.0, room=22, target=38)
    else:
        cfg = m.RunConfig(ml=90, mode=m.Mode.PRECISE, start_bath=22, start_bottle=22, room=22, target=38)
    ctl = m.WarmRun(cfg, true)
    plug, peak = True, plant.bottle
    for _ in range(int(40 * 60 / 5)):
        power = m.nuk_power(plant.bath, cfg.knob_cutoff, true) if plug else 0.0
        plant._physics(5, power)
        ctl.tick(5, power, plug)
        plug = ctl.want_on
        peak = max(peak, plant.bottle)
    return peak


def test_restart_from_the_warm_bath():
    """Stopped and started again at once (18.12. 20:45): without the leftover the bottle got far too hot."""
    assert _restart(leftover_known=False) > 42.0
    assert _restart(leftover_known=True) < 39.5
