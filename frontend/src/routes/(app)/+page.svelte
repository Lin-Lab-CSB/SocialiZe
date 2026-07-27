<script lang="ts">
    import CameraView from "$lib/components/CameraView/CameraView.svelte";
    import PreviewPanel from "$lib/components/PreviewPanel/PreviewPanel.svelte";
    import DotSetup from "$lib/components/Setup/DotSetup.svelte";
    import PathSetup from "$lib/components/Setup/PathSetup.svelte";
    import RecordingSetup from "$lib/components/Setup/RecordingSetup.svelte";
    import UnitSetup from "$lib/components/Setup/UnitSetup.svelte";
    import CameraSetup from "$lib/components/Setup/CameraSetup.svelte";
    import Icon from "@iconify/svelte";
    import DotStatistics from "$lib/components/Output/DotStatistics.svelte";
    import {
        Accordion,
        AccordionItem,
        RadioGroup,
        RadioItem,
        SlideToggle,
    } from "@skeletonlabs/skeleton";
    import { writable, type Writable } from "svelte/store";
    import DotPreview from "$lib/components/DotPreview/DotPreview.svelte";
    import Papa from "papaparse";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import FileUpload from "$lib/components/FileUpload/FileUpload.svelte";
    import ManualDotPreview from "$lib/components/DotPreview/ManualDotPreview.svelte";
    import { handleFileUpload as uploadInputFile } from "$lib/utils/handleInputUpload";

    const API_BASE_URL = "http://127.0.0.1:8000";


    let stimulusType: string = "dot";

    let videoUpload: Writable<[string, boolean, string?, number?, string?]> =
        writable([
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ]);
    let videoPreview: HTMLVideoElement;
    let videoFileInput: HTMLInputElement;
    let offlineVideoFileInput: HTMLInputElement;
    let trackingStatus: string = "";
    let trackingRunning: boolean = false;
    let lastTrackingOutputFilename: string = "";
    let offlineTrackingSource: "stimulus_video" | "separate_video" = "stimulus_video";
    let trackerAlgorithm: "will" | "pauline" = "will";
    let trackerParameterSet: "set1_sensitive" | "set2_balanced" | "set3_strict" = "set2_balanced";
    let trackerParams = getTrackerPresetDefaults(trackerAlgorithm, trackerParameterSet);
    let selectedTrackingFilename: string | undefined = undefined;

    let offlineVideoUpload: Writable<[string, boolean, string?, number?, string?]> =
        writable([
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ]);

    function isLikelyVideoFile(file: File): boolean {
        return (
            file.type.startsWith("video/") ||
            /\.(mp4|mov|avi|mkv|wmv|m4v|webm)$/i.test(file.name)
        );
    }

    let fileUpload: Writable<
        [string, boolean, string?, number?, string?, number?]
    > = writable([
        "Drag and drop a file here or click to upload.",
        false,
        undefined,
        undefined,
        undefined,
        undefined,
    ]);

    // Create a store that's a dictionary that contains the coordinates of the fish at each timepoint.
    let uploadedCoordinates: Writable<Record<string, [number, number]>> =
        writable({});

    /**
     * Handles the upload of a video file.
     * @param {string | Blob} file - The video file to be uploaded.
     * @returns {void}
     */
    const handleVideoUpload = async (
        file: string | Blob,
        mode: "stimulus" | "offline" = "stimulus",
    ): Promise<void> => {
        try {
            const formData = new FormData();
            formData.append("file", file);

            const response = await fetch(`${API_BASE_URL}/api/upload`, {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                const maybeJson = await response.json().catch(() => null);
                const serverError = maybeJson?.error ? `: ${maybeJson.error}` : "";
                throw new Error(`Upload failed (HTTP ${response.status})${serverError}`);
            }

            console.log("File uploaded successfully");

            // Use the response to get the file path.
            const data = await response.json();

            // Get the file path
            const filepath = `${API_BASE_URL}${data.filepath}`;

            // Get the raw name
            const rawName = data.raw_filename;

            // Get the file size
            const filesize = data.filesize;

            if (mode === "stimulus") {
                // Set the video preview.
                videoPreview.src = filepath;

                // Set the video upload store.
                $videoUpload = ["Video uploaded!", true, filepath, filesize, rawName];
            } else {
                $offlineVideoUpload = ["Video uploaded!", true, filepath, filesize, rawName];
            }
            trackingStatus = "";
        } catch (error) {
            console.error("File upload failed", error);
            if (mode === "stimulus") {
                $videoUpload[0] = "Upload failed. Check backend is running and try again.";
                $videoUpload[1] = false;
            } else {
                $offlineVideoUpload[0] = "Upload failed. Check backend is running and try again.";
                $offlineVideoUpload[1] = false;
            }
        }
    };

    function onVideoInputChange(event: Event): void {
        if (!(event.currentTarget instanceof HTMLInputElement)) {
            return;
        }

        const input = event.currentTarget;
        const file = input.files?.[0];
        if (file && isLikelyVideoFile(file)) {
            handleVideoUpload(file, "stimulus");
        } else if (file) {
            $videoUpload[0] = "Selected file is not recognized as a video.";
            $videoUpload[1] = false;
        }

        // Allow selecting the same file again after reset.
        input.value = "";
    }

    function onOfflineVideoInputChange(event: Event): void {
        if (!(event.currentTarget instanceof HTMLInputElement)) {
            return;
        }

        const input = event.currentTarget;
        const file = input.files?.[0];
        if (file && isLikelyVideoFile(file)) {
            handleVideoUpload(file, "offline");
        } else if (file) {
            $offlineVideoUpload[0] = "Selected file is not recognized as a video.";
            $offlineVideoUpload[1] = false;
        }

        input.value = "";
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

    async function runOfflineTracking(): Promise<void> {
        const videoFilename =
            offlineTrackingSource === "stimulus_video"
                ? $videoUpload[4]
                : $offlineVideoUpload[4];
        if (!videoFilename || trackingRunning) {
            return;
        }

        trackingRunning = true;
        trackingStatus = "Running offline tracking...";
        lastTrackingOutputFilename = "";

        try {
            const response = await fetch(`${API_BASE_URL}/api/tracking/offline`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    video_filename: videoFilename,
                    algorithm: trackerAlgorithm,
                    parameter_set: trackerParameterSet,
                    params: buildTrackerParams(),
                }),
            });

            const result = await response.json();
            if (!response.ok || !result.success) {
                throw new Error(result.error || `HTTP error ${response.status}`);
            }

            trackingStatus = `Tracking complete: ${result.output_filename}`;
            lastTrackingOutputFilename = result.output_filename || "";
        } catch (error) {
            trackingStatus = `Tracking failed: ${error}`;
            lastTrackingOutputFilename = "";
        } finally {
            trackingRunning = false;
        }
    }

    async function downloadTrackingCsv(): Promise<void> {
        if (!lastTrackingOutputFilename) {
            return;
        }

        try {
            const csvUrl = `${API_BASE_URL}/trajectories/${encodeURIComponent(lastTrackingOutputFilename)}`;
            const response = await fetch(csvUrl);
            if (!response.ok) {
                throw new Error(`Download failed (HTTP ${response.status})`);
            }

            const blob = await response.blob();
            const objectUrl = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.href = objectUrl;
            link.download = lastTrackingOutputFilename;
            document.body.appendChild(link);
            link.click();
            link.remove();
            URL.revokeObjectURL(objectUrl);
        } catch (error) {
            trackingStatus = `Download failed: ${error}`;
        }
    }

    $: trackerParams = getTrackerPresetDefaults(trackerAlgorithm, trackerParameterSet);
    $: selectedTrackingFilename =
        offlineTrackingSource === "stimulus_video"
            ? $videoUpload[4]
            : $offlineVideoUpload[4];

    /**
     * Handle when the user uploads a CSV file of DLC data containing fish coordinates.
     * Use the parseCSVFromDLC function to parse the CSV file and store the coordinates
     * in the uploadedCoordinates store.
     */
    const handleFileUpload = async (file: string | Blob) => {
        const data = await uploadInputFile(file);
        if (data.filename) {
            console.log("File uploaded successfully");

            // Get the file path
            const filepath = data.filepath;

            // Get the raw name
            const rawName = data.filename;

            // Set dotProperties.test.file to the raw filename.
            $dotProperties.trajectory_filename = rawName;

            // Get the file size
            const filesize = data.filesize;

            // Get the number of lines in the CSV file.
            const numLines = data.numLines;

            // Set the file upload store.
            $fileUpload = [
                $fileUpload[0],
                true,
                filepath,
                filesize,
                rawName,
                numLines,
            ];

            // Post a message to the PreviewPanel to tell it to load the CSV file.
            window.postMessage(
                {
                    type: "FILE",
                    file: $fileUpload,
                },
                "*",
            );

            // Parse the CSV file and store the coordinates in the uploadedCoordinates store using Papa.
            Papa.parse(filepath, {
                download: true,
                header: true,
                complete: function (results: {
                    data: Record<string, [number, number]>;
                }) {
                    console.log("Finished:", results.data);
                    uploadedCoordinates.set(results.data);
                },
            });
        } else {
            console.error("File upload failed");
        }
        
    };

    /**
     * Resets the video upload state and preview.
     * 
     * @param {Event} event The event that triggered the function.
     * @returns {void}
     */
    const resetUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        $videoUpload = [
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ];

        // Reset the video preview.
        videoPreview.src = "";
        trackingStatus = "";
        lastTrackingOutputFilename = "";
    };

    const resetOfflineUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        $offlineVideoUpload = [
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ];

        trackingStatus = "";
        lastTrackingOutputFilename = "";
    };

    /**
     * Resets the file upload state and sends a message to the PreviewPanel to reset.
     * 
     * @param {Event} event The event that triggered the function.
     * @returns {void}
     */
    const resetFileUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        $fileUpload = [
            "Drag and drop a file here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
            undefined,
        ];

        $dotProperties.trajectory_filename = "";

        // Post a message to the PreviewPanel to tell it to reset.
        window.postMessage(
            {
                type: "RESET",
            },
            "*",
        );
    };
