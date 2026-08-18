import { writable } from 'svelte/store';

const DEFAULT_RECORDING_FPS = 25;

export const dotProperties = writable(
    {
        colour: "#000000",
        opacity: 1,
        shape: "dot",           // "dot" | "stick"
        radius: 10,             // px
        height: 35,
        width: 5,
        position: { x: 0, y: 0 },
        angle: 0,               // current angular position
        rotation: 0,            // rotation of the stimulus shape itself  
        trajectory_filename: "",
        path: {
            type: "circular",   // "circular" | "lissajous"
            radius: 0.55,       // % of arena radius
            a: 100,             // Lissajous x amplitude in px
            b: 100,             // Lissajous y amplitude in px
            xFrequency: 3,      // Lissajous x frequency
            yFrequency: 2,      // Lissajous y frequency
            speed: 35.63,       // px per s
            jumpFactor: 1 / DEFAULT_RECORDING_FPS,   // s
            angle: 1000,        // angle between jumps
            direction: "clockwise",
        },
        test: {
            filename: "",
            duration: 0,
            destination: "",
            arenaRadius: 1,
            speed: 0.01,
            history: false,
            recordingFps: 25,
        },
        initial: {
            position: { x: 0, y: 0 },
            angle: 0,
            rotation: 0, 
        }
    }
);