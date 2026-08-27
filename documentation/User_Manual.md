# socialiZe User Manual

socialiZe is a browser-based tool for presenting visual stimuli to zebrafish, recording camera video, tracking fish position, and exporting files for later analysis.

This manual describes the current application workflow. It assumes that socialiZe has already been installed as described in the [Installation Guide](Installation.md).

## 1. Start the application

Start two terminals from the repository root.

### Backend terminal

```bash
conda activate socialize
uvicorn main:app --reload --app-dir backend
```

The backend provides the camera connection, live video stream, file uploads, tracking, and recording services.

### Frontend terminal

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in a browser. Keep both terminals running while using the application. Stop the servers with `Ctrl+C` when finished.

## 2. Main workspace

The main page contains the setup controls on the left and the live stimulus and camera views on the right. For a live experiment, complete the setup sequentially:

1. Select **Live Tracking**.
2. Open **Unit Conversion** and calibrate the experiment display if you are using a dot stimulus. Follow the calibration steps in [Calibrate physical units](#32-calibrate-physical-units).
3. In **Camera Source**, select the camera and open **Camera** to confirm that the live image is visible.
4. In **Stimulus Type**, choose **Dot for shoaling** or **Video for preference**.
5. Configure the selected stimulus. For a dot, complete **Dot Configuration** and **Path Configuration**. For a video, complete **Video Upload**.
6. Open **Preview** and check the stimulus. If the stimulus must appear on another display, open **Popout** and move that window to the experiment display.
7. Complete **Recording Configuration**, including the destination, file name, duration, delay, and tracking settings.
8. Start the experiment with **Start Recording**. Stop it with **Stop Recording**, or let the configured duration stop it automatically.

For an experiment without a live camera, select **Offline Tracking** instead. Upload the recorded video, choose the tracking algorithm and preset, adjust the parameters if needed, select **Run Offline Tracking**, and then download the generated CSV. The live camera, stimulus, preview, and popout controls are not part of this workflow.

Browser popout windows may be blocked by the browser. Allow popups for `localhost` if a stimulus window does not open.

## 3. Live tracking setup

### 3.1 Calibrate physical units

Unit conversion tells the application how many millimeters each browser pixel represents. It is used to display dot sizes and movement settings entered in millimeters at the intended physical scale.

The browser cannot measure the physical size of a projector image or monitor by itself. Use a ruler or other physical measuring tool to measure the reference displayed on the experiment screen. The application then calculates the scale from your measurement.

1. Expand **Unit Conversion**.
2. Click **Open 100px Ruler Popout**. Move the ruler window to the display used for the experiment if necessary.
3. Measure the 100-pixel reference on that display from one end of the grid to the other. Measure the displayed reference itself, not the browser window or screen bezel.
4. Enter the measured physical distance in **Known length** in millimeters. The default **Reference length** is `100 px`, matching the popout, so normally leave it unchanged.
5. Check the calculated **Scale (mm/px)** value. For example, if the 100-pixel reference measures 16 mm, the scale is `0.16 mm/px`.
6. Optionally enter a monitor, output, or calibration-target description.
7. Click **Confirm Display Calibration** after checking the measurement. The confirmation records that the current display setup was checked; it does not measure the display automatically.

Keep the browser window, browser zoom, device-pixel-ratio, and experiment display unchanged after confirming calibration. Recheck the reference and click **Confirm Display Calibration** again if any of them changes. Changing **Known length** or **Reference length** also clears the previous confirmation, so confirm calibration again after editing either value. Use a current confirmation before running a dot experiment.

### 3.2 Select a camera

1. Select **Live Tracking**.
2. In **Camera Source**, choose one of the available sources:
   - **Webcam (Current Device)** for the default computer camera.
   - **PySpin Camera** for a supported FLIR/Teledyne camera.
   - **OpenCV Camera N** for another detected OpenCV camera index.
3. Open **Camera** and confirm that a live image appears.

If no source is listed, confirm that the camera is connected, that no other application is using it, and that the backend terminal is running. PySpin cameras additionally require the Spinnaker SDK and matching Python wheel described in the [Installation Guide](Installation.md).

### 3.3 Camera compatibility

The camera selection works with two types of camera:

- **Webcams and other OpenCV cameras**: Use **Webcam (Current Device)** for the computer's default camera, or **OpenCV Camera N** for another camera detected by the computer. This includes many USB cameras, provided the camera has a compatible operating-system driver. The application requests 25 FPS and 1920 x 1200, but the camera may provide a different resolution or frame rate.
- **FLIR/Teledyne cameras**: Use **PySpin Camera** with a camera supported by the Spinnaker SDK. Install the SDK and the matching Python package as described in the [Installation Guide](Installation.md). The camera must be connected, powered on, and available to socialiZe; another application must not be using it.

Test the camera in the **Camera** view before recording and check the recorded video afterward. Some cameras may need driver, resolution, frame-rate, or image-format adjustments before they work correctly.

The current user interface supports one live camera at a time. It does not provide controls for selecting video files, IP/RTSP streams, or multiple cameras as live camera sources.

## 4. Configure a dot stimulus

Select **Dot for shoaling**, then expand **Dot Configuration**.

### Dot appearance

- **Shape**: Choose **Dot** or **Stick**.
- **Radius**: Set the dot radius in millimeters.
- **Width** and **Length**: Set the stick dimensions in millimeters when **Stick** is selected.
- **Opacity**: Adjust stimulus transparency.
- **Colour**: Choose a color using the color picker or the color value field.

The preview updates as settings change. Enter a valid unit conversion first so millimeter values convert correctly to pixels.

### Movement path

Expand **Path Configuration** and choose a movement path:

- **Circular**: Set **Path Radius (%)**, **Movement Speed**, and **Jump Factor (seconds)**. The path radius is expressed as a fraction of the preview area.
- **Lissajous**: Set the A and B amplitudes and the X and Y frequencies, plus movement speed and jump factor.
- **User defined**: Upload a trajectory CSV file, then set the movement speed and jump factor as needed.

The jump factor is the time between stimulus positions. Click **Use 1/FPS** to set it to one frame interval at the configured recording rate, currently 25 FPS by default. For circular motion, the interface warns when the requested speed and jump factor would move the stimulus farther than the configured path allows; reduce speed or jump factor, or increase the path radius.

Open **Preview** to check the stimulus before recording. Use **Popout** when the stimulus must be displayed in a separate window.

### User-defined trajectory files

User-defined dot paths use CSV files. The upload must contain:

- A header named `x`.
- A header named `y`.
- At least one additional non-empty column, such as `frame`, `time`, or `timestamp`.

The upload validator counts the header as a line and rejects empty files or files without the required columns. Keep coordinates in a consistent coordinate system and verify the path in **Preview** before recording.

## 5. Use a video stimulus

Select **Video for preference**, then expand **Video Upload**.

1. Drag a video into the upload area, or click it and select a file.
2. Use a common video format such as `.mp4`, `.mov`, `.avi`, `.mkv`, `.wmv`, `.m4v`, or `.webm`.
3. Wait for the upload to complete and confirm that the file name and size appear.
4. Open **Preview** to verify playback.
5. Use **Popout** to display the video in its own window during an experiment.

The backend preserves browser-compatible videos where possible and may create a browser-playable version for other containers or codecs.

## 6. Configure and record an experiment

Expand **Recording Details**.

### Recording fields

- **Recordings Directory**: Destination for the recording. The default is under `~/Documents/socialiZe/recordings/`, or under the experimenter’s Documents folder when an experimenter name is entered.
- **Recording Name**: Name of the video file. The application adds `.mp4` if it is missing.
- **Recording Duration (seconds)**: Duration of the recording. A positive value enables automatic stopping.
- **Stimulus Delay (seconds)**: Delay between starting the recording and beginning the configured stimulus.
- **Project Name** and **Experimenter Name**: Metadata used in the suggested recording name and destination.

The suggested file name uses the date, project name, and experimenter name. Edit the directory or file name when a different destination or naming convention is required.

### Tracking fields

Expand **Tracking Configuration** and choose:

- **Tracking**: Enable or disable tracking for the run.
- **Tracking Algorithm**: **Basic** uses the WillTracker median-background approach; **Enhanced** uses the PaulineTracker MOG2 background model.
- **Tracker Preset**:
  - `set1_sensitive`: favors detecting subtle or small movement, with a higher false-positive risk.
  - `set2_balanced`: general-purpose starting point.
  - `set3_strict`: reduces false positives but can miss weaker movement.
- **Tracking Dot Size**: Size of the live tracking overlay.

The parameter fields below the algorithm and preset can be adjusted when custom tuning is needed. Basic tracking exposes threshold, area, jump, hold-frame, background-frame, and kernel settings. Enhanced tracking exposes MOG2 history and threshold, area and jump limits, and shadow detection.

### Start and stop

1. Confirm the camera image and stimulus preview.
2. Confirm calibration if using a dot stimulus.
3. Complete the recording and tracking fields.
4. Open the stimulus popout if the experiment requires a separate display.
5. Click **Start Recording**.
6. Run the experiment. The camera feed shows the live stream and tracking overlay when tracking data are available.
7. Click **Stop Recording**, or allow the configured duration to finish.

The backend records the camera video and tracking data for the session. A tracking CSV is generated when tracking is enabled, including frame/time information, coordinates, detected area, algorithm, and parameter-set metadata. Position data from stimulus popouts may also be written as JSON.

Each recording also writes a summary metadata JSON file in the same recording directory as the video. The summary includes recording timing, tracker settings, camera info, stimulus config, and generated artifact filenames.

## 7. Offline tracking

Offline tracking analyzes a video without a live camera or stimulus presentation.

1. Select **Offline Tracking**.
2. Upload a video using the upload area.
3. Select **Basic** or **Enhanced** tracking.
4. Select a preset and adjust the displayed parameters if necessary.
5. Click **Run Offline Tracking**.
6. Wait for the status message reporting completion and the output filename.
7. Click **Download Tracking CSV**. The download button becomes available after tracking finishes successfully.

The CSV is created in the application's `trajectories/` folder first and is not downloaded to your computer automatically. Download it before leaving the page or starting another offline-tracking run. The downloaded filename identifies the input video, tracking algorithm, and preset.

## 8. Output files

Depending on the workflow, socialiZe can produce or expose:

- Recorded camera video, normally an `.mp4` file.
- Frame timing data as `frame_log_YYYYMMDD_HHMMSS.csv` files.
- Tracking trajectories as `.csv` files.
- Synchronized stimulus and fish-position data as `*_stimulus_tracking.csv` when stimulus-position data were collected during recording.
- Recording summary metadata as `.json` files (`*_summary.json`) in the recording directory.
- Stimulus or position metadata as `.json` files when popout position logging is used.
- Uploaded source videos under `uploads/`.
- Uploaded and generated trajectories under `trajectories/`.

Tracking CSV exports contain a header even when no fish was detected. An empty tracking result therefore indicates that the run completed without accepted detections, rather than that the export was omitted.

## 9. Troubleshooting

### The page does not load

Confirm that the frontend terminal reports a running Vite server and open `http://localhost:5173`. If the backend is not running, start it with `uvicorn main:app --reload --app-dir backend` from the repository root.

### The camera list is empty or the feed is blank

Check the camera connection, close other camera software, and confirm that the backend has access to the device. For FLIR cameras, verify the Spinnaker SDK, camera permissions, and the Python wheel version.

### The dot recording will not start

Record a current physical calibration. Recalibrate after changing the browser window, display, or device-pixel-ratio. Also provide recording metadata such as a duration, project name, experimenter name, or recording name.

### The stimulus popout is missing

Allow popups for `localhost`, then click **Popout** again. Keep the popout window open while starting the recording.

### Tracking is poor

Start with `set2_balanced`. Use `set1_sensitive` when detections are being missed and `set3_strict` when background motion creates false detections. Adjust area bounds and threshold settings to match the fish size, contrast, and lighting. For changing backgrounds or shadows, try **Enhanced** tracking and enable or disable shadow detection as appropriate.

### An upload is rejected

For videos, use a supported video extension and a file that OpenCV can decode. For trajectories, include `x`, `y`, and a third column in the header. The backend must be running during uploads.

## 10. Recommended experimental checklist

Before each run:

- Backend and frontend are running.
- Correct camera source is selected and the camera image is visible.
- Physical calibration is current for the display being used.
- Stimulus appearance and movement are verified in Preview.
- Recording directory and file name are correct.
- Duration and stimulus delay are correct.
- Tracking algorithm, preset, and enabled state are recorded in the experiment notes.
- The stimulus popout is open and visible if required.
- The output directory has enough free space.