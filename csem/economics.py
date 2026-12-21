"""Net present cost, cost of energy and payback (paper, Eqs. 13 to 22)."""

import numpy as np


def annuity_factor(rate, years):
    """Present value of 1 $ paid at the end of every year. Its inverse is the CRF."""
    if abs(rate) < 1e-12:
        return float(years)
    return (1 - (1 + rate) ** -years) / rate


def component_npc(capital, replacement, maintenance, interval, economics):
    """Net present cost of one unit over the project life (Eqs. 18 to 20).

    A replacement is paid every `interval` years, but not in the final year,
    because the project ends there.
    """
    years = range(interval, economics.project_years, interval)
    replacements = sum((1 + economics.interest_rate) ** -y for y in years)
    upkeep = annuity_factor(economics.interest_rate, economics.project_years)
    return capital + replacement * replacements + maintenance * upkeep


def evaluate(turbines, batteries, flows, demand_kw, buy, sell, cfg):
    """Return the yearly energy and cost figures for each simulated design.

    `flows` is the output of `dispatch.simulate`. COE is in $/kWh.
    """
    turbines = np.atleast_1d(np.asarray(turbines, dtype=float))
    batteries = np.atleast_1d(np.asarray(batteries, dtype=float))
    eco, wind, bat = cfg.economics, cfg.wind, cfg.battery

    # Components (Eqs. 13, 16, 20)
    turbine_npc = component_npc(
        wind.capital_per_kw * wind.rated_kw,
        wind.replacement_per_kw * wind.rated_kw,
        wind.maintenance_per_kw * wind.rated_kw,
        wind.replacement_interval, eco)
    battery_npc = component_npc(
        bat.capital_per_kw * bat.power_kw,
        bat.replacement_per_kw * bat.power_kw,
        bat.maintenance_per_kw * bat.power_kw,
        bat.replacement_interval, eco)
    npc_components = turbines * turbine_npc + batteries * battery_npc
    crf_components = 1 / annuity_factor(eco.interest_rate, eco.project_years)

    # Grid exchange (Eqs. 14, 17, 21, 22)
    purchase = buy @ flows["import"]
    revenue = sell @ flows["export"]
    annual_bill = purchase - revenue
    real_rate = (1 + eco.interest_rate) / (1 + eco.escalation_rate) - 1
    grid_factor = annuity_factor(real_rate, eco.project_years)
    npc_grid = annual_bill * grid_factor
    crf_grid = 1 / grid_factor

    # Cost of energy (Eq. 15)
    annual_demand = demand_kw.sum()
    coe = (npc_components * crf_components + npc_grid * crf_grid) / annual_demand

    # Payback: component cost over the project life / first-year bill saving
    saving = buy @ demand_kw - annual_bill
    with np.errstate(divide="ignore", invalid="ignore"):
        payback = np.where((saving > 0) & (npc_components > 0),
                           npc_components / saving, np.nan)

    return {
        "coe": coe,
        "npc_components": npc_components,
        "npc_grid": npc_grid,
        "annual_purchase": purchase,
        "annual_revenue": revenue,
        "payback_years": payback,
        "demand_kwh": np.full(len(turbines), annual_demand),
        "wind_kwh": flows["wind"].sum(axis=0),
        "import_kwh": flows["import"].sum(axis=0),
        "export_kwh": flows["export"].sum(axis=0),
        "dump_kwh": flows["dump"].sum(axis=0),
    }
