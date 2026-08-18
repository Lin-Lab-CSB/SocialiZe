from __future__ import annotations

import csv
from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np

from .base import TrackerBase
from .factory import get_tracker_algorithm_label
from .models import TrackingResult


@dataclass
class TrackingSession:
    tracker: TrackerBase
    algorithm: str
    parameter_set: str
    rows: List[Dict] = field(default_factory=list)

    def process(self, frame: np.ndarray, frame_idx: int, time_s: float) -> TrackingResult | None:
        result = self.tracker.process_frame(frame=frame, frame_idx=frame_idx, time_s=time_s)
        if result is None:
            return None

        row = result.to_dict()
        row["algorithm"] = get_tracker_algorithm_label(self.algorithm)
        row["parameter_set"] = self.parameter_set
        self.rows.append(row)
        return result

    def export_csv(self, csv_path: str) -> None:
        fieldnames = [
            "frame",
            "time_s",
            "x",
            "y",
            "raw_x",
            "raw_y",
            "area",
            "algorithm",
            "parameter_set",
        ]

        with open(csv_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for row in self.rows:
                normalized = {key: row.get(key, "") for key in fieldnames}
                writer.writerow(normalized)
