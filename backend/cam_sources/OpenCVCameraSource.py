from __future__ import annotations

from typing import Tuple

import cv2
import numpy as np

from .CameraSource import CameraSource


class OpenCVCameraSource(CameraSource):
    def __init__(self, source: int | str = 0, api_preference: int = cv2.CAP_ANY):
        self.source = source
        self.cap = cv2.VideoCapture(source, api_preference)

        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open video source: {source}")

        self._fps = None
        self._width = None
        self._height = None

    def read(self) -> Tuple[bool, np.ndarray]:
        try:
            ret, frame = self.cap.read()
            return ret, frame if ret else np.array([])
        except Exception as e:
            print(f"Error reading from OpenCV source: {e}")
            return False, np.array([])

    def release(self):
        try:
            if self.cap is not None:
                self.cap.release()
        except Exception as e:
            print(f"Error releasing OpenCV source: {e}")

    def configure(self, **kwargs):
        try:
            if 'fps' in kwargs:
                self._fps = kwargs['fps']
                self.cap.set(cv2.CAP_PROP_FPS, kwargs['fps'])
                print(f"input fps set to {kwargs['fps']}")

            if 'width' in kwargs:
                self._width = kwargs['width']
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, kwargs['width'])

            if 'height' in kwargs:
                self._height = kwargs['height']
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, kwargs['height'])

            property_map = {
                'brightness': cv2.CAP_PROP_BRIGHTNESS,
                'contrast': cv2.CAP_PROP_CONTRAST,
                'saturation': cv2.CAP_PROP_SATURATION,
                'hue': cv2.CAP_PROP_HUE,
                'exposure': cv2.CAP_PROP_EXPOSURE,
                'autofocus': cv2.CAP_PROP_AUTOFOCUS,
                'focus': cv2.CAP_PROP_FOCUS,
                'white_balance': cv2.CAP_PROP_AUTO_WB,
            }

            for key, cv2_prop in property_map.items():
                if key in kwargs:
                    self.cap.set(cv2_prop, kwargs[key])

        except Exception as e:
            print(f"Error configuring OpenCV source: {e}")

    def get_fps(self) -> float:
        return self.cap.get(cv2.CAP_PROP_FPS)

    def get_frame_count(self) -> int:
        return int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

    def get_frame_size(self) -> Tuple[int, int]:
        w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return w, h
