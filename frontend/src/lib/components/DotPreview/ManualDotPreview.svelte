<script lang="ts">
    import { SeededRandom } from "$lib/helpers/random";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { onMount, onDestroy } from "svelte";
    import { type Writable, writable } from "svelte/store";
    import StimulusShape from "$lib/components/Stimulus/StimulusShape.svelte";

    type DataPoint = {
        x: number;
        y: number;
        frame: number;
    }

    type DotPosition = {
        x: number;
        y: number;
        angle: number;
    }

    type TrailPoint = {
        x: number;
        y: number;
        opacity: number;
    }

    let data: DataPoint[] = [
        { x: 0, y: 0, frame: 0 },
        { x: 0, y: 0, frame: 0 },
    ];
    let trail: TrailPoint[] = [];
    let svgSize: number;
    let svgCenter: number;
    let currentIndex: number = 0;
    let dotElement: SVGCircleElement;
    let stickElement: SVGRectElement;
    let animationInterval: number | NodeJS.Timeout | undefined;
    let isResuming: boolean = false;
    let pathType: string = "circular";
    const text: Writable<string> = writable("");

    // Lissajous parameters
    const delta = Math.PI / 2;
    //

    let nextPoint : DotPosition;
    let lastValidAngle: number = $dotProperties.initial.angle;

    let initialDotProperties = {};

    let divWidth: number = 400;

    function clamp(value: number, min: number, max: number): number {
        return Math.min(max, Math.max(min, value));
    }

    function safePathRadius(): number {
        const radius = Number($dotProperties.path.radius);
        if (!Number.isFinite(radius)) {
            return 0.55;
        }
        return clamp(radius, 0.01, 1);
    }

    function computePathAngleDegrees(): number {
        const radius = safePathRadius();
        const speed = Math.max(0, Number($dotProperties.path.speed) || 0);
        const jumpFactor = Math.max(0, Number($dotProperties.path.jumpFactor) || 0);
        const denominator = radius * divWidth;

        if (denominator <= 0) {
            return 0;
        }

        const ratio = clamp((speed * jumpFactor) / denominator, -1, 1);
        return 2 * Math.asin(ratio) * 180 / Math.PI;
    }

    // Update angle between jumps (calculated with trig)

    $: {
        $dotProperties.path.speed; // Update when speed changes
        $dotProperties.path.jumpFactor;
        $dotProperties.path.radius,
        $dotProperties.path.angle = computePathAngleDegrees();
    }

    let rand: () => number;

    export let mirror: boolean = false;
    export let currentX: number = 0;
    export let currentY: number = 0;

    /**
     * Move the dot in a circle path. Each step is a burst of movement that
     * lasts for a random duration between 500ms and 1000ms.
     * 
     * This burst nature is meant to replicate the movement of zebrafish.
    */
//    function moveInCircleBursts() {

//         let clampedDuration: number = 1000;

//         if (dotElement) {
//             // Define the center of the circle
//             const centerX = divWidth / 2;
//             const centerY = divWidth / 2;

//             // Increment the angle in bursts for jerky movement in random steps
//             // between 10 and 30 degrees
//             if ($dotProperties.path.direction === "clockwise") {
//                 $dotProperties.angle += ((rand() * 20 + 10) * Math.PI) / 180;
//             } else if ($dotProperties.path.direction === "counterclockwise") {
//                 $dotProperties.angle -= ((rand() * 20 + 10) * Math.PI) / 180;
//             }

//             // Convert polar coordinates (angle, radius) to Cartesian (X, Y)
//             const newX = centerX + ($dotProperties.path.radius * centerX) * Math.cos($dotProperties.angle);
//             const newY = centerY + ($dotProperties.path.radius * centerY) * Math.sin($dotProperties.angle);
            
//             // Set the dot's position
//             dotElement.setAttribute("cx", newX.toString());
//             dotElement.setAttribute("cy", newY.toString());

//             // Adjust the baseDuration and scalingFactor according to the new speed range
//             const baseDuration = 1500;
//             const scalingFactor = 0.5;

//             // Calculate the new duration
//             const duration =
//                 baseDuration -
//                 $dotProperties.path.speed * baseDuration * scalingFactor;
            
//             // Ensure that the duration is at least 100ms and at most 1500ms
//             clampedDuration = Math.min(Math.max(duration, 100), 1500);

//             // Add the new data point to the data array
//             data.push({
//                 x: newX,
//                 y: newY,
//                 frame: currentIndex,
//             });

//             // Add the new trail point to the trail array
//             trail.push({
//                 x: newX,
//                 y: newY,
//                 opacity: 1,
//             });

//             // Increment the current index
//             currentIndex++;

//             // Update the current points
//             currentX = newX / divWidth;
//             currentY = newY / divWidth;

