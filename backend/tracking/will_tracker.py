from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from .base import TrackerBase
from .models import TrackingResult


DEFAULT_WILL_PARAMS: Dict[str, Any] = {
    "THRESHOLD_VALUE": 20,
    "MIN_AREA": 10,
    "MAX_AREA": 10000,
    "MAX_JUMP": 500,
    "HOLD_FRAMES": 20,
    "MIN_AREA_RATIO": 0.35,
    "MAX_AREA_RATIO": 2.5,
    "NUM_BG_FRAMES": 300,
    "KERNEL_SIZE": 3,
}


class WillTracker(TrackerBase):
    """Median background subtraction tracker from Will & Pauline notebook."""

    name = "will"

    def __init__(self, params: Optional[Dict[str, Any]] = None):
        merged = {**DEFAULT_WILL_PARAMS, **(params or {})}
        super().__init__(merged)
        self.reset()

    def reset(self) -> None:
        self._background: Optional[np.ndarray] = None
        self._bg_frames: List[np.ndarray] = []
        self._prev_x: Optional[float] = None
        self._prev_y: Optional[float] = None
        self._prev_area: Optional[float] = None
        self._missing_count = 0
        kernel_size = max(1, int(self.params["KERNEL_SIZE"]))
        self._kernel = np.ones((kernel_size, kernel_size), np.uint8)

    def _ensure_background(self, gray: np.ndarray) -> bool:
        if self._background is not None:
            return True

        self._bg_frames.append(gray)
        needed = max(1, int(self.params["NUM_BG_FRAMES"]))
        if len(self._bg_frames) < needed:
            return False

        self._background = np.median(np.stack(self._bg_frames), axis=0).astype(np.uint8)
        self._bg_frames.clear()
        return True

    def initialize_background(self, frames: List[np.ndarray]) -> None:
        """Initialize the median background before an offline tracking pass."""
        if not frames:
            return

        grayscale_frames = [
            cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame.astype(np.uint8)
            for frame in frames
        ]
        self._background = np.median(np.stack(grayscale_frames), axis=0).astype(np.uint8)
        self._bg_frames.clear()

    def process_frame(self, frame: np.ndarray, frame_idx: int, time_s: float) -> Optional[TrackingResult]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame.astype(np.uint8)

        if not self._ensure_background(gray):
            return None

        diff = cv2.absdiff(gray, self._background)
        _, mask = cv2.threshold(diff, int(self.params["THRESHOLD_VALUE"]), 255, cv2.THRESH_BINARY)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self._kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        candidates: List[Tuple[float, float, float]] = []
        min_area = float(self.params["MIN_AREA"])
        max_area = float(self.params["MAX_AREA"])
        for contour in contours:
            area = cv2.contourArea(contour)
            if min_area < area < max_area:
                m = cv2.moments(contour)
                if m["m00"] != 0:
                    candidates.append((m["m10"] / m["m00"], m["m01"] / m["m00"], area))

        cx, cy, final_area = np.nan, np.nan, np.nan
        raw_x, raw_y = np.nan, np.nan

        if candidates:
            best_candidate: Optional[Tuple[float, float, float]] = None
            if self._prev_x is None or self._prev_y is None:
                raw_candidate = max(candidates, key=lambda c: c[2])
                raw_x, raw_y = raw_candidate[0], raw_candidate[1]
                best_candidate = raw_candidate
            else:
                dists = [np.hypot(c[0] - self._prev_x, c[1] - self._prev_y) for c in candidates]
                nearest_idx = int(np.argmin(dists))
                raw_candidate = candidates[nearest_idx]
                raw_x, raw_y = raw_candidate[0], raw_candidate[1]
                if self._prev_area is not None:
                    min_ratio = float(self.params["MIN_AREA_RATIO"])
                    max_ratio = float(self.params["MAX_AREA_RATIO"])
                    consistent = [
                        (distance, candidate)
                        for distance, candidate in zip(dists, candidates)
                        if min_ratio <= candidate[2] / self._prev_area <= max_ratio
                    ]
                else:
                    consistent = list(zip(dists, candidates))

                if consistent:
                    distance, candidate = min(consistent, key=lambda item: item[0])
                    if distance < float(self.params["MAX_JUMP"]):
                        best_candidate = candidate

            if best_candidate is not None:
                cx, cy, final_area = best_candidate
                self._prev_x, self._prev_y = cx, cy
                self._prev_area = final_area
                self._missing_count = 0
            else:
                self._missing_count += 1
        else:
            self._missing_count += 1

        if self._missing_count > int(self.params["HOLD_FRAMES"]):
            self._prev_x, self._prev_y, self._prev_area = None, None, None

        return TrackingResult(
            frame=frame_idx,
            time_s=time_s,
            x=float(cx),
            y=float(cy),
            area=float(final_area),
            raw_x=float(raw_x),
            raw_y=float(raw_y),
        )
