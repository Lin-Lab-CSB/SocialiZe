Engineering SocialiZe: From Prototype to Experimental Platform
Narrative
Social behavior experiments need a controlled visual input and a time-resolved measurement of the animal's response. SocialiZe already had the beginnings of a stimulus-and-recording application when I joined. My work was to build the missing engineering layer between that prototype and a usable behavioral experiment: a first-class tracking system, an integrated workflow, more flexible stimulus delivery, and outputs that preserve experimental context.


The presentation follows a research narrative:


1. Problem statement and requirements: Why the experiment needs this software.
2. System architecture and methods: What I designed and implemented.
3. Results: What the repository can do as a result.
4. Discussion: What remains limited and what should come next.


Slide 1 - Studying social behavior in zebrafish
Zebrafish are a useful model for studying visually guided social behaviour. They show behaviours such as shoaling and schooling, and their responses to other fish depend strongly on visual information, including motion and appearance.


Social behaviour also changes during development. Juvenile zebrafish between roughly 3 and 6 weeks post-fertilization begin to show robust social interactions while remaining small enough to be attractive for future whole-brain optical recording.


That combination gives the experiment a specific biological purpose: measure how social responses develop, and eventually relate those responses to sensory processing and neural activity.


The focus is not simply whether the fish prefer the stimulus. It is also: when did attraction occur, how long did it last, and how did the response change as the stimulus moved? We want to make that experiment controllable and measurable.


Slide 2 - The Problem SocialiZe Addresses
Researchers need to know which visual cues drive social behavior, and how the fish responds to those cues over time. Existing approaches make that difficult: a stimulus can be realistic but variable, or controlled but simplified, and stimulus presentation, recording, tracking, and analysis are often separate steps.


In an assay using a live conspecific, the stimulus is biologically realistic but its movement is autonomous. Because the stimulus animal behaves differently from trial to trial, it is difficult to reproduce the same visual condition or identify which features drove the response.


A simple moving dot or stick gives the experimenter much more control. Its trajectory, size, speed, and timing can be specified exactly. Fish-like motion alone can elicit shoaling, so this simplified stimulus is useful for testing which motion cues increase proximity to the stimulus and produce shoaling. 


A video of freely swimming conspecifics provides a more naturalistic combination of appearance and movement while remaining repeatable across trials. In the social-preference assay, the video is presented on one side of a two-choice arena, alongside a matched empty-tank control on the other side. This assay is designed to measure social preference and its developmental emergence.


What SocialiZe adds is the connection between each assay's stimulus, behavioral measurement, and experimental context. It supports programmable motion for measuring shoaling and repeatable conspecific video for measuring social preference, while recording the fish, tracking its position, and preserving the timing and stimulus context. The result is one workflow for two distinct experiments.


Slide 3 - What socialiZe must do
The biological goals translate into six practical software requirements, in the order that an experiment is performed.


First, the researcher must be able to define the visual stimulus. For the shoaling assay, that means choosing the trajectory, shape, size, color, opacity, speed, and update timing of a moving dot or stick. For the social-preference assay, it also means selecting a conspecific video and its control display.


Second, SocialiZe must present that stimulus reliably. It needs to support the camera and display arrangement used in the experiment, as well as prerecorded videos that can be uploaded, previewed, and played back consistently.


Third, it must record the fish while the stimulus is being presented. The recording needs frame timing and frame logs so that the fish's response can later be aligned with the stimulus shown at that moment.


Fourth, it must measure the response as a time series. The tracking system therefore needs to extract the fish's position at successive frames and export those coordinates for both live recordings and offline videos.


Fifth, the researcher must be able to verify the setup before and during an assay. Users can test and refine tracking settings before running an experiment, thanks to a live camera feed, a tracking overlay, and adjustable parameters for the tracking algorithm.


Sixth, the system must preserve enough context for the result to be interpreted later. The video, coordinates, timing, tracker settings, stimulus configuration, metadata, and logs need to remain associated with one another.


These six requirements define the engineering work I took on.
Slide 4 - From Prototype to Experimental Platform

### Before: what the prototype could do

