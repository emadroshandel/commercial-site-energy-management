"""Example 1: simulate one chosen design for a year.

The design is 40 kW of wind and 20 battery packages (20 kWh). It is chosen by
hand to show the energy flows clearly; example 2 searches for the best design.
"""

from plotting import COLORS, plt, print_results, save  # sets the import path

import numpy as np

from csem import Study, synthetic_site

load, wind = synthetic_site()
study = Study(load, wind)
results, flows = study.run(turbines=40, batteries=20)

print("40 kW wind, 20 kWh battery")
print_results(results)

# --- Figure 1: first week, hour by hour -------------------------------------
week = slice(0, 7 * 24)
days = np.arange(7 * 24) / 24
fig, (top, middle, bottom) = plt.subplots(
    3, 1, figsize=(9, 7), sharex=True, height_ratios=[2, 2, 1])

top.set_title("Demand")
top.step(days, study.load[week], where="post", color=COLORS["load"], label="Site load")
top.step(days, study.ev[week], where="post", color=COLORS["ev"], label="EV charging")

middle.set_title("Supply")
middle.step(days, flows["wind"][week], where="post", color=COLORS["wind"], label="Wind")
middle.step(days, flows["import"][week], where="post", color=COLORS["import"],
            label="Grid import")

bottom.set_title("Battery state of charge")
bottom.plot(days, 100 * flows["soc"][week], color=COLORS["battery"])
bottom.set(ylabel="%", ylim=(0, 100), xlabel="Day of the year", xlim=(0, 7))

for axis in (top, middle):
    axis.set_ylabel("kW")
    axis.legend(loc="upper left", bbox_to_anchor=(1, 1))
fig.tight_layout()
save(fig, "first_week.png")

# --- Figure 2: monthly energy -------------------------------------------------
month_ends = np.cumsum([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]) * 24
starts = np.concatenate([[0], month_ends[:-1]])
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
         "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
own_wind = flows["wind"] - flows["export"] - flows["dump"]  # wind used on site

fig, axis = plt.subplots(figsize=(9, 3.6))
bars = [("Wind used on site", own_wind, COLORS["wind"]),
        ("Grid import", flows["import"], COLORS["import"])]
bottom_of_bar = np.zeros(12)
for label, power, color in bars:
    energy = np.add.reduceat(power, starts) / 1e3
    axis.bar(names, energy, 0.6, bottom=bottom_of_bar, color=color, label=label,
             edgecolor="white", linewidth=1.5)
    bottom_of_bar += energy
axis.set(ylabel="MWh", title="How the demand is supplied each month")
axis.grid(axis="x", visible=False)
axis.legend(loc="upper left", bbox_to_anchor=(1, 1))
fig.tight_layout()
save(fig, "monthly_energy.png")
