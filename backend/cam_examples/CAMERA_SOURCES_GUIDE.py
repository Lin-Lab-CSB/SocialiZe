"""
Camera Source Abstraction Guide and Examples

This document shows how to use the generalized CameraSource interface with
different backends (PySpin, OpenCV) and how to add custom sources.
"""

# ============================================================================
# QUICK START
# ============================================================================

# Example 1: Use PySpin camera (your existing setup)
# ================================================
from PySpinManager import PySpinManager
from PySpinCameraSource import PySpinCameraSource
from routers.ws import set_camera_source

# Initialize PySpin
manager = PySpinManager()
pyspin_source = PySpinCameraSource(manager, camera_index=0)

# Configure camera (optional)
pyspin_source.configure(
    fps=20,
    roi=(224, 224, 1600, 1600),  # optional ROI
    white_balance={'Red': 1.18, 'Blue': 1.46}
)

# Set as the active camera source for the app
set_camera_source(pyspin_source)

# Now start your FastAPI app; ws.py will use this source


# ============================================================================
# Example 2: Use OpenCV camera (USB webcam)
# ============================================================================
from OpenCVCameraSource import OpenCVCameraSource
from routers.ws import set_camera_source

# Open default webcam (device index 0)
opencv_source = OpenCVCameraSource(0)

# Configure camera properties
opencv_source.configure(
    fps=20,
    width=1920,
    height=1200,
    brightness=128,
    contrast=64,
    autofocus=1
)

# Set as active source
set_camera_source(opencv_source)


# ============================================================================
# Example 3: Use OpenCV to stream from a video file
# ================================================
from OpenCVCameraSource import OpenCVCameraSource
from routers.ws import set_camera_source

# Open a video file instead of a camera
video_source = OpenCVCameraSource("path/to/video.mp4")

# Optionally configure
video_source.configure(fps=20)

set_camera_source(video_source)


# ============================================================================
# Example 4: Use OpenCV to stream from an IP camera (RTSP)
# ===========================================================
from OpenCVCameraSource import OpenCVCameraSource
from routers.ws import set_camera_source

# Many IP cameras support RTSP
rtsp_url = "rtsp://admin:password@192.168.1.100:554/stream"
rtsp_source = OpenCVCameraSource(rtsp_url)

set_camera_source(rtsp_source)


# ============================================================================
# Example 5: Use the dummy source for testing (no hardware needed)
# ==================================================================
from CameraSource import DummyCameraSource
from routers.ws import set_camera_source

# Generates random test frames
dummy_source = DummyCameraSource(width=1920, height=1200, fps=20)

set_camera_source(dummy_source)


# ============================================================================
# Example 6: Create a custom camera source
# ==========================================
import numpy as np
from CameraSource import CameraSource

class MyCustomCameraSource(CameraSource):
    """
    Example custom camera source.
    Could read from a USB image acquisition device, a custom Python library,
    or any other video stream source.
    """
    
    def __init__(self, config=None):
        self.config = config or {}
        # Initialize your custom hardware/library here
        print("Custom camera source initialized")
        self.frame_counter = 0
    
    def read(self):
        """
        Capture and return the next frame.
        
        Returns:
            (success, frame) where frame is a numpy array (BGR or grayscale)
        """
        try:
            # TODO: Replace with your actual frame capture logic
            # For now, return a dummy frame
            frame = np.random.randint(0, 256, (1200, 1920, 3), dtype=np.uint8)
            self.frame_counter += 1
            return True, frame
        except Exception as e:
            print(f"Error in custom read: {e}")
            return False, np.array([])
    
    def release(self):
        """Clean up resources."""
        print("Custom camera source released")
    
    def configure(self, **kwargs):
        """Apply any custom settings."""
        self.config.update(kwargs)
        print(f"Custom camera configured: {self.config}")

# Use it like any other source:
from routers.ws import set_camera_source

custom_source = MyCustomCameraSource()
custom_source.configure(resolution="4K", fps=60)
set_camera_source(custom_source)


