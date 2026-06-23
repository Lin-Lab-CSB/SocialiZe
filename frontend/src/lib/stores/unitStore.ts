import { writable } from "svelte/store";

export const unitProperties = writable({
    mm: 0.16,
    px: 1,
    mmPerPx: 0.16,
});