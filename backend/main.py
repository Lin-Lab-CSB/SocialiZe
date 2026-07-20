import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers import api, ws
from contextlib import asynccontextmanager
# from routers import api
from cam_sources.OpenCVCameraSource import OpenCVCameraSource
from camera_config import get_default_camera_source


from fastapi.middleware.cors import CORSMiddleware

# Initialize your camera source at startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # # Example: use OpenCV webcam
    # camera_source = OpenCVCameraSource(0)
    # camera_source.configure(fps=20, width=1920, height=1200)
    
    # # Set it globally so ws.py uses it
    # ws.set_camera_source(camera_source)
    
    # print("Camera source initialized and set")

    yield

    # Release camera source
    try:
        camera_source = ws.get_camera_source()
        if not camera_source:
            print("Camera source does not exist.")
        if camera_source is not None:
            camera_source.release()
            print("Camera source released")
    except Exception as e:
        print(f"Error releasing camera source: {e}")


app = FastAPI(title="socialiZe", version="0.1.0", summary="A user-friendly suite of tools to study the social behaviour of zebrafish.", lifespan=lifespan)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create the directories if they don't exist
os.makedirs("uploads", exist_ok=True)
os.makedirs("trajectories", exist_ok=True)
os.makedirs("recordings", exist_ok=True)

app.include_router(api.router, prefix="/api")
app.include_router(ws.router, prefix="/ws")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/trajectories", StaticFiles(directory="trajectories"), name="trajectories")
app.mount("/recordings", StaticFiles(directory="recordings"), name="recordings")
