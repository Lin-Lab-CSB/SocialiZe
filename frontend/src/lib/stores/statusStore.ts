import { writable } from "svelte/store";

export const activeViews = writable(["Preview", "Camera"]);
export const recordingStatus = writable("stopped");
// "start" or "stop" set by DotStatistics dot-button; consumed and reset by RecordingSetup
export const recordingCommand = writable<"start" | "stop" | null>(null);