"""
OpenCV camera/video source adapter.

Wraps cv2.VideoCapture to implement the generic CameraSource interface.
Works with USB webcams, video files, and network streams.
"""

from __future__ import annotations

import numpy as np
import cv2
from typing import Tuple
from .CameraSource import CameraSource


class OpenCVCameraSource(CameraSource):
    """
    Wrapper around cv2.VideoCapture to implement CameraSource interface.
    
    Supports:
    - USB webcams: OpenCVCameraSource(0)
    - Video files: OpenCVCameraSource("video.mp4")
    - IP cameras/RTSP: OpenCVCameraSource("rtsp://example.com/stream")
    
    Usage:
        # From webcam
        source = OpenCVCameraSource(0)
        source.configure(fps=20, width=1920, height=1200)
        ret, frame = source.read()
        source.release()
        
        # From file
        source = OpenCVCameraSource("recorded_video.mp4")
        while True:
            ret, frame = source.read()
            if not ret:
                break
        source.release()
    """

    def __init__(self, source: int | str = 0, api_preference: int = cv2.CAP_ANY):
        """
        Initialize OpenCV video capture.
        
        Args:
            source: camera index (int, e.g. 0), file path (str), or RTSP URL (str)
            api_preference: cv2 API backend (CAP_ANY, CAP_DSHOW, CAP_V4L2, etc.)
        """
        self.source = source
        self.cap = cv2.VideoCapture(source, api_preference)
        
        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open video source: {source}")
        
        self._fps = None
        self._width = None
        self._height = None

    def read(self) -> Tuple[bool, np.ndarray]:
        """Read next frame from video source."""
        try:
            ret, frame = self.cap.read()
            return ret, frame if ret else np.array([])
        except Exception as e:
            print(f"Error reading from OpenCV source: {e}")
            return False, np.array([])

    def release(self):
        """Release the video capture object."""
        try:
            if self.cap is not None:
                self.cap.release()
        except Exception as e:
            print(f"Error releasing OpenCV source: {e}")

    def configure(self, **kwargs):
        """
        Configure OpenCV video capture properties.
        
        Supported keys:
            - fps: set frames per second (CAP_PROP_FPS)
            - width: frame width (CAP_PROP_FRAME_WIDTH)
            - height: frame height (CAP_PROP_FRAME_HEIGHT)
            - brightness: brightness adjustment
            - contrast: contrast adjustment
            - saturation: color saturation
            - hue: hue adjustment
            - exposure: exposure compensation
            - autofocus: enable/disable autofocus
            - focus: manual focus distance
        """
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
            
            # Common properties with sensible defaults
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
        """Get FPS of the video source."""
        return self.cap.get(cv2.CAP_PROP_FPS)

    def get_frame_count(self) -> int:
        """Get total frame count (if available)."""
        return int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

    def get_frame_size(self) -> Tuple[int, int]:
        """Get current frame size (width, height)."""
        w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return w, h
