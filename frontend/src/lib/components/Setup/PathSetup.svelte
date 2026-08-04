<script lang="ts">

    import { onMount } from "svelte";
    import Icon from "@iconify/svelte";
    import { slide } from "svelte/transition";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { mmToPx, pxToMm } from "$lib/helpers/convertUnits";
    import { unitProperties } from "$lib/stores/unitStore";
    
    let showExtraSettings = false;

    function toggleExtraSettings() {
        showExtraSettings = !showExtraSettings;
    } 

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
    
</script>

<div class="border-2 flex w-full p-2 rounded-xl items-center {$$props.class}">
    <!-- Settings -->
    <div class="flex flex-col p-4 justify-center w-full">
        <!-- if this component is being used from the Dot panel (not File) -->
        {#if $$props.showAll} 
            <div class="flex flex-row items-center my-2">
                <div class="flex flex-col my-2 mr-2 w-full">
                    <label for="movementPath">Movement Path:</label>
                    <div class="flex flex-row items-center w-full">
                        <select name="movementPath" id="movementPath" class="select mr-2" bind:value={$dotProperties.path.type}>
                            <option value="circular">Circular</option>
                            <option value="lissajous">Lissajous</option>
                        </select>

                        <!-- Show Extra Settings -->
                        <button class="w-1/12 btn-icon" type="button" on:click={toggleExtraSettings}>
                            <Icon icon="mdi:cog" class="w-full h-full" />
                        </button>
                    </div>
                </div>
            </div>
            {#if showExtraSettings}
            <div class="transition-all duration-500 ease-in-out" transition:slide>
                {#if $dotProperties.path.type === "circular"}
                    <div class="flex flex-col my-2">
                        <label for="pathRadius">Path Radius (%):</label>
                        <input id="pathRadius" type="number" min="0" max="1" step="0.01" class="input" bind:value={$dotProperties.path.radius} />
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
            <input id="movementSpeed" type="number" min="0" max="1" step="0.01" class="input" bind:value={$dotProperties.path.jumpFactor} />
        </div>
    </div>
</div>
