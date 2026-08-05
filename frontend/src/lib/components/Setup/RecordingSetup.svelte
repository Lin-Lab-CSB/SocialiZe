<script lang="ts">
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { popoutWindow } from "$lib/stores/popoutStore";
    import {
        arenaColour,
        arenaHeight,
        arenaWidth,
    } from "$lib/stores/arenaStore";
    import { writable, type Writable } from "svelte/store";
    import Icon from "@iconify/svelte";
    import { onMount } from "svelte";
    import { Accordion, AccordionItem } from "@skeletonlabs/skeleton";
    import { recordingStatus, recordingCommand } from "$lib/stores/statusStore";
    import { isPathReset } from "$lib/stores/dotState";

    const API_BASE_URL = "http://127.0.0.1:8000";

    //
    // ASHLEY: Calculated as 85/(0.1617 (mmPerPx))
    let popoutW = 525.8, popoutH = 525.8
    // Recording metadata
    let projectName: string = "";
    let experimenterName: Writable<string> = writable("");

    let directoryName: Writable<string> = writable(`${$experimenterName ? `~/Documents/${$experimenterName}` : "~/Documents/socialiZe"}/recordings/`);
    let recordingName: Writable<string> = writable("");
    let manualDirectoryOverride = false;
    let manualRecordingNameOverride = false;
    let recordingDuration: number = 0;
    let adaptationDuration: number = 0;
    let stimulusDelay: number = 0;
    let trackingEnabled: boolean = true;
    let trackerAlgorithm: "will" | "pauline" = "will";
    let trackerParameterSet: "set1_sensitive" | "set2_balanced" | "set3_strict" = "set2_balanced";
    let trackerParams = getTrackerPresetDefaults(trackerAlgorithm, trackerParameterSet);

    let isStartButtonDisabled = true;

    // Window helper
    const popoutOpened: Writable<boolean> = writable(false);
    let autoStopTimeout: ReturnType<typeof setTimeout> | null = null;

    export let windowType: "dot" | "video" | "file" = "dot";
    export let videoFilename: string = "/uploads/video.mp4";

    const buttonText: string[] = [
        `Start Recording`,
        `Stop Recording`,
    ];
    const buttonTextIndex: Writable<number> = writable(0);

    $: {
        isStartButtonDisabled = !recordingName && !recordingDuration && !stimulusDelay && !projectName && !$experimenterName;

        // Update the filename to include the current date (YYYY-MM-DD)
        const date = new Date();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        const dateString = `${date.getFullYear()}-${month}-${day}`;

        let recordingNameParts = [dateString];

        if (projectName) {
            recordingNameParts.push(projectName.replace(/\s/g, "-"));
        }

        if ($experimenterName) {
            recordingNameParts.push($experimenterName.replace(/\s/g, "-"));
        }

        const suggestedRecordingName = recordingNameParts.join('_');

        if (!manualRecordingNameOverride) {
            $recordingName = suggestedRecordingName;
            // Update the recording to have a file extension if it doesn't already
            if ($recordingName && !$recordingName.endsWith(".mp4")) {
                $recordingName = `${$recordingName}.mp4`;
            }
        }

        if (!manualDirectoryOverride) {
            $directoryName = `${$experimenterName ? `~/Documents/${$experimenterName}` : "~/Documents/socialiZe"}/recordings/`;
        }
    }

    function onDirectoryInput(): void {
        manualDirectoryOverride = true;
    }

    function onRecordingNameInput(): void {
        manualRecordingNameOverride = true;
    }

    function handleButtonClick(): void {
        switch ($buttonTextIndex) {
            case 0:
                startRecording();
                $buttonTextIndex = 1;
                break;
            case 1:
                if (autoStopTimeout) {
                    clearTimeout(autoStopTimeout);
                    autoStopTimeout = null;
                }
                if ($popoutWindow) {
                    $popoutWindow.postMessage({ type: "STOP_REC" });
                }
                recordingStatus.set("stopped");
                $buttonTextIndex = 0;
                break;
            default:
                throw new Error(`Unknown button text index: ${$buttonTextIndex}`);
        }
    }

    // Consume commands issued by the DotStatistics record button
    $: if ($recordingCommand === "start") {
        startRecording();
        $buttonTextIndex = 1;
        $recordingCommand = null;
    } else if ($recordingCommand === "stop") {
        if (autoStopTimeout) {
            clearTimeout(autoStopTimeout);
            autoStopTimeout = null;
        }
        if ($popoutWindow) $popoutWindow.postMessage({ type: "STOP_REC" });
        recordingStatus.set("stopped");
        $buttonTextIndex = 0;
        $recordingCommand = null;
    }

    function startRecording(): void {
        syncTrackingConfig();

        const targetFilename = ($recordingName || "recording.mp4").trim();
        const normalizedFilename = targetFilename.endsWith(".mp4") ? targetFilename : `${targetFilename}.mp4`;
        const targetDirectory = ($directoryName || "~/Documents/socialiZe/recordings/").trim();

        // Recording must work without requiring a stimulus popout window.
        $dotProperties.test.filename = normalizedFilename;
        $dotProperties.test.duration = recordingDuration;
        $dotProperties.test.destination = targetDirectory;
        recordingStatus.set("recording");
        $buttonTextIndex = 1;

        // Keep the status/timer UI working even without a popout by dispatching
        // the same event DotStatistics already listens to.
        window.postMessage(
            {
                type: "SYNC_DUR",
                duration: recordingDuration,
                delay: stimulusDelay,
            },
            "*",
        );

        // Reset the path after the configured stimulus delay.
        setTimeout(() => {
            $isPathReset = true;
        }, stimulusDelay * 1000);

        // Auto-reset frontend recording status when expected duration completes.
        if (autoStopTimeout) {
            clearTimeout(autoStopTimeout);
            autoStopTimeout = null;
        }
        if (recordingDuration > 0) {
            autoStopTimeout = setTimeout(() => {
                recordingStatus.set("stopped");
                $buttonTextIndex = 0;
                autoStopTimeout = null;
            }, Math.max(0, stimulusDelay + recordingDuration) * 1000 + 250);
        }

        // Send the "START_REC" message to the popout window
        if ($popoutWindow && !$popoutWindow.closed) {
            $popoutWindow.postMessage({
                type: "START_REC",
                duration: recordingDuration,
                filename: normalizedFilename,
                destination: targetDirectory,
                tracker_algorithm: trackerAlgorithm,
                tracker_parameter_set: trackerParameterSet,
                tracker_params: buildTrackerParams(),
            });
        }
        
        // $isPathReset = true;
    }

    function getTrackerPresetDefaults(
        algorithm: "will" | "pauline",
        preset: "set1_sensitive" | "set2_balanced" | "set3_strict",
    ) {
        if (algorithm === "pauline") {
            switch (preset) {
                case "set1_sensitive":
                    return {
                        mog2History: 1000,
                        mog2Threshold: 4,
                        minArea: 10,
                        maxArea: 10000,
                        maxJump: 300,
                        detectShadows: true,
                    };
                case "set3_strict":
                    return {
                        mog2History: 1000,
                        mog2Threshold: 12,
                        minArea: 10,
                        maxArea: 10000,
                        maxJump: 300,
                        detectShadows: true,
                    };
                default:
                    return {
                        mog2History: 1000,
                        mog2Threshold: 8,
                        minArea: 10,
                        maxArea: 10000,
                        maxJump: 300,
                        detectShadows: true,
                    };
            }
        }

        switch (preset) {
            case "set1_sensitive":
                return {
                    thresholdValue: 16,
                    minArea: 10,
                    maxArea: 10000,
                    maxJump: 500,
                    holdFrames: 20,
                    numBgFrames: 300,
                    kernelSize: 3,
                };
            case "set3_strict":
                return {
                    thresholdValue: 24,
                    minArea: 10,
                    maxArea: 10000,
                    maxJump: 500,
                    holdFrames: 20,
                    numBgFrames: 300,
                    kernelSize: 3,
                };
            default:
                return {
                    thresholdValue: 20,
                    minArea: 10,
                    maxArea: 10000,
                    maxJump: 500,
                    holdFrames: 20,
                    numBgFrames: 300,
                    kernelSize: 3,
                };
        }
    }

    function buildTrackerParams(): Record<string, number | boolean> {
        if (trackerAlgorithm === "pauline") {
            return {
                MOG2_HISTORY: trackerParams.mog2History,
                MOG2_THRESHOLD: trackerParams.mog2Threshold,
                MIN_AREA: trackerParams.minArea,
                MAX_AREA: trackerParams.maxArea,
                MAX_JUMP: trackerParams.maxJump,
                DETECT_SHADOWS: trackerParams.detectShadows,
            };
        }

        return {
            THRESHOLD_VALUE: trackerParams.thresholdValue,
            MIN_AREA: trackerParams.minArea,
            MAX_AREA: trackerParams.maxArea,
            MAX_JUMP: trackerParams.maxJump,
            HOLD_FRAMES: trackerParams.holdFrames,
            NUM_BG_FRAMES: trackerParams.numBgFrames,
            KERNEL_SIZE: trackerParams.kernelSize,
        };
    }

    function syncTrackingConfig(): void {
        fetch(`${API_BASE_URL}/api/tracking/config`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                enabled: trackingEnabled,
                algorithm: trackerAlgorithm,
                parameter_set: trackerParameterSet,
                params: buildTrackerParams(),
            }),
        }).catch((error) => {
            console.error("Failed to sync tracking config:", error);
        });
    }

    $: trackerParams = getTrackerPresetDefaults(trackerAlgorithm, trackerParameterSet);

    function openStimulusWindow(): void {
        // Change the URL based on the window type
        let url = "";

        switch (windowType) {
            case "dot":
                url = "/popout/dot";
                break;
            case "video":
                url = "/popout/video";
                break;
            case "file":
                url = "/popout/file";
                break;
            default:
                throw new Error(`Unknown window type: ${windowType}`);
        }

        // Based on the window type, change the parameters
        let params = "";
        switch (windowType) {
            case "dot":
                params = new URLSearchParams({
                    arenaWidth: $arenaWidth.toString(),
                    arenaHeight: $arenaHeight.toString(),
                    arenaColour: $arenaColour,
                    dotColour: $dotProperties.colour,
                    dotRadius: $dotProperties.radius.toString(),
                    dotPosition: JSON.stringify($dotProperties.position),
                    dotAngle: $dotProperties.angle.toString(),
                    circularRadius: $dotProperties.path.radius.toString(),
                    circularSpeed: $dotProperties.path.speed.toString(),
                    circularDirection: $dotProperties.path.direction,
                }).toString();
                break;
            case "video":
                params = new URLSearchParams({
                    filename: videoFilename,
                }).toString();
                break;
            case "file":
                break;
            default:
                throw new Error(`Unknown window type: ${windowType}`);
        }

        $popoutWindow = window.open(
            `${url}?${params}`,
            "_blank",
            `width=${popoutW},height=${popoutH}`,
        );

    }

    onMount(() => {
        // Add handler for messages from the popout window
        const messageHandler = (event: MessageEvent) => {
            if (event.data.type === "CLOSE") {
                $popoutOpened = false;
            } else if (event.data.type === "POPOUT_OPENED") {
                // Send the 'INIT' message to the popout window
                if ($popoutWindow) {
                    console.log("POPOUT_OPENED message received");

                    switch (windowType) {
                        case "file":
                            $popoutWindow.postMessage({
                                type: "INIT1",
                                destination: $directoryName,
                                recFile: ($recordingName || "recording.mp4").endsWith(".mp4") ? $recordingName : `${$recordingName || "recording"}.mp4`,
                                pathFile: $dotProperties.trajectory_filename,
                                duration: recordingDuration,
                                stimulusDelay: stimulusDelay,
                                colour: $dotProperties.colour,
                                radius: $dotProperties.radius,
                            });
                            break;
                        case "dot":
                            $popoutWindow.postMessage({
                                type: "INIT2",
                                destination: $directoryName,
                                recFile: ($recordingName || "recording.mp4").endsWith(".mp4") ? $recordingName : `${$recordingName || "recording"}.mp4`,
                                pathFile: $dotProperties.trajectory_filename,
                                duration: recordingDuration,
                                stimulusDelay: stimulusDelay,
                                colour: $dotProperties.colour,
                                radius: $dotProperties.radius,
                                pathType: $dotProperties.path.type,
                                pathRadius: $dotProperties.path.radius,
                                pathA: $dotProperties.path.a,
                                pathB: $dotProperties.path.b,
                                pathXFrequency: $dotProperties.path.xFrequency,
                                pathYFrequency: $dotProperties.path.yFrequency,
                                pathSpeed: $dotProperties.path.speed,
                                pathDirection: $dotProperties.path.direction,
                            });
                            break;
                        default:
                            $popoutWindow.postMessage({
                                type: "INIT",
                                colour: $dotProperties.colour,
                                radius: $dotProperties.radius,
                            });
                            break;
                    }

                }
            } else if (event.data.type === "START_REC") {
                console.log("START_REC message received");
                $buttonTextIndex = 1;

                // Set the recording status to "recording"
                recordingStatus.set("recording");
                console.log(`recording status: ${$recordingStatus}`)

                // Reset the path after 'stimulusDelay' seconds
                setTimeout(() => {
                    $isPathReset = true;
                }, stimulusDelay * 1000);

                // Set the dotProperties values so CameraView.svelte can make the request to the backend
                $dotProperties.test.filename = (event.data.message.filename || "recording.mp4").trim();
                $dotProperties.test.duration = event.data.message.duration;
                $dotProperties.test.destination = (event.data.message.destination || "~/Documents/socialiZe/recordings/").trim();
                // let duration: number = $dotProperties.test.duration;

                // Send the message to the backend with the recording metadata
                
            } else if (event.data.type === "POSITION_DATA") {
                if (autoStopTimeout) {
                    clearTimeout(autoStopTimeout);
                    autoStopTimeout = null;
                }
                $buttonTextIndex = 0;
                recordingStatus.set("stopped");

                console.log($recordingStatus)    
                console.log(event.data.data);

                // Send the position data to the backend
                fetch(`${API_BASE_URL}/api/log`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        path: $dotProperties.test.destination,
                        filename: $recordingName.replace(".mp4", ".json"),
                        data: event.data.data,
                    }),
                });
            }
            
        };

        window.addEventListener("message", messageHandler);

        return () => {
            window.removeEventListener("message", messageHandler);
        };
    })
