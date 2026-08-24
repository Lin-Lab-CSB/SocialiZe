<script lang="ts">
    import { onMount } from "svelte";
    import Icon from "@iconify/svelte";
    import { type Writable, writable } from "svelte/store";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { arenaWidth, arenaHeight, arenaColour } from "$lib/stores/arenaStore";
    import DotPreview from "../DotPreview/DotPreview.svelte";
    import JerkCircularPopout from "./JerkCircularPopout.svelte";
    import ManualDotPreview from "../DotPreview/ManualDotPreview.svelte";
    import Mirror from "../Mirror/Mirror.svelte";

    let invisible: Writable<boolean> = writable(true);
    let filename: Writable<string> = writable("");
    let duration: Writable<number> = writable(0);
    let remainingTime: Writable<number> = writable(0);
    let isStimulusVisible: Writable<boolean> = writable(false);
    let isTrailVisible: Writable<boolean> = writable(false);

    const previewType: Writable<"dot" | "video" | "file" | "none"> =
        writable("none");

    // Interface for recording metadata
    interface Recording {
        savePath: string;
        filename: string;
        duration: number;
    }
    const recording: Writable<Recording> = writable({
        savePath: "",
        filename: "",
        duration: 0,
    });

    let currentX: number = 0;
    let currentY: number = 0;
    let stimulusDelay: number = 0;

    const percentage: Writable<number> = writable(0);
    let positionData: {
        x: number;
        y: number;
        angle: number;
        timestamp: number;
    }[] = [];
    let logPositionData: boolean = false;

    /**
     * Closes the current window and sends the position data to the opener
     * window. If the opener window is closed or doesn't exist, the function
     * does nothing.
     *
     * @returns {void}
     */
    function closeWindow(): void {
        console.log(positionData);
        // Close the current window
        // window.close();
    }

    /**
     * Uses the `recording` store to send a message to the backend to start
     * recording.
     *
     * @returns {void}
     */
    function startRecording(): void {
        // Send a message to the backend to start recording
        const message = {
            destination: $recording.savePath,
            filename: $recording.filename,
            duration: $recording.duration,
        };
        console.log(message);

        // Send the message to the main window to send to the backend
        window.opener.postMessage(
            {
                type: "START_REC",
                message: message,
            },
            "*",
        );
        window.opener.postMessage(
            {
                type: "SYNC_DUR",
                duration: $recording.duration,
                delay: stimulusDelay
            }
        )

        // Start the delay countdown
        $remainingTime = stimulusDelay;
        $isStimulusVisible = false;
        let countdown = setInterval(() => {
            if ($remainingTime > 1) {
                $remainingTime -= 1;
            } else {
                $remainingTime = 0;
                clearInterval(countdown);
                // // To tell the preview to reset the path
                    window.opener.postMessage(
                        {
                            type: "RESET_PATH",
                            message: message,
                        },
                        "*",
                    );
                // Once the delay is over, start the duration countdown
                $isStimulusVisible = true;
                $remainingTime = $duration;

                logPositionData = true;

                countdown = setInterval(() => {
                    if ($remainingTime > 0) {
                        $remainingTime -= 1;
                    } else {
                        $remainingTime = 0;
                        logPositionData = false;
                        $isStimulusVisible = false;
                        clearInterval(countdown);

                        // Send the position data to the backend
                        window.opener.postMessage(
                            {
                                type: "POSITION_DATA",
                                data: positionData,
                            },
                            "*",
                        );
                    }
                }, 1000);
            }
        }, stimulusDelay === 0 ? 0 : 1000);
    }

    /**
     * Handles the keydown event and performs actions based on the pressed key.
     * @param {Object} event - The keydown event object.
     * @param {string} event.key - The key that was pressed.
     * @returns {void}
     */
    function onKeydown(event: { key: string }) {
        console.log(event.key)
        if (event.key === "q") {
            closeWindow();
        } else if (event.key === " ") {
            startRecording()
        }
    }

    /**
     * Handles the 'INIT' messages.
     *
     * @param {Object} event - The message event object.
     *
     * @returns {void}
     */
    function handleINITMessage(event: MessageEvent): void {
        const destination: string = event.data.destination;
        const dur: number = event.data.duration;
        const colour: string = event.data.colour;
        const radius: number = event.data.radius;
        const pathFile: string = event.data.pathFile;
        const recFile: string = event.data.recFile;

        // Update the filename, colour, and radius
        dotProperties.update((dp) => {
            dp.trajectory_filename = pathFile;
            dp.colour = colour;
            dp.radius = radius;
            dp.test.duration = dur;
            return dp;
        });

        // Update the duration
        $duration = dur;

        // Update the remaining time
        $remainingTime = dur;

        // Update the recording metadata
        $recording = {
            savePath: destination,
            filename: recFile,
            duration: dur,
        };

        // Set the stimulus delay
        stimulusDelay = event.data.stimulusDelay;
    }

    function handlePopoutInitMessage(event: MessageEvent): void {
        arenaWidth.set(event.data.arenaWidth);
        arenaHeight.set(event.data.arenaHeight);
        arenaColour.set(event.data.arenaColour);
        dotProperties.set(event.data.properties);
        $previewType = "dot";
        $isStimulusVisible = true;
    }

    onMount(() => {
        // Add the Tailwind CSS styles to the head of the document
        const link = document.createElement("link");
        link.rel = "stylesheet";
        link.href = "../src/app.postcss";
        document.head.appendChild(link);

        const messageHandler = (event: MessageEvent) => {
            console.log(event.data.type);
            if (event.data.type === "INIT1") {
                // Set the preview type to "file"
                $previewType = "file";
                handleINITMessage(event);
                $isStimulusVisible = true;
            } else if (event.data.type === "POPOUT_INIT") {
                handlePopoutInitMessage(event);
            } else if (event.data.type === "INIT2") {
                // Set the preview type to "dot"
                $previewType = "dot";
                handleINITMessage(event);
                $isStimulusVisible = true;

                // Set the path properties
                const pathType: string = event.data.pathType;
                const pathRadius: number = event.data.pathRadius;
                const pathA: number = event.data.pathA;
                const pathB: number = event.data.pathB;
                const pathXFrequency: number = event.data.pathXFrequency;
                const pathYFrequency: number = event.data.pathYFrequency;
                const pathSpeed: number = event.data.pathSpeed;
                const pathJumpFactor: number = event.data.pathJumpFactor;
                const pathDirection: string = event.data.pathDirection;

                // Update the path properties
                dotProperties.update((dp) => {
                    dp.path.type = pathType;
                    dp.path.radius = pathRadius;
                    dp.path.a = pathA;
                    dp.path.b = pathB;
                    dp.path.xFrequency = pathXFrequency;
                    dp.path.yFrequency = pathYFrequency;
                    dp.path.speed = pathSpeed;
                    dp.path.jumpFactor = pathJumpFactor;
                    dp.path.direction = pathDirection;
                    return dp;
                });
            } else if (event.data.type === "START_REC") {
                // Set the recording duration
                const duration = event.data.duration;
                $duration = duration;

                // Set the recording filename
                const filename = event.data.filename;
                $filename = filename;

                // Start the recording
                console.log(`Recording started for ${duration} seconds`);
                startRecording();
            }
        };

        window.addEventListener("message", messageHandler);

        // Send a message that the popout window has been opened
        window.opener.postMessage(
            {
                type: "POPOUT_READY",
            },
            "*",
        );
        window.opener.postMessage(
            {
                type: "POPOUT_OPENED",
            },
            "*",
        );

        return () => {
            window.removeEventListener("message", messageHandler);
        };
    });
