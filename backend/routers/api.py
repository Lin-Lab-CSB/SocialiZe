import asyncio
import csv
import io
import json
import mimetypes
import os
from datetime import datetime
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
from typing import Any, Dict, List, Optional
from routers import ws

import matplotlib.pyplot as plt
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from camera_config import get_default_camera_source, get_cv_cam_sources, create_camera_source
import cv2
from tracking import (
    TrackingSession,
    create_tracker,
    get_tracker_algorithm_label,
    get_tracker_algorithm_slug,
)

router = APIRouter()
offline_tracking_cancel = threading.Event()


def _resolve_ffmpeg_exe() -> Optional[str]:
    """Return an ffmpeg executable path from PATH or bundled imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe

    try:
        import imageio_ffmpeg                

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def _get_video_codec_tag(video_path: str) -> str:
    """Best-effort FOURCC tag probe using OpenCV, normalized to lowercase."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return ""
    try:
        fcc = int(cap.get(cv2.CAP_PROP_FOURCC) or 0)
        tag = "".join(chr((fcc >> (8 * i)) & 0xFF) for i in range(4))
        return (tag or "").strip().lower()
    except Exception:
        return ""
    finally:
        cap.release()


def _transcode_video_for_browser(input_path: str) -> str:
    """Transcode a video into a browser-friendly MP4 and return the output path.

    Strategy:
    1) Use ffmpeg with H.264 + yuv420p + faststart when available.
    2) If ffmpeg is unavailable/fails, raise and let caller fall back to original.
    """
    source = Path(input_path)
    stem = source.stem
    output_path = source.with_name(f"{stem}_web.mp4")

    ffmpeg = _resolve_ffmpeg_exe()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not available for transcoding")

    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "23",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-an",
        str(output_path),
    ]

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not output_path.exists() or output_path.stat().st_size == 0:
        stderr_tail = (proc.stderr or "")[-800:]
        raise RuntimeError(f"ffmpeg transcode failed: {stderr_tail}")

    return str(output_path)


async def _run_blocking(func, *args, **kwargs):
    """Run blocking work in a thread, compatible with Python 3.8+."""
    if hasattr(asyncio, "to_thread"):
        return await asyncio.to_thread(func, *args, **kwargs)

    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: func(*args, **kwargs))


class DataModel(BaseModel):
    x: float
    y: float
    angle: float
    timestamp: float

class LogData(BaseModel):
    path: str = Field(..., example="/home/user/Projects/ProjectName")
    filename: str = Field(..., example="test.json")
    data: List[DataModel]

class CamSource(BaseModel):
    device: str


class TrackingConfigRequest(BaseModel):
    enabled: Optional[bool] = None
    algorithm: Optional[str] = None
    parameter_set: Optional[str] = None
    params: Optional[Dict[str, Any]] = None


class OfflineTrackingRequest(BaseModel):
    video_filename: str
    algorithm: Optional[str] = None
    parameter_set: Optional[str] = None
    params: Optional[Dict[str, Any]] = None


                                                                   

@router.get(
        "/ping",
        name="Ping",
        summary="Ping the server to check if it is running.", 
        response_description="Pong!",
        response_model=dict)
async def ping():
    return {"message": "pong"}


@router.post(
        "/echo",
        name="Echo",
        summary="Echo the data back to the client.",
        response_description="The data that was sent to the server.",
        response_model=dict,
        openapi_extra={
            "example": {
                "data": {
                    "foo": "bar"
                }
            }
        })
async def echo(data):
    return data

                                                                          

@router.get(
    "/camera/camera-ready",
    name="Camera Ready",
    summary="Return whether the camera source has been initialized",
    response_description="Camera readiness status",
)
async def camera_ready():
                                                             
    try:
        from routers import ws as ws_router
        ready = ws_router.camera_source is not None
    except Exception:
        ready = False
    return {"ready": ready}

