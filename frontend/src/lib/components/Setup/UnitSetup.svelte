<script lang="ts">
    import { unitProperties } from "$lib/stores/unitStore";
    
    function applyConversionFactor() {
        const mm = Number($unitProperties.mm);
        const px = Number($unitProperties.px);

        if (!Number.isFinite(mm) || !Number.isFinite(px) || mm <= 0 || px <= 0) {
            return;
        }

        const mmPerPx = parseFloat((mm / px).toPrecision(4));
        if (mmPerPx === $unitProperties.mmPerPx) {
            return;
        }

        unitProperties.update((u) => ({
            ...u,
            mmPerPx,
            calibrationId: "",
            calibratedAt: "",
        }));
    }

    function markCalibrationVerified(): void {
        const calibrationId = typeof crypto !== "undefined" && "randomUUID" in crypto
            ? crypto.randomUUID()
            : `cal-${Date.now()}`;
        unitProperties.update((properties) => ({
            ...properties,
            calibrationId,
            calibratedAt: new Date().toISOString(),
            devicePixelRatio: window.devicePixelRatio || 1,
            viewportCssWidth: window.innerWidth,
            viewportCssHeight: window.innerHeight,
        }));
    }

    // Keep conversion in sync as inputs change.
    $: applyConversionFactor();

    // Popout-related
    let popoutWindow: Window | null = null;
    // ASHLEY: Calculated as 85/(0.1617 (mmPerPx))
    let popoutW = 525.8, popoutH = 525.8


    function openConversionPopoutWindow() {
        // Open the popout window
        popoutWindow = window.open(
            `/popout/ruler`,
            "popout",
            `width=${popoutW},height=${popoutH}`
        );

        if (!popoutWindow) {
            console.error("Failed to open popout window");
            return;
        }

        // Set the popout window to be on top of the main window
        popoutWindow.focus();    
    }

</script>

<div class="flex w-full rounded-xl items-center {$$props.class}">
    <!-- Title -->
    <div class="flex flex-row items-center w-full mb-2">
        <!-- Settings -->
        <div class="flex flex-col justify-center w-full pr-2">
            <div>
                <label for="mm" class="font-semibold">Known length:</label>
                <div class="relative">
                    <input id="mm" type="number" min="0.01" max="100" step="0.01" bind:value={$unitProperties.mm} class="input pr-10" />
                    <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none">mm</span>
                </div>
            </div>
        </div>
        <div class="flex flex-col justify-center w-full pr-2">
            <div>
                <label for="px" class="font-semibold">Reference length:</label>
                <div class="relative">
                    <input id="px" type="number" min="0.01" max="1000" step="1" bind:value={$unitProperties.px} class="input pr-10" />
                    <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none">px</span>
                </div>
            </div>
        </div>
        <div class="flex flex-col justify-center w-full pr-2">
            <div>
                <label for="mmperpx" class="font-semibold">Scale (mm/px):</label>
                <label id= "mmperpx" for="radius" class="font-bold">
                    {parseFloat(($unitProperties.mm / $unitProperties.px).toPrecision(4))}
                </label>
                <!-- <input id="radius" type="number" min="0.01" max="100" on:change={updateProperties} bind:value={$unitProperties.mmPerPx} class="input" /> -->
            </div>
        </div>                
    </div>

    <div class="flex flex-col justify-center w-full pr-2">
        <label for="displayDescription" class="font-semibold">Display / calibration reference:</label>
        <input
            id="displayDescription"
            type="text"
            class="input"
            placeholder="Monitor model, output, or calibration target"
            bind:value={$unitProperties.displayDescription}
        />
    </div>
</div>

<!-- Buttons -->
    <div class="flex flex-col px-4 pb-2 justify-center w-full">
        <button
            type="button"
            class="btn outline w-full mt-2"
            on:click={() => {openConversionPopoutWindow()}}
            >Open 100px Ruler Popout</button
        >
        <button
            type="button"
            class="btn variant-filled-primary w-full mt-2"
            on:click={markCalibrationVerified}
        >
            Confirm Display Calibration
        </button>
        {#if $unitProperties.calibratedAt}
            <p class="mt-2 text-sm">Display calibration confirmed {$unitProperties.calibratedAt}.</p>
        {/if}
    </div>
