<script lang="ts">

    import FileUpload from "$lib/components/FileUpload/FileUpload.svelte";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { mmToPx, pxToMm } from "$lib/helpers/convertUnits";
    import { unitProperties } from "$lib/stores/unitStore";

    const PATH_RADIUS_MIN = 0.01;
    const PATH_RADIUS_MAX = 1;
    const PREVIEW_WIDTH_PX = 400;

    let effectivePathRadiusMin = PATH_RADIUS_MIN;

    function roundUpToStep(value: number, step: number): number {
        return Math.ceil(value / step) * step;
    }

    function computeEffectivePathRadiusMin(speed: number, jumpFactor: number): number {
        const safeRadius = (speed * jumpFactor) / PREVIEW_WIDTH_PX;
        return Math.min(
            PATH_RADIUS_MAX,
            Math.max(PATH_RADIUS_MIN, roundUpToStep(safeRadius, 0.01)),
        );
    }

    function clampPathRadius(value: number): number {
        return Math.min(PATH_RADIUS_MAX, Math.max(effectivePathRadiusMin, value));
    }

    let lastValidPathRadius = clampPathRadius(Number($dotProperties.path.radius) || 0.55);
    let pathRadiusInput = String(lastValidPathRadius);

    let speedMm: number = 0;
    let speedPx: number = $dotProperties.path.speed

    let mmPerPx: number = 0;
    $: if ($unitProperties.mmPerPx !== mmPerPx) {
        speedMm = pxToMm($dotProperties.path.speed, $unitProperties.mmPerPx);
        mmPerPx = $unitProperties.mmPerPx;
    }

    function updateSpeedOnMmChange() {
        speedPx = mmToPx(speedMm, $unitProperties.mmPerPx);
        $dotProperties.path.speed = speedPx;

    }

    function updateSpeedOnPxChange() {
        speedMm = pxToMm(speedPx, $unitProperties.mmPerPx)
        $dotProperties.path.speed = speedPx;
    }

    $: effectivePathRadiusMin = computeEffectivePathRadiusMin(
        Number($dotProperties.path.speed) || 0,
        Number($dotProperties.path.jumpFactor) || 0,
    );

    $: {
        const storeRadius = Number($dotProperties.path.radius);
        if (Number.isFinite(storeRadius)) {
            const clamped = clampPathRadius(storeRadius);
            if (clamped !== storeRadius) {
                $dotProperties.path.radius = clamped;
            }
            if (clamped !== lastValidPathRadius) {
                lastValidPathRadius = clamped;
                pathRadiusInput = String(clamped);
            }
        }
    }

    function applyPathRadius(value: number): void {
        const clamped = clampPathRadius(value);
        lastValidPathRadius = clamped;
        pathRadiusInput = String(clamped);
        $dotProperties.path.radius = clamped;
    }

    function onPathRadiusInput(event: Event): void {
        const input = event.currentTarget as HTMLInputElement;
        pathRadiusInput = input.value;

        const parsed = Number(pathRadiusInput);
        if (Number.isFinite(parsed)) {
            applyPathRadius(parsed);
        }
    }

    function onPathRadiusBlur(): void {
        const parsed = Number(pathRadiusInput);
        if (Number.isFinite(parsed)) {
            applyPathRadius(parsed);
            return;
        }

        // Restore the last valid value so bad input cannot break path rendering.
        applyPathRadius(lastValidPathRadius);
    }

    function setJumpFactorToFrameInterval(): void {
        const fps = Math.max(1, Number($dotProperties.test.recordingFps) || 25);
        $dotProperties.path.jumpFactor = Number((1 / fps).toFixed(4));
    }

</script>

<div class="border-2 flex w-full p-2 rounded-xl items-center {$$props.class}">
    <!-- Settings -->
    <div class="flex flex-col p-4 justify-center w-full">
        <!-- if this component is being used from the Dot panel (not File) -->
        {#if $$props.showAll} 
            <div class="flex flex-row items-center my-2">
                <div class="flex flex-col my-2 mr-2 w-full">
                    <label for="movementPath">Movement Path:</label>
                    <select name="movementPath" id="movementPath" class="select" bind:value={$dotProperties.path.type}>
                        <option value="circular">Circular</option>
                        <option value="lissajous">Lissajous</option>
                        <option value="user_defined">User defined</option>
                    </select>
                </div>
            </div>

            {#if $dotProperties.path.type === "user_defined"}
                <div class="mt-2 mb-2">
                    <p class="mb-2 text-sm font-semibold">Upload path</p>
                    <FileUpload />
                </div>
            {/if}

            {#if $dotProperties.path.type === "circular"}
                <div class="flex flex-col my-2">
                    <label for="pathRadius">Path Radius (%):</label>
                    <input
                        id="pathRadius"
                        type="number"
                        min={effectivePathRadiusMin}
                        max="1"
                        step="0.01"
                        class="input"
                        value={pathRadiusInput}
                        on:input={onPathRadiusInput}
                        on:blur={onPathRadiusBlur}
                    />
                </div>
            {:else if $dotProperties.path.type === "lissajous"}
                <div class="flex flex-col my-2">
                    <label for="lissajousA">A Amplitude (px):</label>
                    <input id="lissajousA" type="number" min="0" step="1" class="input" bind:value={$dotProperties.path.a} />
                </div>
                <div class="flex flex-col my-2">
                    <label for="lissajousB">B Amplitude (px):</label>
                    <input id="lissajousB" type="number" min="0" step="1" class="input" bind:value={$dotProperties.path.b} />
                </div>
                <div class="flex flex-col my-2">
                    <label for="lissajousXFrequency">X Frequency:</label>
                    <input id="lissajousXFrequency" type="number" min="0" step="1" class="input" bind:value={$dotProperties.path.xFrequency} />
                </div>
                <div class="flex flex-col my-2">
                    <label for="lissajousYFrequency">Y Frequency:</label>
                    <input id="lissajousYFrequency" type="number" min="0" step="1" class="input" bind:value={$dotProperties.path.yFrequency} />
                </div>
            {/if}

            <div class="flex flex-col my-2">            
                <label for="movementSpeed">Movement Speed:</label>
                <div class = "flex flex-row items-center w-full mb-2 gap-2">
                    <div class="relative w-full">
                        <input
                            id="movementSpeed"
                            type="number"
                            min="0"
                            max="250"
                            step="1"
                            on:change={updateSpeedOnPxChange}
                            bind:value={speedPx}
                            class="input pr-10 w-full"  
                        />
                        <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> px/s</span>
                    </div>
                </div>                            
            </div>
        {/if}
        <div class="flex flex-col my-2">
            <label for="movementSpeed">Jump Factor (seconds):</label>
            <input id="movementSpeed" type="number" min="0" max="1" step="0.001" class="input" bind:value={$dotProperties.path.jumpFactor} />
            <button
                type="button"
                class="btn btn-sm variant-outline mt-2"
                on:click={setJumpFactorToFrameInterval}
            >
                Use 1/FPS ({(1 / Math.max(1, Number($dotProperties.test.recordingFps) || 25)).toFixed(4)} s)
            </button>
        </div>
    </div>
</div>
