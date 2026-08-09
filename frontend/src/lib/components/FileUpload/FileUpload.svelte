<script lang="ts">
    import Icon from "@iconify/svelte";
    import { type Writable, writable } from "svelte/store";
    import { handleFileUpload, resetFileUpload } from "$lib/utils/handleInputUpload";

    const fileUploadDragged: Writable<boolean> = writable(false);

    const fileUploaded: Writable<boolean> = writable(false);
    const fileUploadText: Writable<string> = writable(
        "Drag and drop a file here or click to upload.",
    );
    const filename: Writable<string> = writable("");
    const filesize: Writable<number> = writable(0);
    const filelines: Writable<number> = writable(0);

    const CSV_MIME_TYPES = new Set([
        "text/csv",
        "application/csv",
        "application/vnd.ms-excel",
    ]);

    function isCsvFile(file: File): boolean {
        return file.name.toLowerCase().endsWith(".csv") || CSV_MIME_TYPES.has(file.type);
    }

    $: if ($fileUploaded) {
        $fileUploadText = "File uploaded!";
    } else {
        $fileUploadText = "Drag and drop a file here or click to upload.";
    }

    const handleInputChange = (event: Event) => {
        const input = event.target as HTMLInputElement;
        if (input && input.files && input.files.length > 0) {
            const file = input.files[0];
            if (file) {
                if (!isCsvFile(file)) {
                    $fileUploadText = "Only CSV files are allowed.";
                    $fileUploaded = false;
                    $filename = "";
                    $filesize = 0;
                    $filelines = 0;
                    input.value = "";
                    return;
                }

                handleFileUpload(file)
                    .then((data) => {
                        $filename = data.filename;
                        $filesize = data.filesize;
                        $filelines = data.numLines;
                        $fileUploaded = true;
                    })
                    .catch((error) => {
                        $fileUploadText = String(error?.message || "File upload failed");
                        $fileUploaded = false;
                        $filename = "";
                        $filesize = 0;
                        $filelines = 0;
                    });
            }
            else if (file) {
                $fileUploadText = "Error: Please upload a CSV file.";
            }
        } else {
            $fileUploaded = false;
            $filename = "";
            $filesize = 0;
            $filelines = 0;
            resetFileUpload();
        }
    }

    const resetUpload = () => {
        $fileUploaded = false;
        $filename = "";
        $filesize = 0;
        $filelines = 0;
        resetFileUpload();
    };
</script>

<label
    class="{$fileUploadDragged
        ? 'bg-gray-800'
        : ''} flex flex-col items-center justify-center h-64 w-full max-w-full overflow-hidden border-2 border-dashed border-gray-400 rounded-xl hover:cursor-pointer hover:bg-gray-800"
    on:dragover={(event) => {
        event.preventDefault();
        $fileUploadDragged = true;
    }}
    on:drop={(event) => {
        event.preventDefault();
        const file = event.dataTransfer?.files[0];
        if (file) {
            if (!isCsvFile(file)) {
                $fileUploadText = "Only CSV files are allowed.";
                $fileUploaded = false;
                $filename = "";
                $filesize = 0;
                $filelines = 0;
            } else {
                handleFileUpload(file)
                    .then((data) => {
                        $filename = data.filename;
                        $filesize = data.filesize;
                        $filelines = data.numLines;
                        $fileUploaded = true;
                    })
                    .catch((error) => {
                        $fileUploadText = String(error?.message || "File upload failed");
                        $fileUploaded = false;
                        $filename = "";
                        $filesize = 0;
                        $filelines = 0;
                    });
            }
        }
        $fileUploadDragged = false;
    }}
    on:dragleave={(event) => {
        event.preventDefault();
        $fileUploadDragged = false;
    }}
>
    {#if $fileUploaded}
        <div class="flex w-full max-w-full flex-col items-center justify-center space-y-2 px-4 py-2 overflow-hidden">
            <Icon icon="mdi:file" class="w-12 h-12" />
            <div class="flex w-full max-w-full flex-col items-center justify-center space-y-2 overflow-hidden">
                {#if $filename}
                    <p class="w-full max-w-full text-center text-gray-400 break-all leading-snug">
                        {$filename.split("/").pop()}
                    </p>
                {/if}
                {#if $filesize}
                    <p class="text-gray-400 text-center">
                        {new Intl.NumberFormat("en-US", {
                            style: "decimal",
                        }).format($filesize / 1024 / 1024)}{" "}
                        MB
                    </p>
                {/if}
                {#if $filelines}
                    <p class="text-gray-400 text-center">
                        {new Intl.NumberFormat("en-US", {
                            style: "decimal",
                        }).format($filelines)}{" "}
                        lines
                    </p>
                {/if}
            </div>
            <div class="mt-1 flex w-full max-w-xs">
                <button
                    class="bg-red-500 hover:bg-red-700 text-white font-bold py-2 px-4 rounded w-full"
                    on:click|preventDefault={resetUpload}
                >
                    Reset
                </button>
            </div>
        </div>
    {:else}
        <div class="flex flex-col items-center justify-center space-y-2">
            <Icon icon="mdi:file" class="w-12 h-12" />
            {#if $fileUploadText}
                <p class="text-gray-400">
                    {$fileUploadText}
                </p>
            {:else}
                <p class="text-gray-400">
                    {$fileUploadText}
                </p>
            {/if}
            <p class="text-xs text-gray-500">Only CSV files (.csv) are accepted.</p>
            <input
                type="file"
                accept=".csv,text/csv"
                class="hidden"
                on:change={handleInputChange}
            />
        </div>
    {/if}
</label>
