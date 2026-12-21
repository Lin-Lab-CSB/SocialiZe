"""convert.py - combine two CSV files into one pipeline-ready CSV."""

import argparse
from pathlib import Path

import pandas as pd


REQUIRED = ["time_s", "x", "y"]

def convert(fish_df, stimuli_df):
    for name, df in [("fish", fish_df), ("stimuli", stimuli_df)]:
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            raise ValueError(f"{name} file is missing columns: {missing}")

    fish = fish_df[REQUIRED].rename(
        columns={"time_s": "time", "x": "fish_x", "y": "fish_y"})
    stim = stimuli_df[REQUIRED].rename(
        columns={"time_s": "time", "x": "stimuli_x", "y": "stimuli_y"})
    fish["time"] = fish["time"].round(2)
    stim["time"] = stim["time"].round(2)

    result = fish.merge(stim, on="time", how="inner", validate="one_to_one")
    return result[["time", "fish_x", "fish_y", "stimuli_x", "stimuli_y"]]


def main():
    parser = argparse.ArgumentParser(description="Convert two CSVs into one.")
    parser.add_argument("fish_df", type=Path, help="fish tracking output CSV")
    parser.add_argument("stimuli_df", type=Path, help="stimuli tracking output CSV")
    parser.add_argument("-o", "--output", type=Path, default=Path("output.csv"),
                        help="output CSV path (default: output.csv)")
    args = parser.parse_args()

    result = convert(pd.read_csv(args.fish_df), pd.read_csv(args.stimuli_df))
    result.to_csv(args.output, index=False)
    print(f"Saved {len(result)} rows -> {args.output}")


if __name__ == "__main__":
    main()