</script>

<div
    class="border-2 flex flex-col w-full p-2 rounded-xl items-center {$$props.class}"
>
    <!-- Settings -->
    <div class="flex flex-col py-2 justify-center w-full">
        <Accordion>
            <AccordionItem>
                <svelte:fragment slot="lead">
                    <Icon icon="mdi:movie-open-cog" class="w-6 h-6" />
                </svelte:fragment>
                <svelte:fragment slot="summary">Recording Details</svelte:fragment>
                <svelte:fragment slot="content">
                    <div class="flex flex-col my-2">
                        <label for="recordingsDir">Recordings Directory:</label>
                        <input
                            id="recordingsDir"
                            type="text"
                            class="input"
                            bind:value={$directoryName}
                            on:input={onDirectoryInput}
                        />
                    </div>

                    <div class="flex flex-col my-2">
                        <label for="recordingName">Recording Name:</label>
                        <input
                            id="recordingName"
                            type="text"
                            class="input"
                            bind:value={$recordingName}
                            on:input={onRecordingNameInput}
                        />
                    </div>

                    <div class="flex flex-col my-2">
                        <label for="recordingDuration">Recording Duration (seconds):</label>
                        <input
                            id="recordingDuration"
                            type="number"
                            class="input"
                            bind:value={recordingDuration}
                            min="0"
                        />
                    </div>

                    <!-- <div class="flex flex-col my-2">
                        <label for="adaptation">Adaptation Duration (seconds):</label>
                        <input
                            id="adaptation"
                            type="number"
                            class="input"
                            bind:value={adaptationDuration}
                            min="0"
                        />
                    </div> -->

                    <div class="flex flex-col my-2">
                        <label for="stimulusDelay">Stimulus Delay (seconds):</label>
                        <input
                            id="stimulusDelay"
                            type="number"
                            class="input"
                            bind:value={stimulusDelay}
                            min="0"
                        />
                    </div>

                    <div class="flex flex-col my-2">
                        <label for="projectName">Project Name:</label>
                        <input
                            id="projectName"
                            type="text"
                            class="input"
                            bind:value={projectName}
                        />
                    </div>

                    <div class="flex flex-col my-2">
                        <label for="experimenterName">Experimenter Name:</label>
                        <input
                            id="experimenterName"
                            type="text"
                            class="input"
                            bind:value={$experimenterName}
                        />
                    </div>

                </svelte:fragment>
            </AccordionItem>

            <AccordionItem>
                <svelte:fragment slot="lead">
                    <Icon icon="mdi:chart-timeline-variant" class="w-6 h-6" />
                </svelte:fragment>
                <svelte:fragment slot="summary">Tracking Configuration</svelte:fragment>
                <svelte:fragment slot="content">
                    <div class="flex flex-col my-2">
                        <label for="trackingEnabled">Tracking:</label>
                        <select id="trackingEnabled" class="select" bind:value={trackingEnabled}>
                            <option value={true}>Enabled</option>
                            <option value={false}>Disabled</option>
                        </select>
                    </div>

                    <div class="flex flex-col my-2">
                        <label for="trackerAlgorithm">Tracking Algorithm:</label>
                        <select id="trackerAlgorithm" class="select" bind:value={trackerAlgorithm}>
                            <option value="will">Will</option>
                            <option value="pauline">Pauline</option>
                        </select>
                    </div>

                    <div class="flex flex-col my-2">
                        <label for="trackerParameterSet">Tracker Preset:</label>
                        <select id="trackerParameterSet" class="select" bind:value={trackerParameterSet}>
                            <option value="set1_sensitive">set1_sensitive</option>
                            <option value="set2_balanced">set2_balanced</option>
                            <option value="set3_strict">set3_strict</option>
                        </select>
                    </div>

                    {#if trackerAlgorithm === "will"}
                        <div class="mt-2 rounded-lg border border-base-300 p-3">
                            <h3 class="mb-2 text-sm font-semibold uppercase tracking-wide">Parameters</h3>
                            <div class="grid grid-cols-1 gap-2">
                                <label class="flex flex-col text-sm">
                                    Threshold value
                                    <input class="input input-sm" type="number" bind:value={trackerParams.thresholdValue} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Min area
                                    <input class="input input-sm" type="number" bind:value={trackerParams.minArea} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Max area
                                    <input class="input input-sm" type="number" bind:value={trackerParams.maxArea} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Max jump
                                    <input class="input input-sm" type="number" bind:value={trackerParams.maxJump} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Hold frames
                                    <input class="input input-sm" type="number" bind:value={trackerParams.holdFrames} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Background frames
                                    <input class="input input-sm" type="number" bind:value={trackerParams.numBgFrames} min="1" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Kernel size
                                    <input class="input input-sm" type="number" bind:value={trackerParams.kernelSize} min="1" />
                                </label>
                            </div>
                        </div>
                    {:else}
                        <div class="mt-2 rounded-lg border border-base-300 p-3">
                            <h3 class="mb-2 text-sm font-semibold uppercase tracking-wide">Parameters</h3>
                            <div class="grid grid-cols-1 gap-2">
                                <label class="flex flex-col text-sm">
                                    MOG2 history
                                    <input class="input input-sm" type="number" bind:value={trackerParams.mog2History} min="1" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    MOG2 threshold
                                    <input class="input input-sm" type="number" bind:value={trackerParams.mog2Threshold} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Min area
                                    <input class="input input-sm" type="number" bind:value={trackerParams.minArea} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Max area
                                    <input class="input input-sm" type="number" bind:value={trackerParams.maxArea} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Max jump
                                    <input class="input input-sm" type="number" bind:value={trackerParams.maxJump} min="0" />
                                </label>
                                <label class="flex flex-col text-sm">
                                    Detect shadows
                                    <select class="select select-sm" bind:value={trackerParams.detectShadows}>
                                        <option value={true}>Enabled</option>
                                        <option value={false}>Disabled</option>
                                    </select>
                                </label>
                            </div>
                        </div>
                    {/if}
                </svelte:fragment>
            </AccordionItem>
        </Accordion>
    </div>
</div>
