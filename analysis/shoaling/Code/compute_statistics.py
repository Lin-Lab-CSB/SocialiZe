"""
compute_statistics.py

Computes every statistic reported in the manuscript text / figure captions
from results.csv and writes them to Statistics/*.csv.

Same logic as the figure notebooks (Shoaling Index, Shoaling Percentage,
Regression Analysis), collected in one place so the numbers are saved.

Outputs (Statistics/):
  descriptive_statistics.csv  median, Q1, Q3, IQR per metric x stimulus x age
  pairwise_tests.csv          Mann-Whitney U between ages: raw and Holm-adjusted p
  regression.csv              OLS of peak attraction on age: slope, 95% CI, p, R^2

Requires results.csv (run analysis.py first).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import mannwhitneyu
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results.csv"
OUT_DIR = ROOT / "Statistics"

FULL_LENGTH = 720  # recording length (s)
STIMULI = ["dot", "stick"]
AGES = ["3weeks", "4weeks", "5weeks"]
AGE_LABEL = {"3weeks": "3 wpf", "4weeks": "4 wpf", "5weeks": "5 wpf"}
AGE_WEEKS = {"3weeks": 3, "4weeks": 4, "5weeks": 5}
PAIRS = [("3weeks", "4weeks"), ("4weeks", "5weeks"), ("3weeks", "5weeks")]

# metric name -> column in the per-fish table
METRICS = {
    "shoaling_index": "peak_attraction",
    "shoaling_percentage": "shoaling_percentage",  # % of recording, 2 d.p.
}


def load_fish_table():
    df = pd.read_csv(RESULTS)
    # Shoaling percentage = shoaling duration / recording length * 100, rounded
    # to 2 decimals (identical to the Shoaling Percentage notebook).
    df["shoaling_percentage"] = (df["duration_t0.3"] / FULL_LENGTH * 100).round(2)
    return df


def values(df, stimulus, age, col):
    sel = (df["stimuli"] == stimulus) & (df["age"] == age)
    return df.loc[sel, col].dropna().to_numpy(dtype=float)


def descriptive(df):
    rows = []
    for metric, col in METRICS.items():
        for stim in STIMULI:
            for age in AGES:
                v = values(df, stim, age, col)
                q1, med, q3 = np.percentile(v, [25, 50, 75])  # linear interpolation
                rows.append({
                    "metric": metric, "stimulus": stim, "age": AGE_LABEL[age],
                    "n": len(v), "median": med, "q1": q1, "q3": q3, "iqr": q3 - q1,
                })
    return pd.DataFrame(rows)


def pairwise(df):
    rows = []
    for metric, col in METRICS.items():
        for stim in STIMULI:
            block = []
            for a1, a2 in PAIRS:
                v1, v2 = values(df, stim, a1, col), values(df, stim, a2, col)
                u, p = mannwhitneyu(v2, v1, alternative="two-sided")
                block.append({
                    "metric": metric, "stimulus": stim,
                    "age1": AGE_LABEL[a1], "age2": AGE_LABEL[a2],
                    "n1": len(v1), "n2": len(v2),
                    "mannwhitney_u": u, "p_value": p,
                })
            # Holm correction across the 3 age comparisons within each stimulus
            padj = multipletests([r["p_value"] for r in block], method="holm")[1]
            for r, pa in zip(block, padj):
                r["p_adjusted_holm"] = pa
            rows.extend(block)
    return pd.DataFrame(rows)


def regression(df):
    rows = []
    for stim in STIMULI:
        sub = df[df["stimuli"] == stim]
        x = sub["age"].map(AGE_WEEKS).to_numpy(dtype=float)
        y = sub["peak_attraction"].to_numpy(dtype=float)
        res = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HC3")  # robust SE
        lo, hi = res.conf_int(alpha=0.05)[1]
        rows.append({
            "stimulus": stim, "n": len(y),
            "slope_per_week": res.params[1], "slope_se_hc3": res.bse[1],
            "slope_ci95_low": lo, "slope_ci95_high": hi,
            "p_value": res.pvalues[1], "r_squared": res.rsquared,
            "intercept": res.params[0],
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = load_fish_table()
    OUT_DIR.mkdir(exist_ok=True)
    for name, table in [("descriptive_statistics", descriptive(df)),
                        ("pairwise_tests", pairwise(df)),
                        ("regression", regression(df))]:
        table.to_csv(OUT_DIR / f"{name}.csv", index=False)
        print(f"\n=== {name} ===")
        print(table.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print(f"\nSaved to {OUT_DIR}")
