<script lang="ts">
    import CameraView from "$lib/components/CameraView/CameraView.svelte";
    import PreviewPanel from "$lib/components/PreviewPanel/PreviewPanel.svelte";
    import DotSetup from "$lib/components/Setup/DotSetup.svelte";
    import PathSetup from "$lib/components/Setup/PathSetup.svelte";
    import RecordingSetup from "$lib/components/Setup/RecordingSetup.svelte";
    import UnitSetup from "$lib/components/Setup/UnitSetup.svelte";
    import CameraSetup from "$lib/components/Setup/CameraSetup.svelte";
    import Icon from "@iconify/svelte";
    import DotStatistics from "$lib/components/Output/DotStatistics.svelte";
    import {
        Accordion,
        AccordionItem,
        RadioGroup,
        RadioItem,
        SlideToggle,
    } from "@skeletonlabs/skeleton";
    import { writable, type Writable } from "svelte/store";
    import DotPreview from "$lib/components/DotPreview/DotPreview.svelte";
    import Papa from "papaparse";
    import { dotProperties } from "$lib/stores/dotTestStore";
    import FileUpload from "$lib/components/FileUpload/FileUpload.svelte";
    import ManualDotPreview from "$lib/components/DotPreview/ManualDotPreview.svelte";


    let stimulusType: string = "dot";

    let videoUpload: Writable<[string, boolean, string?, number?, string?]> =
        writable([
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ]);
    let videoPreview: HTMLVideoElement;

    let fileUpload: Writable<
        [string, boolean, string?, number?, string?, number?]
    > = writable([
        "Drag and drop a file here or click to upload.",
        false,
        undefined,
        undefined,
        undefined,
        undefined,
    ]);

    // Create a store that's a dictionary that contains the coordinates of the fish at each timepoint.
    let uploadedCoordinates: Writable<Record<string, [number, number]>> =
        writable({});

    /**
     * Handles the upload of a video file.
     * @param {string | Blob} file - The video file to be uploaded.
     * @returns {void}
     */
    const handleVideoUpload = async (file: string | Blob): Promise<void> => {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch("http://localhost:8000/api/upload", {
            method: "POST",
            body: formData,
        });

        if (response.ok) {
            console.log("File uploaded successfully");

            // Use the response to get the file path.
            const data = await response.json();
            console.log(
                "🚀 ~ file: +page.svelte:52 ~ handleVideoUpload ~ data:",
                data,
            );

            // Get the file path
            const filepath = `http://localhost:8000${data.filepath}`;

            // Get the raw name
            const rawName = data.raw_filename;
            console.log(
                "🚀 ~ file: +page.svelte:69 ~ handleVideoUpload ~ rawName:",
                rawName,
            );

            // Get the file size
            const filesize = data.filesize;

            // Set the video preview.
            videoPreview.src = filepath;

            // Set the video upload store.
            $videoUpload = [$videoUpload[0], true, filepath, filesize, rawName];
        } else {
            console.error("File upload failed");
        }
    };

    /**
     * Handle when the user uploads a CSV file of DLC data containing fish coordinates.
     * Use the parseCSVFromDLC function to parse the CSV file and store the coordinates
     * in the uploadedCoordinates store.
     */
    const handleFileUpload = async (file: string | Blob) => {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch("http://localhost:8000/api/upload", {
            method: "POST",
            body: formData,
        });

        if (response.ok) {
            console.log("File uploaded successfully");

            // Use the response to get the file path.
            const data = await response.json();

            // Get the file path
            const filepath = `http://localhost:8000${data.filepath}`;

            // Get the raw name
            const rawName = data.raw_filename;

            // Set dotProperties.test.file to the raw filename.
            $dotProperties.trajectory_filename = rawName;

            // Get the file size
            const filesize = data.filesize;

            // Get the number of lines in the CSV file.
            const numLines = data.num_lines;

            // Set the file upload store.
            $fileUpload = [
                $fileUpload[0],
                true,
                filepath,
                filesize,
                rawName,
                numLines,
            ];

            // Post a message to the PreviewPanel to tell it to load the CSV file.
            window.postMessage(
                {
                    type: "FILE",
                    file: $fileUpload,
                },
                "*",
            );

            // Parse the CSV file and store the coordinates in the uploadedCoordinates store using Papa.
            Papa.parse(filepath, {
                download: true,
                header: true,
                complete: function (results: {
                    data: Record<string, [number, number]>;
                }) {
                    console.log("Finished:", results.data);
                    uploadedCoordinates.set(results.data);
                },
            });
        } else {
            console.error("File upload failed");
        }
        
    };

    /**
     * Resets the video upload state and preview.
     * 
     * @param {Event} event The event that triggered the function.
     * @returns {void}
     */
    const resetUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        $videoUpload = [
            "Drag and drop a video here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
        ];

        // Reset the video preview.
        videoPreview.src = "";
    };

    /**
     * Resets the file upload state and sends a message to the PreviewPanel to reset.
     * 
     * @param {Event} event The event that triggered the function.
     * @returns {void}
     */
    const resetFileUpload = (event: { preventDefault: () => void; }): void => {
        event.preventDefault();
        $fileUpload = [
            "Drag and drop a file here or click to upload.",
            false,
            undefined,
            undefined,
            undefined,
            undefined,
        ];

        $dotProperties.trajectory_filename = "";

        // Post a message to the PreviewPanel to tell it to reset.
        window.postMessage(
            {
                type: "RESET",
            },
            "*",
        );
    };
