# Energy management of a commercial site with EV charging, wind turbines and batteries

This repository contains a Python implementation of the energy model and sizing method in:

> J. Hosseinzadeh, E. Roshandel and H. Attar, "Energy Management in a Commercial-Site
> Equipped with Electric Vehicle Charging Stations, Wind Turbines, and Battery Energy
> Storages," *2023 2nd International Engineering Conference on Electrical, Energy, and
> Artificial Intelligence (EICEEAI)*, pp. 1-6.
> [doi:10.1109/EICEEAI60672.2023.10590218](https://doi.org/10.1109/EICEEAI60672.2023.10590218)

The study was carried out in 2023 and presented at EICEEAI 2023.

## The problem

A commercial site buys electricity at a time-of-use price. Its employees charge their
electric vehicles (EVs) in the parking lot, and nobody knows in advance how many EVs will
come, when they arrive and leave, or how empty their batteries are.

**How many wind turbines and battery packages give the lowest cost of energy over 20 years?**

```mermaid
flowchart LR
    W[Wind turbines] --> S((Site bus))
    G[Grid] <--> S
    B[Battery] <--> S
    S --> L[Site load]
    S --> E[EV chargers]
    S --> D[Dump load]
```

The method has three steps:

1. **Simulate** every hour of a year. Wind supplies the site first, then the EVs, then the
   battery. Any surplus is exported. The battery and then the grid cover any shortage.
2. **Calculate the cost of energy** from the components, their replacement and maintenance,
   and the electricity bill.
3. **Search** for the best design with particle swarm optimisation (PSO).

The equations are explained in [docs/model.md](docs/model.md).

## Quick start

Python 3.9 or newer is needed.

```bash
git clone https://github.com/emadroshandel/commercial-site-energy-management.git
cd commercial-site-energy-management
pip install -r requirements.txt
python examples/02_optimal_sizing.py
```

To use the model in your own script, run it from the repository folder:

```python
from csem import Study, synthetic_site

load, wind = synthetic_site()             # hourly load (kW) and wind speed (m/s)
study = Study(load, wind)

results, flows = study.run(turbines=40, batteries=20)    # test one design
print(results["coe"], results["payback_years"])          # $/kWh, years

study.cfg.swarm.particles = 60            # smaller swarm than the paper, faster
study.cfg.swarm.generations = 40
turbines, batteries, history = study.optimise()          # find the best design
```

One turbine unit is 1 kW. One battery package is 1 kWh with a 0.5 kW converter.

## Examples

The examples use an **artificial** site with a 40 kW peak load and a mean wind speed of
4.4 m/s. Their results are therefore not the results of the paper.

### 1. Simulate one design

`python examples/01_single_design.py`

This simulates 40 kW of wind and a 20 kWh battery. In the first week below, the grid supplies
most of the demand on the calm days 1 to 3, and the battery is used when the wind returns.

![Energy flows in the first week](docs/figures/first_week.png)

![Monthly energy supply](docs/figures/monthly_energy.png)

### 2. Find the best design

`python examples/02_optimal_sizing.py` (add `--paper` for the swarm size used in the paper)

| | Without wind and battery | Best design |
|---|---|---|
| Wind / battery | 0 / 0 | 61 kW / 1 kWh |
| Cost of energy | 38.02 cents/kWh | 35.20 cents/kWh |
| Grid import | 173.6 MWh/year | 121.1 MWh/year |
| Annual bill | $66,006 | $38,524 |
| Payback period | | 8.1 years |

The map on the right shows that the cost changes little around the best design, so nearby
sizes are almost as good. The best battery is very small because it can only store
surplus wind, and the EVs already use much of the wind during the day.

![Search progress and cost of energy map](docs/figures/optimal_sizing.png)

### 3. Use your own data

`python examples/03_your_own_data.py your_site.csv`

The file needs 8760 hourly rows, starting at midnight on 1 January:

```csv
load_kw,wind_speed
5.71,3.20
5.64,3.45
```

`load_kw` is the site load without EVs. `wind_speed` is in m/s at the height of the turbine.
Use local time in both columns. Hourly wind data for any location is available from
[Renewables.ninja](https://www.renewables.ninja/). The script also shows how to change
prices, costs and the number of EVs. The tariff treats days 1 and 7 of each week,
counted from 1 January, as the weekend.

### 4. Test the EV uncertainty

`python examples/04_ev_uncertainty.py` (about one minute)

The sizing is repeated for 20 random EV years. The random behaviour of the EVs moves the
best wind capacity by only a few kW, while the number of EVs changes it a lot.

![Optimal wind capacity for different EV fleets](docs/figures/ev_uncertainty.png)

## Repository structure

```text
csem/
  config.py        all input parameters, with their source
  profiles.py      load, wind speed and tariff
  wind.py          wind turbine power curve
  ev.py            uncertain EV charging demand
  dispatch.py      hourly power balance and battery
  economics.py     net present cost, cost of energy, payback
  pso.py           particle swarm optimisation
  study.py         connects the parts
examples/          the four examples above
data/              artificial example of an input file
docs/model.md      equations and assumptions
tests/             checks of the model: python -m pytest
```

## Data and assumptions

- The measured load and wind data of the paper are not included.
- `csem/config.py` marks every parameter as `[paper]` or `[assumed]`. Review the assumed
  values before you apply the model to a real site.
- The EVs only charge; vehicle-to-grid operation is not modelled.

## Citation and licence

If this code helps your research, please cite the paper:

```bibtex
@inproceedings{hosseinzadeh2023energy,
  author    = {Hosseinzadeh, Javad and Roshandel, Emad and Attar, Hani},
  title     = {Energy Management in a Commercial-Site Equipped with Electric Vehicle
               Charging Stations, Wind Turbines, and Battery Energy Storages},
  booktitle = {2023 2nd International Engineering Conference on Electrical, Energy,
               and Artificial Intelligence (EICEEAI)},
  year      = {2023},
  pages     = {1--6},
  doi       = {10.1109/EICEEAI60672.2023.10590218}
}
```

The code is released under the [MIT License](LICENSE).
