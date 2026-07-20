from .CameraSource import CameraSource, DummyCameraSource, MultiCameraSource
from .OpenCVCameraSource import OpenCVCameraSource

try:
	from .PySpinCameraSource import PySpinCameraSource
except Exception:
	# PySpin is optional and may not be available on non-FLIR setups.
	PySpinCameraSource = None