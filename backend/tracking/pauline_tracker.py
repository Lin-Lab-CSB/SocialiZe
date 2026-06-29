from __future__ import annotations

import math
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np

from .base import TrackerBase
from .models import TrackingResult


DEFAULT_PAULINE_PARAMS: Dict[str, Any] = {
    "MOG2_HISTORY": 1000,
    "MOG2_THRESHOLD": 8,
    "MIN_AREA": 10,
    "MAX_AREA": 10000,
    "MAX_JUMP": 300,
    "DETECT_SHADOWS": True,
}


class PaulineTracker(TrackerBase):
    """MOG2-based tracker from Will & Pauline notebook."""

    name = "pauline"

    def __init__(self, params: Optional[Dict[str, Any]] = None):
        merged = {**DEFAULT_PAULINE_PARAMS, **(params or {})}
        super().__init__(merged)
        self.reset()

    def reset(self) -> None:
        self._fgbg = cv2.createBackgroundSubtractorMOG2(
            history=int(self.params["MOG2_HISTORY"]),
            varThreshold=float(self.params["MOG2_THRESHOLD"]),
            detectShadows=bool(self.params["DETECT_SHADOWS"]),
        )
        self._fish_loc: Optional[Tuple[float, float]] = None
        self._prev_centroid: Optional[Tuple[float, float]] = None

    def process_frame(self, frame: np.ndarray, frame_idx: int, time_s: float) -> Optional[TrackingResult]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame.astype(np.uint8)

        mask = self._fgbg.apply(gray)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        min_area = float(self.params["MIN_AREA"])
        max_area = float(self.params["MAX_AREA"])
        filtered = [c for c in contours if min_area < cv2.contourArea(c) < max_area]

        cx, cy, final_area = np.nan, np.nan, np.nan
        raw_x, raw_y = np.nan, np.nan

        if filtered:
            fish = max(filtered, key=cv2.contourArea)
            final_area = cv2.contourArea(fish)
            m = cv2.moments(fish)
            if m["m00"] != 0:
                curr_centroid = (float(m["m10"] / m["m00"]), float(m["m01"] / m["m00"]))
                raw_x, raw_y = curr_centroid

                if self._prev_centroid is None or self._fish_loc is None:
                    self._fish_loc = curr_centroid
                else:
                    dist = math.hypot(self._fish_loc[0] - curr_centroid[0], self._fish_loc[1] - curr_centroid[1])
                    if dist > float(self.params["MAX_JUMP"]):
                        self._fish_loc = self._prev_centroid
                    else:
                        self._fish_loc = curr_centroid
                self._prev_centroid = self._fish_loc

        if self._fish_loc is not None:
            cx, cy = self._fish_loc

        return TrackingResult(
            frame=frame_idx,
            time_s=time_s,
            x=float(cx),
            y=float(cy),
            area=float(final_area),
            raw_x=float(raw_x),
            raw_y=float(raw_y),
        )
