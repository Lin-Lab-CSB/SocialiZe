<script lang="ts">
    import { SeededRandom } from "$lib/helpers/random";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { onMount, onDestroy } from "svelte";
    import { type Writable, writable } from "svelte/store";
    import StimulusShape from "$lib/components/Stimulus/StimulusShape.svelte";
    import {
        advanceLissajousByDistance,
        advanceEllipseByDistance,
        circularAngleStepRadians,
        elapsedSeconds,
        isCircularStepValid,
        pointOnLissajous,
    } from "$lib/helpers/stimulusMotion";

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
    let lastUpdateTimeMs: number | null = null;
    let isMotionOwner = true;
    let presentationChannel: BroadcastChannel | undefined;
    let pathType: string = "circular";
    const text: Writable<string> = writable("");

    let lastValidAngle: number = $dotProperties.initial.angle;

    let initialDotProperties = {};

    let divWidth: number = 400;
    let divHeight: number = 400;
    $: divWidth = Math.max(1, divWidth);
    $: divHeight = Math.max(1, divHeight);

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
        const radiusPx = radius * Math.min(divWidth, divHeight) / 2;

        if (!isCircularStepValid(speed, jumpFactor, radiusPx)) {
            return 0;
        }

        return circularAngleStepRadians(speed, jumpFactor, radiusPx) * 180 / Math.PI;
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
    export let presentationOwner: boolean = false;
    export let currentX: number = 0;
    export let currentY: number = 0;

    $: pathType = $dotProperties.path.type;

    $: if (pathType) {
        resetPath();
    }

    function calculateNextPoint(angle: number, elapsedTimeSeconds: number): DotPosition {
        var new_angle = Number.isFinite(angle) ? angle : lastValidAngle;
        const speed = Math.max(0, Number($dotProperties.path.speed) || 0);
        const direction = $dotProperties.path.direction === "counterclockwise" ? -1 : 1;

        if ($dotProperties.path.type === "lissajous") {
            return advanceLissajousByDistance(
                new_angle,
                speed * elapsedTimeSeconds,
                direction,
                {
                    a: $dotProperties.path.a,
                    b: $dotProperties.path.b,
                    xFrequency: $dotProperties.path.xFrequency,
                    yFrequency: $dotProperties.path.yFrequency,
                },
                divWidth / 2,
                divHeight / 2,
            );
        }

        const radius = safePathRadius();
        const nextPoint = advanceEllipseByDistance(
            new_angle,
            speed * elapsedTimeSeconds,
            direction,
            radius * divWidth / 2,
            radius * divHeight / 2,
            divWidth / 2,
            divHeight / 2,
        );

        if (Number.isFinite(nextPoint.angle)) {
            lastValidAngle = nextPoint.angle;
        }

        return nextPoint;
    }

    function calculatePointCircle(new_angle: number): DotPosition {
        const radius = safePathRadius();
        return {
            x: divWidth / 2 + (radius * divWidth / 2) * Math.cos(new_angle),
            y: divHeight / 2 + (radius * divHeight / 2) * Math.sin(new_angle),
            angle: new_angle
        };
    }
    function calculatePointAtAngle(angle: number): DotPosition {
        if ($dotProperties.path.type === "lissajous") {
            return pointOnLissajous(angle, {
                a: $dotProperties.path.a,
                b: $dotProperties.path.b,
                xFrequency: $dotProperties.path.xFrequency,
                yFrequency: $dotProperties.path.yFrequency,
            }, divWidth / 2, divHeight / 2);
        }

        return calculatePointCircle(angle);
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
        if (!isMotionOwner) {
            return;
        }

        const now = performance.now();

        // if resuming, skip this frame and just reschedule
        if (isResuming) {
            isResuming = false;
            lastUpdateTimeMs = now;
            animationInterval = setTimeout(moveStimulus, motionIntervalMs());
            return;
        }

            const actualElapsedSeconds = elapsedSeconds(lastUpdateTimeMs ?? now, now);
            const nextPoint = calculateNextPoint($dotProperties.angle, actualElapsedSeconds);
            const newX = nextPoint.x;
            const newY = nextPoint.y;
            $dotProperties.rotation = - Math.atan2((nextPoint.x - $dotProperties.position.x), (nextPoint.y - $dotProperties.position.y));
            $dotProperties.position.x = newX;
            $dotProperties.position.y = newY;
            $dotProperties.angle = nextPoint.angle;
            lastUpdateTimeMs = now;
            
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
            currentY = newY / divHeight;

            // Send a message to sync the dot position
            if (!mirror) {
                const manualDotSyncData = {
                    shape: $dotProperties.shape,
                    x: newX / divWidth,
                    y: newY / divHeight,
                    angle: $dotProperties.angle,
                    radius: $dotProperties.radius / Math.min(divWidth, divHeight),
                    width: $dotProperties.width / divWidth,
                    height: $dotProperties.height / divHeight,
                    opacity: $dotProperties.opacity,
                    colour: $dotProperties.colour,
                    pathRadius: $dotProperties.path.radius,
                    rotation: $dotProperties.rotation,
                    timestampMs: now,
                    elapsedSeconds: actualElapsedSeconds,
                    requestedSpeedPxPerSecond: $dotProperties.path.speed,
                    requestedIntervalSeconds: $dotProperties.path.jumpFactor,
                };

                const storedData = localStorage.getItem("manualDotSyncData");

                if (storedData) {
                    const parsedData = JSON.parse(storedData);
                    localStorage.setItem("manualDotSyncData", JSON.stringify({ ...parsedData, ...manualDotSyncData }));
                } else {
                    localStorage.setItem("manualDotSyncData", JSON.stringify(manualDotSyncData));
                }
                presentationChannel?.postMessage({ type: "stimulus-update" });

            }
        // }

        animationInterval = setTimeout(moveStimulus, motionIntervalMs());
    }

    function startAnimation() {
        if (!isMotionOwner) {
            return;
        }
        if (animationInterval) {
            clearTimeout(animationInterval);
        }
        lastUpdateTimeMs = performance.now();
        animationInterval = setTimeout(moveStimulus, motionIntervalMs());
    }

    function motionIntervalMs(): number {
        const jumpFactor = Math.max(0.001, Number($dotProperties.path.jumpFactor) || 0.001);
        return Math.max(1, Math.round(jumpFactor * 1000));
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
        
        const nextPoint = calculatePointAtAngle($dotProperties.angle);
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
            if (typeof BroadcastChannel !== "undefined") {
                presentationChannel = new BroadcastChannel("socialize-stimulus-presentation");
                presentationChannel.onmessage = (event: MessageEvent<{ type?: string }>) => {
                    if (event.data.type === "presentation-owner" && !presentationOwner) {
                        isMotionOwner = false;
                        if (animationInterval) {
                            clearTimeout(animationInterval);
                            animationInterval = undefined;
                        }
                    } else if (event.data.type === "presentation-released" && !presentationOwner) {
                        isMotionOwner = true;
                        resetPath();
                        startAnimation();
                    }
                };
                if (presentationOwner) {
                    presentationChannel.postMessage({ type: "presentation-owner" });
                }
            }
            document.addEventListener("visibilitychange", handleVisibilityChange);
            window.addEventListener("message", async (event) => {
                if (event.data.type === "RESET_PATH") {
                    console.log("Resetting path"); 
                    resetPath();
                    // data = [{ x: 0, y: 0, frame: 0 },{ x: 0, y: 0, frame: 0 }];
                    // trail = [];
                }
            }); 
            resetPath();
            startAnimation();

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
        if (presentationOwner) {
            presentationChannel?.postMessage({ type: "presentation-released" });
        }
        presentationChannel?.close();
    });

    // $: {
    //     console.log($dotProperties);
    // }
</script>

<div class="p-2 {$$props.class}">
    <div class="flex w-full h-full items-center justify-center" bind:clientWidth={divWidth} bind:clientHeight={divHeight}>
        <svg width={divWidth} height={divHeight}>
            <!-- Arena -->
            <ellipse
                cx={divWidth / 2}
                cy={divHeight / 2}
                rx={divWidth / 2 - divWidth / 50}
                ry={divHeight / 2 - divHeight / 50}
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