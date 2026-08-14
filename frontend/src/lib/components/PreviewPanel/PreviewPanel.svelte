<script lang="ts">
    import { onDestroy, onMount } from "svelte";
    import {
        arenaWidth,
        arenaHeight,
        arenaColour,
    } from "$lib/stores/arenaStore";
    import { SeededRandom } from "$lib/helpers/random";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { popoutWindow } from "$lib/stores/popoutStore";
    import { writable, type Writable } from "svelte/store";
    import { API_BASE_URL } from "$lib/utils/api";

    // Arena
    $: $arenaWidth = $arenaWidth;
    $: $arenaHeight = $arenaHeight;
    $: $arenaColour = $arenaColour;

    let movementInterval: NodeJS.Timeout | undefined;
    let dot: HTMLDivElement;
    let arena: HTMLDivElement;
    let rand: any;

    let file: [string, boolean, string?, number?, string?, number?];
    let currentLine: number = 0;
    let lineRange: number = 35700;

    export let movementType: string = "circular";

    /**
     * Move the dot in a circle path. Each step is a burst of movement that
     * lasts for a random duration between 500ms and 1000ms.
     *
     * This burst nature is meant to replicate the movement of zebrafish.
     */
    function moveDotJerkyCircle() {
        if (!arena) {
            setTimeout(moveDotJerkyCircle, 100);
            return;
        }

        if (!dot) {
            setTimeout(moveDotJerkyCircle, 100);
            return;
        }

        // Define the center of the circle
        const centerX = arena.clientWidth / 2;
        const centerY = arena.clientHeight / 2;

        // Increment the angle in bursts for jerky movement in random steps
        // between 10 and 30 degrees
        if ($dotProperties.path.direction === "clockwise") {
            $dotProperties.angle += ((rand() * 20 + 10) * Math.PI) / 180;
        } else if ($dotProperties.path.direction === "counterclockwise") {
            $dotProperties.angle -= ((rand() * 20 + 10) * Math.PI) / 180;
        }

        // Convert polar coordinates (angle, radius) to Cartesian (X, Y)
        const newX =
            centerX +
            $dotProperties.path.radius * Math.cos($dotProperties.angle);
        const newY =
            centerY +
            $dotProperties.path.radius * Math.sin($dotProperties.angle);

        dot.style.left = `${newX}px`;
        dot.style.top = `${newY}px`;

        // Adjust the baseDuration and scalingFactor according to the new speed range
        const baseDuration = 1500;
        const scalingFactor = 10000;

        // Calculate totalDuration inversely related to circularSpeed
        let totalDuration =
            baseDuration - $dotProperties.path.speed * scalingFactor;

        // Ensure duration is within a practical range
        totalDuration = Math.max(totalDuration, 100); // minimum 100ms
        totalDuration = Math.min(totalDuration, 1500); // maximum 1500ms

        // Modify the dot's properties by setting the new X and new Y as
        // a percentage of the arena's width and height
        // $dotProperties.position.x = newX;
        // $dotProperties.position.y = newY;
        $dotProperties.position.x = newX / arena.clientWidth;
        $dotProperties.position.y = newY / arena.clientHeight;

        // Post the new position to the popout window
        if ($popoutWindow) {
            $popoutWindow.postMessage({
                type: "SYNC",
                properties: $dotProperties,
            });
        } else {
            // console.log("Popout window is null");
        }

        setTimeout(moveDotJerkyCircle, totalDuration);
    }

    /**
     * Move the dot in a fish path given by CSV coordinates in a file. Each step
     * is a burst of movement that lasts for a random duration between 500ms and
     * 1000ms.
     *
     * This function will send a request to the backend to get a collection of
     * the next bunch of lines (given by lineRange) from the file. The function
     * will then go through each line and move the dot to the coordinates given
     * by the line. Once all the lines have been processed, the function will
     * call itself again to get the next bunch of lines.
     *
     * It should make the request to http://localhost:8000/api/fetch_lines and
     * send the following JSON:
     * {
     *      "start_line": currentLine,
     *      "end_line": currentLine + lineRange,
     *      "trajectory": file
     * }
     *
     * The response will be a JSON array of lines, where each line is an array
     * of three numbers [x, y, t] representing the x, y coordinates at time t.
     */
    async function moveDotFishPath() {
        if (!dot || !file) {
            setTimeout(moveDotFishPath, 100);
            return;
        }

        try {
            const data = JSON.stringify({
                start_line: currentLine,
                end_line: currentLine + lineRange,
                trajectory: file[4],
            });

            const response = await fetch(
                `${API_BASE_URL}/api/fetch_lines`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: data,
                },
            );

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const lines = await response.json();
            console.log("🚀 ~ file: PreviewPanel.svelte:161 ~ moveDotFishPath ~ lines:", lines);
            for (const line of lines) {
                const [x, y, t] = line;
                dot.style.left = `${x}px`;
                dot.style.top = `${y}px`;
                await new Promise((resolve) => setTimeout(resolve, t));
            }

            currentLine += lineRange;
            setTimeout(moveDotFishPath, 100);
        } catch (error) {
            console.error("Failed to fetch lines:", error);
        }
    }

    const messageHandler = (event: MessageEvent) => {
        if (event.data.type === "PLOT_IMAGE") {
            const image = event.data.imageUrl;
            console.log("Received image:", image);

            // Add the image to the document
            const img = document.createElement("img");
            img.src = image;
            document.body.appendChild(img);
        } else if (event.data.type === "FILE") {
            file = event.data.file;
            console.log("Received file:", file);
        }
    };

    onMount(() => {
        // Set the random seed
        rand = SeededRandom(1234);

        if (movementType === "circular") {
            moveDotJerkyCircle();
        } else if (movementType == "fish") {
            moveDotFishPath();
        }

        // Listen for messages from the parent window
        window.addEventListener("message", messageHandler);
    });

    onDestroy(() => {
        console.log("PreviewPanel destroyed");
        if (movementInterval) {
            clearInterval(movementInterval);
        }

        // Remove the event listener
        if (typeof window !== "undefined") {
            window.removeEventListener("message", messageHandler);
        }
    });
</script>

<div class="flex items-center justify-center {$$props.class}">
    <!-- Arena -->
    <div
        class="border rounded-full"
        style="
            width: {$arenaWidth}%;
            height: {$arenaHeight}%;
            background-color: {$arenaColour};
        "
        bind:this={arena}
    >
        {#if $dotProperties.colour && $dotProperties.radius && $dotProperties.path.type === "circular"}
            <!-- Dot (Circular Path) -->
            <div
                class="relative rounded-full"
                style="
            background-color: {$dotProperties.colour};
            height: {$dotProperties.radius * 2}px;
            width: {$dotProperties.radius * 2}px;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) translate(
                {$dotProperties.path.radius * Math.cos($dotProperties.angle)}px,
                {$dotProperties.path.radius * Math.sin($dotProperties.angle)}px
            );
            transition: transform 0.016s linear;"
            ></div>
        {/if}

        {#if $dotProperties.colour && $dotProperties.radius && $dotProperties.path.type === "fish"}
            <!-- Dot (Fish Path) -->
            <div
                bind:this={dot}
                class="relative rounded-full"
                style="
            background-color: {$dotProperties.colour};
            height: {$dotProperties.radius * 2}px;
            width: {$dotProperties.radius * 2}px;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            transition: left 0.5s ease-out, top 0.5s ease-out;"
            ></div>
        {/if}
    </div>
</div>
