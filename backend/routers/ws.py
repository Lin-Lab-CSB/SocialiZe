import asyncio
import csv
import json
import os
from datetime import datetime
from typing import Any, Dict, Optional

import cv2
import numpy as np
from fastapi import APIRouter, WebSocket, Depends
from FrameLogger import AsyncFrameLogger
from cam_sources.CameraSource import CameraSource
from tracking import (
    DEFAULT_TRACKER_PRESETS,
    TRACKER_ALGORITHMS,
    TrackingSession,
    create_tracker,
    get_tracker_algorithm_label,
    get_tracker_algorithm_slug,
)

router = APIRouter()

DEFAULT_RECORDING_FPS = 25  # Frame rate used for recording and tracking timestamps
high_res_frame_size = (1920, 1200)  # High-resolution frame size

# Global camera source (initialized by caller or via config)
camera_source: Optional[CameraSource] = None
camera_source_info: Dict[str, Any] = {}

# Global tracker defaults. These can be updated through API.
tracking_config: Dict[str, Any] = {
    "enabled": True,
    "algorithm": "will",
    "parameter_set": "set2_balanced",
    "params": {},
}

# Lock to synchronize camera swaps and reads to avoid races
camera_lock: asyncio.Lock = asyncio.Lock()


async def _run_blocking(func, *args, **kwargs):
    """Run blocking work in a thread, compatible with Python 3.8+."""
    if hasattr(asyncio, "to_thread"):
        return await asyncio.to_thread(func, *args, **kwargs)

    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: func(*args, **kwargs))

async def async_set_camera_source(source: Optional[CameraSource]):
    """Asynchronously set the camera source while safely releasing the previous one.

    This acquires a lock so the streaming loop won't be reading from the source
    while it is being swapped or released.
    """
    global camera_source
    async with camera_lock:
        prev = camera_source
        camera_source = source
        if source is not None:
            print(f"Camera source set to: {type(source).__name__}")
        else:
            print("Camera source set to: None")

    # Release previous camera outside of lock via thread to avoid blocking the event loop
    if prev is not None:
        try:
            await _run_blocking(prev.release)
        except Exception as e:
            print(f"Error while releasing previous camera source: {e}")

# Backwards-compatible synchronous wrapper (keeps existing callers working)
def set_camera_source(source: CameraSource):
    asyncio.create_task(async_set_camera_source(source))



def get_camera_source():
    """
    Get the camera source, or None if it does not exist.
    """
    global camera_source
    return camera_source


def set_camera_source_info(info: Optional[Dict[str, Any]]) -> None:
    """Store camera source metadata used to initialize the active camera."""
    global camera_source_info
    camera_source_info = dict(info or {})


def get_camera_source_info() -> Dict[str, Any]:
    """Return a copy of camera source metadata for summaries."""
    return dict(camera_source_info)


def set_tracking_config(config_update: Dict[str, Any]) -> Dict[str, Any]:
    """Update default tracking config used when recording starts."""
    global tracking_config

    if "enabled" in config_update:
        tracking_config["enabled"] = bool(config_update["enabled"])

    if "algorithm" in config_update and config_update["algorithm"] is not None:
        algorithm = str(config_update["algorithm"]).lower()
        if algorithm not in TRACKER_ALGORITHMS:
            raise ValueError(f"Unknown tracker algorithm '{algorithm}'")
        tracking_config["algorithm"] = algorithm

    if "parameter_set" in config_update and config_update["parameter_set"] is not None:
        parameter_set = str(config_update["parameter_set"])
        algo = str(tracking_config["algorithm"])
        if parameter_set not in DEFAULT_TRACKER_PRESETS[algo]:
            raise ValueError(
                f"Unknown parameter_set '{parameter_set}' for algorithm '{algo}'"
            )
        tracking_config["parameter_set"] = parameter_set

    if "params" in config_update and config_update["params"] is not None:
        if not isinstance(config_update["params"], dict):
            raise ValueError("tracking params must be an object")
        tracking_config["params"] = config_update["params"]

    return dict(tracking_config)


