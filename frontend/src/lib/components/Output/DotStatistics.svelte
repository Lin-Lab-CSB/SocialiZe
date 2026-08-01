<script lang="ts">

    import { onMount } from "svelte";
    import { recordingCommand, recordingStatus } from "$lib/stores/statusStore";

    type RecState = "idle" | "delay" | "recording" | "done";

    let state: RecState = "idle";
    let elapsed = 0;
    let delayLeft = 0;
    let totalDuration = 0;
    let activeTicker: ReturnType<typeof setInterval> | null = null;
    let activeCountdown: ReturnType<typeof setInterval> | null = null;

    function fmt(s: number): string {
        const m = Math.floor(s / 60);
        const sec = s % 60;
        return `${m}:${String(sec).padStart(2, "0")}`;
    }

    function clearTimers(): void {
        if (activeTicker)   { clearInterval(activeTicker);   activeTicker   = null; }
        if (activeCountdown){ clearInterval(activeCountdown); activeCountdown = null; }
    }

    function startActivePhase(duration: number): void {
        state = "recording";
        elapsed = 0;
        activeTicker = setInterval(() => {
            elapsed += 1;
            if (elapsed >= duration) {
                clearTimers();
                elapsed = duration;
                state = "done";
            }
        }, 1000);
    }

    // Reset to idle when recording is stopped externally (e.g. STOP_REC)
    $: if ($recordingStatus === "stopped" && (state === "recording" || state === "delay")) {
        clearTimers();
        state = "idle";
    }

    function handleDotClick(): void {
        if (state === "idle" || state === "done") {
            $recordingCommand = "start";
        } else if (state === "recording" || state === "delay") {
            clearTimers();
            state = "idle";
            $recordingCommand = "stop";
        }
    }

    onMount(() => {
        const messageHandler = (event: MessageEvent) => {
            if (event.data.type === "SYNC_DUR") {
                const duration: number = event.data.duration;
                const delay: number = event.data.delay;
                clearTimers();
                totalDuration = duration;
                elapsed = 0;
                if (delay > 0) {
                    state = "delay";
                    delayLeft = delay;
                    activeCountdown = setInterval(() => {
                        delayLeft -= 1;
                        if (delayLeft <= 0) {
                            clearInterval(activeCountdown!);
                            activeCountdown = null;
                            startActivePhase(duration);
                        }
                    }, 1000);
                } else {
                    startActivePhase(duration);
                }
            }
        };
        window.addEventListener("message", messageHandler);
        return () => window.removeEventListener("message", messageHandler);
    });
</script>

<div class="w-full">
    <div class="flex items-center gap-3 px-4 py-3 rounded-xl border border-surface-300-600-token bg-surface-100-800-token">

        <!-- Red dot record button -->
        <button
            type="button"
            class="relative flex h-8 w-8 shrink-0 items-center justify-center rounded-full focus:outline-none focus-visible:ring-2 focus-visible:ring-red-500
                {state === 'delay' ? 'cursor-not-allowed opacity-70' : 'cursor-pointer'}"
            title={state === 'recording' || state === 'delay' ? 'Stop recording' : 'Start recording'}
            on:click={handleDotClick}
        >
            {#if state === "recording"}
                <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-60"></span>
                <span class="relative inline-flex rounded-full h-8 w-8 bg-red-600 shadow-lg shadow-red-500/50"></span>
            {:else if state === "delay"}
                <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-60"></span>
                <span class="relative inline-flex rounded-full h-8 w-8 bg-amber-500"></span>
            {:else if state === "done"}
                <span class="relative inline-flex rounded-full h-8 w-8 bg-surface-400 items-center justify-center">
                    <svg class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="3">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
                    </svg>
                </span>
            {:else}
                <!-- idle: hollow red circle inviting the user to press record -->
                <span class="relative inline-flex rounded-full h-8 w-8 border-2 border-red-500 bg-transparent hover:bg-red-500/10 transition-colors"></span>
            {/if}
        </button>

        <!-- State label -->
        <span class="text-sm font-semibold uppercase tracking-widest shrink-0 w-16
            {state === 'recording' ? 'text-red-500'
            : state === 'delay'     ? 'text-amber-500'
            : state === 'done'      ? 'text-surface-400'
            :                         'text-surface-400'}">
            {state === "recording" ? "REC"
            : state === "delay"    ? "WAIT"
            : state === "done"     ? "DONE"
            :                        "IDLE"}
        </span>

        <!-- Time display: elapsed / total when recording, pre-filled total when idle -->
        <span class="ml-auto font-mono text-xl tabular-nums">
            {#if state === "recording"}
                <span class="text-red-400">{fmt(elapsed)}</span><span class="text-surface-400 text-base"> / {fmt(totalDuration)}</span>
            {:else if state === "delay"}
                <span class="text-amber-400">{delayLeft}s</span><span class="text-surface-400 text-base"> delay</span>
            {:else if state === "done"}
                <span class="text-surface-400">{fmt(totalDuration)} / {fmt(totalDuration)}</span>
            {:else if totalDuration > 0}
                <span class="text-surface-400">0:00 / {fmt(totalDuration)}</span>
            {:else}
                <span class="text-surface-400">—</span>
            {/if}
        </span>

    </div>
</div>