</script>

<div class="grid grid-cols-3">
    <div
        class="flex flex-col overflow-y-scroll col-span-1 items-center h-screen mx-2"
    >
        <h1 class="text-4xl font-semibold px-4 py-2">Setup</h1>

        <div class="flex flex-col items-center w-full p-4">
            <Accordion>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:equal-box" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Unit Conversion</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <UnitSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:camera" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Camera Source</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <CameraSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        </div>

        <div class="flex flex-row items-center w-full mb-2 px-4">
            {#if stimulusType === "dot"}
                <Icon icon="mdi:circle" class="w-6 h-6" />
            {:else if stimulusType === "video"}
                <Icon icon="mdi:video" class="w-6 h-6" />
            {:else if stimulusType === "file"}
                <Icon icon="mdi:file" class="w-6 h-6" />
            {/if}
            <h2 class="text-2xl font-semibold ml-2">Stimulus Type</h2>
        </div>

        <RadioGroup class="flex w-full mb-2">
            <RadioItem
                bind:group={stimulusType}
                value="dot"
                class="w-full"
                name="stimulusType"
            >
                Dot
            </RadioItem>
            <RadioItem
                bind:group={stimulusType}
                value="video"
                class="w-full"
                name="stimulusType"
            >
                Video
            </RadioItem>
            <RadioItem
                bind:group={stimulusType}
                value="file"
                class="w-full"
                name="stimulusType"
            >
                File
            </RadioItem>
        </RadioGroup>
        {#if stimulusType === "dot"}
            <!-- Configure Dot Stimulus -->
            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="lets-icons:bubble" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Dot Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <DotSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="iconoir:path-arrow" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Path Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <PathSetup class="border-none p-0.5" showAll/>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:record-rec" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Recording Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <RecordingSetup
                            class="border-none p-0.5"
                            windowType={"dot"}
                        />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        {:else if stimulusType === "video"}
            <!-- Upload Video Stimulus -->
            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:video" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Video Upload</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <label
                            class="{$videoUpload[1]
                                ? 'bg-gray-800'
                                : ''} flex flex-col items-center justify-center h-64 w-full border-2 border-dashed border-gray-400 rounded-xl hover:cursor-pointer hover:bg-gray-800"
                            on:dragover={(event) => {
                                event.preventDefault();
                                $videoUpload[1] = true;

                                // Show that the file can be dropped.
                                $videoUpload[0] = "File can be dropped here!";
                            }}
                            on:drop={(event) => {
                                event.preventDefault();
                                console.log(event.dataTransfer.files[0]);
                                const file = event.dataTransfer.files[0];
                                if (file && isLikelyVideoFile(file)) {
                                    handleVideoUpload(file);
                                } else if (file) {
                                    $videoUpload[0] = "Dropped file is not recognized as a video.";
                                    $videoUpload[1] = false;
                                }

                                $videoUpload[0] = "File dropped!";
                            }}
                            on:dragleave={() => {
                                $videoUpload[1] = false;

                                // Show that the file can be dropped.
                                $videoUpload[0] =
                                    "Drag and drop a video here or click to upload.";
                            }}
                        >
                            {#if $videoUpload[2]}
                                <div
                                    class="flex flex-col items-center justify-center space-y-2 m-2"
                                >
                                    <Icon icon="mdi:video" class="w-12 h-12" />
                                    <!-- Show the filename and the filesize of the video in a box -->
                                    <div
                                        class="flex flex-col items-center justify-center space-y-2"
                                    >
                                        <p class="text-gray-400">
                                            <!-- Display the filename -->
                                            {$videoUpload[2].split("/").pop()}
                                        </p>
                                        <p class="text-gray-400">
                                            {new Intl.NumberFormat("en-US", {
                                                style: "decimal",
                                            }).format(
                                                $videoUpload[3] / 1024 / 1024,
                                            )}{" "}
                                            MB
                                        </p>
                                    </div>
                                    <div class="flex flex-row w-full space-x-2">
                                        <button
                                            class="bg-red-500 hover:bg-red-700 text-white font-bold py-2 px-4 rounded w-full mb-2"
                                            on:click|stopPropagation={resetUpload}
                                        >
                                            Reset
                                        </button>
                                    </div>
                                </div>
                            {:else}
                                <div
                                    class="flex flex-col items-center justify-center space-y-2"
                                >
                                    <Icon icon="mdi:video" class="w-12 h-12" />
                                    {#if $videoUpload[1]}
                                        <p class="text-gray-400">
                                            {$videoUpload[0]}
                                        </p>
                                    {:else}
                                        <p class="text-gray-400">
                                            {$videoUpload[0]}
                                        </p>
                                    {/if}
                                    <button
                                        type="button"
                                        class="btn variant-filled-secondary"
                                        on:click|preventDefault|stopPropagation={() => {
                                            videoFileInput?.click();
                                        }}
                                    >
                                        Choose Video
                                    </button>
                                    <input
                                        type="file"
                                        accept="video/*"
                                        class="hidden"
                                        bind:this={videoFileInput}
                                        on:change={onVideoInputChange}
                                    />
                                </div>
                            {/if}
                        </label>

                        <p class="mt-3 text-sm text-gray-400">
                            This upload is used for on-screen video stimulation during recording.
                        </p>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:chart-timeline-variant" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Offline Tracking</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <div class="w-full rounded-lg border border-base-300 p-3 text-left">
                            <div class="flex flex-col gap-2">
                                <label class="flex flex-col text-sm">
                                    Offline tracking source
                                    <select class="select select-sm" bind:value={offlineTrackingSource}>
                                        <option value="stimulus_video">Use stimulation video</option>
                                        <option value="separate_video">Upload separate tracking video</option>
                                    </select>
                                </label>

                                {#if offlineTrackingSource === "separate_video"}
                                    <label
                                        class="{$offlineVideoUpload[1]
                                            ? 'bg-gray-800'
                                            : ''} flex flex-col items-center justify-center h-48 w-full border-2 border-dashed border-gray-400 rounded-xl hover:cursor-pointer hover:bg-gray-800"
                                        on:dragover={(event) => {
                                            event.preventDefault();
                                            $offlineVideoUpload[1] = true;
                                            $offlineVideoUpload[0] = "File can be dropped here!";
                                        }}
                                        on:drop={(event) => {
                                            event.preventDefault();
                                            const file = event.dataTransfer.files[0];
                                            if (file && isLikelyVideoFile(file)) {
                                                handleVideoUpload(file, "offline");
                                            } else if (file) {
                                                $offlineVideoUpload[0] = "Dropped file is not recognized as a video.";
                                                $offlineVideoUpload[1] = false;
                                            }
                                            $offlineVideoUpload[0] = "File dropped!";
                                        }}
                                        on:dragleave={() => {
                                            $offlineVideoUpload[1] = false;
                                            $offlineVideoUpload[0] =
                                                "Drag and drop a video here or click to upload.";
                                        }}
                                    >
                                        {#if $offlineVideoUpload[2]}
                                            <div
                                                class="flex flex-col items-center justify-center space-y-2 m-2"
                                            >
                                                <Icon icon="mdi:video" class="w-12 h-12" />
                                                <div
                                                    class="flex flex-col items-center justify-center space-y-2"
                                                >
                                                    <p class="text-gray-400">
                                                        {$offlineVideoUpload[2].split("/").pop()}
                                                    </p>
                                                    <p class="text-gray-400">
                                                        {new Intl.NumberFormat("en-US", {
                                                            style: "decimal",
                                                        }).format(
                                                            $offlineVideoUpload[3] / 1024 / 1024,
                                                        )}{" "}
                                                        MB
                                                    </p>
                                                </div>
                                                <div class="flex flex-row w-full space-x-2">
                                                    <button
                                                        class="bg-red-500 hover:bg-red-700 text-white font-bold py-2 px-4 rounded w-full mb-2"
                                                        on:click|stopPropagation={resetOfflineUpload}
                                                    >
                                                        Reset
                                                    </button>
                                                </div>
                                            </div>
                                        {:else}
                                            <div
                                                class="flex flex-col items-center justify-center space-y-2"
                                            >
                                                <Icon icon="mdi:video" class="w-12 h-12" />
                                                <p class="text-gray-400">
                                                    {$offlineVideoUpload[0]}
                                                </p>
                                                <button
                                                    type="button"
                                                    class="btn variant-filled-secondary"
                                                    on:click|preventDefault|stopPropagation={() => {
                                                        offlineVideoFileInput?.click();
                                                    }}
                                                >
                                                    Choose Tracking Video
                                                </button>
                                                <input
                                                    type="file"
                                                    accept="video/*"
                                                    class="hidden"
                                                    bind:this={offlineVideoFileInput}
                                                    on:change={onOfflineVideoInputChange}
                                                />
                                            </div>
                                        {/if}
                                    </label>
                                {/if}

                                <label class="flex flex-col text-sm">
                                    Tracking algorithm
                                    <select class="select select-sm" bind:value={trackerAlgorithm}>
                                        <option value="will">Will</option>
                                        <option value="pauline">Pauline</option>
                                    </select>
                                </label>

                                <label class="flex flex-col text-sm">
                                    Tracker preset
                                    <select class="select select-sm" bind:value={trackerParameterSet}>
                                        <option value="set1_sensitive">set1_sensitive</option>
                                        <option value="set2_balanced">set2_balanced</option>
                                        <option value="set3_strict">set3_strict</option>
                                    </select>
                                </label>

                                <button
                                    class="bg-primary-500 hover:bg-primary-700 text-white font-bold py-2 px-4 rounded w-full mt-2 disabled:opacity-60"
                                    on:click|preventDefault={runOfflineTracking}
                                    disabled={trackingRunning || !selectedTrackingFilename}
                                >
                                    {trackingRunning ? "Tracking..." : "Run Offline Tracking"}
                                </button>

                                <button
                                    class="bg-secondary-500 hover:bg-secondary-700 text-white font-bold py-2 px-4 rounded w-full disabled:opacity-60"
                                    on:click|preventDefault={downloadTrackingCsv}
                                    disabled={!lastTrackingOutputFilename || trackingRunning}
                                >
                                    Download Tracking CSV
                                </button>

                                {#if !selectedTrackingFilename}
                                    <p class="text-sm text-gray-400">Upload a video for the selected offline tracking source.</p>
                                {/if}

                                {#if trackingStatus}
                                    <p class="text-sm text-gray-400">{trackingStatus}</p>
                                {/if}
                            </div>
                        </div>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:record-rec" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Recording Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <RecordingSetup
                            class="border-none p-0.5"
                            windowType={"video"}
                            videoFilename={$videoUpload[4]}
                        />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        {:else if stimulusType === "file"}
            <!-- Upload File Stimulus -->
            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="lets-icons:bubble" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Dot Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <DotSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="iconoir:path-arrow" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Path Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <PathSetup class="border-none p-0.5"/>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:file" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary">File Upload</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <FileUpload />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="iconoir:path-arrow" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Path Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <div class="flex flex-col my-2">
                            <label for="pathHistory">Path History:</label>
                            <SlideToggle name="slide" bind:checked={$dotProperties.test.history} />
                        </div>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:record-rec" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Recording Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <RecordingSetup
                            class="border-none p-0.5"
                            windowType={"file"}
                        />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        {/if}
    </div>

    <div class="flex flex-col col-span-2">
        <div class="flex-1 grid grid-cols-2 col-span-2 gap-2 -mt-2">
            <CameraView
                class="my-2 border-2 rounded-xl w-full aspect-square col-start-1"
            />
            {#if stimulusType === "dot"}
                <!-- <PreviewPanel
                    class="my-2 border-2 rounded-xl w-full aspect-square col-start-2"
                /> -->
                <ManualDotPreview class="my-2 border-2 rounded-xl w-full aspect-square col-start-2" />
            {:else if stimulusType === "video"}
                <div
                    class="my-2 border-2 rounded-xl w-full flex aspect-square col-start-2"
                >
                    <video
                        controls
                        width="100%"
                        height="auto"
                        class="rounded-xl mt-2"
                        bind:this={videoPreview}
                    >
                        <track kind="captions" />
                    </video>
                </div>
            {:else if stimulusType === "file"}
                <DotPreview />
            {/if}
        </div>

        <div class="w-full h-full col-span-2">
            {#if stimulusType === "dot" || stimulusType === "file"}
                <!-- Statistics -->
                <div class="w-1/2 mr-1 p-2 items-center flex">
                    <DotStatistics />
                </div>
            {/if}
            <!-- Buttons -->
            <!-- <div class="border-2 rounded-xl w-1/2 ml-1"></div> -->
        </div>
    </div>
</div>
