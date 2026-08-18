from .CameraSource import CameraSource, MultiCameraSource
from .OpenCVCameraSource import OpenCVCameraSource

try:
    from .PySpinCameraSource import PySpinCameraSource
except Exception:
    PySpinCameraSource = None