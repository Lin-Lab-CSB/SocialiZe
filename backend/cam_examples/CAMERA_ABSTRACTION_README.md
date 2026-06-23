# Camera Source Abstraction Layer

This refactoring generalizes camera/video source handling in the `socialiZe` application, decoupling the WebSocket streaming logic from hardware-specific implementations.

## Files Created / Modified

### New Files

1. **`CameraSource.py`** – Abstract interface and base classes
   - `CameraSource`: Abstract base for single-camera sources
   - `MultiCameraSource`: Abstract base for multi-camera sources
   - `DummyCameraSource`: Test source that generates random frames

2. **`PySpinCameraSource.py`** – PySpin adapter
   - `PySpinCameraSource`: Wraps existing PySpinCam as a CameraSource
   - `PySpinMultiCameraSource`: Multi-camera PySpin implementation

3. **`OpenCVCameraSource.py`** – OpenCV adapter
   - `OpenCVCameraSource`: Works with USB cameras, video files, and IP streams (RTSP)

4. **`camera_config.py`** – Configuration factory
   - `create_camera_source(source_type, **kwargs)`: Factory to create sources by type
   - `get_default_camera_source()`: Returns the configured default source
   - Configuration presets for PySpin, OpenCV, dummy sources

5. **`CAMERA_SOURCES_GUIDE.py`** – Comprehensive documentation with examples

6. **`example_main.py`** – Integration example for FastAPI app initialization

### Modified Files

- **`routers/ws.py`**
  - Removed hardcoded PySpinManager dependency
  - Added `set_camera_source(source: CameraSource)` function
  - `get_camera_feed()` now works with any CameraSource
  - Properly releases camera on shutdown

## How It Works

### Before (PySpin-specific)
```python
from PySpinManager import PySpinManager

manager = PySpinManager()
camera = manager.get_camera(0)
ret, frame = camera.read()
```
→ Tightly coupled to PySpin hardware

### After (Abstraction layer)
```python
from camera_config import get_default_camera_source
from routers.ws import set_camera_source

source = get_default_camera_source()  # Can be any source type
set_camera_source(source)
# ws.py automatically uses it

ret, frame = source.read()  # Same interface, different backend
```
→ Works with any camera/video source

## Usage Examples

### 1. Keep Using PySpin
```python
from camera_config import create_camera_source

source = create_camera_source('pyspin', camera_index=0, config={
    'fps': 20,
    'roi': (224, 224, 1600, 1600),
    'white_balance': {'Red': 1.18, 'Blue': 1.46}
})
```

### 2. Switch to OpenCV USB Webcam
```python
source = create_camera_source('opencv', device=0, config={
    'fps': 20,
    'width': 1920,
    'height': 1200
})
```

### 3. Stream from Video File
```python
source = create_camera_source('opencv', path='video.mp4')
```

### 4. Stream from IP Camera (RTSP)
```python
source = create_camera_source('opencv', path='rtsp://admin:pass@192.168.1.100:554/stream')
```

### 5. Testing without Hardware
```python
source = create_camera_source('dummy', width=1920, height=1200, fps=20)
```

### 6. Create Custom Source
```python
from CameraSource import CameraSource

class MySource(CameraSource):
    def read(self):
        # Your implementation
        return True, frame_array
    
    def release(self):
        pass
    
    def configure(self, **kwargs):
        pass

# Use like any other source
source = MySource()
```

## Integration Steps

### Step 1: Update `camera_config.py`
Edit `DEFAULT_CAMERA_CONFIG` to match your hardware:

```python
# For PySpin (your current setup)
DEFAULT_CAMERA_CONFIG = {
    'source_type': 'pyspin',
    'camera_index': 0,
    'config': {
        'fps': 20,
        'roi': (224, 224, 1600, 1600),
    }
}

# OR for OpenCV USB camera
DEFAULT_CAMERA_CONFIG = {
    'source_type': 'opencv',
    'device': 0,
    'config': {
        'fps': 20,
        'width': 1920,
        'height': 1200,
    }
}
```

