<script lang="ts">
    import { writable } from "svelte/store";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import DotPopout from "$lib/components/Popout/DotPopout.svelte";

    const showLines = writable(false);

    let windowWidth: number = 0;
</script>

<div
    class="w-screen h-screen relative"
    on:click={() => ($showLines = !$showLines)}
    on:keydown={(event) => {
        if (event.key === "Enter" || event.key === " ") {
            $showLines = !$showLines;
        } else if (event.key === "p") {
            // Toggle history
            $dotProperties.test.history = !$dotProperties.test.history;
        }
    }}
    tabindex="0"
    role="button"
    aria-label="Toggle visibility of lines"
    bind:clientWidth={windowWidth}
>
    {#if $showLines}
        <div class="line top" style="top: 0;"></div>
        <div class="line bottom" style="bottom: 0;"></div>
        <div class="line left" style="left: 0;"></div>
        <div class="line right" style="right: 0;"></div>
    {/if}

    <DotPopout />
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
        background-image: repeating-linear-gradient(
            45deg,
            red,
            transparent 10px
        );
    }

    .left,
    .right {
        top: 50%;
        background-image: repeating-linear-gradient(
            45deg,
            blue,
            blue 10px,
            transparent 10px,
            transparent 20px
        );
    }

    .top {
        transform: translateX(-50%);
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
        z-index: -1;
    }
</style>
