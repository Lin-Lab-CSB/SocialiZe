<script lang="ts">
    import { onMount } from "svelte";
    import { type Writable, writable } from "svelte/store";
    import StimulusShape from "$lib/components/Stimulus/StimulusShape.svelte";

    let divWidth: number;
    let divHeight: number;
    $: arenaSize = Math.min(divWidth ?? 0, divHeight ?? 0);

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

    export const percentage: Writable<number> = writable(0);
    export let positionData: {
        x: number;
        y: number;
        angle: number;
        timestamp: number;
    }[] = [];
    export let logPositionData: boolean = false;

    let frameNumber: number = 0;
    let lastSyncData = "";

    const dotX: Writable<number> = writable(0);
    const dotY: Writable<number> = writable(0);

    // Second dot
    const dotX2: Writable<number> = writable(0);
    const dotY2: Writable<number> = writable(0);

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

        if (stimulusSyncData === lastSyncData) {
            return;
        }

        lastSyncData = stimulusSyncData;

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
                frameNumber++;
            }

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



            if (twoDots) {
                $dotX2 = divWidth - $dotX;
                $dotY2 = divWidth - $dotY;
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

        }
    };

    $: if (visible && divWidth) {
        handleLocalStorageChange();
    }

    onMount(() => {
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
                    <circle
                        cx={$dotX}
                        cy={$dotY}
                        r={$radius}
                        fill={$colour}
                        style={"opacity: " + $opacity}
                    />
                    <circle
                        cx={$dotX2}
                        cy={$dotY2}
                        r={$radius}
                        fill={$colour}
                        style={"opacity: " + $opacity}
                    />
                {:else}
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
                {/if}
            {/if}
        </svg>
    </div>
</div>