</script>

<svelte:window on:keydown={onKeydown} />

<div class="flex w-full h-screen items-center justify-center {$$props.class}">
    <!-- Control Buttons -->
    <!-- <div class="fixed top-0 left-0 m-1 z-50 flex"> -->
        <!-- Help/Info Icon -->
        <!-- <button
            class="btn variant-filled-secondary p-1 ml-2"
            title="Keybinds: 'q' to close, 'h' to toggle visibility"
        >
            <Icon
                icon="material-symbols:help-outline-rounded"
                class="w-6 h-6"
            />
        </button> -->
        <!-- Record Button -->
        <!-- <button
            class="btn variant-filled-primary p-1 ml-2"
            title="Record"
            on:click={startRecording}
        >
            <Icon icon="mdi:record" class="w-6 h-6" />
        </button>
    </div> -->

    <!-- Arena -->
    <div class="flex h-full w-full items-center justify-center {$$props.class}">
        {#if $previewType === "file"}
            <Mirror
                bind:positionData={positionData}
                key="fileDotSyncData"
                visible={$isStimulusVisible}
                percentage={percentage}
                logPositionData={logPositionData}
            />
            <!-- <DotPreview /> -->
        {:else if $previewType === "dot"}
            {#if $isStimulusVisible}
                <ManualDotPreview presentationOwner={true} class="w-full h-full" />
            {/if}
            <div class="hidden">
                <Mirror
                    bind:positionData={positionData}
                    key="manualDotSyncData"
                    visible={$isStimulusVisible}
                    percentage={percentage}
                    logPositionData={logPositionData}
                />
            </div>
        {:else if $previewType === "none"}
            <div class="w-full h-full bg-gray-900"></div>
        {/if}
    </div>
    <!-- Text Element at top Right Corner with countdown -->
    <div class="absolute top-0 right-0 p-2">
        <p class="text-white text-sm font-bold">{$remainingTime} s</p>
    </div>
    <!-- Top Right Text -->
    <!-- <div class="fixed top-0 right-0 m-1 z-50 flex">
        <div class="flex flex-col">
            <div class="flex flex-row">
                <p class="text-white text-sm font-bold">{$remainingTime} s</p>
            </div>
        </div>
    </div> -->
</div>
