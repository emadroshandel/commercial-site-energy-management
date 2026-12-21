"""Uncertain charging demand of the EV parking lot (paper, Eqs. 7 to 9)."""

import numpy as np

from .profiles import HOURS, is_weekend


def _truncated_normal(rng, spec, size):
    """Draw from a normal distribution, redrawing values outside [low, high]."""
    mean, std, low, high = spec
    values = rng.normal(mean, std, size)
    outside = (values < low) | (values > high)
    while outside.any():
        values = np.where(outside, rng.normal(mean, std, size), values)
        outside = (values < low) | (values > high)
    return values


def ev_charging_demand(parking, seed=1):
    """Return the hourly power drawn by all chargers together, in kW.

    Each day a random number of EVs arrives. Every EV has its own arrival hour,
    departure hour and arrival SOC. It charges at charger power from arrival
    until it reaches soc_max or leaves, whichever comes first.

    The grid can always cover the chargers, so this demand does not depend on
    the number of turbines or batteries. It is computed once per study.
    """
    rng = np.random.default_rng(seed)
    efficiency = np.sqrt(parking.round_trip_efficiency)  # charging direction only
    demand = np.zeros(HOURS)

    for day in range(HOURS // 24):
        if is_weekend(day) and not parking.open_on_weekends:
            continue
        count = int(_truncated_normal(rng, parking.count, 1)[0])
        arrivals = _truncated_normal(rng, parking.arrival_hour, count).astype(int)
        departures = _truncated_normal(rng, parking.departure_hour, count).astype(int)
        socs = _truncated_normal(rng, parking.arrival_soc, count)

        for arrival, departure, soc in zip(arrivals, departures, socs):
            # Energy still to be taken from the supply side of the charger.
            missing = (parking.soc_max - soc) * parking.battery_kwh / efficiency
            for hour in range(arrival, departure):
                power = min(parking.charger_kw, missing)
                demand[24 * day + hour] += power
                missing -= power
    return demand
