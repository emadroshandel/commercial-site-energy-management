"""Shared plot style and output folder for the examples."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # lets the examples run without installing csem

import matplotlib
matplotlib.use("Agg")  # figures are written to files, no window is needed
import matplotlib.pyplot as plt

FIGURES = ROOT / "docs" / "figures"

# One fixed colour per energy flow, used in every figure.
COLORS = {
    "wind": "#257de0",
    "import": "#f47230",
    "battery": "#00b894",
    "ev": "#f2a600",
    "load": "#191919",
}

plt.rcParams.update({
    "figure.facecolor": "white", "savefig.dpi": 150, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#999999", "axes.grid": True, "axes.axisbelow": True,
    "grid.color": "#e6e6e6", "grid.linewidth": 0.8, "lines.linewidth": 2,
    "legend.frameon": False, "axes.titlelocation": "left",
})


def save(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, bbox_inches="tight")
    plt.close(fig)
    print(f"figure saved: docs/figures/{name}")


def print_results(results):
    """Print the main figures of one design."""
    rows = [
        ("Annual demand (load + EV)", results["demand_kwh"] / 1e3, "MWh"),
        ("Wind generation", results["wind_kwh"] / 1e3, "MWh"),
        ("Grid import", results["import_kwh"] / 1e3, "MWh"),
        ("Grid export", results["export_kwh"] / 1e3, "MWh"),
        ("Dumped energy", results["dump_kwh"] / 1e3, "MWh"),
        ("Annual electricity bill",
         results["annual_purchase"] - results["annual_revenue"], "$"),
        ("Net present cost, components", results["npc_components"], "$"),
        ("Cost of energy", 100 * results["coe"], "cents/kWh"),
        ("Payback period", results["payback_years"], "years"),
    ]
    for name, value, unit in rows:
        if value == value:  # payback is not defined (nan) without components
            print(f"  {name:<30}{value:>12,.2f} {unit}")
