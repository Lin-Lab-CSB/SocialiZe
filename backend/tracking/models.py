from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class TrackingResult:
    frame: int
    time_s: float
    x: float
    y: float
    area: float
    raw_x: Optional[float] = None
    raw_y: Optional[float] = None

    def to_dict(self) -> dict:
        row = {
            "frame": self.frame,
            "time_s": self.time_s,
            "x": self.x,
            "y": self.y,
            "area": self.area,
        }
        if self.raw_x is not None:
            row["raw_x"] = self.raw_x
        if self.raw_y is not None:
            row["raw_y"] = self.raw_y
        return row
