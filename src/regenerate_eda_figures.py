"""Regenerate the four midterm EDA figures at 300 dpi with slide-size fonts.

The plots reproduce cells 8-12 of `unemployment_linear_regression.ipynb` (same data, same
series, same axes, titles, and labels); only the figure size, font sizes, and resolution
differ. The midterm notebook itself is not changed.

Run from `src/`:  python regenerate_eda_figures.py
Inputs : ../data/state_month_unemployment.csv, ../data/eda_pairs.csv
Outputs: ../figures/figure_1_trends.png ... figure_4_autocorrelation.png (300 dpi)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR, FIG_DIR = ROOT.parent / "data", ROOT.parent / "figures"
FIG_DIR.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 18, "axes.titlesize": 20, "axes.labelsize": 18,
                     "xtick.labelsize": 16, "ytick.labelsize": 16, "legend.fontsize": 15})

def save(name):
    plt.tight_layout()
    plt.savefig(FIG_DIR / name, dpi=300, bbox_inches="tight")
    plt.close()
    print("saved", FIG_DIR / name)

data = pd.read_csv(DATA_DIR / "state_month_unemployment.csv", dtype={"state_code": str})
table = pd.read_csv(DATA_DIR / "eda_pairs.csv", dtype={"state_code": str})
assert data.shape == (6732, 3) and len(table) == 5967

# Figure 1: trends (midterm cell 8)
trend = data[data["month"] >= "2015-01"].pivot(index="month", columns="state_code", values="unemployment_rate")
plot_months = pd.to_datetime(trend.index)
plt.figure(figsize=(13, 6.5))
plt.plot(plot_months, trend, color="gray", alpha=0.3, linewidth=0.9)
plt.plot(plot_months, trend.mean(axis=1), color="tab:blue", linewidth=2.5,
         label="Equal-area mean (not the U.S. national rate)")
plt.title("State unemployment rates rose sharply in 2020")
plt.xlabel("Reference month")
plt.ylabel("Seasonally adjusted\nunemployment rate (%)")
plt.xlim(plot_months.min(), plot_months.max())
plt.ylim(0, 32)
plt.legend()
save("figure_1_trends.png")

# Figure 2: current vs. three months later (midterm cell 9)
pandemic_months = table["month"].between("2020-01", "2021-12")
plt.figure(figsize=(9, 8.5))
plt.scatter(table.loc[~pandemic_months, "unemployment_rate"], table.loc[~pandemic_months, "target_unemployment_rate"],
            s=18, alpha=0.25, color="tab:blue", label="Other origin months")
plt.scatter(table.loc[pandemic_months, "unemployment_rate"], table.loc[pandemic_months, "target_unemployment_rate"],
            s=18, alpha=0.25, color="tab:orange", label="Origins in 2020–2021")
plt.plot([0, 32], [0, 32], "k--", label="Future equals current")
plt.title("Most three-month changes are small,\nwith large exceptions")
plt.xlabel("Current unemployment rate (%)")
plt.ylabel("Unemployment rate three months later (%)")
plt.axis("scaled")
plt.xlim(0, 32)
plt.ylim(0, 32)
plt.legend()
save("figure_2_current_future.png")

# Figure 3: target distribution by period (midterm cell 10)
before_2020 = table.loc[table["month"] < "2020-01", "target_unemployment_rate"]
during_2020_2021 = table.loc[table["month"].between("2020-01", "2021-12"), "target_unemployment_rate"]
from_2022 = table.loc[table["month"] >= "2022-01", "target_unemployment_rate"]
plt.figure(figsize=(11, 7))
plt.boxplot([before_2020, during_2020_2021, from_2022],
            tick_labels=["Origins\n2015–2019", "Origins\n2020–2021", "Origins\n2022–Sep 2024"],
            showmeans=True, meanprops={"marker": "D", "markersize": 9},
            flierprops={"marker": ".", "markersize": 5})
plt.title("Calendar periods cover different unemployment ranges")
plt.xlabel("Periods grouped by reference month")
plt.ylabel("Three-month-ahead target\nunemployment rate (%)")
plt.ylim(0, 32)
save("figure_3_period_distributions.png")

# Figure 4: autocorrelation (midterm cell 12)
lags = np.arange(1, 25)
state_acf = {}
for state, group in data[data.month >= "2015-01"].groupby("state_code"):
    rates = group.sort_values("month")["unemployment_rate"].to_numpy()
    centered = rates - rates.mean()
    state_acf[state] = [np.sum(centered[lag:] * centered[:-lag]) / np.sum(centered ** 2) for lag in lags]
acf_table = pd.DataFrame(state_acf, index=lags)
median_acf = acf_table.median(axis=1)
plt.figure(figsize=(12, 6.5))
state_lines = plt.plot(lags, acf_table, color="gray", alpha=0.3, linewidth=1.0)
state_lines[0].set_label("Individual state/DC")
plt.plot(lags, median_acf, color="tab:blue", linewidth=3, label="Median across 51 areas")
plt.axhline(0, color="black", linewidth=0.8)
plt.xlim(1, 24)
plt.xticks([1, 3, 6, 9, 12, 15, 18, 21, 24])
plt.ylim(-1, 1)
plt.xlabel("Lag (months)")
plt.ylabel("Autocorrelation")
plt.title("Unemployment autocorrelation across 50 states and DC")
plt.legend()
save("figure_4_autocorrelation.png")
