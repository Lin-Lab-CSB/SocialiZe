<script lang="ts">
    import CameraView from "$lib/components/CameraView/CameraView.svelte";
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
    import { onDestroy } from "svelte";
    import DotPreview from "$lib/components/DotPreview/DotPreview.svelte";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import ManualDotPreview from "$lib/components/DotPreview/ManualDotPreview.svelte";
    import { popoutWindow } from "$lib/stores/popoutStore";
    import { arenaWidth, arenaHeight, arenaColour } from "$lib/stores/arenaStore";
    import {
        buildTrackerParams,
        getTrackerPresetDefaults,
        type TrackerAlgorithm,
        type TrackerParameterSet,
    } from "$lib/helpers/trackingParams";
    import { API_BASE_URL } from "$lib/utils/api";


    let stimulusType: "dot" | "video" = "dot";
    let trackingMode: "live" | "offline" = "live";
    let popoutReadyListenerAdded = false;

    function sendDotPopoutInit(): void {
        if (!$popoutWindow || $popoutWindow.closed) return;

        $popoutWindow.postMessage({
            type: "POPOUT_INIT",
            arenaWidth: $arenaWidth,
            arenaHeight: $arenaHeight,
            arenaColour: $arenaColour,
            properties: $dotProperties,
        }, "*");
    }

    function sendDotPopoutUpdate(): void {
        if (!$popoutWindow || $popoutWindow.closed) return;

        $popoutWindow.postMessage({
            type: "POPOUT_UPDATE",
            arenaWidth: $arenaWidth,
            arenaHeight: $arenaHeight,
            arenaColour: $arenaColour,
            properties: $dotProperties,
        }, "*");
    }

    let popoutSettingsSignature = "";
    $: popoutSettingsSignature = JSON.stringify({
        arenaWidth: $arenaWidth,
        arenaHeight: $arenaHeight,
        arenaColour: $arenaColour,
        shape: $dotProperties.shape,
        radius: $dotProperties.radius,
        width: $dotProperties.width,
        height: $dotProperties.height,
        colour: $dotProperties.colour,
        opacity: $dotProperties.opacity,
        path: $dotProperties.path,
    });
    $: if (popoutSettingsSignature && $popoutWindow && !$popoutWindow.closed) {
        sendDotPopoutUpdate();
    }

    function openDotPopout() {
        if ($popoutWindow && !$popoutWindow.closed) return;

        if (!popoutReadyListenerAdded) {
            window.addEventListener("message", (event) => {
                if (event.source === $popoutWindow && event.data.type === "POPOUT_READY") {
                    sendDotPopoutInit();
                }
            });
            popoutReadyListenerAdded = true;
        }

        $popoutWindow = window.open('/popout/dot', '_blank', 'width=526,height=526');
    }

    function openVideoPopout() {
        if ($popoutWindow && !$popoutWindow.closed) return;

        const selectedFilename = ($videoUpload[4] || "").trim();
        const safeFilename = selectedFilename || "video.mp4";
        const url = `/popout/video?filename=${encodeURIComponent(safeFilename)}`;
        $popoutWindow = window.open(url, '_blank', 'width=526,height=526');
    }

    let videoUpload: Writable<[string, boolean, string?, number?, string?]> =
        writable([
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ]);
    let localVideoPreviewUrl: string = "";
    let useServerVideoSource: boolean = false;
    let stimulusVideoSrc: string = "";
    let isStimulusVideoLoading: boolean = false;
    let lastLoadedStimulusVideoSrc: string = "";
    let offlineVideoPreviewUrl: string = "";
    let videoUploadRunning: boolean = false;
    let offlineVideoUploadRunning: boolean = false;
    let videoUploadController: AbortController | null = null;
    let offlineVideoUploadController: AbortController | null = null;
    let videoPreview: HTMLVideoElement;
    let videoFileInput: HTMLInputElement;
    let offlineVideoFileInput: HTMLInputElement;
    let trackingStatus: string = "";
    let trackingRunning: boolean = false;
    let lastTrackingOutputFilename: string = "";
    let trackerAlgorithm: TrackerAlgorithm = "will";
    let trackerParameterSet: TrackerParameterSet = "set2_balanced";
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


    /**
     * Handles the upload of a video file.
     * @param {string | Blob} file - The video file to be uploaded.
     * @returns {void}
     */
    const handleVideoUpload = async (
        file: string | Blob,
        mode: "stimulus" | "offline" = "stimulus",
    ): Promise<void> => {
        const controller = new AbortController();
        if (mode === "stimulus") {
            videoUploadController?.abort();
            videoUploadController = controller;
            videoUploadRunning = true;
            $videoUpload = ["Uploading video...", true, undefined, undefined, undefined];
        } else {
            offlineVideoUploadController?.abort();
            offlineVideoUploadController = controller;
            offlineVideoUploadRunning = true;
            $offlineVideoUpload = ["Uploading video...", true, undefined, undefined, undefined];
        }

        try {
            if (mode === "stimulus" && file instanceof File) {
                if (localVideoPreviewUrl) {
                    URL.revokeObjectURL(localVideoPreviewUrl);
                }
                localVideoPreviewUrl = URL.createObjectURL(file);
                useServerVideoSource = false;
            } else if (mode === "offline" && file instanceof File) {
                if (offlineVideoPreviewUrl) {
                    URL.revokeObjectURL(offlineVideoPreviewUrl);
                }
                offlineVideoPreviewUrl = URL.createObjectURL(file);
            }

            const formData = new FormData();
            formData.append("file", file);

            const response = await fetch(`${API_BASE_URL}/api/upload`, {
                method: "POST",
                body: formData,
                signal: controller.signal,
            });

            if (!response.ok) {
                const maybeJson = await response.json().catch(() => null);
                const detail = maybeJson?.detail ?? maybeJson?.error;
                const serverError = detail ? `: ${detail}` : "";
                throw new Error(`Upload failed (HTTP ${response.status})${serverError}`);
            }

            console.log("File uploaded successfully");

            // Use the response to get the file path.
            const data = await response.json();

            if (data?.error) {
                throw new Error(String(data.error));
            }
            if (!data?.raw_filename) {
                throw new Error("Upload response missing filename.");
            }

            const filepath = `${API_BASE_URL}${data.filepath}`;

            // Get the raw name
            const rawName = data.raw_filename;

            // Get the file size
            const filesize = data.filesize;

            if (mode === "stimulus") {
                // Set the video upload store.
                $videoUpload = ["Video uploaded!", true, filepath, filesize, rawName];
                // Keep local blob source for fastest preview; fallback to backend only on playback error.
                useServerVideoSource = false;
            } else {
                $offlineVideoUpload = ["Video uploaded!", true, filepath, filesize, rawName];
            }
            trackingStatus = "";
        } catch (error) {
            console.error("File upload failed", error);
            if (mode === "stimulus") {
                $videoUpload[0] = controller.signal.aborted ? "Drag and drop a video here or click to upload." : "Upload failed. Check backend is running and try again.";
                $videoUpload[1] = false;
                if (controller.signal.aborted && localVideoPreviewUrl) {
                    URL.revokeObjectURL(localVideoPreviewUrl);
                    localVideoPreviewUrl = "";
                }
            } else {
                $offlineVideoUpload[0] = controller.signal.aborted ? "Drag and drop a video here or click to upload." : "Upload failed. Check backend is running and try again.";
                $offlineVideoUpload[1] = false;
                if (controller.signal.aborted && offlineVideoPreviewUrl) {
                    URL.revokeObjectURL(offlineVideoPreviewUrl);
                    offlineVideoPreviewUrl = "";
                }
            }
        } finally {
            if (mode === "stimulus" && videoUploadController === controller) {
                videoUploadRunning = false;
                videoUploadController = null;
            } else if (mode === "offline" && offlineVideoUploadController === controller) {
                offlineVideoUploadRunning = false;
                offlineVideoUploadController = null;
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
            $videoUpload[0] = "Only video files are allowed.";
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
            $offlineVideoUpload[0] = "Only video files are allowed.";
            $offlineVideoUpload[1] = false;
        }

        input.value = "";
    }

    function handleStimulusVideoError(): void {
        isStimulusVideoLoading = false;
        // If local blob playback fails, fall back to the backend-served source.
        if (!useServerVideoSource && localVideoPreviewUrl && $videoUpload[2]) {
            useServerVideoSource = true;
        }
    }

    function handleStimulusVideoLoadStart(): void {
        isStimulusVideoLoading = Boolean(stimulusVideoSrc);
    }

    function handleStimulusVideoLoaded(): void {
        isStimulusVideoLoading = false;
    }

    async function runOfflineTracking(): Promise<void> {
        const videoFilename = $offlineVideoUpload[4];
        if (trackingRunning) {
            fetch(`${API_BASE_URL}/api/tracking/offline/cancel`, { method: "POST" });
            trackingStatus = "Canceling offline tracking...";
            return;
        }
        if (!videoFilename) {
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
                    params: buildTrackerParams(trackerAlgorithm, trackerParams),
                }),
            });

            const result = await response.json();
            if (result.error === "Offline tracking canceled") {
                trackingStatus = "";
                lastTrackingOutputFilename = "";
                return;
            }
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
    $: selectedTrackingFilename = $offlineVideoUpload[4];
    $: if (videoPreview && stimulusVideoSrc && stimulusVideoSrc !== lastLoadedStimulusVideoSrc) {
        videoPreview.load();
        lastLoadedStimulusVideoSrc = stimulusVideoSrc;
    }

    /**
     * Resets the video upload state and preview.
     * 
     * @param {Event} event The event that triggered the function.
     * @returns {void}
     */
    const resetUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        if (localVideoPreviewUrl) {
            URL.revokeObjectURL(localVideoPreviewUrl);
            localVideoPreviewUrl = "";
        }
        useServerVideoSource = false;
        $videoUpload = [
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ];

        trackingStatus = "";
        lastTrackingOutputFilename = "";
    };

    const resetOfflineUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        offlineVideoUploadController?.abort();
        offlineVideoUploadRunning = false;
        if (trackingRunning) {
            fetch(`${API_BASE_URL}/api/tracking/offline/cancel`, { method: "POST" });
        }
        if (offlineVideoPreviewUrl) {
            URL.revokeObjectURL(offlineVideoPreviewUrl);
            offlineVideoPreviewUrl = "";
        }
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

    onDestroy(() => {
        if (localVideoPreviewUrl) {
            URL.revokeObjectURL(localVideoPreviewUrl);
            localVideoPreviewUrl = "";
        }
        if (offlineVideoPreviewUrl) {
            URL.revokeObjectURL(offlineVideoPreviewUrl);
            offlineVideoPreviewUrl = "";
        }
    });

    $: stimulusVideoSrc = useServerVideoSource
        ? ($videoUpload[2] || "")
        : (localVideoPreviewUrl || $videoUpload[2] || "");

    $: if (!stimulusVideoSrc) {
        isStimulusVideoLoading = false;
        lastLoadedStimulusVideoSrc = "";
    }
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
            </Accordion>
        </div>

        <div class="flex w-full px-4 mb-3 gap-2">
            <button
                type="button"
                class={`flex-1 rounded-lg border px-3 py-2 font-semibold transition-colors ${
                    trackingMode === "live"
                        ? "bg-primary-500 border-primary-500 text-white"
                        : "border-base-300 hover:bg-surface-200"
                }`}
                on:click={() => {
                    trackingMode = "live";
                }}
            >
                Live Tracking
            </button>
            <button
                type="button"
                class={`flex-1 rounded-lg border px-3 py-2 font-semibold transition-colors ${
                    trackingMode === "offline"
                        ? "bg-primary-500 border-primary-500 text-white"
                        : "border-base-300 hover:bg-surface-200"
                }`}
                on:click={() => {
                    trackingMode = "offline";
                }}
            >
                Offline Tracking
            </button>
        </div>

        <div class:hidden={trackingMode !== "live"} class="contents">
        <div class="flex flex-row items-center w-full mb-2 px-4">
            <Icon icon="mdi:camera" class="w-6 h-6" />
            <h2 class="text-2xl font-semibold ml-2">Camera Source</h2>
        </div>

        <CameraSetup class="border-none p-0.5 w-full" />

        <div class="flex flex-row items-center w-full mb-2 px-4">
            {#if stimulusType === "dot"}
                <Icon icon="mdi:circle" class="w-6 h-6" />
            {:else if stimulusType === "video"}
                <Icon icon="mdi:video" class="w-6 h-6" />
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
                Dot for shoaling
            </RadioItem>
            <RadioItem
                bind:group={stimulusType}
                value="video"
                class="w-full"
                name="stimulusType"
            >
                Video for preference
            </RadioItem>
        </RadioGroup>

        <div class:hidden={stimulusType !== "dot"} class="contents">
            <!-- Configure Dot Stimulus -->
            <Accordion>
                <AccordionItem>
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
            </Accordion>
        </div>

        <div class:hidden={stimulusType !== "video"} class="contents">
            <!-- Upload Video Stimulus -->
            <Accordion>
                <AccordionItem>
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
                                console.log(event.dataTransfer?.files[0]);
                                const file = event.dataTransfer?.files[0];
                                if (file && isLikelyVideoFile(file)) {
                                    handleVideoUpload(file);
                                    $videoUpload[0] = "File dropped!";
                                } else if (file) {
                                    $videoUpload[0] = "Only video files are allowed.";
                                    $videoUpload[1] = false;
                                }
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
                                            <!-- Prefer original uploaded filename so extension is accurate (e.g. .avi). -->
                                            {$videoUpload[4] || $videoUpload[2]?.split("/").pop()}
                                        </p>
                                        <p class="text-gray-400">
                                            {new Intl.NumberFormat("en-US", {
                                                style: "decimal",
                                            }).format(
                                                ($videoUpload[3] ?? 0) / 1024 / 1024,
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
                                            videoUploadRunning ? videoUploadController?.abort() : videoFileInput?.click();
                                        }}
                                    >
                                        {videoUploadRunning ? "Cancel Upload" : "Choose Video"}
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
                        <p class="text-xs text-gray-500">
                            Only video files are accepted (for example .mp4, .mov, .avi, .mkv, .webm).
                        </p>
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        </div>

        <div class="flex flex-row items-center w-full mt-3 mb-2 px-4">
            <Icon icon="mdi:record-rec" class="w-6 h-6" />
            <h2 class="text-2xl font-semibold ml-2">Recording Configuration</h2>
        </div>

        <RecordingSetup
            class="border-none p-0.5 w-full"
            windowType={stimulusType}
            videoFilename={
                stimulusType === "video" && $videoUpload[4]
                    ? $videoUpload[4]
                    : "/uploads/video.mp4"
            }
        />
        </div>

        <div class:hidden={trackingMode !== "offline"} class="contents">
            <div class="flex flex-row items-center w-full mb-2 px-4">
                <Icon icon="mdi:chart-timeline-variant" class="w-6 h-6" />
                <h2 class="text-2xl font-semibold ml-2">Offline Tracking</h2>
            </div>

            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:video" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Video Upload</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <div class="w-full rounded-lg border border-base-300 p-3 text-left">
                            <div class="flex flex-col gap-2">
                                <label
                                    class="{$offlineVideoUpload[1]
                                        ? 'bg-gray-800'
                                        : ''} flex flex-col items-center justify-center h-64 w-full border-2 border-dashed border-gray-400 rounded-xl hover:cursor-pointer hover:bg-gray-800"
                                    on:dragover={(event) => {
                                        event.preventDefault();
                                        $offlineVideoUpload[1] = true;
                                        $offlineVideoUpload[0] = "File can be dropped here!";
                                    }}
                                    on:drop={(event) => {
                                        event.preventDefault();
                                        const file = event.dataTransfer?.files[0];
                                        if (file && isLikelyVideoFile(file)) {
                                            handleVideoUpload(file, "offline");
                                            $offlineVideoUpload[0] = "File dropped!";
                                        } else if (file) {
                                            $offlineVideoUpload[0] = "Only video files are allowed.";
                                            $offlineVideoUpload[1] = false;
                                        }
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
                                                    {$offlineVideoUpload[4] || $offlineVideoUpload[2]?.split("/").pop()}
                                                </p>
                                                <p class="text-gray-400">
                                                    {new Intl.NumberFormat("en-US", {
                                                        style: "decimal",
                                                    }).format(
                                                        ($offlineVideoUpload[3] ?? 0) / 1024 / 1024,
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
                                                    offlineVideoUploadRunning ? offlineVideoUploadController?.abort() : offlineVideoFileInput?.click();
                                                }}
                                            >
                                                {offlineVideoUploadRunning ? "Cancel Upload" : "Choose Video"}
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

                                <p class="mt-3 text-sm text-gray-400">
                                    This upload is used as the video source for offline tracking.
                                </p>
                                <p class="text-xs text-gray-500">
                                    Only video files are accepted (for example .mp4, .mov, .avi, .mkv, .webm).
                                </p>

                                <label class="flex flex-col text-sm">
                                    Tracking algorithm
                                    <select class="select select-sm" bind:value={trackerAlgorithm}>
                                        <option value="will">Basic</option>
                                        <option value="pauline">Enhanced</option>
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
                                    disabled={!selectedTrackingFilename}
                                >
                                    {trackingRunning ? "Cancel Tracking" : "Run Offline Tracking"}
                                </button>

                                <button
                                    class="bg-secondary-500 hover:bg-secondary-700 text-white font-bold py-2 px-4 rounded w-full disabled:opacity-60"
                                    on:click|preventDefault={downloadTrackingCsv}
                                    disabled={!lastTrackingOutputFilename || trackingRunning}
                                >
                                    Download Tracking CSV
                                </button>

                                {#if !selectedTrackingFilename}
                                    <p class="text-sm text-gray-400">Upload a video to run offline tracking.</p>
                                {/if}

                                {#if trackingStatus}
                                    <p class="w-full min-w-0 break-words text-center text-sm text-gray-400">
                                        {trackingStatus}
                                    </p>
                                {/if}
                            </div>
                        </div>
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        </div>
    </div>

    <div class="flex flex-col col-span-2">
        <div class:hidden={trackingMode !== "live"} class="contents">
            <div class="flex-1 grid grid-cols-2 col-span-2 gap-2 -mt-2">
                <CameraView
                    class="my-2 border-2 rounded-xl w-full aspect-square col-start-1"
                />
                <div
                    class:hidden={stimulusType !== "dot"}
                    class="relative my-2 border-2 rounded-xl w-full aspect-square col-start-2"
                >
                    {#if $dotProperties.path.type === "user_defined"}
                        <DotPreview />
                    {:else}
                        <ManualDotPreview class="w-full h-full rounded-xl" />
                    {/if}
                    <button
                        type="button"
                        class="absolute top-2 right-2 btn btn-sm variant-filled-surface z-10"
                        title="Detach stimulus window"
                        on:click={openDotPopout}
                    >
                        <Icon icon="mdi:open-in-new" class="w-4 h-4" />
                    </button>
                </div>

                <div
                    class:hidden={stimulusType !== "video"}
                    class="relative my-2 border-2 rounded-xl w-full flex aspect-square col-start-2"
                >
                    <video
                        controls
                        width="100%"
                        height="auto"
                        class="rounded-xl mt-2"
                        preload="auto"
                        src={stimulusVideoSrc}
                        bind:this={videoPreview}
                        on:loadstart={handleStimulusVideoLoadStart}
                        on:loadeddata={handleStimulusVideoLoaded}
                        on:canplay={handleStimulusVideoLoaded}
                        on:error={handleStimulusVideoError}
                    >
                        <track kind="captions" />
                    </video>
                    {#if isStimulusVideoLoading}
                        <p class="absolute bottom-3 left-1/2 -translate-x-1/2 text-sm text-gray-400 bg-black/40 px-3 py-1 rounded">
                            Loading uploaded video
                        </p>
                    {/if}
                    <button
                        type="button"
                        class="absolute top-2 right-2 btn btn-sm variant-filled-surface z-10"
                        title="Detach stimulus window"
                        on:click={openVideoPopout}
                    >
                        <Icon icon="mdi:open-in-new" class="w-4 h-4" />
                    </button>
                </div>
            </div>

            <div class="w-full h-full col-span-2">
                {#if stimulusType === "dot"}
                    <!-- Statistics -->
                    <div class="w-1/2 mr-1 p-2 items-center flex">
                        <DotStatistics />
                    </div>
                {/if}
                <!-- Buttons -->
                <!-- <div class="border-2 rounded-xl w-1/2 ml-1"></div> -->
            </div>
        </div>

        <div class:hidden={trackingMode !== "offline"} class="contents">
            <div class="my-2 border-2 rounded-xl w-full p-6">
                <h3 class="text-xl font-semibold">Offline Tracking</h3>
                <p class="text-gray-400 mt-2">
                    Upload a recorded video from the Offline Tracking tab on the left and run tracking.
                </p>
                {#if offlineVideoPreviewUrl}
                    <video
                        controls
                        preload="auto"
                        class="mt-4 w-full rounded-lg border border-base-300"
                        src={offlineVideoPreviewUrl}
                    >
                        <track kind="captions" />
                    </video>
                {/if}
            </div>
        </div>
    </div>
</div>
