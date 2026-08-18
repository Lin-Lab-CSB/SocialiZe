from __future__ import annotations

from typing import Any, Dict, Optional

from .base import TrackerBase
from .pauline_tracker import DEFAULT_PAULINE_PARAMS, PaulineTracker
from .will_tracker import DEFAULT_WILL_PARAMS, WillTracker

TRACKER_ALGORITHMS = {
    "will": WillTracker,
    "pauline": PaulineTracker,
}

TRACKER_ALGORITHM_LABELS = {
    "will": "Basic",
    "pauline": "Enhanced",
}

DEFAULT_TRACKER_PRESETS: Dict[str, Dict[str, Dict[str, Any]]] = {
    "will": {
        "set1_sensitive": {
            "THRESHOLD_VALUE": 16,
            "MIN_AREA": 10,
            "MAX_AREA": 10000,
            "MAX_JUMP": 500,
            "HOLD_FRAMES": 20,
            "NUM_BG_FRAMES": 300,
            "KERNEL_SIZE": 3,
        },
        "set2_balanced": DEFAULT_WILL_PARAMS,
        "set3_strict": {
            "THRESHOLD_VALUE": 24,
            "MIN_AREA": 10,
            "MAX_AREA": 10000,
            "MAX_JUMP": 500,
            "HOLD_FRAMES": 20,
            "NUM_BG_FRAMES": 300,
            "KERNEL_SIZE": 3,
        },
    },
    "pauline": {
        "set1_sensitive": {
            "MOG2_HISTORY": 1000,
            "MOG2_THRESHOLD": 4,
            "MIN_AREA": 10,
            "MAX_AREA": 10000,
            "MAX_JUMP": 300,
            "DETECT_SHADOWS": True,
        },
        "set2_balanced": DEFAULT_PAULINE_PARAMS,
        "set3_strict": {
            "MOG2_HISTORY": 1000,
            "MOG2_THRESHOLD": 12,
            "MIN_AREA": 10,
            "MAX_AREA": 10000,
            "MAX_JUMP": 300,
            "DETECT_SHADOWS": True,
        },
    },
}


def get_tracker_algorithm_label(algorithm: str) -> str:
    algo = (algorithm or "").lower()
    return TRACKER_ALGORITHM_LABELS.get(algo, algorithm)


def get_tracker_algorithm_slug(algorithm: str) -> str:
    label = get_tracker_algorithm_label(algorithm)
    return label.strip().lower().replace(" ", "_")


def create_tracker(algorithm: str, parameter_set: str = "set2_balanced", overrides: Optional[Dict[str, Any]] = None) -> TrackerBase:
    algo = (algorithm or "will").lower()
    if algo not in TRACKER_ALGORITHMS:
        raise ValueError(f"Unknown tracker algorithm '{algorithm}'. Available: {list(TRACKER_ALGORITHMS.keys())}")

    presets = DEFAULT_TRACKER_PRESETS[algo]
    if parameter_set not in presets:
        raise ValueError(f"Unknown parameter_set '{parameter_set}' for algorithm '{algo}'. Available: {list(presets.keys())}")

    params = {**presets[parameter_set], **(overrides or {})}
    return TRACKER_ALGORITHMS[algo](params=params)
