<script lang="ts">
    // Make 100x100 pixel ruler
    import { onMount } from 'svelte';

    // Add the Tailwind CSS styles to the head of the document (kept from original)
    onMount(() => {
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = "../src/app.postcss";
        document.head.appendChild(link);
    });
</script>

<style>
    
    /* Centering container for the ruler (component-scoped) */
    .ruler-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
    }

    /* 100x100px grid with visible thin lines between cells using repeating background gradients.
       Change background-size to control cell size, and the rgba color / 1px to control line color/thickness. */
    #grid {
        width: 100px;
        height: 100px;
        /* Draw vertical and horizontal lines */
        background-image:
            linear-gradient(to right, rgb(255, 255, 255) 1px, transparent 1px),
            linear-gradient(to bottom, rgb(255, 255, 255) 1px, transparent 1px);
        /* 10 columns × 10 rows => cell size 10px */
        background-size: 10px 10px;
        border-bottom: 1px solid #ffffff;
        border-right: 1px solid #ffffff;
        box-sizing: border-box;
    }
</style>

<div class="flex items-center justify-center {$$props.class}">
    <div class="ruler-container">
        <div id="grid" aria-hidden="true"></div>
    </div>
</div>
