<script lang="ts">
    import { onMount } from "svelte";
    import { type Writable, writable } from "svelte/store";
    // import { stimulus } from "$lib/stores/stimulus";
    import StimulusShape from "$lib/components/Stimulus/StimulusShape.svelte";
    import { dotProperties } from "$lib/stores/dotTestStore";

    let dotElement: SVGCircleElement;
    let stickElement: SVGRectElement;
    let divWidth: number;
    let divHeight: number;
    $: arenaSize = Math.min(divWidth ?? 0, divHeight ?? 0);

// ASHLEY NOTE: doesn't need to be writeables?
    let shape: Writable<"dot" | "stick"> = writable("dot");
    let radius: Writable<number> = writable(0);
    let opacity: Writable<number> = writable(0);
    let colour: Writable<string> = writable("black");
    let width: Writable<number> = writable(0);
    let height: Writable<number> = writable(0);
    let rotation: Writable<number> = writable(0);

    export let key: string = "manualDotSyncData";
    export let visible: boolean = false;
    export let twoDots: boolean = false;
    export let showTrail: boolean = false;

    export const percentage: Writable<number> = writable(0);
    export let positionData: {
        x: number;
        y: number;
        angle: number;
        timestamp: number;
    }[] = [];
    export let logPositionData: boolean = false;

    let fps: number = Number($dotProperties.test.recordingFps) || 25;
    let FRAME_TIME: number = 1000 / fps;
    let frameNumber: number = 0;
    let frameTimeElapsed: number = 0;

    let lastUpdateTime = Date.now();
    let lastData: any = {};

    // NEW *****
    const dotX: Writable<number> = writable(0);
    const dotY: Writable<number> = writable(0);
    export let remainingTime: number = 0;
    export let totalTime: number = 0;

    // Second dot
    const dotX2: Writable<number> = writable(0);
    const dotY2: Writable<number> = writable(0);
    let dotElement2: SVGCircleElement;

    // Get the time per frame in MS (approx 33.33ms)
    let TIME_PER_FRAME: number = 1000 / fps;
    const TOTAL_TIME_MS: number = totalTime * 1000;

    $: {
        fps = Number($dotProperties.test.recordingFps) || 25;
        FRAME_TIME = 1000 / fps;
        TIME_PER_FRAME = 1000 / fps;
    }

    let transitionStarted = false;

    let startTime: number | null = null;
    let lastLoggedFrame: number | null = null;


    // Modify stimulus based on the dot properties
    // $: {
        
    //     if (dotElement) {
    //         $stimulus = {
    //             colour: $colour,
    //             opacity: $opacity,
    //             radius: $radius,
    //         };
    //         // console.log(`The dot is '${$stimulus.colour}' with opacity ${$stimulus.opacity} and radius ${$stimulus.radius}`);
    //     }
        
    // }


    function logPosition() {
        if (!transitionStarted) {
            return;
        }

        let rect = dotElement.getBoundingClientRect();

        // If the timer hasn't started yet, start it now
        if (startTime === null) {
            startTime = performance.now();
        }

        // Calculate the elapsed time in milliseconds
        const timeElapsed = performance.now() - startTime;

        // Calculate the current frame number
        const frameNumber = Math.floor(timeElapsed / TIME_PER_FRAME);

        // Only log the position if this is a new frame
        if (frameNumber !== lastLoggedFrame) {
            console.log("🚀 ~ logPosition ~ frameNumber:", frameNumber);

            // Add the dot's position to the positionData array with the frame number
            if (logPositionData) {
                positionData = [
                    ...positionData,
                    {
                        x: rect.left / divWidth,
                        y: rect.top / divWidth,
                        angle: 0,
                        timestamp: frameNumber,
                    },
                ];
            }

            // Update the last logged frame number
            lastLoggedFrame = frameNumber;
        }

        requestAnimationFrame(logPosition);
    }

    function calculatePercentage() {
        const outerRadius: number = divWidth / 2 - divWidth / 50;
        const innerRadius: number = $radius;

        const percentageValue: number =
            Math.pow(innerRadius / outerRadius, 2) * 100;

        $percentage = percentageValue;
    }

    const handleLocalStorageChange = () => {
        if (!divWidth) {
            return;
        }

        const stimulusSyncData = localStorage.getItem(key);

        if (!stimulusSyncData) {
            return;
        }

        if (!visible) {
            return;
        }

        // Calculate the percent size of the dot
        calculatePercentage();

        if (key === "manualDotSyncData") {
            const data = JSON.parse(stimulusSyncData);

            $dotX = data.x * arenaSize;
            $dotY = data.y * arenaSize;

            $radius = data.radius * arenaSize;
            $width = data.width * arenaSize;
            $height = data.height * arenaSize;
            $opacity = data.opacity;
            $colour = data.colour;
            $shape = data.shape;
            $rotation = data.rotation;

            console.log(data);
        } else if (key === "fileDotSyncData") {
            const data = JSON.parse(stimulusSyncData);

            $dotX = data.x * arenaSize;
            $dotY = data.y * arenaSize;

            $radius = data.radius * arenaSize;
            $width = data.width * arenaSize;
            $height = data.height * arenaSize;
            $opacity = data.opacity;
            $colour = data.colour;
            $shape = data.shape;
            $rotation = data.rotation;



            // Check if two dots should be visible
            if (twoDots) {
                // Set dotX2 and dotY2 to dotX and dotY transformed by flipping on the x-axis and y-axis
                $dotX2 = divWidth - $dotX;
                $dotY2 = divWidth - $dotY;

                // Set the second dot's position
                dotElement2.setAttribute("cx", $dotX2.toString());
                dotElement2.setAttribute("cy", $dotY2.toString());
            }


            if (logPositionData) {
                positionData = [
                    ...positionData,
                    {
                        x: $dotX,
                        y: $dotY,
                        angle: 0,
                        timestamp: frameNumber,
                    },
                ];
            }

            frameNumber++;

            // Update the last logged frame number
            lastLoggedFrame = frameNumber;
        } else if (key === "videoSyncData") {
            const data = JSON.parse(stimulusSyncData);
        }
    };

    $: if (visible && divWidth) {
        handleLocalStorageChange();
    }

    onMount(() => {
        // Try to get the dot element
        const checkDotInterval = setInterval(() => {
            if (dotElement) {
                console.log("Dot element exists");


                if (key === "manualDotSyncData") {
                    dotElement.addEventListener("transitionstart", () => {
                        transitionStarted = true;
                        logPosition();
                    });

                    dotElement.addEventListener("transitionend", () => {
                        transitionStarted = false;
                    });
                } else if (key === "fileDotSyncData") {
                    // ***
                    dotElement.addEventListener("transitionstart", () => {
                        transitionStarted = true;
                        logPosition();
                    });

                    dotElement.addEventListener("transitionend", () => {
                        transitionStarted = false;
                    });
                }

                clearInterval(checkDotInterval);
            }

            if (dotElement2) {
                console.log("Second dot element exists");
            }
        }, 1000);

        window.addEventListener("storage", handleLocalStorageChange);

        // Poll localStorage every frame so the popout mirrors the main window in real-time.
        // The browser only fires the 'storage' event in *other* windows, not the one that wrote.
        // For the opener→popout direction this is fine, but an rAF loop ensures we never miss a frame.
        let rafId: number;
        function pollStorage() {
            handleLocalStorageChange();
            rafId = requestAnimationFrame(pollStorage);
        }
        rafId = requestAnimationFrame(pollStorage);

        return () => {
            cancelAnimationFrame(rafId);
        };
    });