def get_tracking_config() -> Dict[str, Any]:
    return dict(tracking_config)


async def get_camera_feed():
    """
    Async generator that yields frames from the configured camera source.
    Uses a lock to safely swap camera sources and runs blocking reads in a thread.
    """
    print("in get_camera_feed")

    def resize_and_letterbox(img, target_w, target_h, color=(0, 0, 0)):
        """Resize img to fit into (target_w, target_h) keeping aspect ratio and pad with color.

        Returns an image exactly target_w x target_h.
        """
        # Protect against unexpected shapes
        if img is None:
            return np.zeros((target_h, target_w, 3), dtype=np.uint8)
        if img.size == 0:
            return cv2.resize(img, (target_w, target_h))

        h, w = img.shape[:2]
        if w == 0 or h == 0:
            return cv2.resize(img, (target_w, target_h))

        scale = min(target_w / w, target_h / h)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))
        resized = cv2.resize(img, (new_w, new_h))

        pad_w = target_w - new_w
        pad_h = target_h - new_h
        top = pad_h // 2
        bottom = pad_h - top
        left = pad_w // 2
        right = pad_w - left

        if len(img.shape) == 3 and img.shape[2] == 3:
            return cv2.copyMakeBorder(resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
        else:
            # grayscale
            return cv2.copyMakeBorder(resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color[0])

    try:
        while True:
            # Acquire a snapshot of the current camera source safely
            async with camera_lock:
                src = camera_source
            if src is None:
                await asyncio.sleep(0.05)
                continue

            # Run the blocking read in a thread
            try:
                ret, frame = await _run_blocking(src.read)
            except Exception as e:
                print(f"Error during camera read: {e}")
                await asyncio.sleep(0.01)
                continue

            if not ret:
                # Failed frame, skip
                await asyncio.sleep(0)
                continue

            # Produce a high-resolution frame for recording while preserving aspect ratio
            target_high_w, target_high_h = high_res_frame_size
            high_res_frame = resize_and_letterbox(frame, target_high_w, target_high_h)

            # Produce a preview frame for WebSocket transmission; keep aspect ratio and pad to fixed preview size
            preview_w, preview_h = 960, 600
            resized_frame = resize_and_letterbox(frame, preview_w, preview_h)

            yield high_res_frame, resized_frame

            await asyncio.sleep(0)
    except Exception as e:
        print(f"An error occurred in get_camera_feed: {e}")

async def get_logger():
    # Instantiate the AsyncFrameLogger
    logger = AsyncFrameLogger(db_path='frame_log.db', batch_size=500)
    # Ensure the database is set up
    await logger._setup_db()
    return logger


def get_default_recording_destination() -> str:
    """Return the default recording path relative to the user's Documents folder."""
    return os.path.join("socialiZe", "recordings")


def _write_stimulus_tracking_csv(csv_path: str, rows: list[Dict[str, Any]]) -> None:
    fieldnames = [
        "frame",
        "time_s",
        "stimulus_x",
        "stimulus_y",
        "stimulus_timestamp_ms",
        "stimulus_elapsed_s",
        "requested_speed_px_s",
        "requested_interval_s",
        "fish_x",
        "fish_y",
        "fish_area",
        "fish_raw_x",
        "fish_raw_y",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})

