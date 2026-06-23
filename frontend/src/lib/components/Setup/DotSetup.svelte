<script lang="ts">

    import { writable, type Writable } from "svelte/store";
    import Icon from "@iconify/svelte";
    import { slide } from "svelte/transition";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { onMount } from "svelte";
    import { unitProperties } from "$lib/stores/unitStore";
    import { pxToMm, mmToPx } from "$lib/helpers/convertUnits";

    let radiusMm: number = 0;
    let radiusPx: number = $dotProperties.radius;

    let widthMm: number = 0;
    let widthPx: number = $dotProperties.width;

    let heightMm: number = 0;
    let heightPx: number = $dotProperties.height;


    let mmPerPx: number = 0;

    $: if ($unitProperties.mmPerPx !== mmPerPx) {
        radiusMm = pxToMm($dotProperties.radius, $unitProperties.mmPerPx);
        widthMm = pxToMm($dotProperties.width, $unitProperties.mmPerPx);
        heightMm = pxToMm($dotProperties.height, $unitProperties.mmPerPx);
        mmPerPx = $unitProperties.mmPerPx;
    }

    let dot: HTMLDivElement;

    let showExtraSettings = false;

    function toggleExtraSettings() {
        showExtraSettings = !showExtraSettings;
    }

    function updateDot() {
        dot.style.width = `calc(100% * ${$dotProperties.width / 100})`;
        dot.style.height = `calc(100% * ${$dotProperties.height / 100})`;
        dot.style.backgroundColor = $dotProperties.colour;
        dot.style.opacity = $dotProperties.opacity.toString();
        dot.style.borderRadius = "50%";
        dot.style.top = "50%";
        dot.style.left = "50%";
        dot.style.transform = "translate(-50%, -50%)";
    }

    function updateDotOnMmChange() {
        radiusPx = mmToPx(radiusMm, $unitProperties.mmPerPx);
        widthPx = mmToPx(widthMm, $unitProperties.mmPerPx);
        heightPx = mmToPx(heightMm, $unitProperties.mmPerPx);
        $dotProperties.radius = radiusPx;
        $dotProperties.width = widthPx;
        $dotProperties.height = heightPx;
        updateDot();
    }

    function updateDotOnPxhange() {
        radiusMm = pxToMm(radiusPx, $unitProperties.mmPerPx);
        widthMm = pxToMm(widthPx, $unitProperties.mmPerPx);
        heightMm = pxToMm(heightPx, $unitProperties.mmPerPx);
        $dotProperties.radius = radiusPx;
        $dotProperties.width = widthPx;
        $dotProperties.height = heightPx;
        updateDot();
    }

    onMount(() => {
        updateDot();
    });
</script>

<div class="border-2 flex w-full p-2 rounded-xl items-center {$$props.class}">
    <!-- Settings -->
    <div class="flex flex-col p-4 justify-center w-7/12">
        <div class="flex flex-row items-center my-2">
            <div class="flex flex-col my-2 mr-2 w-full">
                <label for="stimulusShape">Shape:</label>
                <div class="flex flex-row items-center w-full">
                    <!-- TODO: bind to shape trait in store -->
                    <select name="stimulusShape" id="stimulusShape" class="select mr-2" on:input={updateDot} bind:value={$dotProperties.shape}>
                        <option value="dot">Dot</option>
                        <option value="stick">Stick</option>
                    </select>

                    <!-- Show Extra Settings -->
                    <button class="w-1/12 btn-icon" type="button" on:click={toggleExtraSettings}>
                        <Icon icon="mdi:cog" class="w-full h-full" />
                    </button>
                </div>
            </div>
        </div>
        {#if showExtraSettings}
            {#if $dotProperties.shape === 'dot'}
                <div class="transition-all duration-500 ease-in-out" transition:slide>
                    <label for="radius" class="font-semibold">Radius:</label>
                    <div class = "flex flex-row items-center w-full mb-2 gap-2">
                        <div class="relative w-full">
                            <input
                                id="radius"
                                type="number"
                                min="0"
                                max="100"
                                on:change={updateDotOnPxhange}
                                bind:value={radiusPx}
                                class="input pr-10 w-full"  
                            />
                            <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> px</span>
                        </div>
                        =
                        <div class="relative w-full">
                            <input
                                id="radius"
                                type="number"
                                min="0"
                                max="100"
                                on:change={updateDotOnMmChange}
                                bind:value={radiusMm}
                                class="input pr-10 w-full"  
                            />
                            <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> mm</span>
                        </div>            
                    </div>
                </div>
            {:else if $dotProperties.shape === 'stick'}
                <div class="transition-all duration-500 ease-in-out" transition:slide>
                    <label for="radius" class="font-semibold">Width:</label>
                    <div class = "flex flex-row items-center w-full mb-2 gap-2">
                        <div class="relative w-full">
                            <input
                                id="radius"
                                type="number"
                                min="0"
                                max="100"
                                on:change={updateDotOnPxhange}
                                bind:value={widthPx}
                                class="input pr-10 w-full"  
                            />
                            <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> px</span>
                        </div>
                        =
                        <div class="relative w-full">
                            <input
                                id="radius"
                                type="number"
                                min="0"
                                max="100"
                                on:change={updateDotOnMmChange}
                                bind:value={widthMm}
                                class="input pr-10 w-full"  
                            />
                            <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> mm</span>
                        </div>            
                    </div>

                    <label for="radius" class="font-semibold">Length:</label>
                    <div class = "flex flex-row items-center w-full mb-2 gap-2">
                        <div class="relative w-full">
                            <input
                                id="radius"
                                type="number"
                                min="0"
                                max="100"
                                on:change={updateDotOnPxhange}
                                bind:value={heightPx}
                                class="input pr-10 w-full"  
                            />
                            <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> px</span>
                        </div>
                        =
                        <div class="relative w-full">
                            <input
                                id="radius"
                                type="number"
                                min="0"
                                max="100"
                                on:change={updateDotOnMmChange}
                                bind:value={heightMm}
                                class="input pr-10 w-full"  
                            />
                            <span class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none"> mm</span>
                        </div>            
                    </div>

                </div>
            {/if}
        {/if}


        <div>
            <label for="opacity" class="font-semibold">Opacity:</label>
            <input id="opacity" type="range" min="0" max="1" step="0.01" on:input={updateDot} bind:value={$dotProperties.opacity} class="py-2" />
        </div>

        <div>
            <label for="colour" class="font-semibold">Colour:</label>
            <div class="grid grid-cols-[auto_1fr] gap-2 py-2">
                <input id="colour" class="input" type="color" bind:value={$dotProperties.colour} on:input={updateDot} />
                <input class="input" type="text" bind:value={$dotProperties.colour} readonly tabindex="-1" />
            </div>
        </div>
    </div>

    <!-- Dot Preview (centered vertically and horizontally) -->
    <div class="aspect-square border-2 rounded-xl relative w-5/12">
        <!-- Dot -->
        <div class="dot relative" bind:this={dot}></div>
    </div>
</div>