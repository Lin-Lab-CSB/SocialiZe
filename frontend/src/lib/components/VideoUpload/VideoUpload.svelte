<script lang="ts">
    import Icon from "@iconify/svelte";
    import { type Writable, writable } from "svelte/store";
    import { handleFileUpload } from "$lib/utils/handleInputUpload";
    import {
        buildTrackerParams,
        getTrackerPresetDefaults,
        type TrackerAlgorithm,
        type TrackerParameterSet,
    } from "$lib/helpers/trackingParams";
    import { API_BASE_URL } from "$lib/utils/api";

    const fileUploadDragged: Writable<boolean> = writable(false);

    const fileUploaded: Writable<boolean> = writable(false);
    const fileUploadText: Writable<string> = writable(
        "Drag and drop a video here or click to upload.",
    );
    const filename: Writable<string> = writable("");
    const filesize: Writable<number> = writable(0);
    const filelines: Writable<number> = writable(0);
    const trackingStatus: Writable<string> = writable("");
    const trackingRunning: Writable<boolean> = writable(false);
    let trackerAlgorithm: TrackerAlgorithm = "will";
    let trackerParameterSet: TrackerParameterSet = "set2_balanced";
    let trackerParams = getTrackerPresetDefaults(trackerAlgorithm, trackerParameterSet);

    function isLikelyVideoFile(file: File): boolean {
        return (
            file.type.startsWith("video/") ||
            /\.(mp4|mov|avi|mkv|wmv|m4v|webm)$/i.test(file.name)
        );
    }

    $: if ($fileUploaded) {
        $fileUploadText = "File uploaded!";
    } else {
        $fileUploadText = "Drag and drop a video here or click to upload.";
    }

    const handleInputChange = (event: Event) => {
        const input = event.target as HTMLInputElement;
        if (input && input.files) {
            const file = input.files[0];
            if (file) {
                if (!isLikelyVideoFile(file)) {
                    $fileUploadText = "Only video files are allowed.";
                    $fileUploaded = false;
                    $filename = "";
                    $filesize = 0;
                    $filelines = 0;
                    $trackingStatus = "";
                    input.value = "";
                    return;
                }

                handleFileUpload(file).then((data) => {
                    $filename = data.filename;
                    $filesize = data.filesize;
                    $filelines = data.numLines;
                });
                $fileUploaded = true;
                $trackingStatus = "";
            }
        }
    }

    async function runOfflineTracking(): Promise<void> {
        if (!$filename || $trackingRunning) {
            return;
        }

        $trackingRunning = true;
        $trackingStatus = "Running offline tracking...";

        try {
            const response = await fetch(`${API_BASE_URL}/api/tracking/offline`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    video_filename: $filename,
                    algorithm: trackerAlgorithm,
                    parameter_set: trackerParameterSet,
                    params: buildTrackerParams(trackerAlgorithm, trackerParams),
                }),
            });

            const result = await response.json();
            if (!response.ok || !result.success) {
                throw new Error(result.error || `HTTP error ${response.status}`);
            }

            $trackingStatus = `Tracking complete: ${result.output_filename}`;
        } catch (error) {
            $trackingStatus = `Tracking failed: ${error}`;
        } finally {
            $trackingRunning = false;
        }
    }

    $: trackerParams = getTrackerPresetDefaults(trackerAlgorithm, trackerParameterSet);
</script>

<label
    class="{$fileUploadDragged
        ? 'bg-gray-800'
        : ''} flex flex-col items-center justify-center h-64 w-full border-2 border-dashed border-gray-400 rounded-xl hover:cursor-pointer hover:bg-gray-800"
    on:dragover={(event) => {
        event.preventDefault();
        $fileUploadDragged = true;
    }}
    on:drop={(event) => {
        event.preventDefault();
        const file = event.dataTransfer?.files[0];
        if (file) {
            if (!isLikelyVideoFile(file)) {
                $fileUploadText = "Only video files are allowed.";
                $fileUploaded = false;
                $filename = "";
                $filesize = 0;
                $filelines = 0;
            } else {
                handleFileUpload(file).then((data) => {
                    $filename = data.filename;
                    $filesize = data.filesize;
                    $filelines = data.numLines;
                });
                $fileUploaded = true;
            }
        }
        $fileUploadDragged = false;
    }}
    on:dragleave={(event) => {
        event.preventDefault();
        $fileUploadDragged = false;
    }}
>
    {#if $fileUploaded}
        <div class="flex flex-col items-center justify-center space-y-2 m-2">
            <Icon icon="mdi:file" class="w-12 h-12" />
            <div class="flex flex-col items-center justify-center space-y-2">
                {#if $filename}
                    <p class="text-gray-400">
                        {$filename.split("/").pop()}
                    </p>
                {/if}
                {#if $filesize}
                    <p class="text-gray-400">
                        {new Intl.NumberFormat("en-US", {
                            style: "decimal",
                        }).format($filesize / 1024 / 1024)}{" "}
                        MB
                    </p>
                {/if}
                {#if $filelines}
                    <p class="text-gray-400">
                        {new Intl.NumberFormat("en-US", {
                            style: "decimal",
                        }).format($filelines)}{" "}
                        lines
                    </p>
                {/if}
            </div>
            <div class="w-full rounded-lg border border-base-300 p-3 text-left">
                <div class="flex flex-col gap-2">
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

                    {#if trackerAlgorithm === "will"}
                        <div class="grid grid-cols-1 gap-2 pt-2">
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
                    {:else}
                        <div class="grid grid-cols-1 gap-2 pt-2">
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
                    {/if}
                </div>
            </div>
            <div class="flex flex-row w-full space-x-2">
                <button
                    class="bg-red-500 hover:bg-red-700 text-white font-bold py-2 px-4 rounded w-full mb-2"
                    on:click|preventDefault={() => {
                        $fileUploaded = false;
                        $filename = "";
                        $filesize = 0;
                        $filelines = 0;
                        $trackingStatus = "";
                    }}
                >
                    Reset
                </button>
            </div>
            <button
                class="bg-primary-500 hover:bg-primary-700 text-white font-bold py-2 px-4 rounded w-full mb-2 disabled:opacity-60"
                on:click|preventDefault={runOfflineTracking}
                disabled={$trackingRunning}
            >
                {$trackingRunning ? "Tracking..." : "Run Offline Tracking"}
            </button>
            {#if $trackingStatus}
                <p class="w-full min-w-0 break-words text-gray-400 text-center text-sm">
                    {$trackingStatus}
                </p>
            {/if}
        </div>
    {:else}
        <div class="flex flex-col items-center justify-center space-y-2">
            <Icon icon="mdi:file" class="w-12 h-12" />
            {#if $fileUploadText}
                <p class="text-gray-400">
                    {$fileUploadText}
                </p>
            {:else}
                <p class="text-gray-400">
                    {$fileUploadText}
                </p>
            {/if}
            <p class="text-xs text-gray-500">Only video files are accepted (for example .mp4, .mov, .avi, .mkv, .webm).</p>
            <input
                type="file"
                accept="video/*,.mp4,.mov,.avi,.mkv,.wmv,.m4v,.webm"
                class="hidden"
                on:change={handleInputChange}
            />
        </div>
    {/if}
</label>
