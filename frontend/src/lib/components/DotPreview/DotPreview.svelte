<script lang="ts">
    import Papa from "papaparse";
    import { onDestroy, onMount } from "svelte";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { writable, type Writable } from "svelte/store";
    import { isPathReset } from "$lib/stores/dotState";
    import StimulusShape from "$lib/components/Stimulus/StimulusShape.svelte";
    import { API_BASE_URL } from "$lib/utils/api";

    export let baseDotRadius: number = 5; // Base value for dot radius

    type DataPoint = {
        x: number;
        y: number;
        frame: number;
        time?: number;
        coords?: number;
        X?: number;
        Y?: number;
        Frame?: number;
        Coords?: number;
        time_s?: number;
        timestamp?: number;
    };

    type TrailPoint = {
        x: number;
        y: number;
        opacity: number;
    };

    let subscriber: (() => void) | undefined;

    let rawdata: DataPoint[] = []; // Store the original data
    let data: DataPoint[] = []; // Store the scaled data
    let flippedData: DataPoint[] = [];
    let originalData: DataPoint[] = [];
    let trail: TrailPoint[] = [];
    let svgSize: number;
    let svgCenter: number;
    let currentIndex: number = 0;
    let dotElement: SVGCircleElement | undefined;
    let dotElementFlipped: SVGCircleElement | undefined;
    let animationInterval: number | NodeJS.Timeout | undefined;
    const text: Writable<string> = writable("");
    let previousPosition: { x: number; y: number } | null = null;
    let currentPosition: { x: number; y: number } = { x: 0, y: 0 };
    let rotation: number = 0;

    const videoResolution = { width: 1920, height: 1200 };

    let dotRadius: number;

    let divWidth: number = 400;
    let pathData: string = "";
    let lastTrajectoryFilename: string = "";
    let lastAnimationIntervalMs: number = 0;

    let trajectoryCursor = 0;
    let trajectoryDistances: number[] = [];
    let trajectoryLength = 0;
    let hasInferredTrajectoryMotion = false;

    const DEFAULT_RECORDING_FPS = 25;

    function median(values: number[]): number | undefined {
        if (values.length === 0) {
            return undefined;
        }

        const sorted = [...values].sort((a, b) => a - b);
        const middle = Math.floor(sorted.length / 2);
        return sorted.length % 2 === 0
            ? (sorted[middle - 1] + sorted[middle]) / 2
            : sorted[middle];
    }

    function inferTrajectoryMotion(): void {
        if (hasInferredTrajectoryMotion || data.length < 2) {
            return;
        }

        const timeDeltas = rawdata.slice(1)
            .map((point, index) => (point.time ?? NaN) - (rawdata[index].time ?? NaN))
            .filter((delta) => Number.isFinite(delta) && delta > 0);
        const frameDeltas = data.slice(1)
            .map((point, index) => point.frame - data[index].frame)
            .filter((delta) => Number.isFinite(delta) && delta > 0);
        const hasRecordedTimes = timeDeltas.length > 0;
        const elapsedSeconds = hasRecordedTimes
            ? (rawdata[rawdata.length - 1].time ?? 0) - (rawdata[0].time ?? 0)
            : (data[data.length - 1].frame - data[0].frame) / DEFAULT_RECORDING_FPS;
        const sampleInterval = hasRecordedTimes
            ? (median(timeDeltas) ?? 0)
            : (median(frameDeltas) ?? 1) / DEFAULT_RECORDING_FPS;

        if (!Number.isFinite(elapsedSeconds) || elapsedSeconds <= 0 || sampleInterval <= 0) {
            return;
        }

        const speed = trajectoryLength / elapsedSeconds;
        if (Number.isFinite(speed) && speed >= 0) {
            dotProperties.update((properties) => {
                properties.path.speed = speed;
                properties.path.jumpFactor = sampleInterval;
                return properties;
            });
            hasInferredTrajectoryMotion = true;
        }
    }

    $: {
        const nextIntervalMs = Math.max(1, Math.round(1000 * Math.max(0.01, Number($dotProperties.path.jumpFactor) || 0.01)));
        if (data.length > 0 && nextIntervalMs !== lastAnimationIntervalMs) {
            restartAnimationTimer(nextIntervalMs);
        }
    }

    /**
     * This reactive statement updates the SVG size, center, dot radius, and scales the data points
     * based on the arenaRadius and divWidth variables.
     */
    $: {
        svgSize = $dotProperties.test.arenaRadius * divWidth;
        svgCenter = svgSize / 2;
        dotRadius = baseDotRadius * ($dotProperties.test.arenaRadius / 0.5); // Scale dotRadius based on arenaRadius
        scaleData(); // Scale the data points when arenaRadius changes

        // Flip the data
        flipData();
    }

    /**
     * Resets the trail and pathData variables if the dotProperties.test.history is falsy.
     */
     $: if (!$dotProperties.test.history) {
        trail = [];
        pathData = "";
    }

    /**
     * Resets the animation if isPathReset is true.
     */
     $: if ($isPathReset) {
        console.log("Resetting the path!");
        reloadFile();
        isPathReset.set(false);
    }

    /**
     * Scales the data points based on the video resolution and SVG size.
     * This is done so that the data points can be plotted on the SVG.
     * 
     * @returns void
     */
    function scaleData(): void {
        data = rawdata.map((d) => {
            let scaledX = (d.x / videoResolution.width) * svgSize;
            let scaledY = (d.y / videoResolution.height) * svgSize;
            return {
                x: svgCenter + scaledX - svgSize / 2,
                y: svgCenter + scaledY - svgSize / 2,
                frame: d.frame,
            };
        });

        // Store the original scaled data
        originalData = data;
        buildTrajectoryDistances();
    }

    function buildTrajectoryDistances(): void {
        trajectoryDistances = [];
        trajectoryLength = 0;

        data.forEach((point, index) => {
            if (index > 0) {
                const previous = data[index - 1];
                trajectoryLength += Math.hypot(point.x - previous.x, point.y - previous.y);
            }
            trajectoryDistances.push(trajectoryLength);
        });
    }

    function pointAtDistance(distance: number): { point: DataPoint; index: number } {
        if (data.length === 0) {
            return { point: { x: 0, y: 0, frame: 0 }, index: 0 };
        }

        const targetDistance = Math.min(Math.max(0, distance), trajectoryLength);
        let high = trajectoryDistances.findIndex((value) => value >= targetDistance);
        if (high < 0) {
            high = data.length - 1;
        }

        if (high === 0 || trajectoryDistances[high] === targetDistance) {
            return { point: data[high], index: high };
        }

        const low = high - 1;
        const segmentLength = trajectoryDistances[high] - trajectoryDistances[low];
        const interpolation = segmentLength > 0
            ? (targetDistance - trajectoryDistances[low]) / segmentLength
            : 0;

        return {
            point: {
                x: data[low].x + (data[high].x - data[low].x) * interpolation,
                y: data[low].y + (data[high].y - data[low].y) * interpolation,
                frame: data[low].frame + (data[high].frame - data[low].frame) * interpolation,
            },
            index: high,
        };
    }


    /**
     * Flips the data points based on the SVG size.
     * This is done so that the flipped data points can be plotted on the SVG.
     *
     * @returns void
     */
    function flipData(): void {

        // Make a copy of the data and flip the x and y values
        let dataCopy: DataPoint[] = data.slice();

        flippedData = dataCopy.map((d) => {
            let flippedX = svgSize - d.x;
            let flippedY = svgSize - d.y;
            return {
                x: flippedX,
                y: flippedY,
                frame: d.frame,
            };
        });
    }


    /**
     * Loads a file and parses it as CSV data.
     * If the text is empty, it fetches the file from the server using the specified URL.
     * Once the file is loaded and parsed, it stores the original data, scales the data, removes any data points with missing or zero x or y values, and starts the animation if there is data available.
     * @throws {Error} If there is an error loading or parsing the CSV file.
     * @returns void
     */
    async function loadFile(forceReloadText = false): Promise<void> {
        try {
            if (forceReloadText) {
                $text = "";
            }
            if ($text === "") {
                const response = await fetch(
                    `${API_BASE_URL}/trajectories/${$dotProperties.trajectory_filename}`,
                );
                $text = await response.text();
            }
            Papa.parse<DataPoint>($text, {
                header: true,
                dynamicTyping: true,
                complete: (result) => {
                    // Store the original data
                    rawdata = result.data.map((d, idx) => {
                        const x = Number(d.x ?? d.X ?? 0);
                        const y = Number(d.y ?? d.Y ?? 0);
                        const frame = Number(d.frame ?? d.Frame ?? d.coords ?? d.Coords ?? idx);

                        return {
                            x: Number.isFinite(x) ? x : 0,
                            y: Number.isFinite(y) ? y : 0,
                            frame: Number.isFinite(frame) ? frame : idx,
                            time: Number.isFinite(Number(d.time_s ?? d.time ?? d.timestamp))
                                ? Number(d.time_s ?? d.time ?? d.timestamp)
                                : undefined,
                        };
                    });

                    // Initial scaling of data
                    scaleData();

                    // Initial flipping of data
                    flipData();

                    // Remove any data points with missing/0 x or y values
                    data = data.filter((d) => d.x !== 0 && d.y !== 0);
                    flipData();
                    buildTrajectoryDistances();
                    inferTrajectoryMotion();

                    if (data.length > 0) {
                        trajectoryCursor = 0;
                        currentPosition = { x: data[0].x, y: data[0].y };
                        previousPosition = { x: data[0].x, y: data[0].y };
                        restartAnimationTimer();
                    }
                },
            });
        } catch (error) {
            console.error("Error loading or parsing CSV:", error);
        }
    }

    
    /**
     * Reloads the file and starts the path again from the beginning.
     * @returns void
     */
     function reloadFile(): void {
          clearInterval(animationInterval); // Clear the animation interval
        currentIndex = 0; // Reset the current index
        trajectoryCursor = 0;
        trail = []; // Reset the trail
        pathData = ""; // Reset the path data

        // Set data to the original scaled data
        data = originalData;
        flipData();
        buildTrajectoryDistances();

        if (data.length > 0) {
            currentPosition = { x: data[0].x, y: data[0].y };
            previousPosition = { x: data[0].x, y: data[0].y };
            rotation = 0;
            restartAnimationTimer();
        }
    }

    function restartAnimationTimer(intervalMs?: number): void {
        clearInterval(animationInterval);
        const resolvedIntervalMs = intervalMs ?? Math.max(1, Math.round(1000 * Math.max(0.01, Number($dotProperties.path.jumpFactor) || 0.01)));
        lastAnimationIntervalMs = resolvedIntervalMs;
        animationInterval = setInterval(animateDot, resolvedIntervalMs);
    }


    /**
     * Updates the trail and dot position based on the current data point.
     * @param {DataPoint} currentData - The current data point.
     * @returns {void}
     */
    function updateTrail(
        currentData: DataPoint,
        dotElement?: SVGCircleElement,
        syncToStorage: boolean = true,
    ): void {
        if ($dotProperties.test.history) {
            // If x or y is 0, don't update the trail
            if (currentData.x === 0 || currentData.y === 0) {
                return;
            }

            // Only update the trail if history is true
            // Add new point to the trail
            trail.unshift({ x: currentData.x, y: currentData.y, opacity: 1 });

            // Update path data for SVG path
            pathData = trail.reduce((acc, point, index) => {
                let command = index === 0 ? "M" : "L";
                return `${acc} ${command} ${point.x} ${point.y}`;
            }, "");
        }

        // Send a message to sync the dot position
        if (syncToStorage) {
            const fileDotSyncData = {
                x: currentData.x / svgSize,
                y: currentData.y / svgSize,
                angle: $dotProperties.angle,
                radius: $dotProperties.radius / svgSize,
                width: $dotProperties.width / svgSize,
                height: $dotProperties.height / svgSize,
                opacity: $dotProperties.opacity,
                colour: $dotProperties.colour,
                pathRadius: $dotProperties.path.radius,
                rotation: rotation,
                shape: $dotProperties.shape,
            };

            const storedData = localStorage.getItem("fileDotSyncData");

            if (storedData) {
                const parsedData = JSON.parse(storedData);
                localStorage.setItem(
                    "fileDotSyncData",
                    JSON.stringify({ ...parsedData, ...fileDotSyncData }),
                );
            } else {
                localStorage.setItem(
                    "fileDotSyncData",
                    JSON.stringify(fileDotSyncData),
                );
            }
        }
    }


    /**
     * Animates the dot based on the current index and data.
    * The selected speed determines how far along the rendered path to move per tick.
     * 
     * @returns void
     */
    function animateDot(): void {
        const selectedSpeed = Math.max(0, Number($dotProperties.path.speed) || 0);
        const jumpFactor = Math.max(0, Number($dotProperties.path.jumpFactor) || 0);
        const previewScale = svgSize / videoResolution.width;
        const currentPoint = pointAtDistance(trajectoryCursor);
        const currentData = currentPoint.point;
        const currentFlippedData = flippedData[currentPoint.index];

        if (previousPosition && $dotProperties.shape === "stick") {
            const dx = currentData.x - previousPosition.x;
            const dy = currentData.y - previousPosition.y;
            if ((dx !== 0 || dy !== 0)) {
                // Add π/2 offset to account for stick's default vertical orientation
                rotation = Math.atan2(dy, dx) + Math.PI / 2;
            }
        }
        previousPosition = { x: currentData.x, y: currentData.y };
        currentPosition = { x: currentData.x, y: currentData.y };
        updateTrail(currentFlippedData, dotElementFlipped, false);
        updateTrail(currentData, dotElement, true);
        if (trajectoryLength > 0) {
            trajectoryCursor = (trajectoryCursor + selectedSpeed * jumpFactor) % trajectoryLength;
        }
        currentIndex = currentPoint.index;
    }


    onMount(async () => {
        $dotProperties.trajectory_filename = "";
        // Wait for filename to be set. Once it is, load the file using loadFile().
        subscriber = dotProperties.subscribe((dp) => {
            const nextFilename = (dp.trajectory_filename || "").trim();

            if (nextFilename !== "") {
                if (nextFilename === lastTrajectoryFilename) {
                    return;
                }

                lastTrajectoryFilename = nextFilename;
                // Reset the animation
                clearInterval(animationInterval);
                loadFile(true);
            } else {
                lastTrajectoryFilename = "";
                lastAnimationIntervalMs = 0;
                // Reset the animation
                clearInterval(animationInterval);
                // Reset the data
                rawdata = [];
                data = [];
                hasInferredTrajectoryMotion = false;
                trail = [];
                pathData = "";
                currentIndex = 0;
                $text = "";

            }
        });
    });

    onDestroy(() => {
        console.log("Destroying DotPreview component");
        subscriber?.();
        clearInterval(animationInterval);
    });
