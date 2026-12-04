"""Regenerate CV, test, predicted-vs-actual, and permutation figures from saved results.

The plots follow cells 21, 25, and 30 of `final_pipeline.ipynb` (same series, axes,
labels, and plain titles). Feature names on the permutation chart use display
labels only; column names in the CSV stay lag_0, lag_1, and so on. Run after
that notebook, or after its result CSVs are already in `../results/`.

Run from `src/`:  python regenerate_result_figures.py
Inputs : ../results/uncertainty_full_pipeline_summary.csv, ../results/test_predictions.csv,
         ../results/permutation_importance_test.csv
Outputs: ../figures/cv_scores_uncertainty.png, cv_scores_zoom.png,
         model_comparison_uncertainty.png, predicted_vs_actual.png,
         global_permutation_importance.png (300 dpi)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR, FIG_DIR = ROOT / "results", ROOT / "figures"
FIG_DIR.mkdir(exist_ok=True)

matplotlib.rcParams.update({
    "font.size": 18, "axes.titlesize": 20, "axes.labelsize": 18,
    "xtick.labelsize": 16, "ytick.labelsize": 16, "legend.fontsize": 15,
})

order = ["Persistence baseline", "Ridge", "KNN", "RandomForest", "XGBoost"]
summary = pd.read_csv(RESULTS_DIR / "uncertainty_full_pipeline_summary.csv")
summary = summary.set_index("model").loc[order].reset_index()

labels = ["Persistence", "Ridge", "KNN", "Random\nforest", "XGBoost"]
colors = ["gray", "tab:blue", "tab:purple", "tab:green", "tab:orange"]
x = np.arange(len(summary))
baseline_val_mean = float(summary.loc[summary.model == "Persistence baseline", "val_rmse_mean"].iloc[0])
baseline_test_rmse = float(summary.loc[summary.model == "Persistence baseline", "test_rmse_mean"].iloc[0])

fig, axes = plt.subplots(1, 2, figsize=(17, 6.5))
axes[0].errorbar(x + 0.14, summary.val_rmse_mean, yerr=summary.val_rmse_fold_std_mean, fmt="none", ecolor="silver",
                 elinewidth=3, capsize=6, label="± 1 std across 5 CV folds")
for ax in axes:
    ax.errorbar(x, summary.val_rmse_mean, yerr=summary.val_rmse_std, fmt="none", ecolor="black", elinewidth=3, capsize=8,
                label="± 1 std over 10 random states")
    ax.scatter(x, summary.val_rmse_mean, s=160, c=colors, zorder=3)
    ax.axhline(baseline_val_mean, ls="--", color="gray", lw=2, label=f"Persistence ({baseline_val_mean:.3f})")
    ax.set_xticks(x, labels)
    ax.set_ylabel("Mean validation RMSE (pp)")
axes[0].set_ylim(0, 4.1)
axes[0].set_title("Validation RMSE")
axes[0].legend(loc="upper center", fontsize=14)
axes[1].set_title("Validation RMSE")
plt.tight_layout()
fig.savefig(FIG_DIR / "cv_scores_uncertainty.png", dpi=300)
plt.close()
print("saved", FIG_DIR / "cv_scores_uncertainty.png")

fig, ax = plt.subplots(figsize=(10, 6.5))
ax.errorbar(x, summary.val_rmse_mean, yerr=summary.val_rmse_std, fmt="none", ecolor="black",
            elinewidth=3, capsize=8, label="± 1 std over 10 random states")
ax.scatter(x, summary.val_rmse_mean, s=160, c=colors, zorder=3)
ax.axhline(baseline_val_mean, ls="--", color="gray", lw=2, label=f"Persistence ({baseline_val_mean:.3f})")
ax.set_xticks(x, labels)
ax.set_ylabel("Mean validation RMSE (pp)")
ax.legend(loc="upper right", fontsize=14)
plt.tight_layout()
fig.savefig(FIG_DIR / "cv_scores_zoom.png", dpi=300)
plt.close()
print("saved", FIG_DIR / "cv_scores_zoom.png")

plt.figure(figsize=(11, 6.5))
interval = np.vstack([
    summary.test_rmse_mean - summary.test_rmse_boot_low,
    summary.test_rmse_boot_high - summary.test_rmse_mean,
]).clip(0)
plt.errorbar(x + 0.12, summary.test_rmse_mean, yerr=interval, fmt="none", ecolor="silver", elinewidth=3, capsize=6,
             label="95% bootstrap interval (test months)")
plt.errorbar(x, summary.test_rmse_mean, yerr=summary.test_rmse_std, fmt="none", ecolor="black", elinewidth=3, capsize=8,
             label="± 1 std over 10 random states")
plt.scatter(x, summary.test_rmse_mean, s=160, c=colors, zorder=3)
plt.axhline(baseline_test_rmse, ls="--", color="gray", lw=2, label=f"Persistence baseline ({baseline_test_rmse:.3f})")
plt.xticks(x, labels)
plt.ylabel("Test RMSE (percentage points)")
plt.ylim(0, None)
plt.title("Test RMSE")
plt.legend(loc="lower center")
plt.tight_layout()
plt.savefig(FIG_DIR / "model_comparison_uncertainty.png", dpi=300)
plt.close()
print("saved", FIG_DIR / "model_comparison_uncertainty.png")

predictions = pd.read_csv(RESULTS_DIR / "test_predictions.csv", dtype={"state_code": str})
predictions["state_code"] = predictions["state_code"].str.zfill(2)
y_test = predictions.actual
y_test_pred = predictions.pred_best
best_name = "RandomForest"
state_names = predictions.drop_duplicates("state_code").set_index("state_code")["state_name"].to_dict()

fig, axes = plt.subplots(1, 2, figsize=(18, 7), gridspec_kw={"width_ratios": [1, 1.4]})
lim = [min(y_test.min(), y_test_pred.min()) - 0.2, max(y_test.max(), y_test_pred.max()) + 0.2]
axes[0].scatter(y_test, y_test_pred, s=14, alpha=0.5, color="tab:green")
axes[0].plot(lim, lim, "k--", lw=1.5, label="perfect prediction")
axes[0].set_xlim(lim)
axes[0].set_ylim(lim)
axes[0].set_xlabel("Actual rate at t+3 (%)")
axes[0].set_ylabel(f"{best_name} prediction (%)")
axes[0].set_title("All test rows")
axes[0].legend(loc="upper left")

for state, color in [("06", "tab:blue"), ("48", "tab:orange"), ("36", "tab:purple")]:
    d = predictions[predictions.state_code == state]
    target_dates = pd.PeriodIndex(d.target_month, freq="M").to_timestamp()
    axes[1].plot(target_dates, d.actual, "-", color=color, lw=2.5, label=f"{state_names[state]} actual")
    axes[1].plot(target_dates, d.pred_best, "--", color=color, lw=2.5, label=f"{state_names[state]} predicted")
axes[1].xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 7]))
axes[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y-%m"))
axes[1].set_xlabel("Target month")
axes[1].set_ylabel("Unemployment rate (%)")
axes[1].set_title("Three states")
axes[1].legend(loc="center left", bbox_to_anchor=(1.01, 0.5))
plt.tight_layout()
plt.savefig(FIG_DIR / "predicted_vs_actual.png", dpi=300, bbox_inches="tight")
plt.close()
print("saved", FIG_DIR / "predicted_vs_actual.png")


# Permutation importance from final_pipeline cell 25 (saved CSV; display labels only).
DISPLAY_LABELS = {
    "lag_0": "Rate this month",
    "lag_1": "Rate 1 month ago",
    "lag_2": "Rate 2 months ago",
    "lag_3": "Rate 3 months ago",
    "lag_6": "Rate 6 months ago",
    "lag_12": "Rate 12 months ago",
    "state_code": "State",
    "state": "State",
    "state (51 dummies)": "State",
}

def display_label(name):
    return DISPLAY_LABELS.get(name, name)

perm_path = RESULTS_DIR / "permutation_importance_test.csv"
if perm_path.exists():
    perm_df = pd.read_csv(perm_path).sort_values("rmse_increase_mean", ascending=False)
    p = perm_df.iloc[::-1]
    plt.figure(figsize=(10, 6))
    plt.barh([display_label(f) for f in p.feature], p.rmse_increase_mean,
             xerr=p.rmse_increase_std, color="tab:green", capsize=5)
    plt.xlabel("Increase in test RMSE when shuffled (pp)")
    plt.title("Permutation importance, test set")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "global_permutation_importance.png", dpi=300)
    plt.close()
    print("wrote", FIG_DIR / "global_permutation_importance.png")