```text
Configure a visual stimulus
			↓
Present it to the fish
			↓
Record the camera view
			↓
Save a video of the response
```

The prototype could deliver the stimulus and preserve a recording, but the recording was largely the endpoint. It did not yet produce a time-resolved fish trajectory, show tracking feedback during acquisition, or connect the fish's movement to the stimulus in structured output files. The workflow was also not yet organized around the different cameras, displays, stimulus types, and review steps required by the two assays.

### Structural gaps

```text
Stimulus:        user-defined paths could be uploaded, but speed and jump-factor controls were not applied to them; no video upload workflow
Camera:          acquisition tied to a camera implementation, with no common source interface
Display:         no independent stimulus window for a second monitor or projector
Tracking:        no fish coordinates, live overlay, offline review, or tunable tracker settings
Experimental record: no linked video, coordinates, frame timing, and configuration metadata
```

### What I added

```text
Speed and jump-factor control applied to uploaded paths + conspecific video upload and playback
Detachable stimulus window + CameraSource interface for multiple acquisition sources
Basic / Enhanced trackers + algorithm-specific parameter controls
Live overlay + offline tracking review and export
Coordinates, frame logs, stimulus context, and summary outputs
```

"When I joined, SocialiZe already handled stimulus presentation and camera recording. A researcher could configure a visual stimulus, show it to the fish, and save the camera view as a video. That was a usable starting point, but it described what had been presented more clearly than what the fish had done in response.

The main structural gap was measurement. There was no first-class tracking layer that turned camera frames into fish coordinates, returned a current position for live feedback, and saved the trajectory for later analysis. The recording and the stimulus were not yet connected through a common, time-resolved data model.

The prototype also lacked the specific infrastructure needed to run and interpret both assays. User-defined stimulus paths could be uploaded, but the movement controls were not yet fully applied to those paths: the researcher could not reliably specify a movement speed and jump factor that changed how the uploaded trajectory was replayed. Conspecific-video upload and playback also had to be added for the preference assay. Camera setup and frame acquisition were embedded in the application, so supporting a different camera required changes to the workflow code rather than swapping in another source. The researcher did not yet have an independent stimulus window for a second monitor or projector that was adjustable in size. The tracking workflow lacked selectable Basic and Enhanced algorithms with adjustable parameters, a live position overlay, and an offline review-and-export path. Finally, the run did not produce a linked record containing the behavioral video, fish coordinates, stimulus coordinates, frame timing, tracker settings, and other experimental metadata.

I therefore treated the work as a platform integration problem rather than as a standalone tracking addition. The result was a workflow in which the researcher can choose the assay, present the appropriate stimulus, record the response, monitor or review tracking, and export an interpretable experimental record."

---

## Slide 5 - Controlling How the Stimulus Moves

### Show on the slide

```text
Define the stimulus route
	circular / Lissajous / uploaded CSV path
							↓
Choose speed and update interval
							↓
Replay the route smoothly or in discrete jumps
```

Show the path selector beside a short sequence comparing continuous movement with discrete swim-bout-like jumps. Include a small callout: `speed = displacement / time`.

### Script

"The first part of extending the existing assay was giving the researcher direct control over the stimulus route. SocialiZe provides built-in circular and Lissajous paths, but it also supports a user-defined path: the researcher can upload a CSV containing the coordinates of the trajectory and then use that path as the stimulus.

This gives the experimenter more flexibility than the built-in path shapes alone. A recorded or designed trajectory can be replayed as a controlled stimulus, while parameterized paths support systematic comparisons. Path selection determines where the stimulus moves; the motion controls determine how quickly and continuously it follows that route.

SocialiZe can update the stimulus position at defined intervals rather than moving it continuously. That makes it possible to approximate the discrete movement pattern of zebrafish swim bouts: a jump followed by a pause.

The speed control gives those jumps a defined meaning. For a chosen average speed and update interval, the software calculates how far the stimulus must move at each update. If the interval becomes longer, the individual jumps become larger while the average speed remains consistent. If the interval becomes shorter, the movement becomes smoother.