</script>

<div class="flex w-full h-full {$$props.class}">
    <div
        class="flex w-full h-full items-center justify-center"
        bind:clientWidth={divWidth}
        bind:clientHeight={divHeight}
    >
        <svg width={arenaSize} height={arenaSize}>
            <circle
                cx={arenaSize / 2}
                cy={arenaSize / 2}
                r={arenaSize / 2}
                fill="white"
            />
            {#if visible}
                {#if twoDots}
                    <!-- Dot One -->
                    <circle
                        bind:this={dotElement}
                        r={$radius}
                        fill={$colour}
                        style={"opacity: " + $opacity}
                        class={key === "manualDotSyncData"
                            ? "transition-all duration-500"
                            : ""}
                    />
                    <!-- Dot Two -->
                    <circle
                        bind:this={dotElement2}
                        r={$radius}
                        fill={$colour}
                        style={"opacity: " + $opacity}
                        class={key === "manualDotSyncData"
                            ? "transition-all duration-500"
                            : ""}
                    />
                {:else}
                    <!-- Single Dot -->
                    <StimulusShape
                        shape={$shape}
                        radius={$radius}
                        width={$width}
                        height={$height}
                        fill={$colour}
                        opacity={$opacity}
                        positionX={$dotX}
                        positionY={$dotY}
                        rotation={$rotation}
                    />
                    <!-- <circle
                        bind:this={dotElement}
                        r={$radius}
                        fill={$colour}
                        style={"opacity: " + $opacity}
                        class={key === "manualDotSyncData"
                            ? "transition-opacity duration-100 ease-in opacity-0"
                            : ""}
                    /> -->
                {/if}
            {/if}
        </svg>
    </div>
</div>
