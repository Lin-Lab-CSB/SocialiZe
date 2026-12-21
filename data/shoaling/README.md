# Shoaling data

Frame-wise positions of zebrafish and of the visual stimulus from the shoaling assay, used as input to the shoaling analysis in [`analysis/shoaling/`](../../analysis/shoaling/).

## Folder structure

```
data/shoaling/
└── <stimulus>/<age>/<fish_id>.csv
```

| Level | Values |
|---|---|
| `<stimulus>` | `dot`, `stick` |
| `<age>` | `3weeks`, `4weeks`, `5weeks` (weeks post-fertilization, wpf) |
| `<fish_id>` | integer; one CSV per fish, one trial per fish |

Number of fish:

| Stimulus | 3 wpf | 4 wpf | 5 wpf |
|---|---|---|---|
| dot | 11 | 11 | 11 |
| stick | 11 | 10 | 11 |

## File format

Each CSV contains one row per frame (sampled at 20 Hz) over the experimental phase of the assay (about 12 min), with these columns:

| Column | Description |
|---|---|
| `time` | time (s) |
| `fish_x`, `fish_y` | fish position (cm) |
| `stimuli_x`, `stimuli_y` | stimulus position (cm) |

## Preprocessing

The recordings from the shoaling assays are analyzed with tracking algorithms that extract the positions of the fish and of the stimulus under the dot and stick conditions. Two positional datasets are generated per trial: one with the frame-wise coordinates of the zebrafish, and one with the coordinates of the stimulus during the experimental phase.

These two datasets are then combined and the coordinates are normalized, so that the arena is centered at (0, 0) with a radius of 3.5 cm, the physical boundary of the arena. The files in this folder contain the normalized coordinates, and they are the input to all downstream analyses.

The normalization is applied for plotting and visual inspection. It does not affect the shoaling score or the shoaling index, because both are proportional metrics, computed relative to a randomized baseline.

## Use

The analysis reads these files directly; see the [analysis README](../../analysis/shoaling/README.md) for how to run it.