# NOTE: if camera runs below the configured recording fps, output timing will drift.
@router.websocket("/camera-feed")
async def websocket_endpoint(websocket: WebSocket, logger: AsyncFrameLogger = Depends(get_logger)):
    await websocket.accept()
    camera_feed = get_camera_feed()
    # Per-connection synchronization primitives / counters (don't share across connections)
    writer_ready = asyncio.Event()
    frame_count = 0
    is_recording = False
    video_writer: Optional[cv2.VideoWriter] = None
    start_time: Optional[datetime] = None
    duration = 0
    video_save_path = ""
    recording_fps = float(DEFAULT_RECORDING_FPS)
    recording_filename = ""
    recording_full_path = ""
    recording_started_at: Optional[datetime] = None
    stop_reason = "unknown"
    tracking_enabled_for_run = False
    tracking_algorithm_used: Optional[str] = None
    tracking_parameter_set_used: Optional[str] = None
    tracking_params_used: Dict[str, Any] = {}
    tracking_dot_size_percent_for_run: float = 80.0
    camera_info_at_start: Dict[str, Any] = {}
    stimulus_config_for_run: Dict[str, Any] = {}
    tracking_session: Optional[TrackingSession] = None
    tracking_csv_stem: str = ""
    stimulus_position: Optional[Dict[str, float]] = None
    stimulus_tracking_rows: list[Dict[str, Any]] = []

    # Tasks will be assigned below; declare here so inner functions can reference them
    sender_task = None
    receiver_task = None

    async def send_camera_feed():
        nonlocal frame_count, sender_task, receiver_task, tracking_session
        nonlocal is_recording, video_writer, start_time, duration, video_save_path
        nonlocal tracking_dot_size_percent_for_run, stimulus_tracking_rows
        # frame_count is tracked per-connection and reset on each start

        try:
            # camera_feed is now an async generator
            async for high_res_frame, resized_frame in camera_feed:
                # Process tracking early so we can draw on the frame
                tracking_result = None
                if is_recording and tracking_session is not None:
                    try:
                        tracking_result = tracking_session.process(
                            frame=high_res_frame,
                            frame_idx=frame_count,
                            time_s=frame_count / recording_fps,
                        )
                    except Exception as track_err:
                        print(f"Tracking error: {track_err}")

                # Draw tracking marker on both frames if we have valid tracking data
                frame_to_display = resized_frame.copy()
                frame_to_write = high_res_frame.copy()
                
                if tracking_result is not None and np.isfinite(tracking_result.x) and np.isfinite(tracking_result.y):
                    size_scale = max(0.25, float(tracking_dot_size_percent_for_run) / 80.0)
                    hires_radius = max(3, int(round(15 * size_scale)))
                    preview_radius = max(2, int(round(8 * size_scale)))

                    # Draw on high-res frame (for video)
                    x_hires, y_hires = int(tracking_result.x), int(tracking_result.y)
                    cv2.circle(frame_to_write, (x_hires, y_hires), radius=hires_radius, color=(0, 0, 255), thickness=2)
                    
                    # Draw on resized frame (for preview) - scale coordinates
                    scale_x = resized_frame.shape[1] / high_res_frame.shape[1]
                    scale_y = resized_frame.shape[0] / high_res_frame.shape[0]
                    x_preview = int(tracking_result.x * scale_x)
                    y_preview = int(tracking_result.y * scale_y)
                    cv2.circle(frame_to_display, (x_preview, y_preview), radius=preview_radius, color=(0, 0, 255), thickness=2)

                if is_recording:
                    print(f"frame rate: {recording_fps},  duration: {duration},  frame count: {frame_count}")
                    if frame_count < recording_fps * duration:
                        # Capture the timestamp when the frame is processed
                        timestamp = datetime.now()
                        # Asynchronously log the frame with the captured timestamp
                        await logger.log_frame(frame_count, timestamp)

                        await writer_ready.wait()
                        # write in a thread to avoid blocking if OpenCV is slow
                        if video_writer is not None:
                            try:
                                await _run_blocking(video_writer.write, frame_to_write)
                            except Exception as e:
                                print(f"Error writing video frame: {e}")

                        stimulus_row: Dict[str, Any] = {
                            "frame": frame_count,
                            "time_s": frame_count / recording_fps,
                            "stimulus_x": "",
                            "stimulus_y": "",
                        }
                        if stimulus_position is not None:
                            stimulus_row["stimulus_x"] = stimulus_position["x"] * high_res_frame.shape[1]
                            stimulus_row["stimulus_y"] = stimulus_position["y"] * high_res_frame.shape[0]
                            stimulus_row["stimulus_timestamp_ms"] = stimulus_position.get("timestamp_ms", "")
                            stimulus_row["stimulus_elapsed_s"] = stimulus_position.get("elapsed_s", "")
                            stimulus_row["requested_speed_px_s"] = stimulus_position.get("requested_speed_px_s", "")
                            stimulus_row["requested_interval_s"] = stimulus_position.get("requested_interval_s", "")
                        if tracking_result is not None:
                            stimulus_row.update({
                                "fish_x": tracking_result.x,
                                "fish_y": tracking_result.y,
                                "fish_area": tracking_result.area,
                                "fish_raw_x": tracking_result.raw_x if tracking_result.raw_x is not None else "",
                                "fish_raw_y": tracking_result.raw_y if tracking_result.raw_y is not None else "",
                            })
                        stimulus_tracking_rows.append(stimulus_row)

                        # Send tracking data to websocket
                        if tracking_result is not None and np.isfinite(tracking_result.x) and np.isfinite(tracking_result.y):
                            await websocket.send_json({
                                "type": "tracking",
                                "frame": tracking_result.frame,
                                "time_s": tracking_result.time_s,
                                "x": tracking_result.x,
                                "y": tracking_result.y,
                                "area": tracking_result.area,
                                "frame_width": high_res_frame.shape[1],
                                "frame_height": high_res_frame.shape[0],
                            })

                        frame_count += 1
                    else:
                        # Reached duration limit — perform centralized stop/cleanup
                        await stop_recording_and_export(reason="duration_reached")

                # Convert frame to JPEG for WebSocket transmission
                try:
                    ret, jpeg_frame = cv2.imencode('.jpg', frame_to_display)
                    if ret:
                        await websocket.send_bytes(jpeg_frame.tobytes())
                except Exception as e:
                    # If websocket has been closed by client, stop the loop and cancel the receiver
                    print(f"Error encoding/sending frame over websocket: {e}")
                    try:
                        # Cancel receive loop if running
                        if receiver_task is not None and not receiver_task.done():
                            receiver_task.cancel()
                    except Exception:
                        pass

                    # Ensure recording stops and logs are flushed
                    try:
                        await logger.flush()
                    except Exception:
                        pass
                    try:
                        await stop_recording_and_export()
                    except Exception as e2:
                        print(f"Error during cleanup after websocket send failure: {e2}")

                    # Break out of send loop
                    break

                await asyncio.sleep(0)
        except asyncio.CancelledError:
            print("Error - Connection closed (sender)...")
            await logger.flush()
            try:
                await stop_recording_and_export()
            except Exception as e:
                print(f"Error during cleanup after cancel: {e}")
        except Exception as e:
            # Catch-all to ensure unexpected exceptions stop the connection cleanly
            print(f"Unexpected error in send loop: {e}")
            try:
                if receiver_task is not None and not receiver_task.done():
                    receiver_task.cancel()
            except Exception:
                pass
            try:
                await logger.flush()
            except Exception:
                pass
            try:
                await stop_recording_and_export()
            except Exception as e2:
                print(f"Error during cleanup after unexpected send error: {e2}")


    async def receive_messages():
        nonlocal frame_count, sender_task, receiver_task, tracking_session, tracking_csv_stem
        nonlocal stimulus_position, stimulus_tracking_rows
        nonlocal is_recording, video_writer, start_time, duration, video_save_path
        nonlocal recording_fps
        nonlocal recording_filename, recording_full_path, recording_started_at
        nonlocal stop_reason, tracking_enabled_for_run, tracking_algorithm_used
        nonlocal tracking_parameter_set_used, tracking_params_used, tracking_dot_size_percent_for_run, camera_info_at_start
        nonlocal stimulus_config_for_run
        try:
            while True:
                message = await websocket.receive_json()
                print(message)
                command = message.get("command", "")
                if command == "start" and not is_recording:
                    duration = int(message.get("duration", 0))
                    requested_fps = float(message.get("recording_fps", DEFAULT_RECORDING_FPS))
                    recording_fps = max(1.0, requested_fps)
                    requested_tracking_dot_size = float(message.get("tracking_dot_size_percent", 80.0))
                    tracking_dot_size_percent_for_run = max(20.0, min(100.0, requested_tracking_dot_size))
                    requested_stimulus_config = message.get("stimulus_config", {})
                    stimulus_config_for_run = dict(requested_stimulus_config) if isinstance(requested_stimulus_config, dict) else {}
                    start_time = datetime.now()
                    recording_started_at = start_time
                    stop_reason = "in_progress"
                    destination = message.get("recording_directory", message.get("destination", get_default_recording_destination()))

                    # Determine the save path for the video
                    video_save_path, filename = setup_video_recording(destination, message)
                    full_video_path = os.path.join(video_save_path, filename)
                    recording_filename = filename
                    recording_full_path = full_video_path
                    tracking_csv_stem = filename.replace(".mp4", "")

                    async with camera_lock:
                        src = camera_source
                    camera_info_at_start = {
                        "source_class": type(src).__name__ if src is not None else None,
                        "source_details": get_camera_source_info(),
                    }

                    video_writer = cv2.VideoWriter(full_video_path, cv2.VideoWriter_fourcc(*'mp4v'), recording_fps, high_res_frame_size)

                    use_tracking = bool(message.get("tracking_enabled", tracking_config["enabled"]))
                    tracking_enabled_for_run = use_tracking
                    tracking_session = None
                    stimulus_position = None
                    stimulus_tracking_rows = []
                    tracking_algorithm_used = None
                    tracking_parameter_set_used = None
                    tracking_params_used = {}
                    if use_tracking:
                        algorithm = str(message.get("tracker_algorithm", tracking_config["algorithm"]))
                        parameter_set = str(message.get("tracker_parameter_set", tracking_config["parameter_set"]))

                        merged_params: Dict[str, Any] = {}
                        default_params = tracking_config.get("params", {})
                        if isinstance(default_params, dict):
                            merged_params.update(default_params)
                        per_run_params = message.get("tracker_params", {})
                        if isinstance(per_run_params, dict):
                            merged_params.update(per_run_params)

                        tracking_algorithm_used = algorithm
                        tracking_parameter_set_used = parameter_set
                        tracking_params_used = dict(merged_params)

                        try:
                            tracker = create_tracker(
                                algorithm=algorithm,
                                parameter_set=parameter_set,
                                overrides=merged_params,
                            )
                            tracking_session = TrackingSession(
                                tracker=tracker,
                                algorithm=algorithm,
                                parameter_set=parameter_set,
                            )
                            print(f"Tracking enabled: algorithm={algorithm}, parameter_set={parameter_set}")
                        except Exception as e:
                            print(f"Failed to initialize tracker; tracking disabled for this run: {e}")

                    writer_ready.set()
                    # reset per-recording frame counter
                    frame_count = 0
                    is_recording = True
                    print("Recording started")

                elif command == "stop" and is_recording:
                    print("Stop command received")
                    await stop_recording_and_export(reason="manual_stop")
                elif command == "stimulus_position" and is_recording:
                    x = float(message.get("x", "nan"))
                    y = float(message.get("y", "nan"))
                    if np.isfinite(x) and np.isfinite(y):
                        stimulus_position = {
                            "x": max(0.0, min(1.0, x)),
                            "y": max(0.0, min(1.0, y)),
                        }
                        for key in ("timestamp_ms", "elapsed_s", "requested_speed_px_s", "requested_interval_s"):
                            try:
                                value = float(message.get(key, "nan"))
                            except (TypeError, ValueError):
                                continue
                            if np.isfinite(value):
                                stimulus_position[key] = value
                else:
                    print("Skipping command. Invalid.")
        except asyncio.CancelledError:
            print("WebSocket closed (receiver).")
            # Make sure sender quits too
            try:
                if sender_task is not None and not sender_task.done():
                    sender_task.cancel()
            except Exception:
                pass
            try:
                await stop_recording_and_export()
            except Exception as e:
                print(f"Error during cleanup after receiver cancel: {e}")
        except Exception as e:
            # Handle WebSocketDisconnect and other errors cleanly
            print(f"Receive loop exception: {e}")
            try:
                if sender_task is not None and not sender_task.done():
                    sender_task.cancel()
            except Exception:
                pass
            try:
                await stop_recording_and_export()
            except Exception as e2:
                print(f"Error during cleanup after receive exception: {e2}")
            return

    async def stop_recording_and_export(reason: str = "unknown"):
        """Safely stop recording and export video-adjacent artifacts, including metadata."""
        nonlocal is_recording, video_writer, video_save_path, start_time
        nonlocal tracking_session, tracking_csv_stem, stimulus_position, stimulus_tracking_rows
        nonlocal recording_filename, recording_full_path, recording_started_at
        nonlocal stop_reason, tracking_enabled_for_run, tracking_algorithm_used
        nonlocal tracking_parameter_set_used, tracking_params_used, tracking_dot_size_percent_for_run, camera_info_at_start
        nonlocal stimulus_config_for_run

        # If nothing to do, return
        if not is_recording and (video_writer is None):
            return

        stop_reason = reason
        stop_time = datetime.now()
        started_at = recording_started_at
        elapsed_seconds = (stop_time - started_at).total_seconds() if started_at is not None else None

        output_files: Dict[str, Optional[str]] = {
            "video": recording_filename or None,
            "frame_log_csv": None,
            "tracking_csv": None,
            "stimulus_tracking_csv": None,
            "summary_json": None,
        }

        is_recording = False
        start_time = None

        # Release video writer if present
        try:
            if video_writer is not None:
                try:
                    video_writer.release()
                except Exception as e:
                    print(f"Error releasing VideoWriter: {e}")
                video_writer = None
        finally:
            try:
                writer_ready.clear()
            except Exception:
                pass

        print("Recording stopped and writer released")

        # Flush and export logs if a save path exists
        try:
            await logger.flush()
            if video_save_path:
                csv_filename = f"frame_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                csv_path = os.path.join(video_save_path, csv_filename)
                await logger.export_to_csv(csv_path)
                await logger.clear_database()
                output_files["frame_log_csv"] = csv_filename
                print(f"Exported logs to {csv_path}")

                tracked_rows = 0
                if tracking_session is not None:
                    tracked_rows = len(tracking_session.rows)
                    tracking_csv = os.path.join(
                        video_save_path,
                        f"{tracking_csv_stem}_{get_tracker_algorithm_slug(tracking_session.algorithm)}_{tracking_session.parameter_set}_tracking.csv",
                    )
                    await _run_blocking(tracking_session.export_csv, tracking_csv)
                    output_files["tracking_csv"] = os.path.basename(tracking_csv)
                    print(f"Exported tracking to {tracking_csv}")

                if stimulus_tracking_rows:
                    stimulus_tracking_csv = os.path.join(
                        video_save_path,
                        f"{tracking_csv_stem}_stimulus_tracking.csv",
                    )
                    await _run_blocking(
                        _write_stimulus_tracking_csv,
                        stimulus_tracking_csv,
                        stimulus_tracking_rows,
                    )
                    output_files["stimulus_tracking_csv"] = os.path.basename(stimulus_tracking_csv)
                    print(f"Exported stimulus and tracking coordinates to {stimulus_tracking_csv}")

                summary_filename = f"{tracking_csv_stem}_summary.json" if tracking_csv_stem else "recording_summary.json"
                summary_path = os.path.join(video_save_path, summary_filename)
                output_files["summary_json"] = summary_filename

                summary_payload: Dict[str, Any] = {
                    "recording": {
                        "filename": recording_filename,
                        "full_path": recording_full_path,
                        "destination": video_save_path,
                        "requested_duration_s": duration,
                        "actual_recorded_frames": frame_count,
                        "recording_fps": recording_fps,
                        "high_res_frame_size": {
                            "width": high_res_frame_size[0],
                            "height": high_res_frame_size[1],
                        },
                        "started_at": started_at.isoformat() if started_at else None,
                        "stopped_at": stop_time.isoformat(),
                        "elapsed_s": elapsed_seconds,
                        "stop_reason": stop_reason,
                    },
                    "tracker": {
                        "enabled": tracking_enabled_for_run,
                        "algorithm": get_tracker_algorithm_label(tracking_algorithm_used) if tracking_algorithm_used else None,
                        "algorithm_key": tracking_algorithm_used,
                        "parameter_set": tracking_parameter_set_used,
                        "dot_size_percent": tracking_dot_size_percent_for_run,
                        "params": tracking_params_used,
                        "tracked_rows": tracked_rows,
                        "stimulus_tracking_rows": len(stimulus_tracking_rows),
                    },
                    "camera": camera_info_at_start,
                    "stimulus": stimulus_config_for_run,
                    "artifacts": output_files,
                }

                await _run_blocking(_write_json_file, summary_path, summary_payload)
                print(f"Exported summary to {summary_path}")
        except Exception as e:
            print(f"Error exporting/clearing logs: {e}")
        finally:
            tracking_session = None
            tracking_csv_stem = ""
            stimulus_position = None
            stimulus_tracking_rows = []
            recording_filename = ""
            recording_full_path = ""
            recording_started_at = None
            tracking_enabled_for_run = False
            tracking_algorithm_used = None
            tracking_parameter_set_used = None
            tracking_params_used = {}
            tracking_dot_size_percent_for_run = 80.0
            camera_info_at_start = {}
            stimulus_config_for_run = {}

    # Start receiver first so it exists before sender begins sending
    receiver_task = asyncio.create_task(receive_messages())
    sender_task = asyncio.create_task(send_camera_feed())

    try:
        await asyncio.gather(sender_task, receiver_task, return_exceptions=True)
    finally:
        # Ensure cleanup on exit
        try:
            await stop_recording_and_export()
        except Exception as e:
            print(f"Error during final cleanup: {e}")
        await logger.flush()
        # Release camera source
        # try:
        #     if camera_source is not None:
        #         camera_source.release()
        #         print("Camera source released")
        # except Exception as e:
        #     print(f"Error releasing camera source: {e}")