This means that speed and update interval can be manipulated separately without losing the relationship between distance and time. The researcher can therefore compare smoother and more bout-like motion while knowing what movement condition was delivered. I also incorporated the unit conversion that allows the experimenter to specify distances in millimetres even though the display operates in pixels."

Repository evidence: `6bfc2e0`, `55472f6`, `2888962`, and the stimulus animation and unit-conversion code.

---

## Slide 6 - Matching the Stimulus to the Apparatus

### Show on the slide

```text
Researcher monitor              Projector / stimulus display
camera view                     dot, stick, or video
setup and status                positioned for the arena
```

Show the detachable stimulus window moved to a second display.

### Script

"A stimulus is only useful if it can be presented in the geometry of the assay.

The researcher needs to see the camera and controls, while the fish needs to see the stimulus on a projector or separate display. I incorporated a detachable stimulus window so the display could be moved independently of the main application and placed on another monitor. The popup can also be reshaped and resized to match the projected area or the geometry of a particular arena.

Reshaping is useful because the stimulus window is not constrained to the proportions of the researcher's monitor. The experimenter can match the window to the projected arena, so the stimulus fills the intended visual field. This separates the interface used by the researcher from the image shown to the fish without forcing the physical setup to match a fixed application window.

I also corrected the display behavior so the preview matched the stimulus shape and size, the position stayed stable when parameters changed, and the popout showed the current experiment state. Together, these changes made the display a dependable part of the assay rather than a separate preview."

Repository evidence: `f85476d`, `586fd41`, `8dee18`, `f24a2b5`, and the popout and preview components.

---

## Slide 7 - Supporting Cameras and Recording Conditions

### Show on the slide

```text
OpenCV / USB / video source  ─┐
FLIR / PySpin camera         ─┼→ CameraSource interface → same workflow
							  ─┘
```

```text
Select source → receive frames → record and track → release source
```

### Script

"The manuscript presents SocialiZe as an open-source framework for controlled social stimulation and quantitative analysis. That goal requires the workflow to be usable by researchers working with different equipment, rather than being tied to one laboratory's camera setup.

Before this integration, camera acquisition was closely tied to the camera-specific implementation already in the application. I introduced a common `CameraSource` interface and adapted the rest of SocialiZe to work with that interface. The WebSocket path now receives images from the selected source without containing the setup details for that source, so the same recording and tracking workflow can be used across different acquisition conditions.

This changed the boundary between the hardware and the experiment. Camera-specific code is responsible for opening and reading its source, while the application handles the resulting images in one consistent way. A researcher can therefore use the equipment available in their lab, or a prerecorded video for testing, without changing the rest of the assay.

I also changed how the application manages a source while it is running. It can show when a source is unavailable, release the previous source before switching, and clean up after a failed setup. As a result, a camera problem is handled at the acquisition layer instead of leaving the recording and tracking workflow in an unclear state. This prevents hardware-specific problems from interrupting the rest of the assay and makes the abstraction practical for shared use across laboratories."

Repository evidence: initial camera-source foundation in `eafce77`, integration changes in `a9081a8` and `34fafdb`, plus failure and lifecycle handling in `ed7e832`, `aebb68f`, and `09a9985`.

---

## Slide 8 - The Missing Measurement in the Prototype

### Show on the slide

```text
Before: stimulus display + camera recording
			 ↓
		 saved video, no fish trajectory
```

```text
Required: camera frame → fish position over time
			      ↓
		    measurable behavioral response
```

Show the inherited recording workflow beside the missing measurement: a video file on one side, and a frame-wise fish trajectory on the other.

### Script

"Once the application could accept images from different camera sources, the next question was what to do with those images. The manuscript describes SocialiZe as a unified workflow that combines stimulus presentation, behavioral recording, online tracking, and downstream analysis. Tracking is the backbone of that workflow because it turns a camera recording into a time-resolved description of the fish's response.

Without tracking, the researcher has to open the video later and still has no structured answer to the central question: where was the fish at each point in time? That makes it difficult to calculate fish-stimulus distance, identify visits or shoaling events, or compare behavior across development.

