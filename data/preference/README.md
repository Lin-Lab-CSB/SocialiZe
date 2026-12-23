# Social preference data

Frame-wise positions of juvenile zebrafish from the social preference assay, used as input to the preference analysis in [`analysis/preference/`](../../analysis/preference/).

## Folder structure

```
data/preference/
└── <stimulus>/<age>/<side>/<fish_id>.csv
```

| **Level**    | **Values**                                                   |
| ------------ | ------------------------------------------------------------ |
| `<stimulus>` | `fish`, `square`                                             |
| `<age>`      | `3wpf`, `4wpf`, `5wpf` (weeks post-fertilization, wpf)       |
| `<side>`     | `left`, `right` (original stimulus presentation side)         |
| `<fish_id>`  | individual fish identifier; one CSV per fish, one trial per fish |

Number of fish:

| **Stimulus** | **3 wpf** | **4 wpf** | **5 wpf** |
| ------------ | --------- | --------- | --------- |
| fish         | 8         | 10        | 8         |
| square       | 8         | 10        | 8         |

## File format

Each CSV contains one row per frame (sampled at approximately 30 Hz), covering both the habituation phase (5 min) and the stimulus presentation phase (15 min).

| **Column**               | **Description**                              |
| ------------------------ | -------------------------------------------- |
| `time`                   | time from recording onset (s)                |
| `fish_x`, `fish_y`       | standardized fish position (pixels)          |
| `stimuli_x`, `stimuli_y` | stimulus position (unused in this assay)     |

The stimulus coordinate columns are retained for compatibility with the SocialiZe output format and are left empty because the visual stimuli are presented at fixed screen locations.

## Experimental conditions

- `fish`: video playback of freely swimming conspecifics.
- `square`: video of squares moving at constant speeds serving as a non-social control.

In both conditions, the visual stimulus is presented on one side of a U-shaped preference arena, while the opposite side serves as the control.

## Preprocessing

The recordings from the social preference assays are processed using tracking algorithms that extract the frame-wise positions of individual zebrafish throughout the habituation and stimulus presentation phases.

The coordinates are spatially standardized to a common arena coordinate system of 1600 × 1200 pixels, corresponding to physical dimensions of 9 × 6 cm. The coordinate origin is located at the bottom-left corner of the standardized arena.

To account for differences in stimulus presentation side, trajectories are horizontally mirrored as necessary to align the stimulus location across recordings. The `left` and `right` directories retain information about the original stimulus presentation side prior to spatial standardization.

The files in this folder contain the standardized coordinates and are used as input to all downstream analyses. No additional mirroring is required.

## Use

The analysis reads these files directly. See the [analysis README](../../analysis/preference/code/README.md) for instructions on how to run the analysis.
