from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Tuple

import numpy as np


class CameraSource(ABC):
    @abstractmethod
    def read(self) -> Tuple[bool, np.ndarray]:
        pass

    @abstractmethod
    def release(self):
        pass

    def configure(self, **kwargs):
        pass


class MultiCameraSource(ABC):
    @abstractmethod
    def grab(self):
        pass

    @abstractmethod
    def retrieve(self) -> Tuple[bool, list]:
        pass

    @abstractmethod
    def release(self):
        pass


class DummyCameraSource(CameraSource):
    def __init__(self, width: int = 640, height: int = 480, fps: int = 20):
        self.width = width
        self.height = height
        self.fps = fps
        self.frame_count = 0

    def read(self) -> Tuple[bool, np.ndarray]:
        import cv2

        frame = np.random.randint(0, 256, (self.height, self.width, 3), dtype=np.uint8)
        cv2.putText(frame, f"Frame {self.frame_count}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        self.frame_count += 1
        return True, frame

    def release(self):
        pass

    def configure(self, **kwargs):
        if 'fps' in kwargs:
            self.fps = kwargs['fps']
        if 'width' in kwargs:
            self.width = kwargs['width']
        if 'height' in kwargs:
            self.height = kwargs['height']
