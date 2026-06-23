<script lang="ts">
    import { page } from "$app/stores";
    import JerkCircularPopout from "$lib/components/Popout/JerkCircularPopout.svelte";
    import { writable } from "svelte/store";

    // Grab URL params
    const arenaWidth = $page.url.searchParams.get("arenaWidth");
    const arenaHeight = $page.url.searchParams.get("arenaHeight");
    const arenaColour = $page.url.searchParams.get("arenaColour") || "#000000";
    const dotColour = $page.url.searchParams.get("dotColour") || "#000000";
    const dotRadius = $page.url.searchParams.get("dotRadius");
    const dotPosition = $page.url.searchParams.get("dotPosition");
    const dotAngle = $page.url.searchParams.get("dotAngle");
    const circularRadius = $page.url.searchParams.get("circularRadius");
    const circularSpeed = $page.url.searchParams.get("circularSpeed");
    const circularDirection = $page.url.searchParams.get("circularDirection") || "clockwise";

    const showLines = writable(false);

    $: console.log($showLines);
</script>

<div
    class="w-screen h-screen relative"
    on:click={() => ($showLines = !$showLines)}
    on:keydown={(event) => {
        if (event.key === "Enter" || event.key === " ") {
            $showLines = !$showLines;
        }
    }}
    tabindex="0"
    role="button"
    aria-label="Toggle visibility of lines"
>
    {#if $showLines}
        <div class="line top" style="top: 0;"></div>
        <div class="line bottom" style="bottom: 0;"></div>
        <div class="line left" style="left: 0;"></div>
        <div class="line right" style="right: 0;"></div>
    {/if}

    <JerkCircularPopout
        arenaWidth={Number(arenaWidth)}
        arenaHeight={Number(arenaHeight)}
        arenaColour={arenaColour}
        dotColour={dotColour}
        dotRadius={Number(dotRadius)}
        dotAngle={Number(dotAngle)}
        circularRadius={Number(circularRadius)}
        circularSpeed={Number(circularSpeed)}
        circularDirection={circularDirection}
        class="w-full h-full"
    />
</div>

<style>
    .line {
        position: absolute;
        background-color: white;
        width: 15px;
        height: 20px;
    }

    .top,
    .bottom {
        left: 50%;
    }

    .left,
    .right {
        top: 50%;
    }

    .top {
        transform: translateX(-50%);
        background-color: red;
        z-index: -1;
    }

    .bottom {
        transform: translate(-50%, -1px);
    }

    .left {
        transform: translateY(-50%) translateX(0) rotate(90deg);
    }

    .right {
        transform: translate(-1px, -50%) translateX(0) rotate(90deg);
        background-color: blue;
        z-index: -1;
    }
</style>
