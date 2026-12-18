# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Learning from the bath and room thermometers."""

from dataclasses import replace

from conftest import learning as ln

P = ln.ThermalParams()


def record(plant_params, cfg, minutes=25, cut_at=4.5 * 60, probe=True):
    """A run as the coordinator records it: NUK heats, then the plug goes off."""
    plant = ln.WarmRun(cfg, plant_params)
    samples = []
    for k in range(int(minutes * 60 / 5)):
        on = k * 5 < cut_at
        power = plant_params.power_at(plant.bath) if on else 0.0
        if on and k * 5 < 20:
            power = 250.0  # inrush, ignored
        plant._physics(5, power)
        samples.append((5.0, power, on, round(plant.bath, 1) if probe else None))
    return samples


CFG = ln.RunConfig(ml=90, start_bottle=21.0, start_bath=21.0, room=21.0)


def test_learns_power_line_and_bath():
    plant = replace(P, p_a=125.0, c_bath=1100.0)
    learned = ln.Learned()
    for _ in range(6):
        learned = ln.learn(learned, record(plant, CFG), CFG, P, with_room=False)
    assert learned.runs == 6
    assert abs(learned.p_a - 125.0) < 1.0
    assert abs(learned.c_bath - 1100.0) < 60
    assert learned.loss is None  # needs a room thermometer
    # and the applied parameters carry it into the next run
    assert learned.apply(P).c_bath == learned.c_bath


def test_room_probe_learns_loss():
    plant = replace(P, loss=0.6)
    learned = ln.learn(ln.Learned(), record(plant, CFG, minutes=35), CFG, P, with_room=True)
    assert learned.loss is not None and learned.loss > P.loss


def test_first_run_moves_only_half_way():
    plant = replace(P, c_bath=1200.0)
    learned = ln.learn(ln.Learned(), record(plant, CFG), CFG, P, with_room=False)
    assert P.c_bath < learned.c_bath < 1200.0


def test_nothing_learned_without_probe_or_heating():
    assert ln.learn(ln.Learned(), record(P, CFG, probe=False), CFG, P, False) == ln.Learned()
    short = record(P, CFG, cut_at=30)
    assert ln.learn(ln.Learned(), short, CFG, P, False) == ln.Learned()


def test_bad_fit_is_ignored():
    samples = record(P, CFG)
    # probe taken out of the bath halfway through
    broken = [(dt, p, on, (b if i < 150 else 21.0)) for i, (dt, p, on, b) in enumerate(samples)]
    learned = ln.learn(ln.Learned(), broken, CFG, P, False)
    assert learned.c_bath is None


def test_stored_values_are_bounded():
    raw = {"p_a": 999, "c_bath": "x", "loss": 0.2, "runs": 3}
    learned = ln.Learned.from_dict(raw)
    assert learned.p_a == ln.BOUNDS["p_a"][1]
    assert learned.c_bath is None and learned.loss == 0.2 and learned.runs == 3
    assert ln.Learned.from_dict(None) == ln.Learned()
