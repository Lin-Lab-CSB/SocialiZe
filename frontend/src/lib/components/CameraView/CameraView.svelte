<script lang="ts">
    import { onMount } from "svelte";
    import {
        recordingStatus,
        trackingDotSizePercent,
    } from "$lib/stores/statusStore";
    import { popoutWindow } from "$lib/stores/popoutStore";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import { unitProperties } from "$lib/stores/unitStore";
    import {camChoice} from "$lib/stores/cameraStore";
    import { positionData } from "$lib/stores/loggingStore";
    import { API_BASE_URL, WS_BASE_URL } from "$lib/utils/api";

    let videoStreamUrl: string = "";
    let ws: WebSocket;
    let trackingVisible = false;
    let frameWidth = 1920;
    let frameHeight = 1200;
    const TRACKING_DOT_MAX_DIAMETER_PX = 25;
    let trackingDotDiameterPx = 20;
    let cameraSwitchToken = 0;
    let cameraError = "";
    let pendingStart = false;
    let stimulusSyncTimer: ReturnType<typeof setInterval> | undefined;
    let stimulusUpdateChannel: BroadcastChannel | undefined;

    /**
     * Establishes a WebSocket connection and sets up event listeners.
     */
    async function setupWebSocket() {
        ws = new WebSocket(`${WS_BASE_URL}/ws/camera-feed`);

        ws.onopen = () => {
            console.log("WebSocket connection established");
            if (pendingStart || $recordingStatus === "recording") {
                pendingStart = false;
                sendStartMessage();
            }
        };

        ws.onmessage = (event) => {
            if (event.data instanceof Blob) {
                handleBlobMessage(event.data);
            } else {
                handleOtherMessage(event.data);
            }
        };

        ws.onerror = (error) => {
            console.error("WebSocket error:", error);
        };

        ws.onclose = () => {
            console.log("WebSocket connection closed");
        };
    }

    /**
     * Handles Blob messages received from the WebSocket.
     * @param {Blob} data - The Blob data received from the WebSocket.
     */
    function handleBlobMessage(data: Blob) {
        if (videoStreamUrl) {
            URL.revokeObjectURL(videoStreamUrl);
        }
        videoStreamUrl = URL.createObjectURL(data);
    }

    /**
     * Handles other messages received from the WebSocket.
     * @param {string} data - The message data received from the WebSocket.
     */
    function handleOtherMessage(data: string) {
        try {
            const payload = JSON.parse(data);
            if (payload.type === "tracking") {
                frameWidth = payload.frame_width ?? frameWidth;
                frameHeight = payload.frame_height ?? frameHeight;
                $positionData = {
                    x: payload.x,
                    y: payload.y,
                    angle: 0,
                    timestamp: payload.time_s,
                };
                trackingVisible = Number.isFinite(payload.x) && Number.isFinite(payload.y);
                return;
            }
        } catch {
            console.log("Received message:", data);
        }
    }

    /**
     * Closes the WebSocket connection and cleans up resources.
     */
    function cleanupWebSocket() {
        stopStimulusSync();
        if (!ws){ return };
        ws.close();
        if (videoStreamUrl) {
            URL.revokeObjectURL(videoStreamUrl);
            videoStreamUrl = "";
        }
        trackingVisible = false;
        $positionData = { x: 0, y: 0, angle: 0, timestamp: 0 };
    }

    function sendStimulusPosition(): void {
        if (!ws || ws.readyState !== WebSocket.OPEN || $recordingStatus !== "recording") {
            return;
        }

        const storageKey = $dotProperties.trajectory_filename
            ? "fileDotSyncData"
            : "manualDotSyncData";
        const storedData = localStorage.getItem(storageKey);
        if (!storedData) {
            return;
        }

        try {
            const stimulus = JSON.parse(storedData);
            const x = Number(stimulus.x);
            const y = Number(stimulus.y);
            if (Number.isFinite(x) && Number.isFinite(y)) {
                ws.send(JSON.stringify({
                    command: "stimulus_position",
                    x,
                    y,
                    timestamp_ms: Number(stimulus.timestampMs),
                    elapsed_s: Number(stimulus.elapsedSeconds),
                    requested_speed_px_s: Number(stimulus.requestedSpeedPxPerSecond),
                    requested_interval_s: Number(stimulus.requestedIntervalSeconds),
                }));
            }
        } catch {
            // Ignore incomplete localStorage updates while the stimulus starts.
        }
    }

    function startStimulusSync(): void {
        stopStimulusSync();
        sendStimulusPosition();
        const recordingFps = Math.max(1, Number($dotProperties.test.recordingFps) || 25);
        stimulusSyncTimer = setInterval(sendStimulusPosition, 1000 / recordingFps);
    }

    function stopStimulusSync(): void {
        if (stimulusSyncTimer) {
            clearInterval(stimulusSyncTimer);
            stimulusSyncTimer = undefined;
        }
    }

    $: {
        const safePercent = Math.max(20, Math.min(100, Number($trackingDotSizePercent) || 80));
        trackingDotDiameterPx = (safePercent / 100) * TRACKING_DOT_MAX_DIAMETER_PX;
    }

    /**
     * Sends a start message to the backend when recordingStatus is set to "recording".
     */
    function sendStartMessage() {
        if (ws && ws.readyState === WebSocket.OPEN) {
            let filename: string = $dotProperties.test.filename;
            let duration: number = $dotProperties.test.duration;
            let destination: string = $dotProperties.test.destination;
            let recordingFps: number = Number($dotProperties.test.recordingFps) || 25;
            const trackingDotSize = Math.max(20, Math.min(100, Number($trackingDotSizePercent) || 80));
            const stimulusConfig = {
                path: { ...$dotProperties.path },
                shape: $dotProperties.shape,
                colour: $dotProperties.colour,
                opacity: $dotProperties.opacity,
                widthPx: $dotProperties.width,
                heightPx: $dotProperties.height,
                radiusPx: $dotProperties.radius,
                calibration: { ...$unitProperties },
            };

            ws.send(JSON.stringify({
                command: "start",
                recording_name: filename,
                duration: duration,
                recording_directory: destination,
                recording_fps: recordingFps,
                tracking_dot_size_percent: trackingDotSize,
                stimulus_config: stimulusConfig,
            }));
            startStimulusSync();
            pendingStart = false;

            // Post a message to the popout window of the filename and duration
            // if ($popoutWindow) {
            //     $popoutWindow.postMessage({
            //         type: "START_REC",
            //         filename: filename,
            //         duration: duration,
            //     });
            // }
        } else {
            // Queue the start command so it is sent automatically once websocket connects.
            pendingStart = true;
            console.warn("WebSocket not open yet; recording start queued.");
        }
    }

    /**
     * Sends a stop message to the backend when recordingStatus is set to "stopped".
     */
    function sendStopMessage() {
        pendingStart = false;
        stopStimulusSync();
        if (ws && ws.readyState === WebSocket.OPEN) {
            console.log("Sending 'stop' message");
            ws.send(JSON.stringify({ command: "stop" }));
        }
        trackingVisible = false;
    }

    // onMount(() => {
    //     // Wait for backend camera readiness before opening websocket
    //     (async () => {
    //         const ready = await waitForCameraReady(20000, 500); // 20s timeout
    //         if (!ready) {
    //             console.warn('Camera not ready after timeout — attempting websocket anyway');
    //         }
    //         await setupWebSocket();
    //     })();

    //     // Cleanup function when the component is unmounted
    //     return cleanupWebSocket;
    // });

    /**
     * Poll the backend readiness endpoint until camera is set or timeout.
     * @param timeoutMs total milliseconds to wait
     * @param intervalMs poll interval
     * @returns {Promise<boolean>} true if ready, false on timeout
     */
    async function waitForCameraReady(timeoutMs = 10000, intervalMs = 250) {
        const start = Date.now();
        const url = `${API_BASE_URL}/api/camera/camera-ready`;
        while (Date.now() - start < timeoutMs) {
            try {
                const r = await fetch(url);
                if (r.ok) {
                    const j = await r.json();
                    if (j && j.ready) return true;
                }
            } catch (e) {
                // ignore network errors and retry
                console.log("Camera not ready yet, retrying...");
            }
            await new Promise((res) => setTimeout(res, intervalMs));
        }
        return false;
    }

    /**
     * Poll the backend readiness endpoint until camera is set or timeout.
     * @param timeoutMs total milliseconds to wait
     * @param intervalMs poll interval
     * @returns {Promise<boolean>} true if ready, false on timeout
     */
    async function setCameraSource(device: string): Promise<void> {
        console.log(`camChoice (calling set endpoint): ${device}`);
        const response = await fetch(`${API_BASE_URL}/api/camera/set`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",

            },
            body: JSON.stringify({ device }),
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(data.message ?? `Failed to set camera source (HTTP ${response.status})`);
        }
    }

    /**
     * Poll the backend readiness endpoint until camera is set or timeout.
     * @param timeoutMs total milliseconds to wait
     * @param intervalMs poll interval
     * @returns {Promise<boolean>} true if ready, false on timeout
     */
    async function closeCameraSource(): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/api/camera/close`, {
            method: "POST",
        });

        if (!response.ok) {
            throw new Error(`Failed to close camera source (HTTP ${response.status})`);
        }
    }


    $: {
        if ($recordingStatus === "recording") {
            sendStartMessage();
        } else if ($recordingStatus === "stopped") {
            sendStopMessage();
        }
    }

    $: if ($camChoice !== "-1") {
        // Wait for backend camera readiness before opening websocket
        (async () => {
            const currentToken = ++cameraSwitchToken;
            const selectedDevice = $camChoice;

            cleanupWebSocket();
            cameraError = "";

            try {
                await closeCameraSource();
            } catch (error) {
                console.warn("Camera close before switch failed:", error);
            }

            try {
                await setCameraSource(selectedDevice);
            } catch (error) {
                console.error("Camera source set failed:", error);
                cameraError = error instanceof Error ? error.message : "Failed to set camera source";
                return;
            }

            if (currentToken !== cameraSwitchToken) {
                return;
            }

            const ready = await waitForCameraReady(20000, 500); // 20s timeout
            if (!ready) {
                console.warn("Camera not ready after timeout; websocket will still try to connect.");
            }

            if (currentToken !== cameraSwitchToken) {
                return;
            }

            await setupWebSocket();
        })();

    }

    onMount(() => {
        if (typeof BroadcastChannel !== "undefined") {
            stimulusUpdateChannel = new BroadcastChannel("socialize-stimulus-presentation");
            stimulusUpdateChannel.onmessage = (event: MessageEvent<{ type?: string }>) => {
                if (event.data.type === "stimulus-update") {
                    sendStimulusPosition();
                }
            };
        }

        return () => {
            stimulusUpdateChannel?.close();
            cleanupWebSocket();
        };
    });
</script>

<div class="w-full h-auto flex items-center justify-center {$$props.class}">
    {#if $camChoice === "-1"}
        <div class="w-full h-full flex items-center justify-center aspect-square">
            <p class="text-surface-400 text-sm">Please select a camera source</p>
        </div>
    {:else if cameraError}
        <div class="w-full h-full flex items-center justify-center aspect-square px-4 text-center">
            <p class="text-surface-400 text-sm">{cameraError}</p>
        </div>
    {:else}
        {#if videoStreamUrl}
            <div class="relative w-full max-w-5xl">
                <img src={videoStreamUrl} alt="Camera feed" class="block w-full h-auto" />
                {#if trackingVisible && $recordingStatus === "recording"}
                    <div
                        class="pointer-events-none absolute z-10 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white bg-red-500 shadow-lg"
                        style={`left: ${(Math.max(0, Math.min(1, $positionData.x / frameWidth))) * 100}%; top: ${(Math.max(0, Math.min(1, $positionData.y / frameHeight))) * 100}%; width: ${trackingDotDiameterPx}px; height: ${trackingDotDiameterPx}px;`}
                    />
                {/if}
            </div>
        {:else}
            <div class="w-full h-full flex items-center justify-center aspect-square">
                <p class="text-surface-400 text-sm">Loading camera feed...</p>
            </div>
        {/if}
    {/if}
</div>