@router.post(
        "/camera/set",
        name="Set Camera Source",
        response_description="A success message.",
)
async def set_camera(source: CamSource):
                                       
    cam_args = {}
    device = int(source.device)
    if device == 0:
        cam_args = {
                'source_type': 'pyspin',
                'camera_index': 0,
                'config': {
                    'fps': 25,
                    'roi': (224, 224, 1600, 1600),
                    'white_balance': {'Red': 1.18, 'Blue': 1.46},
                }
            }
    else:
        api_preference = cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY
        cam_args = {
            'source_type': 'opencv',
            'device': device - 1,
            'api_preference': api_preference,
            'config': {
                'fps': 25,
                'width': 1920,
                'height': 1200,
                                    
                                 
            }
        }
                                                 
    try:
        print("creating camera source")
                                                                                                       
                                                                                                   
        if device == 0:
            max_attempts = 3
            last_error: Optional[Exception] = None
            src = None

            for attempt in range(1, max_attempts + 1):
                try:
                    src = await _run_blocking(create_camera_source, **cam_args)
                    break
                except Exception as attempt_error:
                    last_error = attempt_error
                    print(f"PySpin init attempt {attempt}/{max_attempts} failed: {attempt_error}")
                    if attempt < max_attempts:
                        await asyncio.sleep(0.35 * attempt)

            if src is None:
                raise last_error if last_error is not None else RuntimeError("Unknown PySpin initialization error")
        else:
            src = await _run_blocking(create_camera_source, **cam_args)

        ws.set_camera_source_info({
            "selected_device": source.device,
            "camera_args": cam_args,
            "configured_at": datetime.now().isoformat(),
        })
        print("setting camera source")
                                                                    
        await ws.async_set_camera_source(src)
    except Exception as e:
        print(f"Error setting camera source: {e}")
        if device == 0 and isinstance(e, KeyError):
            msg = (
                "Could not start PySpin camera: no compatible camera was detected. "
                "Check that the camera is connected and powered on, the Spinnaker SDK "
                "is installed, and no other application is using the camera."
            )
        else:
            msg = f"Could not start camera source: {e}"
        return JSONResponse(status_code=400, content={"message": msg})
    return {"message": "Camera Source set"}


@router.get(
        "/camera/get-cv-cameras",
        name="Get OpenCV Camera Sources",
        response_description="OpenCV camera indices that are active.",
)
async def get_camera_sources():
    srcs = get_cv_cam_sources()
    print(srcs)
    return {"response": srcs}


@router.get(
        "/recording/pick-directory",
        name="Pick Recording Directory",
        response_description="Open a native folder picker and return the selected directory.",
)
async def pick_recording_directory():
    def choose_directory() -> str:
        try:
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            selected = filedialog.askdirectory(title="Choose recordings directory")
            root.destroy()
            return selected
        except Exception as error:
            raise RuntimeError(f"Unable to open the folder picker: {error}") from error

    try:
        return {"path": await _run_blocking(choose_directory)}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.post(
        "/camera/close",
        name="Close the currently used camera.",
        response_description="Success message.",
)
async def close_camera_source():
                                                             
    try:
        from routers import ws as ws_router
                                                                          
        await ws_router.async_set_camera_source(None)
        ws_router.set_camera_source_info({})
        msg = "Success"
    except Exception as e:
        print(f"Error closing camera source: {e}")
        msg = "Closure Failed"
    return {"message": msg}


@router.get(
        "/tracking/options",
        name="Tracking Options",
        response_description="Available tracking algorithms and presets.",
)
async def tracking_options():
    from tracking import DEFAULT_TRACKER_PRESETS, TRACKER_ALGORITHMS

    return {
        "algorithms": sorted(list(TRACKER_ALGORITHMS.keys())),
        "presets": DEFAULT_TRACKER_PRESETS,
    }


@router.get(
        "/tracking/config",
        name="Get Tracking Config",
        response_description="Current default tracking configuration.",
)
async def get_tracking_config():
    return ws.get_tracking_config()


@router.post(
        "/tracking/config",
        name="Set Tracking Config",
        response_description="Updated default tracking configuration.",
)
async def set_tracking_config(config: TrackingConfigRequest):
    try:
        updated = ws.set_tracking_config(config.model_dump(exclude_none=True))
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {"success": True, "config": updated}


