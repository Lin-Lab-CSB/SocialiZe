from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from camera_config import get_default_camera_source
from routers import ws


def create_app():
    app = FastAPI(
        title="Socialized - Fish Tracking",
        description="Real-time camera streaming and recording system",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    async def startup_event():
        try:
            print("Initializing camera source...")
            camera_source = get_default_camera_source()
            ws.set_camera_source(camera_source)
            print(f"✓ Camera source initialized: {type(camera_source).__name__}")
        except Exception as e:
            print(f"✗ Error initializing camera: {e}")
            print("  Falling back to dummy camera for testing")
            from backend.cameras.CameraSource import DummyCameraSource
            dummy = DummyCameraSource()
            ws.set_camera_source(dummy)

    @app.on_event("shutdown")
    async def shutdown_event():
        print("Shutting down application...")

    app.include_router(ws.router)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