</script>

{#if data.length > 0}
    <div
        class="flex w-full h-full items-center justify-center {$$props.class}"
        bind:clientWidth={divWidth}
    >
        <svg width={svgSize} height={svgSize}>
            <circle
                cx={svgCenter}
                cy={svgCenter}
                fill="white"
                stroke="white"
                stroke-width="2"
                r={svgSize / 2 - svgSize / 50}
            />
            {#each trail as point}
                <circle
                    cx={point.x}
                    cy={point.y}
                    r={dotRadius / 2}
                    fill="red"
                    opacity={point.opacity}
                />
            {/each}
            {#if $dotProperties.test.history}
                <path
                    d={pathData}
                    fill="none"
                    stroke={$dotProperties.colour}
                    stroke-width={dotRadius / 4}
                    opacity="0.5"
                />
            {/if}
            <!-- DOT -->
            <StimulusShape
                shape={$dotProperties.shape}
                radius={$dotProperties.radius}
                width={$dotProperties.width}
                height={$dotProperties.height}
                fill={$dotProperties.colour}
                opacity={$dotProperties.opacity}
                positionX={currentPosition.x}
                positionY={currentPosition.y}
                rotation={rotation}
            />
            <!-- FLIPPED DOT -->
            <!-- <circle
                bind:this={dotElementFlipped}
                cx={flippedData[0].x}
                cy={flippedData[0].y}
                r={$dotProperties.radius}
                fill={$dotProperties.colour}
            /> -->
        </svg>
    </div>
{:else}
    {#if $dotProperties.trajectory_filename}
        <div class="flex w-full h-full items-center justify-center text-center text-gray-400 p-6 {$$props.class}">
            Error: Uploaded file has no valid data. Ensure the file is a CSV with columns "x", "y", and "frame".
        </div>
    {/if}
{/if}