</script>

<div class="grid grid-cols-3">
    <div
        class="flex flex-col overflow-y-scroll col-span-1 items-center h-screen mx-2"
    >
        <h1 class="text-4xl font-semibold px-4 py-2">Setup</h1>

        <div class="flex flex-col items-center w-full p-4">
            <Accordion>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:equal-box" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Unit Conversion</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <UnitSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:camera" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Camera Source</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <CameraSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        </div>

        <div class="flex flex-row items-center w-full mb-2 px-4">
            {#if stimulusType === "dot"}
                <Icon icon="mdi:circle" class="w-6 h-6" />
            {:else if stimulusType === "video"}
                <Icon icon="mdi:video" class="w-6 h-6" />
            {:else if stimulusType === "file"}
                <Icon icon="mdi:file" class="w-6 h-6" />
            {/if}
            <h2 class="text-2xl font-semibold ml-2">Stimulus Type</h2>
        </div>

        <RadioGroup class="flex w-full mb-2">
            <RadioItem
                bind:group={stimulusType}
                value="dot"
                class="w-full"
                name="stimulusType"
            >
                Dot
            </RadioItem>
            <RadioItem
                bind:group={stimulusType}
                value="video"
                class="w-full"
                name="stimulusType"
            >
                Video
            </RadioItem>
            <RadioItem
                bind:group={stimulusType}
                value="file"
                class="w-full"
                name="stimulusType"
            >
                File
            </RadioItem>
        </RadioGroup>
        {#if stimulusType === "dot"}
            <!-- Configure Dot Stimulus -->
            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="lets-icons:bubble" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Dot Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <DotSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="iconoir:path-arrow" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Path Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <PathSetup class="border-none p-0.5" showAll/>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:record-rec" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Recording Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <RecordingSetup
                            class="border-none p-0.5"
                            windowType={"dot"}
                        />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        {:else if stimulusType === "video"}
            <!-- Upload Video Stimulus -->
            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:video" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Video Upload</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <label
                            class="{$videoUpload[1]
                                ? 'bg-gray-800'
                                : ''} flex flex-col items-center justify-center h-64 w-full border-2 border-dashed border-gray-400 rounded-xl hover:cursor-pointer hover:bg-gray-800"
                            on:dragover={(event) => {
                                event.preventDefault();
                                $videoUpload[1] = true;

                                // Show that the file can be dropped.
                                $videoUpload[0] = "File can be dropped here!";
                            }}
                            on:drop={(event) => {
                                event.preventDefault();
                                console.log(event.dataTransfer.files[0]);
                                const file = event.dataTransfer.files[0];
                                if (file && file.type.startsWith("video/")) {
                                    handleVideoUpload(file);
                                }

                                $videoUpload[0] = "File dropped!";
                            }}
                            on:dragleave={() => {
                                $videoUpload[1] = false;

                                // Show that the file can be dropped.
                                $videoUpload[0] =
                                    "Drag and drop a video here or click to upload.";
                            }}
                        >
                            {#if $videoUpload[2]}
                                <div
                                    class="flex flex-col items-center justify-center space-y-2 m-2"
                                >
                                    <Icon icon="mdi:video" class="w-12 h-12" />
                                    <!-- Show the filename and the filesize of the video in a box -->
                                    <div
                                        class="flex flex-col items-center justify-center space-y-2"
                                    >
                                        <p class="text-gray-400">
                                            <!-- Display the filename -->
                                            {$videoUpload[2].split("/").pop()}
                                        </p>
                                        <p class="text-gray-400">
                                            {new Intl.NumberFormat("en-US", {
                                                style: "decimal",
                                            }).format(
                                                $videoUpload[3] / 1024 / 1024,
                                            )}{" "}
                                            MB
                                        </p>
                                    </div>
                                    <div class="flex flex-row w-full space-x-2">
                                        <button
                                            class="bg-red-500 hover:bg-red-700 text-white font-bold py-2 px-4 rounded w-full mb-2"
                                            on:click={resetUpload}
                                        >
                                            Reset
                                        </button>
                                    </div>
                                </div>
                            {:else}
                                <div
                                    class="flex flex-col items-center justify-center space-y-2"
                                >
                                    <Icon icon="mdi:video" class="w-12 h-12" />
                                    {#if $videoUpload[1]}
                                        <p class="text-gray-400">
                                            {$videoUpload[0]}
                                        </p>
                                    {:else}
                                        <p class="text-gray-400">
                                            {$videoUpload[0]}
                                        </p>
                                    {/if}
                                    <input
                                        type="file"
                                        accept="video/*"
                                        class="hidden"
                                        on:change={(event) => {
                                            // @ts-ignore
                                            const file = event.target.files[0];
                                            if (
                                                file &&
                                                file.type.startsWith("video/")
                                            ) {
                                                handleVideoUpload(file);
                                            }
                                        }}
                                    />
                                </div>
                            {/if}
                        </label>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:record-rec" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Recording Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <RecordingSetup
                            class="border-none p-0.5"
                            windowType={"video"}
                            videoFilename={$videoUpload[4]}
                        />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        {:else if stimulusType === "file"}
            <!-- Upload File Stimulus -->
            <Accordion>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="lets-icons:bubble" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Dot Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <DotSetup class="border-none p-0.5" />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="iconoir:path-arrow" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Path Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <PathSetup class="border-none p-0.5"/>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem open>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:file" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary">File Upload</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <FileUpload />
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="iconoir:path-arrow" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Path Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <div class="flex flex-col my-2">
                            <label for="pathHistory">Path History:</label>
                            <SlideToggle name="slide" bind:checked={$dotProperties.test.history} />
                        </div>
                    </svelte:fragment>
                </AccordionItem>
                <AccordionItem>
                    <svelte:fragment slot="lead">
                        <Icon icon="mdi:record-rec" class="w-6 h-6" />
                    </svelte:fragment>
                    <svelte:fragment slot="summary"
                        >Recording Configuration</svelte:fragment
                    >
                    <svelte:fragment slot="content">
                        <RecordingSetup
                            class="border-none p-0.5"
                            windowType={"file"}
                        />
                    </svelte:fragment>
                </AccordionItem>
            </Accordion>
        {/if}
    </div>

    <div class="flex flex-col col-span-2">
        <div class="flex-1 grid grid-cols-2 col-span-2 gap-2 -mt-2">
            <CameraView
                class="my-2 border-2 rounded-xl w-full aspect-square col-start-1"
            />
            {#if stimulusType === "dot"}
                <!-- <PreviewPanel
                    class="my-2 border-2 rounded-xl w-full aspect-square col-start-2"
                /> -->
                <ManualDotPreview class="my-2 border-2 rounded-xl w-full aspect-square col-start-2" />
            {:else if stimulusType === "video"}
                <div
                    class="my-2 border-2 rounded-xl w-full flex aspect-square col-start-2"
                >
                    <video
                        controls
                        width="100%"
                        height="auto"
                        class="rounded-xl mt-2"
                        bind:this={videoPreview}
                    >
                        <track kind="captions" />
                    </video>
                </div>
            {:else if stimulusType === "file"}
                <DotPreview />
            {/if}
        </div>

        <div class="w-full h-full col-span-2">
            {#if stimulusType === "dot" || stimulusType === "file"}
                <!-- Statistics -->
                <div class="w-1/2 mr-1 p-2 items-center flex">
                    <DotStatistics />
                </div>
            {/if}
            <!-- Buttons -->
            <!-- <div class="border-2 rounded-xl w-1/2 ml-1"></div> -->
        </div>
    </div>
</div>
