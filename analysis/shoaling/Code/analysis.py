"""
analysis.py

Batch windowed attraction analysis for all four conditions.

For each fish × window_size combination, computes:
  - peak_attraction      : highest attraction index across all windows
  - n_windows_tX         : number of non-overlapping windows above threshold X (greedy selection by attraction, highest first)
  - duration_tX          : total disjoint duration (seconds) = n_windows × window_size

Output: results.csv (in the repo root)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analysis_utils import windowed_attraction, select_disjoint_duration

# ── Config ────────────────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_PATH = REPO_ROOT / "data" / "shoaling"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "results.csv"

np.random.seed(23) #remove randomness by the shuffling method

WINDOW_SIZES          = [30]
ATTRACTION_THRESHOLDS = [0.3]
N_SHUFFLES            = 10
STEP_SIZE             = 1

CONDITIONS = [
    ("dot",   "3weeks"),
    ("dot",   "4weeks"),
    ("dot",   "5weeks"),
    ("stick", "4weeks"),
    ("stick", "5weeks"),
    ("stick", "3weeks"),
]

# ── Run ───────────────────────────────────────────────────────────────────────
results = []

for stimuli, age in CONDITIONS:
    csv_dir = DATA_PATH / stimuli / age
    fish_files = sorted(csv_dir.glob("*.csv"), key=lambda p: int(p.stem))
    print(f"\n=== {stimuli.upper()} / {age}  ({len(fish_files)} fish) ===")

    for csv_path in fish_files:
        fish_id = int(csv_path.stem)
        df = pd.read_csv(csv_path)
        print(f"  fish {fish_id:2d}", end="", flush=True)

        for ws in WINDOW_SIZES:
            win_df = windowed_attraction(df, ws, step_size=STEP_SIZE, n_shuffles=N_SHUFFLES)
            if win_df.empty:
                print(f" [fish {fish_id} ws={ws}: no windows]", end="")
                continue

            best = win_df.loc[win_df["attraction"].idxmax()]
            peak = best["attraction"]

            row = {
                "stimuli":          stimuli,
                "age":              age,
                "fish_id":          fish_id,
                "window_size":      ws,
                "peak_attraction":  round(peak, 5),
                "peak_start":       int(best["start"]),
                "peak_end":         int(best["end"]),
            }

            for t in ATTRACTION_THRESHOLDS:
                duration = select_disjoint_duration(win_df, t, ws)
                row[f"n_windows_t{t}"] = duration // ws   # greedy non-overlapping count
                row[f"duration_t{t}"]  = duration

            results.append(row)
            print(".", end="", flush=True)

        print()

# ── Save ──────────────────────────────────────────────────────────────────────
results_df = pd.DataFrame(results)

col_order = (
    ["stimuli", "age", "fish_id", "window_size", "peak_attraction", "peak_start", "peak_end"]
    + [f"n_windows_t{t}" for t in ATTRACTION_THRESHOLDS]
    + [f"duration_t{t}"  for t in ATTRACTION_THRESHOLDS]
)
results_df = results_df[col_order]

results_df.to_csv(OUTPUT_PATH, index=False)
print(f"\nSaved {len(results_df)} rows → {OUTPUT_PATH}")
print(results_df.head(8).to_string(index=False))
