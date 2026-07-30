<script lang="ts">

    import { dotProperties } from "$lib/stores/dotTestStore";
    import { onMount } from "svelte";
    import { writable, type Writable } from "svelte/store";


    const remainingTime: Writable<number> = writable(0);
    let isActive = false;
    let isDelay  = false;
    $: isActive = remainingTimeCaption === "Active";
    $: isDelay  = remainingTimeCaption === "Delay";
    const timeCaption: string[] = [
        "Delay",
        "Active",
        "Inactive"
    ]
    let remainingTimeCaption: string = "Inactive";

    onMount(() => {
        const messageHandler = (event: MessageEvent) => {
            if (event.data.type === "SYNC_DUR") {
                console.log(event.data);

                const duration: number = event.data.duration;
                const delay: number = event.data.delay;

                // Set the caption
                remainingTimeCaption = timeCaption[0];

                // Start the delay countdown
                $remainingTime = delay;
                let countdown = setInterval(() => {
                    if ($remainingTime > 0) {
                        $remainingTime -= 1;
                    } else {
                        clearInterval(countdown);

                        // Once the delay is over, start the duration countdown
                        $remainingTime = duration;
                        remainingTimeCaption = timeCaption[1];
                        countdown = setInterval(() => {
                            if ($remainingTime > 0) {
                                $remainingTime -= 1;
                            } else {
                                clearInterval(countdown);
                                remainingTimeCaption = timeCaption[2];
                            }
                        }, 1000);
                    }
                }, 1000);
            } else if (event.data.type === "DOT_SIZE") {
                // DOT_SIZE messages ignored — field removed
            }
        }

        window.addEventListener('message', messageHandler)

        return () => {
            window.removeEventListener('message', messageHandler)
        }
    })
</script>


<div class="w-full">
    <div class="flex items-center gap-3 px-4 py-3 rounded-xl border border-surface-300-600-token bg-surface-100-800-token">
        <!-- Pulsing status dot -->
        <span class="relative flex h-3 w-3 shrink-0">
            {#if isActive}
                <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                <span class="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
            {:else if isDelay}
                <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75"></span>
                <span class="relative inline-flex rounded-full h-3 w-3 bg-amber-500"></span>
            {:else}
                <span class="relative inline-flex rounded-full h-3 w-3 bg-surface-400"></span>
            {/if}
        </span>

        <!-- Label -->
        <span class="text-sm font-semibold uppercase tracking-wide w-20 shrink-0
            {isActive ? 'text-red-500' : isDelay ? 'text-amber-500' : 'text-surface-400'}">
            {remainingTimeCaption}
        </span>

        <!-- Countdown -->
        <span class="ml-auto font-mono text-2xl tabular-nums">
            {#if isActive || isDelay}
                {$remainingTime}s
            {:else}
                —
            {/if}
        </span>
    </div>
</div>