"""Example 2: find the design with the lowest cost of energy.

Run with a small swarm (seconds):      python examples/02_optimal_sizing.py
Run with the swarm size of the paper:  python examples/02_optimal_sizing.py --paper
"""

import sys

from plotting import COLORS, plt, print_results, save  # sets the import path

import numpy as np

from csem import Config, Study, synthetic_site

cfg = Config()
if "--paper" not in sys.argv:
    cfg.swarm.particles = 60
    cfg.swarm.generations = 40

load, wind = synthetic_site()
study = Study(load, wind, cfg)

turbines, batteries, history = study.optimise()
results, _ = study.run(turbines, batteries)
baseline, _ = study.run(0, 0)

print(f"Best design: {turbines} kW wind, {batteries} kWh battery")
print_results(results)
print("\nWithout wind and battery")
print_results(baseline)
reduction = 1 - results["import_kwh"] / baseline["import_kwh"]
print(f"\nGrid import is reduced by {100 * reduction:.0f} %")

# --- Figure: search progress and the cost surface ---------------------------
# The problem has only two variables, so a coarse map shows the whole surface
# and confirms that the swarm stopped in the right place.
turbine_axis = np.arange(0, cfg.swarm.max_turbines + 1, 5)
battery_axis = np.arange(0, cfg.swarm.max_batteries + 1, 10)
mesh_t, mesh_b = np.meshgrid(turbine_axis, battery_axis)
surface = study.cost_of_energy(np.column_stack([mesh_t.ravel(), mesh_b.ravel()]))
surface = 100 * surface.reshape(mesh_t.shape)

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))
left.plot(100 * history, color=COLORS["wind"])
left.set(title="Best cost found by the swarm", xlabel="Generation",
         ylabel="Cost of energy (cents/kWh)")
left.ticklabel_format(axis="y", useOffset=False)

filled = right.contourf(mesh_t, mesh_b, surface, levels=12, cmap="Blues")
right.plot(turbines, batteries, "o", markersize=10, color=COLORS["import"],
           markeredgecolor="white", markeredgewidth=2, clip_on=False, zorder=5)
right.annotate("best design", (turbines, batteries), xytext=(8, 10),
               textcoords="offset points")
right.set(title="Cost of energy (cents/kWh)", xlabel="Wind turbines (kW)",
          ylabel="Battery (kWh)")
right.grid(False)
fig.colorbar(filled, ax=right)
fig.tight_layout()
save(fig, "optimal_sizing.png")
