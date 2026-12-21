"""
analysis_utils.py
Shared attraction analysis functions for SocialiZe manuscript notebooks.

Input DataFrames must have columns: time, fish_x, fish_y, stimuli_x, stimuli_y

Usage:
    from analysis_utils import calc_mean_attraction, windowed_attraction, select_disjoint_duration
"""

import numpy as np
import pandas as pd


# helper functions

def _distances(df):
    return np.sqrt(
        (df["fish_x"].to_numpy() - df["stimuli_x"].to_numpy()) ** 2 +
        (df["fish_y"].to_numpy() - df["stimuli_y"].to_numpy()) ** 2
    )


def _shuffled_mean_dist(df, n_shuffles=10):
    fx = df["fish_x"].to_numpy()
    fy = df["fish_y"].to_numpy()
    sx = df["stimuli_x"].to_numpy()
    sy = df["stimuli_y"].to_numpy()
    avgs = np.zeros(n_shuffles)
    for i in range(n_shuffles):
        idx = np.random.permutation(len(fx))
        avgs[i] = np.sqrt((fx[idx] - sx) ** 2 + (fy[idx] - sy) ** 2).mean()
    return avgs.mean()


# public functions

def calc_mean_attraction(df, n_shuffles=10):
    """
    Overall attraction index for a full recording.
    Returns (shuffled_dist - real_dist) / shuffled_dist.
    Positive = attraction, negative = avoidance.
    """
    real_dist = _distances(df).mean()
    shuf_dist = _shuffled_mean_dist(df, n_shuffles)
    return (shuf_dist - real_dist) / shuf_dist


def windowed_attraction(df, window_size, step_size=1, n_shuffles=10):
    """
    Sliding-window attraction index.

    Parameters
    ----------
    df          : DataFrame with columns time, fish_x, fish_y, stimuli_x, stimuli_y
    window_size : window length in seconds
    step_size   : step between windows in seconds (default 1)
    n_shuffles  : shuffles used to estimate the null distance, should be consistent with n_shuffle for calc_shuffled_distance

    Returns
    -------
    DataFrame with columns: start, end, attraction
    """
    shuf_dist = _shuffled_mean_dist(df, n_shuffles)
    end_time = df["time"].max()
    rows = []
    for start in range(0, int(end_time - window_size), step_size):
        w = df[(df["time"] >= start) & (df["time"] < start + window_size)]
        if len(w) == 0:
            continue
        real = _distances(w).mean()
        rows.append({
            "start":      start,
            "end":        start + window_size,
            "attraction": (shuf_dist - real) / shuf_dist,
        })
    return pd.DataFrame(rows)


def select_disjoint_duration(window_df, threshold, window_size):
    """
    Greedy non-overlapping selection of windows with attraction >= threshold.
    Sorts by attraction descending, adds a window only if it doesn't overlap
    any already-selected window. Returns total duration in seconds.
    """
    qualifying = (
        window_df[window_df["attraction"] >= threshold]
        .sort_values("attraction", ascending=False)
    )
    selected = []
    for _, row in qualifying.iterrows():
        s = row["start"]
        if all(abs(s - sel) >= window_size for sel in selected):
            # Ensures that the start is atleast one window size away from the start and end of other selected windows
            selected.append(s)
    return len(selected) * window_size
