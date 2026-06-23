"""
Example integration of the camera source abstraction into a FastAPI app.

This shows how to initialize your camera and wire it into the WebSocket router.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Import the camera config and router
from camera_config import get_default_camera_source
from routers import ws


def create_app():
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Socialized - Fish Tracking",
        description="Real-time camera streaming and recording system"
    )

    # Add CORS middleware (adjust origins as needed)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize camera source on startup
    @app.on_event("startup")
    async def startup_event():
        """Initialize the camera source when the app starts."""
        try:
            print("Initializing camera source...")
            camera_source = get_default_camera_source()
            
            # Set it globally so ws.py uses it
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
        """Clean up on shutdown."""
        print("Shutting down application...")

    # Include the WebSocket router
    app.include_router(ws.router)

    # Optional: Add a health check endpoint
    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    app = create_app()
    
    # Run the server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
