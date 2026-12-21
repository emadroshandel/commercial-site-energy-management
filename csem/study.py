"""Connects the model parts: profiles -> dispatch -> economics -> optimisation."""

import numpy as np

from .dispatch import simulate
from .economics import evaluate
from .ev import ev_charging_demand
from .profiles import time_of_use_tariff
from .pso import optimise
from .wind import turbine_output

BATCH = 250  # designs simulated together; keeps memory use below about 300 MB


class Study:
    """One site with one EV scenario.

    Example
    -------
    >>> load, wind = synthetic_site()
    >>> study = Study(load, wind)
    >>> results, flows = study.run(turbines=20, batteries=10)
    """

    def __init__(self, load_kw, wind_speed, cfg=None, ev_seed=1):
        if cfg is None:
            from .config import Config
            cfg = Config()
        self.cfg = cfg
        self.load = np.asarray(load_kw, dtype=float)
        self.ev = ev_charging_demand(cfg.parking, seed=ev_seed)
        self.demand = self.load + self.ev
        self.unit_wind = turbine_output(wind_speed, cfg.wind)
        self.buy, self.sell = time_of_use_tariff(cfg.grid)

    def _simulate(self, turbines, batteries):
        flows = simulate(turbines, batteries, self.demand, self.unit_wind,
                         self.cfg.battery, self.cfg.grid)
        results = evaluate(turbines, batteries, flows, self.demand,
                           self.buy, self.sell, self.cfg)
        return results, flows

    def run(self, turbines, batteries):
        """Evaluate one design. Returns (results, hourly flows)."""
        results, flows = self._simulate(turbines, batteries)
        return ({name: float(value[0]) for name, value in results.items()},
                {name: value[:, 0] for name, value in flows.items()})

    def cost_of_energy(self, designs):
        """COE in $/kWh for an array of (turbines, batteries) rows."""
        designs = np.asarray(designs)
        batches = np.array_split(designs, max(1, -(-len(designs) // BATCH)))
        return np.concatenate(
            [self._simulate(batch[:, 0], batch[:, 1])[0]["coe"] for batch in batches])

    def optimise(self, seed=1, verbose=False):
        """Find the design with the lowest COE.

        Returns (turbines, batteries, best COE after each generation).
        """
        swarm = self.cfg.swarm
        best, _, history = optimise(
            self.cost_of_energy, (swarm.max_turbines, swarm.max_batteries),
            swarm, seed=seed, verbose=verbose)
        return int(best[0]), int(best[1]), history
