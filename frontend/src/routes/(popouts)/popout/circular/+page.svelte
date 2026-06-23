<script lang="ts">
    import { page } from "$app/stores";
	import CircularPopout from "$lib/components/Popout/CircularPopout.svelte";

    // Grab URL params
    const arenaWidth = $page.url.searchParams.get("arenaWidth");
    const arenaHeight = $page.url.searchParams.get("arenaHeight");
    const dotColour = $page.url.searchParams.get("dotColour") || "#000000";
    const dotRadius = $page.url.searchParams.get("dotRadius");
    const dotPosition = $page.url.searchParams.get("dotPosition");
    const dotAngle = $page.url.searchParams.get("dotAngle");
    const circularRadius = $page.url.searchParams.get("circularRadius");
    const circularSpeed = $page.url.searchParams.get("circularSpeed");
    const circularDirection = $page.url.searchParams.get("circularDirection");
</script>


<div class="w-screen h-screen">
    <CircularPopout
        arenaWidth={Number(arenaWidth)}
        arenaHeight={Number(arenaHeight)}
        dotColour={dotColour}
        dotRadius={Number(dotRadius)}
        dotPosition={dotPosition}
        dotAngle={Number(dotAngle)}
        circularRadius={Number(circularRadius)}
        circularSpeed={Number(circularSpeed)}
        class="w-full h-full"
    />
</div>

