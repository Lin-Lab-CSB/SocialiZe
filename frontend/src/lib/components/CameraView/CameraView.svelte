<script lang="ts">
    import { onMount } from "svelte";
    import { recordingStatus } from "$lib/stores/statusStore";
    import { popoutWindow } from "$lib/stores/popoutStore";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import {camChoice} from "$lib/stores/cameraStore";
    import { positionData } from "$lib/stores/loggingStore";

    let videoStreamUrl: string = "";
    let ws: WebSocket;
    let trackingVisible = false;
    let frameWidth = 1920;
    let frameHeight = 1200;

    /**
     * Establishes a WebSocket connection and sets up event listeners.
     */
    async function setupWebSocket() {
        ws = new WebSocket("ws://localhost:8000/ws/camera-feed");

        ws.onopen = () => {
            console.log("WebSocket connection established");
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
        if (!ws){ return };
        ws.close();
        if (videoStreamUrl) {
            URL.revokeObjectURL(videoStreamUrl);
        }
        trackingVisible = false;
        $positionData = { x: 0, y: 0, angle: 0, timestamp: 0 };
    }

    /**
     * Sends a start message to the backend when recordingStatus is set to "recording".
     */
    function sendStartMessage() {
        if (ws && ws.readyState === WebSocket.OPEN) {
            let filename: string = $dotProperties.test.filename;
            let duration: number = $dotProperties.test.duration;
            let destination: string = $dotProperties.test.destination;

            ws.send(JSON.stringify({ command: "start", filename: filename, duration: duration, destination: destination }));

            // Post a message to the popout window of the filename and duration
            // if ($popoutWindow) {
            //     $popoutWindow.postMessage({
            //         type: "START_REC",
            //         filename: filename,
            //         duration: duration,
            //     });
            // }
        } else {
            console.error("WebSocket is not open. Try running the backend using `uvicorn main:app --reload`.");
        }
    }

    /**
     * Sends a stop message to the backend when recordingStatus is set to "stopped".
     */
    function sendStopMessage() {
        if (ws && ws.readyState === WebSocket.OPEN) {
            console.log("Sending 'stop' message");
            ws.send(JSON.stringify({ command: "stop" }));
        }
        trackingVisible = false;
    }

    /**
     * Handles the upload of a file.
     * 
     * @param file - The file to be uploaded, either as a string or a Blob.
     * @returns A Promise that resolves to an object containing the filename, filesize, and number of lines in the uploaded file.
     */
    export const handleFileUpload = async (file: string | Blob): Promise<{
        filename: string;
        filesize: number;
        numLines: number;
    }> => {

        const response = await fetch("http://localhost:8000/api/cam_status", {
            method: "POST"
        });

        if (response.ok) {
            console.log("Camera ");

            // Use the response to get the file path.
            const r = await response.json();

            // Get the file path
            const filepath = `http://localhost:8000${r.filepath}`;

            // Get the raw name
            const rawName = r.raw_filename;

            // Get the file size
            const filesize = r.filesize;

            // Get the number of lines in the CSV file.
            const numLines = r.num_lines;

            // Set dotProperties.test.file to the raw filename.
            dotProperties.update((n) => {
                n.test.filename = rawName;
                return n;
            });

            return {
                filename: rawName,
                filesize: filesize,
                numLines: numLines,
            }
        } else {
            console.error("File upload failed");
        }

        return {
            filename: "",
            filesize: 0,
            numLines: 0,
        };

    };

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
        const url = 'http://localhost:8000/api/camera/camera-ready';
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
    function setCameraSource(): void {
        console.log(`camChoice (calling set enpoint): ${$camChoice}`)
        // set new camera source
        fetch("http://localhost:8000/api/camera/set", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",

            },
            body: JSON.stringify({device: $camChoice}),
        })
        .then((response) => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
        })
        .catch((error) => {
            console.error(
                "There was a problem with camera setting: ",
                error,
            );
        });
        };

    /**
     * Poll the backend readiness endpoint until camera is set or timeout.
     * @param timeoutMs total milliseconds to wait
     * @param intervalMs poll interval
     * @returns {Promise<boolean>} true if ready, false on timeout
     */
    function closeCameraSource(): void {
        // close potential existing camera feed
        fetch("http://localhost:8000/api/camera/close", {
            method: "POST",
            // headers: {
            //     "Content-Type": "application/json",
            // },
            // body: JSON.stringify({"device": Number(e.target.value)}),
        })
        .then((response) => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
        })
        .catch((error) => {
            console.error(
                "There was a problem with camera closing: ",
                error,
            );
        });
    };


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
            closeCameraSource();
            cleanupWebSocket();  // Clean up any existing connection
            setCameraSource();
            
            const ready = await waitForCameraReady(20000, 500); // 20s timeout
            if (!ready) {
                console.warn('Camera not ready after timeout — attempting websocket anyway');
            }
            await setupWebSocket();
        })();

    }

    onMount(() => {
        // Cleanup function when the component is unmounted
        return cleanupWebSocket;
    });
</script>

<div class="w-full h-auto flex items-center justify-center {$$props.class}">
    <div class="relative w-full max-w-5xl">
        <img src={videoStreamUrl} alt="Live Video Feed" class="block w-full h-auto" />
        {#if trackingVisible}
            <div
                class="pointer-events-none absolute z-10 h-5 w-5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white bg-red-500 shadow-lg"
                style={`left: ${(Math.max(0, Math.min(1, $positionData.x / frameWidth))) * 100}%; top: ${(Math.max(0, Math.min(1, $positionData.y / frameHeight))) * 100}%;`}
            />
        {/if}
    </div>
</div>
