"""Checks of the physics, the economics and the optimiser. Run: python -m pytest"""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from csem import Config, Study, load_site_csv, synthetic_site, turbine_output
from csem.economics import annuity_factor, component_npc


@pytest.fixture(scope="module")
def study():
    cfg = Config()
    cfg.swarm.particles, cfg.swarm.generations = 60, 40
    return Study(*synthetic_site(), cfg)


def test_power_curve():
    turbine = Config().wind
    power = turbine_output([0, 2.9, 5.5, 8, 20, 20.1], turbine)
    assert power == pytest.approx([0, 0, 0.9 * 0.125, 0.9, 0.9, 0])


@pytest.mark.parametrize("design", [(0, 0), (40, 20), (150, 150), (0, 10)])
def test_energy_balance_in_every_hour(study, design):
    _, f = study.run(*design)
    supply = f["wind"] + f["import"] + f["discharge"]
    use = study.demand + f["charge"] + f["export"] + f["dump"]
    assert supply == pytest.approx(use)
    for name in ("import", "export", "dump", "charge", "discharge"):
        assert f[name].min() >= -1e-9


def test_battery_limits_and_losses(study):
    battery, units = study.cfg.battery, 20
    _, f = study.run(80, units)
    assert f["soc"].min() >= battery.soc_min - 1e-9
    assert f["soc"].max() <= battery.soc_max + 1e-9
    assert max(f["charge"].max(), f["discharge"].max()) <= units * battery.power_kw + 1e-9
    # Energy still in the battery + energy delivered = energy charged, with losses.
    eta = np.sqrt(battery.round_trip_efficiency)
    change = (f["soc"][-1] - battery.soc_start) * units * battery.energy_kwh
    assert change == pytest.approx(f["charge"].sum() * eta - f["discharge"].sum() / eta)


def test_export_limit(study):
    _, f = study.run(150, 0)
    assert f["export"].max() == pytest.approx(study.cfg.grid.export_limit_kw)
    assert f["dump"].max() > 0


def test_ev_charging_only_while_parked(study):
    by_hour = study.ev.reshape(-1, 24).sum(axis=0)
    assert by_hour[:7].sum() == 0 and by_hour[18:].sum() == 0
    assert study.ev.max() <= 7 * study.cfg.parking.charger_kw


def test_economics_by_hand(study):
    assert annuity_factor(0.08, 20) == pytest.approx(9.81815, abs=1e-5)
    # One replacement in year 10; the one in year 20 is not needed.
    npc = component_npc(3000, 300, 50, 10, study.cfg.economics)
    assert npc == pytest.approx(3000 + 300 / 1.08**10 + 50 * 9.81815, abs=0.01)
    # Without components the cost of energy is the average purchase price.
    results, _ = study.run(0, 0)
    average_price = (study.buy @ study.demand) / study.demand.sum()
    assert results["coe"] == pytest.approx(average_price)


def test_optimiser_matches_full_search(study):
    turbines, batteries, _ = study.optimise()
    grid = np.array([(t, b) for t in range(0, 151) for b in range(0, 31)])
    best = study.cost_of_energy(grid).min()
    assert study.cost_of_energy([(turbines, batteries)])[0] == pytest.approx(best, rel=1e-4)


def test_example_csv_loads():
    path = Path(__file__).resolve().parents[1] / "data" / "example_site.csv"
    load, wind = load_site_csv(path)
    assert load.min() > 0 and wind.min() >= 0
