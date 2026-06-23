<script lang="ts">
    import { onMount } from "svelte";
    import Icon from "@iconify/svelte";
    import { SeededRandom } from "$lib/helpers/random";
    import { recordingStatus } from "$lib/stores/statusStore";
    import { type Writable, writable } from "svelte/store";
    import { dotProperties } from "$lib/stores/dotTestStore";

    export let arenaWidth = 100;
    export let arenaHeight = 100;
    export let arenaColour = "#000000";
    export let dotAngle = 0;

    let dot: HTMLDivElement;
    let arena: HTMLDivElement;
    let positionData: {
        x: number;
        y: number;
        angle: number;
        timestamp: number;
    }[] = [];
    let rand: any;
    let invisible: Writable<boolean> = writable(true);
    let filename: Writable<string> = writable("");
    let duration: Writable<number> = writable(0);
    let remainingTime: Writable<number> = writable(0);

    /**
     * Closes the current window and sends the position data to the opener
     * window. If the opener window is closed or doesn't exist, the function
     * does nothing.
     *
     * @returns {void}
     */
    function closeWindow(): void {
        // Send the position data to the opener window
        // if (window.opener) {
        //     window.opener.postMessage(
        //         {
        //             type: "SYNC",
        //             properties: $dotProperties,
        //             positionData: positionData,
        //         },
        //         "*",
        //     );
        // }

        // Close the current window
        window.close();
    }

    /**
     * Saves the plot by sending a POST request to the server and asking the user to select a file location.
     * @returns {void}
     */
    function savePlot(): void {
        fetch("http://localhost:8000/api/plot", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(positionData),
        })
        .then((response) => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.blob();
        })
        .then((blob) => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = "plot.png";
            a.style.display = "none";
            document.body.appendChild(a);
            a.click();
            a.remove();
        })
        .catch((error) => {
            console.error(
                "There was a problem with the fetch operation: ",
                error,
            );
        });
    }

    /**
     * Reset the path of the dot so that the animation starts from the same
     * initial state as if the window was just opened.
     *
     * @returns {void}
     */
    function resetPath(): void {
        // Reset the dot's path to start from the top of the circle
        dotAngle = -Math.PI / 2;

        const centerX = arena.clientWidth / 2;
        const centerY = arena.clientHeight / 2;

        dotProperties.update((values) => ({
            ...values,
            position: {
                x: centerX + $dotProperties.radius * Math.cos(dotAngle),
                y: centerY + $dotProperties.radius * Math.sin(dotAngle),
            },
        }));

        dot.style.left = `${$dotProperties.position.x}px`;
        dot.style.top = `${$dotProperties.position.y}px`;

        // Clear the positionData array
        positionData = [];

        // Add the reset position to the positionData array
        positionData.push({
            x: $dotProperties.position.x,
            y: $dotProperties.position.y,
            angle: dotAngle,
            timestamp: Date.now(),
        });
    }

    onMount(() => {
        // Add the Tailwind CSS styles to the head of the document
        const link = document.createElement("link");
        link.rel = "stylesheet";
        link.href = "../src/app.postcss";
        document.head.appendChild(link);

        window.addEventListener("message", (event) => {
            if (event.data.type === "INIT") {
                const properties = event.data.properties;
                console.log("Received properties:", properties);
                dotProperties.set(properties);

                // position.x and position.y are percentages of the arena's width
                // and height, respectively. Convert them to a pixel coordinate
                // relative to the arena's width and height.
                const newX = arena.clientWidth * properties.position.x;
                console.log(
                    "🚀 ~ file: JerkCircularPopout.svelte:113 ~ onMount ~ newX:",
                    newX,
                );
                const newY = arena.clientHeight * properties.position.y;
                console.log(
                    "🚀 ~ file: JerkCircularPopout.svelte:115 ~ onMount ~ newY:",
                    newY,
                );

                // Update the dot's position
                dotProperties.update((values) => ({
                    ...values,
                    position: {
                        x: newX,
                        y: newY,
                    },
                }));

                // Update the position data
                positionData.push({
                    x: $dotProperties.position.x,
                    y: $dotProperties.position.y,
                    angle: dotAngle,
                    timestamp: Date.now(),
                });
            } else if (event.data.type === "SYNC") {
                const properties = event.data.properties;
                dotProperties.set(properties);

                // position.x and position.y are percentages of the arena's width
                // and height, respectively. Convert them to a pixel coordinate
                // relative to the arena's width and height.
                const newX = arena.clientWidth * properties.position.x;
                const newY = arena.clientHeight * properties.position.y;

                // Update the dot's position
                dotProperties.update((values) => ({
                    ...values,
                    position: {
                        x: newX,
                        y: newY,
                    },
                }));

                // Update the position data
                positionData.push({
                    x: $dotProperties.position.x,
                    y: $dotProperties.position.y,
                    angle: dotAngle,
                    timestamp: Date.now(),
                });
            } else if (event.data.type === "START_REC") {
                // Set the recording duration
                const duration = event.data.duration;
                $duration = duration;

                // Set the recording filename
                const filename = event.data.filename;
                $filename = filename;
            }
        });

        // Set the random seed
        rand = SeededRandom(1234);

        // Load the broadcast channel
        let channel = new BroadcastChannel("recording-channel");
        channel.onmessage = (event) => {
            if (event.data === "recording_start") {
                console.log("invisible dot");
                setTimeout(() => {
                    $invisible = false;
                    console.log("visible...");
                }, 300000); // TODO: Change this to modify when dot shows up
            }
        };

        setTimeout(() => {
            $invisible = false;
        }, 1000); // TODO: Change this to modify when dot shows up
    });

    function onKeydown(event: { key: string }) {
        if (event.key === "q") {
            closeWindow();
        } else if (event.key === "r") {
            resetPath();
        } else if (event.key === "h") {
            $invisible = !$invisible;
        }
    }

    $: dotProperties.subscribe((value) => {
        if (value.position.x && value.position.y) {
            dot.style.left = `${value.position.x}px`;
            dot.style.top = `${value.position.y}px`;
        }
    });

    $: duration.subscribe((value) => {
        if (value) {
            remainingTime.set(value);
            const interval = setInterval(() => {
                remainingTime.update((value) => value - 1);
            }, 1000);
            setTimeout(() => {
                clearInterval(interval);
            }, value * 1000);
        }
    });
