<script lang="ts">

    import FileUpload from "$lib/components/FileUpload/FileUpload.svelte";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { mmToPx, pxToMm } from "$lib/helpers/convertUnits";
    import { unitProperties } from "$lib/stores/unitStore";
    import { isCircularStepValid } from "$lib/helpers/stimulusMotion";

    const PATH_RADIUS_MIN = 0.01;
    const PATH_RADIUS_MAX = 1;
    const PREVIEW_WIDTH_PX = 400;

    let effectivePathRadiusMin = PATH_RADIUS_MIN;
    let isCircularConfigurationValid = true;
    let pathRadiusInput = String($dotProperties.path.radius);
    let isEditingPathRadius = false;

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

    let speedMm: number = 0;
    let speedPx: number = $dotProperties.path.speed
    let lissajousAMm: number = 0;
    let lissajousBMm: number = 0;

    let mmPerPx: number = 0;
    $: if ($unitProperties.mmPerPx !== mmPerPx || $dotProperties.path.speed !== speedPx) {
        speedMm = pxToMm($dotProperties.path.speed, $unitProperties.mmPerPx);
        speedPx = $dotProperties.path.speed;
        lissajousAMm = pxToMm($dotProperties.path.a, $unitProperties.mmPerPx);
        lissajousBMm = pxToMm($dotProperties.path.b, $unitProperties.mmPerPx);
        mmPerPx = $unitProperties.mmPerPx;
    }

    function updateSpeedOnMmChange() {
        speedPx = mmToPx(speedMm, $unitProperties.mmPerPx);
        $dotProperties.path.speed = speedPx;

    }

    function updateLissajousOnMmChange(): void {
        $dotProperties.path.a = mmToPx(lissajousAMm, $unitProperties.mmPerPx);
        $dotProperties.path.b = mmToPx(lissajousBMm, $unitProperties.mmPerPx);
    }

    $: effectivePathRadiusMin = computeEffectivePathRadiusMin(
        Number($dotProperties.path.speed) || 0,
        Number($dotProperties.path.jumpFactor) || 0,
    );

    $: if (!isEditingPathRadius) {
        pathRadiusInput = String($dotProperties.path.radius);
    }

    $: isCircularConfigurationValid = $dotProperties.path.type !== "circular" || isCircularStepValid(
        Number($dotProperties.path.speed) || 0,
        Number($dotProperties.path.jumpFactor) || 0,
        (Number($dotProperties.path.radius) || 0) * PREVIEW_WIDTH_PX / 2,
    );

    function normalizePathRadius(): void {
        const radius = Number(pathRadiusInput);
        $dotProperties.path.radius = Number.isFinite(radius)
            ? clampPathRadius(radius)
            : $dotProperties.path.radius;
        pathRadiusInput = String($dotProperties.path.radius);
        isEditingPathRadius = false;
    }

    function onPathRadiusInput(event: Event): void {
        isEditingPathRadius = true;
        pathRadiusInput = (event.currentTarget as HTMLInputElement).value;
    }

    function onPathRadiusKeydown(event: KeyboardEvent): void {
        if (event.key === "Enter") {
            event.preventDefault();
            normalizePathRadius();
        }
    }

    function onPathRadiusBlur(): void {
        if (isEditingPathRadius) {
            pathRadiusInput = String($dotProperties.path.radius);
            isEditingPathRadius = false;
        }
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
                        on:keydown={onPathRadiusKeydown}
                        on:blur={onPathRadiusBlur}
                    />
                </div>
            {:else if $dotProperties.path.type === "lissajous"}
                <div class="flex flex-col my-2">
                    <label for="lissajousA">A Amplitude:</label>
                    <div class="relative">
                        <input id="lissajousA" type="number" min="0" step="0.01" class="input pr-10 w-full" on:change={updateLissajousOnMmChange} bind:value={lissajousAMm} />
                        <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none">mm</span>
                    </div>
                </div>
                <div class="flex flex-col my-2">
                    <label for="lissajousB">B Amplitude:</label>
                    <div class="relative">
                        <input id="lissajousB" type="number" min="0" step="0.01" class="input pr-10 w-full" on:change={updateLissajousOnMmChange} bind:value={lissajousBMm} />
                        <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none">mm</span>
                    </div>
                </div>
                <div class="flex flex-col my-2">
                    <label for="lissajousXFrequency">X Frequency (cycles):</label>
                    <input id="lissajousXFrequency" type="number" min="0" step="1" class="input" bind:value={$dotProperties.path.xFrequency} />
                </div>
                <div class="flex flex-col my-2">
                    <label for="lissajousYFrequency">Y Frequency (cycles):</label>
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
                            max={$unitProperties.mmPerPx * 250}
                            step="0.01"
                            on:change={updateSpeedOnMmChange}
                            bind:value={speedMm}
                            class="input pr-10 w-full"  
                        />
                        <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> mm/s</span>
                    </div>
                </div>                            
            </div>
        {/if}
        <div class="flex flex-col my-2">
            <label for="movementSpeed">Jump Factor (seconds):</label>
            <input id="movementSpeed" type="number" min="0.001" max="1" step="0.001" class="input" bind:value={$dotProperties.path.jumpFactor} />
            <button
                type="button"
                class="btn btn-sm variant-outline mt-2"
                on:click={setJumpFactorToFrameInterval}
            >
                Use 1/FPS ({(1 / Math.max(1, Number($dotProperties.test.recordingFps) || 25)).toFixed(4)} s)
            </button>
            {#if !isCircularConfigurationValid}
                <p class="mt-2 text-sm text-error" role="alert">
                    The requested circular displacement exceeds the path diameter. Reduce speed or jump factor, or increase path radius.
                </p>
            {/if}
        </div>
    </div>
</div>
