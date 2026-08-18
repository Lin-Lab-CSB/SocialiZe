import { dotProperties } from "$lib/stores/dotTestStore";
import { API_BASE_URL } from "$lib/utils/api";
import Papa from "papaparse";
import type { Writable } from "svelte/store";


/**
 * Handles the upload of a file.
 * 
 * @param file - The file to be uploaded, either as a string or a Blob.
 * @returns A Promise that resolves to an object containing the filename, filesize, and number of lines in the uploaded file.
 */
export const handleFileUpload = async (file: string | Blob): Promise<{
    filename: string;
    filepath: string;
    filesize: number;
    numLines: number;
}> => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`${API_BASE_URL}/api/upload`, {
        method: "POST",
        body: formData,
    });

    if (response.ok) {
        console.log("File uploaded successfully");

        // Use the response to get the file path.
        const r = await response.json();

        // Get the file path
        const filepath = `${API_BASE_URL}${r.filepath}`;

        // Get the raw name
        const rawName = r.raw_filename;

        // Get the file size
        const filesize = r.filesize;

        // Get the number of lines in the CSV file.
        const numLines = Number(r.num_lines ?? 0);

        // Set dotProperties.test.file to the raw filename.
        dotProperties.update((n) => {
            n.trajectory_filename = rawName;
            return n;
        });

        return {
            filename: rawName,
            filepath: filepath,
            filesize: filesize,
            numLines: numLines,
        }
    } else {
        let errorMessage = "File upload failed";
        try {
            const err = await response.json();
            errorMessage = err?.detail || errorMessage;
        } catch {
            // Keep default error message when response body isn't JSON.
        }
        throw new Error(errorMessage);
    }

};


/**
 * Resets the file upload.
 */
export const resetFileUpload = (): void => {
    // Reset dotProperties.test.file to its initial state.
    dotProperties.update((n) => {
        n.trajectory_filename = "";
        return n;
    });
};
