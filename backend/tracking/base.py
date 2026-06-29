from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import numpy as np

from .models import TrackingResult


class TrackerBase(ABC):
    name: str = "base"

    def __init__(self, params: Optional[Dict[str, Any]] = None):
        self.params = params or {}

    @abstractmethod
    def reset(self) -> None:
        pass

    @abstractmethod
    def process_frame(self, frame: np.ndarray, frame_idx: int, time_s: float) -> Optional[TrackingResult]:
        pass
