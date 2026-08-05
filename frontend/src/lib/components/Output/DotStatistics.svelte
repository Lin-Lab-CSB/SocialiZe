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
        if ($recordingStatus !== "recording") {
            $recordingCommand = "start";
        } else {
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

        <!-- Record control: explicit text + indicator for clear affordance -->
        <button
            type="button"
            class="group inline-flex items-center gap-3 rounded-full border px-2 py-1 focus:outline-none focus-visible:ring-2 focus-visible:ring-red-500
                {state === 'recording'
                    ? 'border-red-500/60 bg-red-500/10'
                    : state === 'delay'
                        ? 'border-amber-500/60 bg-amber-500/10 opacity-80'
                        : 'border-surface-300-600-token hover:border-red-500/60 hover:bg-red-500/5'}"
            title={state === 'recording' || state === 'delay' ? 'Stop recording' : 'Start recording'}
            aria-label={state === 'recording' || state === 'delay' ? 'Stop recording' : 'Start recording'}
            on:click={handleDotClick}
        >
            <span class="relative flex h-8 w-8 shrink-0 items-center justify-center rounded-full">
            {#if state === "recording"}
                <span class="animate-ping absolute inline-flex h-8 w-8 rounded-full bg-red-400 opacity-60"></span>
                <span class="relative inline-flex rounded-full h-8 w-8 bg-red-600 shadow-lg shadow-red-500/50"></span>
            {:else if state === "delay"}
                <span class="animate-ping absolute inline-flex h-8 w-8 rounded-full bg-amber-400 opacity-60"></span>
                <span class="relative inline-flex rounded-full h-8 w-8 bg-amber-500"></span>
            {:else if state === "done"}
                <span class="relative inline-flex rounded-full h-8 w-8 bg-surface-400 items-center justify-center">
                    <svg class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="3">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
                    </svg>
                </span>
            {:else}
                <!-- idle: filled red circle (standard record affordance) -->
                <span class="relative inline-flex rounded-full h-8 w-8 bg-red-500 shadow-md shadow-red-500/40 hover:bg-red-600 transition-colors"></span>
            {/if}
            </span>

            <span class="pr-2 text-sm font-semibold tracking-wide uppercase
                {state === 'recording'
                    ? 'text-red-400'
                    : state === 'delay'
                        ? 'text-amber-400'
                        : 'text-surface-700-200-token group-hover:text-red-400'}">
                {state === "recording" || state === "delay" ? "Stop Recording" : "Start Recording"}
            </span>
        </button>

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