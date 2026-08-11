export type TrackerAlgorithm = "will" | "pauline";
export type TrackerParameterSet =
  | "set1_sensitive"
  | "set2_balanced"
  | "set3_strict";

export type TrackerParams = {
  thresholdValue: number;
  mog2History: number;
  mog2Threshold: number;
  minArea: number;
  maxArea: number;
  maxJump: number;
  holdFrames: number;
  numBgFrames: number;
  kernelSize: number;
  detectShadows: boolean;
};

const baseParams: TrackerParams = {
  thresholdValue: 20,
  mog2History: 1000,
  mog2Threshold: 8,
  minArea: 10,
  maxArea: 10000,
  maxJump: 500,
  holdFrames: 20,
  numBgFrames: 300,
  kernelSize: 3,
  detectShadows: true,
};

export function getTrackerPresetDefaults(
  algorithm: TrackerAlgorithm,
  preset: TrackerParameterSet,
): TrackerParams {
  if (algorithm === "pauline") {
    switch (preset) {
      case "set1_sensitive":
        return {
          ...baseParams,
          mog2Threshold: 4,
          maxJump: 300,
        };
      case "set3_strict":
        return {
          ...baseParams,
          mog2Threshold: 12,
          maxJump: 300,
        };
      default:
        return {
          ...baseParams,
          maxJump: 300,
        };
    }
  }

  switch (preset) {
    case "set1_sensitive":
      return {
        ...baseParams,
        thresholdValue: 16,
      };
    case "set3_strict":
      return {
        ...baseParams,
        thresholdValue: 24,
      };
    default:
      return { ...baseParams };
  }
}

export function buildTrackerParams(
  algorithm: TrackerAlgorithm,
  trackerParams: TrackerParams,
): Record<string, number | boolean> {
  if (algorithm === "pauline") {
    return {
      MOG2_HISTORY: trackerParams.mog2History,
      MOG2_THRESHOLD: trackerParams.mog2Threshold,
      MIN_AREA: trackerParams.minArea,
      MAX_AREA: trackerParams.maxArea,
      MAX_JUMP: trackerParams.maxJump,
      DETECT_SHADOWS: trackerParams.detectShadows,
    };
  }

  return {
    THRESHOLD_VALUE: trackerParams.thresholdValue,
    MIN_AREA: trackerParams.minArea,
    MAX_AREA: trackerParams.maxArea,
    MAX_JUMP: trackerParams.maxJump,
    HOLD_FRAMES: trackerParams.holdFrames,
    NUM_BG_FRAMES: trackerParams.numBgFrames,
    KERNEL_SIZE: trackerParams.kernelSize,
  };
}
