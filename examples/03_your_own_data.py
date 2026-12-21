"""Example 3: size the system for your own site.

    python examples/03_your_own_data.py path/to/your_site.csv

The CSV file needs 8760 hourly rows, starting at midnight on 1 January, with
the columns `load_kw` and `wind_speed` (m/s at hub height). Without a path, the
artificial file data/example_site.csv is used.
"""

import sys

from plotting import ROOT, print_results  # sets the import path

from csem import Config, Study, load_site_csv

path = sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "example_site.csv"
load, wind = load_site_csv(path)

# Every input can be changed here. All of them are listed in csem/config.py.
cfg = Config()
cfg.grid.off_peak_price = 0.25          # $/kWh
cfg.grid.peak_price = 0.45              # $/kWh
cfg.wind.capital_per_kw = 2500.0        # $/kW
cfg.parking.count = (10, 2, 6, 14)      # EVs per day: mean, std, low, high
cfg.swarm.particles = 60
cfg.swarm.generations = 40

study = Study(load, wind, cfg)
turbines, batteries, _ = study.optimise()
results, _ = study.run(turbines, batteries)

print(f"Best design: {turbines} kW wind, {batteries} kWh battery")
print_results(results)