def _run_offline_tracking(request: OfflineTrackingRequest) -> Dict[str, Any]:
    offline_tracking_cancel.clear()
    source_path = os.path.join("uploads", request.video_filename)
    if not os.path.exists(source_path):
        raise ValueError(f"Video file not found: {request.video_filename}")

    current_config = ws.get_tracking_config()
    algorithm = str(request.algorithm or current_config.get("algorithm", "will")).lower()
    parameter_set = str(request.parameter_set or current_config.get("parameter_set", "set2_balanced"))

    merged_params: Dict[str, Any] = {}
    default_params = current_config.get("params", {})
    if isinstance(default_params, dict):
        merged_params.update(default_params)
    if isinstance(request.params, dict):
        merged_params.update(request.params)

    tracker = create_tracker(
        algorithm=algorithm,
        parameter_set=parameter_set,
        overrides=merged_params,
    )

    capture = cv2.VideoCapture(source_path)
    if not capture.isOpened():
        raise ValueError(f"Unable to open video file: {request.video_filename}")

    try:
        fps = capture.get(cv2.CAP_PROP_FPS) or 20.0
        session = TrackingSession(tracker=tracker, algorithm=algorithm, parameter_set=parameter_set)
        frame_idx = 0

        initialize_background = getattr(tracker, "initialize_background", None)
        if callable(initialize_background):
            background_frame_count = max(1, int(tracker.params.get("NUM_BG_FRAMES", 1)))
            background_frames = []
            for _ in range(background_frame_count):
                if offline_tracking_cancel.is_set():
                    raise RuntimeError("Offline tracking canceled")
                ret, frame = capture.read()
                if not ret:
                    break
                background_frames.append(frame)

            initialize_background(background_frames)
            rewound = capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            if not rewound:
                for frame in background_frames:
                    session.process(frame=frame, frame_idx=frame_idx, time_s=frame_idx / fps)
                    frame_idx += 1
            background_frames.clear()

        while True:
            if offline_tracking_cancel.is_set():
                raise RuntimeError("Offline tracking canceled")
            ret, frame = capture.read()
            if not ret:
                break

            session.process(frame=frame, frame_idx=frame_idx, time_s=frame_idx / fps)
            frame_idx += 1

        os.makedirs("trajectories", exist_ok=True)
        stem = os.path.splitext(os.path.basename(request.video_filename))[0]
        output_filename = f"{stem}_{get_tracker_algorithm_slug(algorithm)}_{parameter_set}_tracking.csv"
        output_path = os.path.join("trajectories", output_filename)
        session.export_csv(output_path)

        return {
            "success": True,
            "input_video": request.video_filename,
            "output_filename": output_filename,
            "output_path": f"/trajectories/{output_filename}",
            "processed_frames": frame_idx,
            "tracked_rows": len(session.rows),
            "algorithm": algorithm,
            "algorithm_label": get_tracker_algorithm_label(algorithm),
            "parameter_set": parameter_set,
        }
    finally:
        capture.release()


@router.post(
    "/tracking/offline",
    name="Offline Tracking",
    response_description="Track an uploaded video and export a CSV without live recording.",
)
async def offline_tracking(request: OfflineTrackingRequest):
    try:
        result = await _run_blocking(_run_offline_tracking, request)
    except Exception as e:
        return {"success": False, "error": str(e)}

    return result


@router.post(
    "/tracking/offline/cancel",
    name="Cancel Offline Tracking",
    response_description="Cancel all offline tracking jobs.",
)
async def cancel_offline_tracking():
    offline_tracking_cancel.set()
    return {"success": True}


######################## Other endpoints ########################


@router.post(
    "/plot",
    name="Plot",
    summary="Plot the given data.",
)
async def plot_data(data: List[Dict[str, float]]):

    print("Plotting data")

    plt.ioff()                                                     

    x_values = [data[i]['x'] for i in range(len(data))]
    y_values = [data[i]['y'] for i in range(len(data))]
    timestamps = [data[i]['timestamp'] for i in range(len(data))]

    fig, ax = plt.subplots()
    ax.plot(x_values, y_values)

                                       
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
        plot_filepath = temp_file.name
        plt.savefig(plot_filepath, format='png')

                                         
    with open(plot_filepath, "rb") as file:
        plot_data = file.read()

    return StreamingResponse(io.BytesIO(plot_data), media_type="image/png")


