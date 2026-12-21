"""Rule-based hourly power balance (paper, Fig. 2 and Eqs. 2 to 6, 10 to 12).

Priority in every hour:
    1. wind supplies the site load,
    2. then the EV chargers,
    3. then it charges the battery,
    4. what is left is exported, up to the export limit,
    5. anything above that limit is dumped.
If wind is not enough, the battery discharges first and the grid covers the rest.
"""

import numpy as np


def simulate(turbines, batteries, demand_kw, unit_wind_kw, battery, grid):
    """Simulate one year for one or many designs at once.

    turbines, batteries : numbers of units (scalars or arrays of equal length D)
    demand_kw           : site load plus EV charging, shape (T,)
    unit_wind_kw        : output of one turbine, shape (T,)

    Returns a dict of arrays with shape (T, D). All powers are in kW and are
    measured on the AC side. The time step is one hour, so kW equals kWh.
    """
    turbines = np.atleast_1d(np.asarray(turbines, dtype=float))
    batteries = np.atleast_1d(np.asarray(batteries, dtype=float))
    steps, designs = len(demand_kw), len(turbines)

    eta = np.sqrt(battery.round_trip_efficiency)  # one-way efficiency
    power_limit = batteries * battery.power_kw
    capacity = batteries * battery.energy_kwh
    energy_min = capacity * battery.soc_min
    energy_max = capacity * battery.soc_max
    stored = capacity * battery.soc_start         # kWh inside the battery

    # Positive balance = surplus wind, negative balance = shortage.
    balance = np.outer(unit_wind_kw, turbines) - np.asarray(demand_kw)[:, None]
    surplus = np.maximum(balance, 0.0)
    shortage = np.maximum(-balance, 0.0)

    charge = np.empty((steps, designs))
    discharge = np.empty((steps, designs))
    soc_energy = np.empty((steps, designs))

    for t in range(steps):  # the battery couples the hours, so step through time
        charge[t] = np.minimum(
            np.minimum(surplus[t], power_limit),
            np.maximum(energy_max - stored, 0.0) / eta,
        )
        discharge[t] = np.minimum(
            np.minimum(shortage[t], power_limit),
            np.maximum(stored - energy_min, 0.0) * eta,
        )
        stored = stored + charge[t] * eta - discharge[t] / eta
        soc_energy[t] = stored

    after_battery = surplus - charge
    export = np.minimum(after_battery, grid.export_limit_kw)
    with np.errstate(divide="ignore", invalid="ignore"):
        soc = np.where(capacity > 0, soc_energy / capacity, 0.0)

    return {
        "wind": np.outer(unit_wind_kw, turbines),
        "charge": charge,
        "discharge": discharge,
        "soc": soc,
        "import": shortage - discharge,
        "export": export,
        "dump": after_battery - export,
    }