# ============================================================================
# Example 7: Multi-camera setup with PySpin
# ===========================================
from PySpinManager import PySpinManager
from PySpinCameraSource import PySpinMultiCameraSource
from routers.ws import set_camera_source

manager = PySpinManager()

# Create multi-camera source (software-synchronized)
multi_source = PySpinMultiCameraSource(manager, camera_indices=[0, 1])

# Configure all cameras at once
multi_source.configure(
    fps=20,
    software_trigger=True
)

# Note: For multi-camera, you'd need to extend ws.py to support
# multi_source.grab() / multi_source.retrieve() instead of single read()
# See PySpinMultiCameraSource for the interface.


# ============================================================================
# INTEGRATION WITH FASTAPI / MAIN.PY
# ============================================================================

# In your main.py or app initialization:

from fastapi import FastAPI
from routers import ws
from OpenCVCameraSource import OpenCVCameraSource

app = FastAPI()

# Initialize your camera source at startup
@app.on_event("startup")
async def startup_event():
    # Example: use OpenCV webcam
    camera_source = OpenCVCameraSource(0)
    camera_source.configure(fps=20, width=1920, height=1200)
    
    # Set it globally so ws.py uses it
    ws.set_camera_source(camera_source)
    
    print("Camera source initialized and set")

@app.on_event("shutdown")
async def shutdown_event():
    # If needed, you can clean up here too
    # (ws.py already releases it in the finally block)
    pass

# Include the WebSocket router
app.include_router(ws.router)


# ============================================================================
# KEY DESIGN PRINCIPLES
# ============================================================================

# 1. **Abstraction**: CameraSource is the common interface.
#    - read() -> (bool, np.ndarray)
#    - release()
#    - configure(**kwargs)
#    Any implementation is compatible with ws.py without changes.

# 2. **Extensibility**: Add custom sources by subclassing CameraSource.
#    No need to modify ws.py or other core code.

# 3. **Flexibility**: Supports any backend:
#    - Hardware: PySpin cameras, USB webcams
#    - Files: MP4, AVI, raw video
#    - Network: RTSP streams, IP cameras
#    - Testing: Dummy frames for development

# 4. **Configuration**: Each source has its own configure() method.
#    Common keys (fps, width, height) work across sources.
#    Backend-specific keys are supported when relevant.

# 5. **Resource Management**: release() ensures cleanup.
#    ws.py calls it in finally block on shutdown.


# ============================================================================
# TROUBLESHOOTING
# ============================================================================

# Issue: "No camera source configured"
# ----
# Solution: Call set_camera_source(source) before starting the WebSocket server.
#           (You'll see a warning and it will use DummyCameraSource as fallback.)

# Issue: Camera not opening
# ----
# OpenCV:
#   - Webcam might be busy. Close other applications using it.
#   - Check device index: try 0, 1, 2, etc.
#   - For IP camera, verify RTSP URL and network connectivity.
# PySpin:
#   - PySpin library must be installed and configured.
#   - Camera must be connected and powered.
#   - Check if already in use by another process.

# Issue: Frames are corrupt, frozen, or wrong color
# ----
# - Check frame size and format (should be BGR for OpenCV)
# - Verify camera/source is properly configured
# - Check if frame is being resized correctly in ws.py

# Issue: Performance is slow
# ----
# - Reduce resolution in configure()
# - Lower frame rate (fps parameter)
# - For network streams (RTSP), check bandwidth


# ============================================================================
# ADDING A NEW CAMERA BACKEND
# ============================================================================

# 1. Create a new file: YourCameraSource.py
# 2. Subclass CameraSource
# 3. Implement read(), release(), configure()
# 4. Import and use set_camera_source(YourCameraSource(...))

# Example:
# 
# from CameraSource import CameraSource
# import your_camera_library
# 
# class YourCameraSource(CameraSource):
#     def __init__(self, device_id):
#         self.device = your_camera_library.open(device_id)
#     
#     def read(self):
#         frame = self.device.capture()
#         return True, frame
#     
#     def release(self):
#         self.device.close()
#     
#     def configure(self, **kwargs):
#         if 'fps' in kwargs:
#             self.device.set_fps(kwargs['fps'])