@router.get("/download/{filename}")
async def download_video(filename: str):
    safe_filename = os.path.basename(str(filename or "")).strip()
    if not safe_filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    print("Attempting to download file:", safe_filename)

    candidate_paths = [
        os.path.join("recordings", safe_filename),
        os.path.join("uploads", safe_filename),
        os.path.join(os.path.expanduser("~"), "Documents", "socialiZe", "recordings", safe_filename),
    ]

    for file_path in candidate_paths:
        if os.path.exists(file_path):
            return FileResponse(file_path)

    raise HTTPException(status_code=404, detail="File not found")


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    print("Attempting to upload file")

    raw_name = os.path.basename(str(file.filename or "")).strip()
    if not raw_name:
        raise HTTPException(status_code=400, detail="Missing filename")

                                                                             
    safe_name = re.sub(r"[^A-Za-z0-9._\- ]", "_", raw_name)
    if not safe_name:
        raise HTTPException(status_code=400, detail="Invalid filename")

    os.makedirs("uploads", exist_ok=True)
    os.makedirs("trajectories", exist_ok=True)

                                  
    guessed_mime = mimetypes.guess_type(safe_name)[0] or ""
    content_type = str(file.content_type or "")
    is_video = guessed_mime.startswith('video') or content_type.startswith('video/')

    if is_video:
        upload_path = os.path.join('uploads', safe_name)
        with open(upload_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)

                                                                                       
        ext = Path(safe_name).suffix.lower()
        web_friendly_exts = {".mp4", ".webm", ".ogg", ".ogv"}
        safe_codec_tags = {"h264", "avc1", "vp80", "vp90", "av01"}
        codec_tag = _get_video_codec_tag(upload_path)

        playback_name = safe_name
        playback_rel = f"/uploads/{safe_name}"
        playback_size = os.path.getsize(upload_path)
        transcoded = False

                                                                                             
        should_transcode = (ext not in web_friendly_exts) or (
            ext == ".mp4" and codec_tag and codec_tag not in safe_codec_tags
        )

        if should_transcode:
            try:
                playback_path = _transcode_video_for_browser(upload_path)
                playback_name = os.path.basename(playback_path)
                playback_rel = f"/uploads/{playback_name}"
                playback_size = os.path.getsize(playback_path)
                transcoded = True
            except Exception as err:
                print(f"Video transcode failed, using original: {err}")

                                               
        return {
            "filepath": playback_rel,
            "filesize": playback_size,
            "raw_filename": playback_name,
            "original_filename": safe_name,
            "transcoded": transcoded,
            "codec_tag": codec_tag,
        }
    
                                 
    elif safe_name.lower().endswith('.csv'):
        trajectory_path = os.path.join('trajectories', safe_name)
        with open(trajectory_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
        
                                                     
                                                                                          
        num_lines = 0
        with open(trajectory_path, 'r', encoding='utf-8', errors='ignore', newline='') as buffer:
            reader = csv.reader(buffer)
            header = next(reader, None)
            if not header:
                raise HTTPException(status_code=400, detail="CSV file is empty")

            normalized_header = {str(name or "").strip().lower() for name in header}
            has_xy = "x" in normalized_header and "y" in normalized_header
            non_empty_header_count = sum(1 for name in header if str(name or "").strip())
            has_third_column = non_empty_header_count >= 3
            if not has_xy or not has_third_column:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid trajectory CSV format. Expected headers with x, y, and at least one additional column.",
                )

                                              
            num_lines = 1 + sum(1 for _ in reader)
        
        return {
            "filepath": f"/trajectories/{safe_name}",
            "filesize": os.path.getsize(trajectory_path),
            "raw_filename": safe_name,
            "num_lines": num_lines,
        }

                                                                
    raise HTTPException(status_code=400, detail="Invalid file format")

@router.post("/log/")
async def log_data(log_data: LogData):
    print("Logging data to file:", log_data.filename)
    print("Directory:", log_data.path)

                                        
    documents_dir = os.path.join(os.path.expanduser('~'), 'Documents')

                                           
    save_dir = log_data.path.split('/')[:-1]
    save_dir = '/'.join(save_dir)
    print(os.path.join(documents_dir, save_dir))

                                                                                   
    if not os.path.exists(os.path.join(documents_dir, save_dir)):
                              
        os.makedirs(os.path.join(documents_dir, save_dir))

                                  
    if log_data.filename.endswith('.json'):
                                       
        with open(os.path.join(documents_dir, save_dir, log_data.filename), 'w') as buffer:
            json.dump(log_data.model_dump(include={'data'}), buffer, indent=4)

        return {"success": True}
    
                                                 
    return {"error": "Invalid file format"}
