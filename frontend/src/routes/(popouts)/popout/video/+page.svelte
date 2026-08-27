<script lang="ts">
    import { page } from "$app/stores";
    import VideoPopout from "$lib/components/Popout/VideoPopout.svelte";
    import { onMount } from "svelte";
    import { writable, type Writable } from "svelte/store";

    // const filename = $page.url.searchParams.get("filename");
    const filename: Writable<string | null> = writable($page.url.searchParams.get("filename"));

    onMount(() => {
        console.log("Mounted");
        console.log($filename);
    });
</script>

<VideoPopout filename={$filename} />
