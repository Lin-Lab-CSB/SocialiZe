<script lang="ts">
    import { onMount } from "svelte";
    import { type Writable, writable } from "svelte/store";
    import { API_BASE_URL } from "$lib/utils/api";

    // Stores
    let invisible: Writable<boolean> = writable(false);
    let duration: Writable<number> = writable(0);
    export let filename: string | null = "";
    let remainingTime: Writable<number> = writable(0);    

    /**
     * Closes the current window and sends the position data to the opener
     * window. If the opener window is closed or doesn't exist, the function
     * does nothing.
     *
     * @returns {void}
     */
    function closeWindow(): void {
        // Close the current window
        window.close();
    }

    onMount(() => {
        // Add the Tailwind CSS styles to the head of the document
        const link = document.createElement("link");
        link.rel = "stylesheet";
        link.href = "../src/app.postcss";
        document.head.appendChild(link);

        // 
        console.log("🚀 ~ file: VideoPopout.svelte:10 ~ filename:", filename)

        

        window.addEventListener("message", (event) => {
            if (event.data.type === "START_REC") {
                // Set the recording duration
                const duration = event.data.duration;
                $duration = duration;

                // Set the recording filename
                // const recFilename = event.data.filename;
                // console.log(recFilename);
                // filename = recFilename;
            }
        });
    });

    function onKeydown(event: { key: string }) {
        if (event.key === "q") {
            closeWindow();
        } else if (event.key === "h") {
            $invisible = !$invisible;
        }
    }
</script>

<svelte:window on:keydown={onKeydown} />

<div class="flex items-center justify-center {$$props.class}">
    <!-- Video -->
    <div class="border rounded-full w-screen h-screen z-10 border-red-500">
        <div class="w-full h-full relative -z-10">
            <video
                class="w-full h-full -z-10 object-cover rounded-full"
                autoplay
                muted
                loop
                width="100%"
                src={`${API_BASE_URL}/uploads/${filename ? encodeURIComponent(filename) : ""}`}
            >

            </video>
        </div>
    </div>

    <!-- Top Right Text -->
    <div class="fixed top-0 right-0 m-1 z-50 flex">
        <div class="flex flex-col">
            <!-- <div class="flex flex-row">
                <p class="text-white text-sm font-bold">{$filename}</p>
            </div> -->
            <div class="flex flex-row">
                <p class="text-white text-sm font-bold">{$remainingTime} s</p>
            </div>
        </div>
    </div>
</div>
