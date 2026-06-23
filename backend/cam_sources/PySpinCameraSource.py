"""
PySpin camera source adapter.

Wraps PySpinCam and PySpinManager to implement the generic CameraSource interface.
Allows PySpin cameras to be used interchangeably with other video sources.
"""

import numpy as np
from typing import Tuple, Optional
from .CameraSource import CameraSource, MultiCameraSource
from .PySpinManager import PySpinManager
from .PySpinManager.PySpinCam import PySpinCam


class PySpinCameraSource(CameraSource):
    """
    Wrapper around PySpinCam to implement CameraSource interface.
    
    Usage:
        manager = PySpinManager()
        source = PySpinCameraSource(manager, camera_index=0)
        ret, frame = source.read()
        source.configure(fps=20, roi=(224, 224, 1600, 1600))
        source.release()
    """

    def __init__(self, manager: PySpinManager, camera_index: int):
        """
        Initialize a PySpin camera source.
        
        Args:
            manager: PySpinManager instance
            camera_index: index or serial number of camera
        """
        self.manager = manager
        self.camera_index = camera_index
        self.cam: PySpinCam = manager.get_camera(camera_index)

    def read(self) -> Tuple[bool, np.ndarray]:
        """Capture frame from PySpin camera."""
        try:
            ret, frame = self.cam.read()
            return ret, frame if ret else np.array([])
        except Exception as e:
            print(f"Error reading from PySpin camera: {e}")
            return False, np.array([])

    def release(self):
        """Release the PySpin camera."""
        try:
            if self.cam is not None:
                self.cam.release()
        except Exception as e:
            print(f"Error releasing PySpin camera: {e}")

    def configure(self, **kwargs):
        """
        Apply PySpin-specific camera settings.
        
        Supported keys:
            - fps: set acquisition frame rate
            - roi: tuple (offset_x, offset_y, width, height)
            - software_trigger: bool, enable software trigger
            - white_balance: dict with 'Red' and/or 'Blue' keys
        """
        try:
            if 'fps' in kwargs:
                self.cam.set_frame_rate(kwargs['fps'])
            if 'roi' in kwargs:
                x, y, w, h = kwargs['roi']
                self.cam.set_roi(x, y, w, h)
            if 'software_trigger' in kwargs and kwargs['software_trigger']:
                self.cam.set_software_trigger()
            if 'white_balance' in kwargs:
                wb = kwargs['white_balance']
                if 'Red' in wb:
                    self.cam.set_white_balance_ratio(wb['Red'], select='Red')
                if 'Blue' in wb:
                    self.cam.set_white_balance_ratio(wb['Blue'], select='Blue')
        except Exception as e:
            print(f"Error configuring PySpin camera: {e}")


class PySpinMultiCameraSource(MultiCameraSource):
    """
    Wrapper around PySpinMultiCam for synchronized multi-camera capture.
    
    Usage:
        manager = PySpinManager()
        multi_source = PySpinMultiCameraSource(manager, camera_indices=[0, 1])
        multi_source.configure(software_trigger=True)
        multi_source.grab()
        ret, frames = multi_source.retrieve()
        multi_source.release()
    """

    def __init__(self, manager: PySpinManager, camera_indices: list):
        """
        Initialize multi-camera source.
        
        Args:
            manager: PySpinManager instance
            camera_indices: list of camera indices or serials
        """
        self.manager = manager
        self.camera_indices = camera_indices
        self.sources = [PySpinCameraSource(manager, idx) for idx in camera_indices]

    def grab(self):
        """Trigger acquisition on all cameras (software sync)."""
        for source in self.sources:
            try:
                source.cam.grab()
            except Exception as e:
                print(f"Error grabbing from camera: {e}")

    def retrieve(self) -> Tuple[bool, list]:
        """Retrieve frames from all cameras."""
        success = True
        frames = []
        for source in self.sources:
            try:
                ret, frame = source.cam.retrieve()
                success &= ret
                frames.append(frame if ret else np.array([]))
            except Exception as e:
                print(f"Error retrieving from camera: {e}")
                success = False
                frames.append(np.array([]))
        return success, frames

    def release(self):
        """Release all cameras."""
        for source in self.sources:
            source.release()

    def configure(self, **kwargs):
        """Apply settings to all cameras."""
        for source in self.sources:
            source.configure(**kwargs)
