<script lang="ts">
    import { recordingCommand, recordingStatus } from "$lib/stores/statusStore";
    

    // Button handlers
    const record = () => {
        console.log("Record");

        // Let RecordingSetup prepare the recording metadata before starting it.
        if ($recordingStatus === "recording") {
            $recordingCommand = "stop";
        } else {
            $recordingCommand = "start";
        }
    }

</script>


<div class="w-full flex flex-row">
    <!-- Popout Button -->
    <button type="button" class="btn variant-filled w-full" on:click={record}>
        {#if $recordingStatus === "recording"}
            Stop Recording
        {:else}
            Start Recording
        {/if}
    </button>
</div>