Tracking therefore had to become part of the application itself, rather than remain a separate analysis step. The system needed a shared representation of the fish's position over time that could connect the stimulus to the response, support live monitoring, and provide data for later analysis.

This made the recording useful as a behavioral measurement: each processed frame could be associated with a fish position and a time point. The response could then be aligned with the stimulus shown during the trial and examined as it changed over time.

The tracking work was therefore designed around a consistent tracking output that could be used in both live experiments and offline analysis."

Repository evidence: the gap analysis in the research proposal, manuscript Figure 1A, and the transition from the pre-tracking prototype to `04dd333`.

---

## Slide 9 - Two Trackers, One Measurement Contract

### Show on the slide

```text
Camera frame
	↓
TrackerBase interface
	├─ Basic: median background + contour selection
	└─ Enhanced: MOG2 background + contour selection
	↓
TrackingResult: frame, time, centroid (x,y), area

```

```text
create_tracker(algorithm, preset, overrides)
	↓
TrackingSession.process(frame, frame_idx, time_s)
	↓
live overlay + tracking CSV
```

### Script

"The implementation introduced two algorithms behind one interface.

The basic tracker builds a median background from incoming frames, subtracts that background, thresholds the difference, and selects a plausible contour. It also uses area consistency, jump limits, and short hold behavior to avoid immediately losing the fish when a detection is imperfect.

The enhanced tracker uses OpenCV's MOG2 background subtractor. It filters candidate contours by area and rejects implausible jumps before returning the current centroid. The two trackers use different background models, but the rest of the application does not need to know those internal details.

Both trackers serve the same purpose: locating the fish in each camera frame so its movement can be measured over time. I wired them into a shared tracking session that passes each frame to the selected tracker and connects its result to the rest of the application.

The current position can be returned to the live camera view for visual feedback, while the frame number, time, position, and detected area are written to the coordinate output. The researcher can therefore use either tracker within the same recording workflow, while the downstream analysis receives the same type of behavioral data."

Repository evidence: `04dd333` added `TrackerBase`, the tracking implementations, the factory, `TrackingResult`, and `TrackingSession`; `34fafdb` connected that session to the WebSocket recording loop; `09f64f7` and `9bf2c64` refined offline behavior and tracker performance.

---

## Slide 10 - Two Tracking Workflows for the Researcher

### Show on the slide

```text
Live camera frame                 Recorded video
	↓                              ↓
Online tracking                   Offline tracking
	↓                              ↓
Immediate overlay                 Review, run, cancel, export
```

Show the live camera view and the offline video-tracking panel as two researcher tools that produce comparable coordinate data.

### Script

"The tracking system supports two different research needs: checking the experiment while it is running, and extracting trajectories from recordings afterward.

During a live experiment, the current fish position is drawn directly on the camera view as an overlay. This gives the researcher an immediate visual check that the fish is being detected and that the tracked position is plausible for the current camera view. It turns tracking into a setup and monitoring tool: problems with lighting, framing, or the arena can be noticed before they affect a full recording.

After acquisition, the researcher can upload a prerecorded video and run the same kind of position extraction offline. The resulting trajectory can be reviewed before it is used in the behavioral analysis. This makes it possible to work with recordings collected earlier and to inspect the quality of the extracted data without repeating the experiment.

Together, these modes extend the role of tracking beyond a final analysis step. Live tracking helps the researcher judge the setup as data are collected; offline tracking turns completed recordings into trajectories that can be checked and analyzed. Both support the manuscript's goal of relating continuous behavioral recordings to time-resolved measures of social response."

Repository evidence: `04dd333`, `09f64f7`, `361c8be`, `a8a4375`, `545b7f7`, and the camera view and offline-tracking UI.

---

## Slide 11 - Making Tracking Adaptable to the Recording

### Show on the slide

```text
Different recording conditions
	↓
Researcher chooses the tracking method and settings
	↓
Detection is tuned to the image conditions
	↓
More usable fish trajectories
```

Show the tracking controls with method selection and adjustable parameters.

### Script

