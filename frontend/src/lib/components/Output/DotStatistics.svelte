<script lang="ts">

    import { dotProperties } from "$lib/stores/dotTestStore";
    import Icon from "@iconify/svelte";
    import { onMount } from "svelte";
    import { writable, type Writable } from "svelte/store";


    const dotSize: Writable<number> = writable(0);
    const remainingTime: Writable<number> = writable(0);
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
                $dotSize = event.data.size
            }
        }

        window.addEventListener('message', messageHandler)

        return () => {
            window.removeEventListener('message', messageHandler)
        }
    })
</script>


<div class="w-full">
    <h1 class="text-2xl font-semibold mb-2">
        Trial Information
    </h1>

    <div class="grid grid-cols-3 justify-center items-center">

        <!-- Colour -->
        <div class="flex flex-col justify-center items-center">
            <span class="badge-icon variant-filled w-20 h-20">
                <Icon icon="mdi:paint-outline" class="w-full h-full" />
            </span>
            <p class="text-center">Dot Colour</p>
            <p class="text-center">{$dotProperties.colour}</p>
        </div>

        <!-- Radius -->
        <!-- <div class="flex flex-col justify-center items-center">
            <span class="badge-icon variant-filled w-20 h-20">
                <Icon icon="mdi:circle-outline" class="w-full h-full" />
            </span>
            <p class="text-center">Dot Radius</p>
            <p class="text-center">{$dotProperties.radius}</p>
        </div> -->

        <!-- Remaining Time -->
        <div class="flex flex-col justify-center items-center">
            <span class="badge-icon variant-filled w-20 h-20">
                <Icon icon="mdi:clock" class="w-full h-full" />
            </span>
            <p class="text-center">{remainingTimeCaption}</p>
            <p class="text-center">{$remainingTime}</p>
        </div>

        <!-- Dot Size -->
        <div class="flex flex-col justify-center items-center">
            <span class="badge-icon variant-filled w-20 h-20">
                <Icon icon="mdi:arrow-split-vertical" class="w-full h-full" />
            </span>
            <p class="text-center">Diameter (px)</p>
            <p class="text-center">{$dotSize}</p>
        </div>


        <!-- X Coordinate -->
        <!-- <div class="flex flex-col justify-center items-center">
            <span class="badge-icon variant-filled w-20 h-20">
                <Icon icon="mdi:axis-x-arrow" class="w-2/3 h-2/3" />
            </span>
            <p class="text-center">X</p>
            <p class="text-center">{Math.round($dotProperties.position.x * 100) / 100}</p>
        </div> -->

        <!-- Y Coordinate -->
        <!-- <div class="flex flex-col justify-center items-center">
            <span class="badge-icon variant-filled w-20 h-20">
                <Icon icon="mdi:axis-y-arrow" class="w-2/3 h-2/3" />
            </span>
            <p class="text-center">Y</p>
            <p class="text-center">{Math.round($dotProperties.position.y * 100) / 100}</p>
        </div> -->
    </div>
</div>