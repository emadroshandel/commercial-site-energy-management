"""Hourly input profiles: site load, wind speed and electricity price.

The measured data used in the paper is not distributed. `synthetic_site` creates
a comparable, fully artificial year so that the examples run out of the box.
"""

import csv

import numpy as np

HOURS = 8760  # one non-leap year in 1-hour steps


def is_weekend(day):
    """Day 0 and day 6 of each 7-day block are weekend days."""
    return (np.asarray(day) % 7 == 0) | (np.asarray(day) % 7 == 6)


def synthetic_site(seed=1, peak_kw=40.0, mean_wind=4.4):
    """Return (load_kw, wind_speed), two artificial hourly profiles.

    load : working-hours shape, lower at weekends, higher in summer, small noise,
           scaled so that the largest value equals `peak_kw`.
    wind : Weibull distribution with shape 2 (Rayleigh), correlated from hour to
           hour, stronger around midday, scaled to `mean_wind` in m/s.
    """
    rng = np.random.default_rng(seed)
    hours = np.arange(HOURS)
    hour, day = hours % 24, hours // 24

    # --- Load ---------------------------------------------------------------
    # Smooth steps make the site ramp up around 07:00 and down around 19:00.
    working = 1 / (1 + np.exp(-(hour - 7) * 1.5)) - 1 / (1 + np.exp(-(hour - 19) * 1.0))
    working = np.where(is_weekend(day), 0.25 * working, working)
    summer = 1 + 0.30 * np.cos(2 * np.pi * (day - 200) / 365)
    load = (0.20 + 0.80 * working * summer) * (1 + 0.05 * rng.standard_normal(HOURS))
    load = np.clip(load, 0.05, None)
    load *= peak_kw / load.max()

    # --- Wind ---------------------------------------------------------------
    # A first-order autoregressive Gaussian series gives the hourly correlation.
    rho = 0.94
    noise = rng.standard_normal(HOURS)
    gauss = np.empty(HOURS)
    gauss[0] = noise[0]
    for t in range(1, HOURS):
        gauss[t] = rho * gauss[t - 1] + np.sqrt(1 - rho**2) * noise[t]
    # Rank -> uniform -> Weibull with shape 2.
    uniform = (gauss.argsort().argsort() + 0.5) / HOURS
    wind = np.sqrt(-np.log(1 - uniform))
    wind *= 1 + 0.25 * np.cos(2 * np.pi * (hour - 12) / 24)
    wind *= mean_wind / wind.mean()
    return load, wind


def load_site_csv(path):
    """Read a CSV file with the columns load_kw and wind_speed (8760 rows)."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != HOURS:
        raise ValueError(f"{path}: expected {HOURS} hourly rows, found {len(rows)}")
    try:
        load = np.array([float(row["load_kw"]) for row in rows])
        wind = np.array([float(row["wind_speed"]) for row in rows])
    except KeyError as missing:
        raise ValueError(f"{path}: column {missing} is missing") from None
    return load, wind


def time_of_use_tariff(grid):
    """Return (import_price, export_price) for every hour, in $/kWh."""
    hours = np.arange(HOURS)
    peak = np.isin(hours % 24, grid.peak_hours) & ~is_weekend(hours // 24)
    buy = np.where(peak, grid.peak_price, grid.off_peak_price)
    return buy, grid.feed_in_ratio * buy
