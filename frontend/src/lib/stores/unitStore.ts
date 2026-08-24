import { writable } from "svelte/store";

export const unitProperties = writable({
    mm: 16,
    px: 100,
    mmPerPx: 0.16,
    calibrationId: "",
    calibratedAt: "",
    displayDescription: "",
    devicePixelRatio: 1,
    viewportCssWidth: 0,
    viewportCssHeight: 0,
});