</script>

<svelte:window on:keydown={onKeydown} />

<div class="flex items-center justify-center {$$props.class}">
    <!-- Control Buttons -->
    <div class="fixed top-0 left-0 m-1 z-50 flex">
        <!-- Close Button -->
        <button class="btn variant-filled-primary p-1" on:click={closeWindow}>
            <Icon icon="material-symbols:close-rounded" class="w-6 h-6" />
        </button>
        <!-- Reset Button -->
        <button
            class="btn variant-filled-tertiary p-1 ml-2"
            on:click={resetPath}
        >
            <Icon icon="material-symbols:refresh-rounded" class="w-6 h-6" />
        </button>
        <!-- Help/Info Icon -->
        <button
            class="btn variant-filled-secondary p-1 ml-2"
            title="Keybinds: 'q' to close, 'r' to reset, 'h' to toggle visibility"
        >
            <Icon
                icon="material-symbols:help-outline-rounded"
                class="w-6 h-6"
            />
        </button>
    </div>

    <!-- Arena -->
    <div
        class="border rounded-full"
        style="
            width: {arenaWidth}%;
            height: {arenaHeight}%;
            background-color: {arenaColour};
            z-index: -10;
        "
        bind:this={arena}
    >
        {#if $dotProperties.colour && $dotProperties.radius}
            <!-- Dot -->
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
                transition: left 0.5s ease-out, top 0.5s ease-out;
                visibility: {$invisible ? 'hidden' : 'visible'};"
            />
        {/if}
    </div>

    <!-- Bottom Right Buttons -->
    <div class="fixed bottom-0 right-0 m-1 z-50 flex">
        <!-- Save Plot Button -->
        <button
            class="btn variant-filled-secondary p-1 ml-2"
            title="Save the plot"
            on:click={savePlot}
        >
            <Icon icon="mdi:chart-bell-curve-cumulative" class="w-6 h-6" />
        </button>
    </div>

    <!-- Top Right Text -->
    <div class="fixed top-0 right-0 m-1 z-50 flex">
        <div class="flex flex-col">
            <!-- <div class="flex flex-row">
                <p class="text-white text-sm font-bold">{$filename}</p>
            </div> -->
            <div class="flex flex-row">
                <p class="text-white text-sm font-bold">{$remainingTime} s</p>
            </div>
        </div>
    </div>
</div>