def setup_video_recording(destination, message):
    documents_folder = os.path.join(os.path.expanduser('~'), 'Documents')
    default_dest = os.path.join(documents_folder, get_default_recording_destination())

    # Accept absolute paths, '~' paths, or paths relative to Documents.
    destination_str = str(destination or "").strip()
    if destination_str:
        expanded = os.path.expanduser(destination_str)
        if os.path.splitext(os.path.basename(expanded))[1].lower() == ".mp4":
            expanded = os.path.dirname(expanded)

        if os.path.isabs(expanded):
            dest_folder = os.path.normpath(expanded)
        else:
            dest_folder = os.path.normpath(os.path.join(documents_folder, expanded))
    else:
        dest_folder = default_dest

    if not dest_folder:
        dest_folder = default_dest

    if not os.path.exists(dest_folder):
        os.makedirs(dest_folder)

    trial_number = len([name for name in os.listdir(dest_folder) if os.path.isfile(os.path.join(dest_folder, name))])
    requested_name = str(
        message.get("recording_name", message.get("filename", f"RENAME_recording_{trial_number + 1}.mp4"))
    ).strip()
    video_file_name = os.path.basename(requested_name) if requested_name else f"RENAME_recording_{trial_number + 1}.mp4"
    if not video_file_name.endswith(".mp4"):
        video_file_name += ".mp4"

    # Avoid overwriting existing recordings by adding numeric suffixes.
    base_name, ext = os.path.splitext(video_file_name)
    candidate = video_file_name
    suffix = 1
    while os.path.exists(os.path.join(dest_folder, candidate)):
        candidate = f"{base_name} ({suffix}){ext}"
        suffix += 1
    video_file_name = candidate

    return dest_folder, video_file_name


def _write_json_file(path: str, payload: Dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
