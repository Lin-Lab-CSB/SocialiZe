<script lang="ts">
    import { camChoice, camOptions } from "$lib/stores/cameraStore";
    import { onMount } from "svelte";

    const API_BASE_URL = "http://127.0.0.1:8000";
    
    // function update_selection(options: Array<number>) {
    //     var select = document.getElementById("camChoice");

    //     for(var i = 0; i < options.length; i++) {
    //         var opt = options[i];
    //         var el = document.createElement("option");
    //         el.textContent = `OpenCV Camera ${opt}`;
    //         el.value = String(opt + 1);
    //         select.appendChild(el); 
    //     }
    // }

    /**
     * Poll the backend readiness endpoint until camera is set or timeout.
     * @param timeoutMs total milliseconds to wait
     * @param intervalMs poll interval
     * @returns Promise<Array<number>
     */
    async function getSources(timeoutMs = 10000, intervalMs = 250): Promise<Array<number>> {
        console.log("Fetching camera sources from backend...");
        try {
            const r = await fetch(`${API_BASE_URL}/api/camera/get-cv-cameras`);
            if (r.ok) {
                const j = await r.json();
                if (j) return j.response;
            }
            } catch (e) {
                // ignore network errors and retry
            }
            await new Promise((res) => setTimeout(res, intervalMs));
            return [];
    }

    onMount(async () => {

        const loadingDiv = document.getElementById("cam-loading");
        const dropdownDiv = document.getElementById("cam-dropdown");

        // camera source detection has not been done yet
        if ($camOptions.length == 0) {
            $camOptions = await getSources();
        }
        
        // replace the loading placeholder with the dropdown
        loadingDiv.style.display = "none";
        dropdownDiv.style.display = "flex";
    });
    
</script>

<div class="flex flex-col w-full rounded-xl items-center {$$props.class}">
    <!-- Loading placeholder indicator -->
    <div id="cam-loading" class="flex flex-col px-2 pb-2 justify-center w-full" >
        <label for="placeholder">Searching for camera sources...</label>
        <div id="placeholder" class="placeholder animate-pulse flex-col px-2 pb-2 justify-center w-full" style="height: 40px"> </div>
    </div>

    <!-- Camera selection dropdown -->
    <div id="cam-dropdown" class="flex flex-col px-2 pb-2 justify-center w-full" style="display: none">
        <label for="camChoice">Choose a camera source...</label>
        <select name="camChoice" id="camChoice" class="select"
                bind:value={$camChoice}>
            <option value="-2">Dummy (Test Source)</option>
            <option value="1">Webcam (OpenCV Camera 0)</option>
            <option value="0">PySpin Camera</option>
            {#each $camOptions.filter((opt) => opt !== 0) as opt (opt)}
                <option value={String(opt + 1)}>OpenCV Camera {opt}</option>
            {/each}
        </select>
    </div>
</div>
