# **Software Development Suggested Timeline** 

1. Understand and test the existing codebase 

Install and run the application locally (Ashley main version). 

Understand the role of each major component: 

- ➢ Frontend 

- ➢ Backend 

- ➢ Camera interface 

- ➢ Stimulus display 

- ➢ Video recording 

Test existing features and document any bugs, crashes, or unexpected behaviour. 

Deliverables: 

List of bugs and issues (if any) 

## 2. Implement a tracking system 

Create a dedicated tracking module separate from the main application logic. 

   - ➢ Organize the code into reusable functions (e.g., frame acquisition, preprocessing, fish detection, coordinate extraction, data saving). 

- Implement real-time fish tracking using a basic algorithm. 

- Output fish coordinates and timestamps. 

- Save tracking data to CSV files. 

- Double-check that the code is modular and well documented. 

Deliverables: 

Working tracking module 

- CSV output containing fish coordinates 

- Documentation of the tracking pipeline 

## 3. Display tracking results in the application 

Send tracking coordinates from the backend to the frontend. 

Display the tracked fish position on top of the video feed. 

- Add an option to enable or disable the tracking overlay. 

Deliverables: 

Real-time tracking overlay 

## 4. Improve the tracking algorithm 

Integrate Harry's tracking algorithm 

- ➢ The app could optionally allow switching between the basic tracker and Harry's tracker. 

- ➢ Since the tracking code is modular, this should be achievable by selecting the desired tracker within the main tracking function. 

Deliverable: 

Tracking using an enhanced algorithm. 

## 5. Add real-time tracking controls 

Add user controls for the tracking parameters on the app interface. 

➢ Parameters should include settings such as thresholds, fish size limits, and so on 

➢ Changes made through the interface should affect tracking performance. 

Deliverables: 

Tracking control panel 

Real-time parameter adjustment 

## 6. Code cleanup and documentation 

Remove unused code and files. 

Improve code organization where appropriate. 

Add comments to important functions and modules. 

Update the README with all new functionality. 

Deliverables: 

Clean and organized codebase 

Updated documentation 

—-------------------At this point, the tracking system is implemented and functional—------------------- 

## 7. Create a detachable stimulus window 

Create a separate stimulus display window. Allow the window to: 

- ➢ Be moved independently 

- ➢ Be resized 

- ➢ Be placed on a different monitor 

Deliverables: 

Detachable and resizable stimulus window. 

## 8. Implement the conspecific video feature 

Allow users to upload any video as a stimulus. 

Add video playback controls to the main user interface. 

Ensure uploaded videos can be displayed in the stimulus window. 

Deliverables: 

Support for custom video stimuli. 