"Slide 10 showed how tracking helps the researcher check a live setup and review a completed recording. That review also highlights why the tracking method cannot use one fixed setting for every recording. The images can differ in background, illumination, reflections, and the apparent size of the fish. The manuscript also uses different stimulus configurations and projected fish sizes, so the image conditions are not identical across assays.

I therefore added controls that let the researcher choose between the Basic and Enhanced trackers and adjust their settings for the recording. In practical terms, these settings control how strongly the tracker responds to a candidate change in the image, which object sizes it accepts, and how much movement it allows between frames. Lowering the detection threshold can help identify the fish when its contrast against the background is small, but it can also cause background movement or reflections to be selected as fish candidates. Raising the threshold filters out more of those candidates, but can also cause genuine fish positions to be missed.

Giving the researcher this choice makes the live overlay and the offline trajectory review more useful. They can inspect whether the detected position follows the fish and adjust the configuration when the image conditions cause missed or misplaced detections. This prevents those detection errors from being carried into analysis of fish-stimulus distance, arena occupancy, or behavioral events.

The result is a tracking workflow that adapts the fish-position extraction to the recording while leaving stimulus presentation and camera acquisition unchanged."

Repository evidence: `04dd333`, `f50c3a8`, `42c1860`, `9bf2c64`, and the tracker selection and parameter-control code.

---

## Slide 12 - Conspecific Video as a Naturalistic Stimulus

### Show on the slide

```text
Upload conspecific video
	      ↓
Preview and seek
	      ↓
Present beside matched empty-tank control
	      ↓
Record fish position during the test
```

Show the conspecific video, matched empty-tank display, and U-shaped arena.

### Script

"The manuscript's second assay required a different kind of stimulus workflow: a two-choice U-shaped arena with a video of freely swimming conspecifics on one side and a matched empty-tank display on the other. The video preserves the appearance and movement of real fish, while presenting it through SocialiZe keeps the stimulus timing and display under experimental control.

To support that assay, I added video upload and playback to the existing stimulus workflow. The researcher can select a video, preview it, move to different points in the video to inspect its contents, and send it to the separate stimulus display.

This feature extends the platform without creating a second application for the preference assay. The fish receives a different kind of visual stimulus, but the researcher still uses the same procedure: prepare the display, record the fish, track its position, and analyze where and when it approaches the stimulus."

Repository evidence: `a2be827`, `7f5f488`, `ce2db3e`, `361c8be`, `a8a4375`, and the video-upload and video-popout components.

---

## Slide 13 - Keeping Each Run Interpretable

### Show on the slide

```text
Behavioral video + fish coordinates + frame log
		  + stimulus and tracker settings
		  ↓
	      Experimental record
```

Show an MP4, coordinate CSV, summary JSON, and frame log together.

### Script

"The manuscript's analysis compares the fish's position with the visual stimulus shown during the same trial. A coordinate file is therefore meaningful only when it can be connected to the recording and its timing. Without that connection, a difference between trials could reflect a different stimulus, a different recording condition, or a tracking change rather than a difference in behavior. Reproducibility means preserving enough context to distinguish those possibilities and interpret the trajectory correctly.

One reproducibility feature is that adjustable controls have explicit numeric values. A setting such as stimulus size, speed, update interval, recording frame rate, or tracker threshold is represented by a number that can be recorded and reproduced, rather than only by the visual position of a slider.

The main part of this design is the output record created at the end of each run. The MP4 preserves the recorded behavioral response. The frame-log CSV connects camera frame numbers to timestamps. The fish-coordinate CSV gives the fish position for each tracked frame. The stimulus-coordinate CSV records where the stimulus was and when it moved. Together, the two coordinate files show how the fish's position changed in relation to the stimulus during the trial, allowing the researcher to calculate measures such as distance, approach, and time spent near it. The summary JSON acts as the record for the trial: it connects these files and stores the camera, stimulus, timing, and tracking context. Together, these files allow a researcher to identify the response being analyzed and understand how the trajectory was produced."

Repository evidence: `3d0996d`, `e99bf4d`, `acf9a08`, `d516e65`, `5558123`, `361c8be`, `a8a4375`, and the documentation updates.

---

