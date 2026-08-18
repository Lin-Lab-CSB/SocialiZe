import { writable } from "svelte/store";

export const activeViews = writable(["Preview", "Camera"]);
export const recordingStatus = writable("stopped");
// "start" or "stop" set by DotStatistics dot-button; consumed and reset by RecordingSetup
export const recordingCommand = writable<"start" | "stop" | null>(null);
// Tracking overlay marker size as a percent of max diameter.
// 80 keeps the current visual size as default.
export const trackingDotSizePercent = writable(80);