//             // Send a message to sync the dot position
//             if (!mirror) {
//                 const manualDotSyncData = {
//                     x: newX / divWidth,
//                     y: newY / divWidth,
//                     angle: $dotProperties.angle,
//                     radius: $dotProperties.radius / divWidth,
//                     opacity: $dotProperties.opacity,
//                     colour: $dotProperties.colour,
//                     pathRadius: $dotProperties.path.radius,
//                 };

//                 const storedData = localStorage.getItem("manualDotSyncData");

//                 if (storedData) {
//                     const parsedData = JSON.parse(storedData);
//                     localStorage.setItem("manualDotSyncData", JSON.stringify({ ...parsedData, ...manualDotSyncData }));
//                 } else {
//                     localStorage.setItem("manualDotSyncData", JSON.stringify(manualDotSyncData));
//                 }

//             }
//         }

//         setTimeout(moveInCircleBursts, clampedDuration);
//     }

    $: pathType = $dotProperties.path.type;

    $: if (pathType) {
        resetPath();
    }

    function calculateNextPoint(angle: number): DotPosition {
        var new_angle = Number.isFinite(angle) ? angle : lastValidAngle;

        if ($dotProperties.path.direction === "clockwise") {
            new_angle += ($dotProperties.path.angle * Math.PI) / 180;
        } else if ($dotProperties.path.direction === "counterclockwise") {
            new_angle -= ($dotProperties.path.angle * Math.PI) / 180;
        }

        if (Number.isFinite(new_angle)) {
            lastValidAngle = new_angle;
        }

        if ($dotProperties.path.type === "circular") {
            return calculateNextPointCircle(new_angle);
        } else if ($dotProperties.path.type === "lissajous") {
            return calculateNextPointLissajous(new_angle);
        }

        return calculateNextPointCircle(new_angle);
    }

    function calculateNextPointCircle(new_angle: number): DotPosition {
        const radius = safePathRadius();
        return {
            x: divWidth / 2 + (radius * divWidth / 2) * Math.cos(new_angle),
            y: divWidth / 2 + (radius * divWidth / 2) * Math.sin(new_angle),
            angle: new_angle
        };
    }


    function calculateNextPointLissajous(new_angle: number): DotPosition {
        return {
            x: divWidth / 2 + $dotProperties.path.a * Math.sin($dotProperties.path.xFrequency * new_angle + delta),
            y: divWidth / 2 + $dotProperties.path.b * Math.sin($dotProperties.path.yFrequency * new_angle),
            angle: new_angle
        };
    }

    /**
     * Move the dot in a circle path with constant speed. 
     * 
     * @param angle: the angle between dot positions.
     *                     calculated using jumpFactor and speed.
     *  ASHLEY: speed: how long for one rotation of the circle; dictates timeout
     *          jumpfactor: how many jumps to make a full rotation; dictates angle and duration
    */
    function moveStimulus() {

        // if resuming, skip this frame and just reschedule
        if (isResuming) {
            isResuming = false;
            animationInterval = setTimeout(moveStimulus, $dotProperties.path.jumpFactor * 1000);
            return;
        }

            const newX = nextPoint.x;
            const newY = nextPoint.y;
            $dotProperties.rotation = - Math.atan2((nextPoint.x - $dotProperties.position.x), (nextPoint.y - $dotProperties.position.y));
            $dotProperties.position.x = newX;
            $dotProperties.position.y = newY;
            $dotProperties.angle = nextPoint.angle;


            // update next point
            nextPoint = calculateNextPoint($dotProperties.angle);
            
            // Add the new data point to the data array
            data.push({
                x: newX,
                y: newY,
                frame: currentIndex,
            });

            // Add the new trail point to the trail array
            trail.push({
                x: newX,
                y: newY,
                opacity: 1,
            });

            // Increment the current index
            currentIndex++;

            // Update the current points
            currentX = newX / divWidth;
            currentY = newY / divWidth;

            // Send a message to sync the dot position
            if (!mirror) {
                const manualDotSyncData = {
                    shape: $dotProperties.shape,
                    x: newX / divWidth,
                    y: newY / divWidth,
                    angle: $dotProperties.angle,
                    radius: $dotProperties.radius / divWidth,
                    width: $dotProperties.width / divWidth,
                    height: $dotProperties.height / divWidth,
                    opacity: $dotProperties.opacity,
                    colour: $dotProperties.colour,
                    pathRadius: $dotProperties.path.radius,
                    rotation: $dotProperties.rotation,
                };

                const storedData = localStorage.getItem("manualDotSyncData");

                if (storedData) {
                    const parsedData = JSON.parse(storedData);
                    localStorage.setItem("manualDotSyncData", JSON.stringify({ ...parsedData, ...manualDotSyncData }));
                } else {
                    localStorage.setItem("manualDotSyncData", JSON.stringify(manualDotSyncData));
                }

            }
        // }

        animationInterval = setTimeout(moveStimulus, $dotProperties.path.jumpFactor * 1000);
    }

    function startAnimation() {
        if (animationInterval) {
            clearTimeout(animationInterval);
        }
        animationInterval = setTimeout(moveStimulus, $dotProperties.path.jumpFactor * 1000);
    }

    function handleVisibilityChange() {
        if (typeof document === "undefined") {
            return;
        }

        if (document.visibilityState === "hidden") {
            if (animationInterval) {
                clearTimeout(animationInterval);
                animationInterval = undefined;
            }
        } else {
            isResuming = true;
            startAnimation();
        }
    }

    function resetPath() {
        // set dotProperties to be the starting ones
        $dotProperties.angle = $dotProperties.initial.angle;
        $dotProperties.rotation = $dotProperties.initial.rotation;
        
        // Recalculate nextPoint to update position immediately instead of on next animation tick
        // NOTE: causes division error when calculating rotation angle
        nextPoint = calculateNextPoint($dotProperties.angle);
        $dotProperties.position.x = nextPoint.x;
        $dotProperties.position.y = nextPoint.y;
        $dotProperties.angle = nextPoint.angle;
    }

    /**
     * When this component is mounted, move `dotElement` in a circular motion.
    */
    onMount(() => {
        $dotProperties.path.angle = computePathAngleDegrees();
        rand = SeededRandom(1234);
        // set dot's initial state if empty
        if (Object.keys(initialDotProperties).length === 0){
            initialDotProperties = JSON.parse(JSON.stringify($dotProperties))
        }
        console.log(initialDotProperties)

        if (!mirror) {
            document.addEventListener("visibilitychange", handleVisibilityChange);
            window.addEventListener("message", async (event) => {
                if (event.data.type === "RESET_PATH") {
                    console.log("Resetting path"); 
                    resetPath();
                    // data = [{ x: 0, y: 0, frame: 0 },{ x: 0, y: 0, frame: 0 }];
                    // trail = [];
                }
            }); 
            nextPoint = calculateNextPoint($dotProperties.angle);
            moveStimulus();

        } else {
            // console.log("adding event listener...");
            // window.addEventListener("message", (event) => {

            // // Add the following event listener iff the component is in mirror mode

            //     if (event.data.type === "SYNC2") {
            //         console.log(event.data);
            //     }
            // });
         
        }
    });

    onDestroy(() => {
        if (animationInterval) {
            clearTimeout(animationInterval);
            animationInterval = undefined;
        }
        if (typeof document !== "undefined") {
            document.removeEventListener("visibilitychange", handleVisibilityChange);
        }
    });

    // $: {
    //     console.log($dotProperties);
    // }
