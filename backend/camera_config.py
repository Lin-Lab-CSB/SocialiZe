from typing import List

import cv2

from cam_sources.CameraSource import CameraSource


def create_camera_source(source_type: str, **kwargs) -> CameraSource:
    if source_type == 'pyspin':
        from cam_sources.PySpinManager import PySpinManager
        from cam_sources.PySpinCameraSource import PySpinCameraSource

        manager = PySpinManager()
        camera_index = kwargs.get('camera_index', 0)
        source = PySpinCameraSource(manager, camera_index)

        config = kwargs.get('config', {})
        if config:
            source.configure(**config)

        return source

    if source_type == 'opencv':
        from cam_sources.OpenCVCameraSource import OpenCVCameraSource

        device_or_path = kwargs.get('device', kwargs.get('path', 0))
        api_preference = kwargs.get('api_preference', cv2.CAP_ANY)

        source = OpenCVCameraSource(device_or_path, api_preference=api_preference)

        config = kwargs.get('config', {})
        if config:
            source.configure(**config)

        return source

    raise ValueError(f"Unknown source type: {source_type}")


DEFAULT_CAMERA_CONFIG = {
    'source_type': 'opencv',
    'device': 0,
    'config': {
        'fps': 25,
        'width': 1920,
        'height': 1200,
    },
}


def get_default_camera_source() -> CameraSource:
    return create_camera_source(**DEFAULT_CAMERA_CONFIG)


def get_cv_cam_sources() -> List[int]:
    arr = []
    for i in range(5):
        try:
            cap = cv2.VideoCapture(i)
            if cap.read()[0]:
                arr.append(i)
                cap.release()
        except Exception:
            print(f"No camera at index {i}")
        finally:
            cap.release()
    return arr

