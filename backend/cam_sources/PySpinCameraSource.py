import numpy as np
from typing import Tuple

from .CameraSource import CameraSource, MultiCameraSource
from .PySpinManager import PySpinManager
from .PySpinManager.PySpinCam import PySpinCam


class PySpinCameraSource(CameraSource):
    def __init__(self, manager: PySpinManager, camera_index: int):
        self.manager = manager
        self.camera_index = camera_index
        self.cam: PySpinCam = manager.get_camera(camera_index)

    def read(self) -> Tuple[bool, np.ndarray]:
        try:
            ret, frame = self.cam.read()
            return ret, frame if ret else np.array([])
        except Exception as e:
            print(f"Error reading from PySpin camera: {e}")
            return False, np.array([])

    def release(self):
        try:
            if self.cam is not None:
                self.cam.release()
        except Exception as e:
            print(f"Error releasing PySpin camera: {e}")

    def configure(self, **kwargs):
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
    def __init__(self, manager: PySpinManager, camera_indices: list):
        self.manager = manager
        self.camera_indices = camera_indices
        self.sources = [PySpinCameraSource(manager, idx) for idx in camera_indices]

    def grab(self):
        for source in self.sources:
            try:
                source.cam.grab()
            except Exception as e:
                print(f"Error grabbing from camera: {e}")

    def retrieve(self) -> Tuple[bool, list]:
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
        for source in self.sources:
            source.release()

    def configure(self, **kwargs):
        for source in self.sources:
            source.configure(**kwargs)
