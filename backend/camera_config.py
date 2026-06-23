"""
Camera source configuration and initialization.

This module provides a simple way to select and initialize a camera source
for your application. Update this file to choose your camera backend.
"""

from typing import List, Optional
from cam_sources.CameraSource import CameraSource, DummyCameraSource
import cv2

def create_camera_source(source_type: str, **kwargs) -> CameraSource:
    """
    Factory function to create a camera source based on type.
    
    Args:
        source_type: 'pyspin', 'opencv', 'dummy', or other custom type
        **kwargs: arguments to pass to the source constructor
    
    Returns:
        A CameraSource instance ready to use
    
    Examples:
        # PySpin camera (existing setup)
        source = create_camera_source('pyspin', camera_index=0)
        
        # OpenCV webcam
        source = create_camera_source('opencv', device=0)
        
        # OpenCV from file
        source = create_camera_source('opencv', path='video.mp4')
        
        # Dummy source for testing
        source = create_camera_source('dummy', width=1920, height=1200)
    """
    
    if source_type == 'pyspin':
        from cam_sources.PySpinManager import PySpinManager
        from cam_sources.PySpinCameraSource import PySpinCameraSource
        
        manager = PySpinManager()
        camera_index = kwargs.get('camera_index', 0)
        source = PySpinCameraSource(manager, camera_index)
        
        # Apply any additional config
        config = kwargs.get('config', {})
        if config:
            source.configure(**config)
        
        return source
    
    elif source_type == 'opencv':
        from cam_sources.OpenCVCameraSource import OpenCVCameraSource
        
        # Support both 'device' (webcam index) and 'path' (file/RTSP URL)
        device_or_path = kwargs.get('device', kwargs.get('path', 0))
        api_preference = kwargs.get('api_preference', -1)  # -1 means CV_CAP_ANY

        source = OpenCVCameraSource(device_or_path)
        
        # Apply config
        config = kwargs.get('config', {})
        if config:
            source.configure(**config)
        
        return source
    
    elif source_type == 'dummy':
        width = kwargs.get('width', 640)
        height = kwargs.get('height', 480)
        fps = kwargs.get('fps', 20)
        
        source = DummyCameraSource(width=width, height=height, fps=fps)
        
        config = kwargs.get('config', {})
        if config:
            source.configure(**config)
        
        return source
    
    else:
        raise ValueError(f"Unknown source type: {source_type}")


# Example configurations for different scenarios
# Uncomment and customize as needed

# ============================================================
# CONFIG 1: PySpin camera (your current setup)
# ============================================================
# DEFAULT_CAMERA_CONFIG = {
#     'source_type': 'pyspin',
#     'camera_index': 0,
#     'config': {
#         'fps': 20,
#         'roi': (224, 224, 1600, 1600),
#         'white_balance': {'Red': 1.18, 'Blue': 1.46},
#     }
# }

# ============================================================
# CONFIG 2: OpenCV USB webcam
# ============================================================
DEFAULT_CAMERA_CONFIG = {
    'source_type': 'opencv',
    'device': 0,
    'config': {
        'fps': 20,
        'width': 1920,
        'height': 1200,
        # 'brightness': 128,
        # 'autofocus': 1,
    }
}

# ============================================================
# CONFIG 3: OpenCV video file
# ============================================================
# DEFAULT_CAMERA_CONFIG = {
#     'source_type': 'opencv',
#     'path': 'path/to/video.mp4',
#     'config': {
#         'fps': 20,
#     }
# }

# ============================================================
# CONFIG 4: Dummy source for testing
# ============================================================
# DEFAULT_CAMERA_CONFIG = {
#     'source_type': 'dummy',
#     'width': 1920,
#     'height': 1200,
#     'fps': 20,
# }


def get_default_camera_source() -> CameraSource:
    """Create and return the default camera source based on DEFAULT_CAMERA_CONFIG."""
    return create_camera_source(**DEFAULT_CAMERA_CONFIG)


def get_cv_cam_sources() -> List[int]:
    """ Gets a list of OpenCV camera indices that are connected. Checks 5 indices. """
    arr = []
    for i in range(5):
        try:
            cap = cv2.VideoCapture(i)
            if cap.read()[0]:
                arr.append(i)
                cap.release()
        except Exception:
            print(f"No camera at index {i}")
    return arr

