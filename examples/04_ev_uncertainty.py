"""Example 4: how much do the uncertain EVs change the answer?

The number of EVs, their arrival and departure hours and their state of charge
are random. This example repeats the sizing for 20 random EV years, and for
three sizes of the EV fleet. It takes about one minute.
"""

from plotting import COLORS, plt, save  # sets the import path

import numpy as np

from csem import Config, Study, synthetic_site

FLEETS = {  # label: EVs per day as (mean, std, low, high)
    "5 EVs": (5, 1, 4, 7),
    "10 EVs": (10, 2, 7, 13),
    "15 EVs": (15, 2, 11, 19),
}
SCENARIOS = 20

load, wind = synthetic_site()
turbines = {label: [] for label in FLEETS}

for label, count in FLEETS.items():
    costs = []
    for seed in range(SCENARIOS):
        cfg = Config()
        cfg.parking.count = count
        cfg.swarm.particles, cfg.swarm.generations = 40, 30
        study = Study(load, wind, cfg, ev_seed=seed)
        best_turbines, _, history = study.optimise(seed=seed)
        turbines[label].append(best_turbines)
        costs.append(100 * history[-1])
    print(f"{label:>7}: wind {min(turbines[label])} to {max(turbines[label])} kW, "
          f"cost of energy {np.mean(costs):.2f} +/- {np.std(costs):.2f} cents/kWh")

rng = np.random.default_rng(0)
fig, axis = plt.subplots(figsize=(7, 3.4))
for row, label in enumerate(FLEETS):
    jitter = row + rng.uniform(-0.15, 0.15, SCENARIOS)
    axis.scatter(turbines[label], jitter, s=55, color=COLORS["wind"],
                 edgecolor="white", linewidth=1)
axis.set(yticks=range(len(FLEETS)), yticklabels=FLEETS, ylim=(-0.5, 2.5),
         xlabel="Optimal wind capacity (kW)",
         title="Optimal wind capacity in 20 random EV years")
axis.grid(axis="y", visible=False)
fig.tight_layout()
save(fig, "ev_uncertainty.png")
