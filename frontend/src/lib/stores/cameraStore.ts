import { writable, type Writable } from "svelte/store";

export const camChoice: Writable<string> = writable("-1");  // -1 indicates no camera selected
export const camOptions: Writable<number[]> = writable([]);