### Step 2: Update `main.py`
(See `example_main.py` for a full example)

```python
from camera_config import get_default_camera_source
from routers import ws

@app.on_event("startup")
async def startup_event():
    source = get_default_camera_source()
    ws.set_camera_source(source)
```

### Step 3: No changes to WebSocket code
`ws.py` works with any CameraSource automatically!

## Benefits

| Aspect | Before | After |
|--------|--------|-------|
| **Hardware dependency** | PySpin only | Any camera/video source |
| **Adding new source type** | Modify `ws.py` | Create new adapter, no changes to core |
| **Testing without hardware** | Not possible | Use DummyCameraSource |
| **Switching cameras** | Change code | Change config |
| **Video files** | Not supported | Supported via OpenCV |
| **IP cameras** | Not supported | Supported via OpenCV RTSP |

## Common Scenarios

### "I want to keep using PySpin"
No problem! It still works exactly the same way, just wrapped in the abstraction layer.

### "I want to test without hardware"
```python
DEFAULT_CAMERA_CONFIG = {'source_type': 'dummy', 'width': 1920, 'height': 1200}
```

### "I want to switch to a USB webcam"
```python
DEFAULT_CAMERA_CONFIG = {
    'source_type': 'opencv',
    'device': 0,
    'config': {'fps': 20, 'width': 1920, 'height': 1200}
}
```

### "I want to support multiple camera types"
Users can pass the source type as a startup parameter:
```python
@app.on_event("startup")
async def startup(source_type: str = "pyspin"):
    source = create_camera_source(source_type)
    ws.set_camera_source(source)
```

## Extending the System

To add a new camera backend:

1. Create a new file (e.g., `MyCustomSource.py`)
2. Subclass `CameraSource` and implement `read()`, `release()`, `configure()`
3. Add a case in `camera_config.create_camera_source()`
4. Document in `CAMERA_SOURCES_GUIDE.py`

No changes to `ws.py` required!

## API Reference

### CameraSource (Abstract)
```python
class CameraSource(ABC):
    def read() -> Tuple[bool, np.ndarray]:
        """Returns (success, frame). Frame is BGR or grayscale numpy array."""
    
    def release():
        """Clean up resources. Idempotent."""
    
    def configure(**kwargs):
        """Optional: apply camera settings."""
```

### Concrete Implementations
- `PySpinCameraSource(manager, camera_index)`
- `OpenCVCameraSource(source_or_path, api_preference)`
- `DummyCameraSource(width, height, fps)`

### WebSocket Integration
```python
from routers.ws import set_camera_source
set_camera_source(your_source)  # Called once at startup
```

## Troubleshooting

**"No camera source configured"**
→ Make sure to call `set_camera_source()` before starting the server or enable fallback to dummy source

**"Camera not opening"**
→ Check device availability, permissions, and that no other process is using it

**"ImportError: cannot import PySpinCameraSource"**
→ PySpin library not installed; use a different source type or install via conda/pip

## Files Summary

```
backend/
├── CameraSource.py              ← Abstract interfaces
├── PySpinCameraSource.py        ← PySpin adapter
├── OpenCVCameraSource.py        ← OpenCV adapter
├── camera_config.py             ← Configuration & factory
├── example_main.py              ← Integration example
├── CAMERA_SOURCES_GUIDE.py      ← Detailed documentation
├── routers/
│   └── ws.py                    ← Updated to use abstraction
└── PySpinManager/               ← Unchanged (still works)
    ├── PySpinManager.py
    └── PySpinCam.py
```

## Next Steps

1. Edit `camera_config.py` to select your camera source
2. Update your `main.py` using the pattern from `example_main.py`
3. Test with a simple script or the dummy source first
4. Run your application!
