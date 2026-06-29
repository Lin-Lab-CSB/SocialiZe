"""
Abstract camera source interface.

This module defines a generalized interface for any camera or video source,
allowing the rest of the application (e.g., WebSocket streaming) to be
agnostic to whether frames come from PySpin, OpenCV, a file, a network stream, etc.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
import numpy as np
from typing import Tuple, Optional


class CameraSource(ABC):
    """
    Abstract base class for any video/camera source.
    
    Subclasses must implement read() and release().
    Optional methods: configure(), supports camera-specific settings.
    """

    @abstractmethod
    def read(self) -> Tuple[bool, np.ndarray]:
        """
        Capture and return the next frame.
        
        Returns:
            (success: bool, frame: np.ndarray)
            - success: True if frame was captured, False on error/EOF
            - frame: BGR or grayscale numpy array, or empty array if failed
        """
        pass

    @abstractmethod
    def release(self):
        """
        Release all resources (close file/connection, stop acquisition, etc.).
        Should be idempotent (safe to call multiple times).
        """
        pass

    def configure(self, **kwargs):
        """
        Optional method to apply camera-specific settings.
        
        Subclasses override to handle relevant config keys.
        By default, ignores all settings (safe fallback).
        
        Args:
            **kwargs: e.g., fps=20, roi=(x, y, w, h), format='BGR8', etc.
        """
        pass


class MultiCameraSource(ABC):
    """
    Abstract base class for synchronized multi-camera sources.
    
    Subclasses implement grab() (trigger all cameras) and retrieve() (get all frames).
    """

    @abstractmethod
    def grab(self):
        """Trigger acquisition on all cameras (e.g., software sync)."""
        pass

    @abstractmethod
    def retrieve(self) -> Tuple[bool, list]:
        """
        Retrieve frames from all cameras.
        
        Returns:
            (success: bool, frames: list of np.ndarray)
            - success: True if all cameras returned valid frames
            - frames: list of BGR/grayscale arrays
        """
        pass

    @abstractmethod
    def release(self):
        """Release all cameras and resources."""
        pass


class DummyCameraSource(CameraSource):
    """
    Dummy camera source for testing: generates random frames.
    Useful for development/debugging without real hardware.
    """

    def __init__(self, width: int = 640, height: int = 480, fps: int = 20):
        self.width = width
        self.height = height
        self.fps = fps
        self.frame_count = 0

    def read(self) -> Tuple[bool, np.ndarray]:
        """Generate a dummy frame with frame counter text."""
        import cv2
        
        frame = np.random.randint(0, 256, (self.height, self.width, 3), dtype=np.uint8)
        # Add frame counter text for visibility
        cv2.putText(frame, f"Frame {self.frame_count}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        self.frame_count += 1
        return True, frame

    def release(self):
        """No resources to release."""
        pass

    def configure(self, **kwargs):
        """Accept fps and size settings."""
        if 'fps' in kwargs:
            self.fps = kwargs['fps']
        if 'width' in kwargs:
            self.width = kwargs['width']
        if 'height' in kwargs:
            self.height = kwargs['height']
