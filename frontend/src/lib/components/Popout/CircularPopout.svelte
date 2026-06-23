<script lang="ts">
	import { onMount } from 'svelte';


    export let arenaWidth = 100;
    export let arenaHeight = 100;
    export let dotColour = "#000000";
    export let dotRadius = 10;
    export let dotAngle = 0;
    export let circularRadius = 50;
    export let circularSpeed = 1;

    // Set up an interval to move the dot in a circular path
    onMount(() => {

        // Add the Tailwind CSS styles to the head of the document
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = 'src/app.postcss';
        document.head.appendChild(link);

        const updateInterval = setInterval(() => {
            dotAngle = (dotAngle + circularSpeed) % 360;
        }, 16); // approximately 60 FPS

        return () => {
            clearInterval(updateInterval);
        };
    });
</script>

<div class="flex items-center justify-center {$$props.class}">
    <!-- Arena -->
    <div
        class="border rounded-full"
        style="
            width: {arenaWidth}%;
            height: {arenaHeight}%;
        "
    >
	{#if dotColour && dotRadius}
		<!-- Dot -->
        <div class="relative rounded-full"
			style="
                background-color: {dotColour};
                height: {dotRadius * 2}px;
                width: {dotRadius * 2}px;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%) translate(
                    {circularRadius * Math.cos(dotAngle)}px,
                    {circularRadius * Math.sin(dotAngle)}px
                );
                transition: transform 0.016s linear;"
		></div>
	{/if}
    </div>
</div>