</script>

<div class="p-2 {$$props.class}">
    <div class="flex w-full h-full items-center justify-center" bind:clientWidth={divWidth}>
        <svg width={divWidth} height={divWidth}>
            <!-- Arena -->
            <circle
                cx={divWidth / 2}
                cy={divWidth / 2}
                r={divWidth / 2 - divWidth / 50}
                fill="white"
                stroke="white"
                stroke-width="2"
            />
            <!-- Stimulus -->
            <StimulusShape 
                shape={$dotProperties.shape}
                radius={$dotProperties.radius}
                width={$dotProperties.width}
                height={$dotProperties.height}
                fill={$dotProperties.colour}
                opacity={$dotProperties.opacity}
                positionX={$dotProperties.position.x}
                positionY={$dotProperties.position.y}
                rotation={$dotProperties.rotation}
            />
            <!-- {#if $dotProperties.shape === "dot"}
            <circle
                bind:this={dotElement}
                r={$dotProperties.radius}
                fill={$dotProperties.colour}
                style={"opacity: " + $dotProperties.opacity}
            />
            {:else if $dotProperties.shape === "stick"}
            <rect
                bind:this={stickElement}
                x = {$dotProperties.position.x - $dotProperties.width / 2}
                y = {$dotProperties.position.y - $dotProperties.height / 2}
                width={$dotProperties.width}
                height={$dotProperties.height}
                fill={$dotProperties.colour}
                style={`opacity: ${$dotProperties.opacity}`}
                transform={`translate(${$dotProperties.position.x}, ${$dotProperties.position.y}) rotate(${($dotProperties.rotation * 180/Math.PI)}) translate(${-$dotProperties.position.x}, ${-$dotProperties.position.y})`}
            />
            {/if} -->
            <!-- ASHLEY: removed class="transition-all duration-500" -->
        </svg>
    </div>
</div>