## Slide 14 - The Completed Experimental Workflow

### Show on the slide

```text
Choose assay and stimulus → present and record → track fish and stimulus
	      → review trajectories → measure behavior over time
```

```text
Programmable motion  → shoaling and motion-cue experiments
Conspecific video    → social preference and naturalistic stimuli
```

### Script

"This is the distinction from using separate existing tools. A stimulus-presentation system can control what the fish sees, but it does not by itself produce a time-aligned behavioral trajectory. An offline tracking tool can extract movement from a video, but it does not define or preserve the stimulus condition that produced that movement. SocialiZe connects those steps in one open-source workflow and supports both controlled fish-like motion and standardized naturalistic video.

For a researcher, the value is practical: one experiment can manipulate a visual cue, record the response, check the tracking, and carry the resulting trajectories into the biological analysis without rebuilding the link between stimulus and behavior. That is why SocialiZe is more than a display application or a tracking script. It is a common tool for testing how visual social information shapes behavior across stimulus types and developmental stages."

---

## Slide 15 - Limitations: What the Current Measurement Cannot Capture

### Show on the slide

```text
1. Feature extraction is currently 2D
	The output is position and displacement-derived heading.

2. Stimuli are geometric or prerecorded
	The platform does not render articulated virtual fish.

3. Analysis remains a separate step
	Final metrics require post-hoc scripts.
```

### Script

"SocialiZe currently records one x-y position for the fish in each frame and estimates heading from its displacement between frames. That supports the manuscript's measures of proximity, occupancy, visits, and preference. It does not capture posture. We cannot yet measure body midline curvature, tail-beat amplitude, or tail-beat frequency. As a result, the platform describes where the fish moved, but not the fine-grained swimming kinematics or distinct behavioral states that produced that movement.

SocialiZe currently presents either a programmable geometric stimulus, such as a dot or stick, or a prerecorded video. This gives the researcher control over trajectory and playback, but it does not provide an articulated virtual conspecific whose body, fins, and tail move in a parameterized way. The researcher can manipulate fish-like motion or show naturalistic fish appearance, but cannot yet vary body deformation and swimming kinematics independently within one stimulus model.

After SocialiZe exports the video and coordinate files, the researcher must move those files into separate Python scripts to calculate the behavioral results. Those scripts produce the frame-wise shoaling scores, preference indices, visit dynamics, and occupancy heatmaps used in the manuscript. This manual handoff adds work after each trial, and the researcher cannot see these analytical results immediately when the experiment finishes."

Repository and research context: `backend/tracking/models.py` currently defines centroid-level results; the manuscript's event-based analysis depends on reliable frame-wise trajectories; SLEAP provides an independent example of human-in-the-loop animal tracking and review.

---

## Slide 16 - Future Steps: Expand the Measurement and Analysis

### Show on the slide

```text
Step 1: Add posture and kinematics
		↓
Step 2: Render articulated virtual fish
		↓
Step 3: Integrate analysis into the platform
```

```text
camera frame
	↓
keypoints or midline + posture features
	↓
stimulus parameters + rendered fish
	↓
metrics, plots, and quality checks
```

### Script

"The first future step is to expand tracking from one centroid to a multi-point description of the fish. Automated midline or keypoint tracking could capture body bend, tail-beat dynamics, and body orientation alongside the existing x and y coordinates. That would let researchers distinguish a fish's location from the way it is swimming and connect spatial responses to more specific behavioral states.

The second step is to make the stimulus model more realistic without giving up experimental control. Procedurally animated 2D or 3D virtual conspecifics could include rhythmic tail beats, fin movement, body undulation, and adjustable body shape. Researchers could then vary the fish's appearance independently from how it swims, instead of choosing only between a geometric dot or stick and a prerecorded video.

The third step is to bring the analysis into the application. After a trial, SocialiZe could check whether the recorded trajectory is usable and turn the fish and stimulus coordinates into the behavioral results used in the manuscript. The researcher would see how the fish interacted with the stimulus without first moving files into separate analysis scripts. Standardized plots and summaries could then make it easier to review a trial and decide which results to carry forward.