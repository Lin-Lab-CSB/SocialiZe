# Social Preference Analysis

The `preference_analysis.ipynb` notebook analyzes zebrafish social preference behavior in a U-shaped arena and generates the corresponding figures and statistical summaries for the fish and square stimulus conditions.

## Running the analysis

The notebook is designed to run in Google Colab but can also be adapted to run locally by configuring the appropriate file paths and dependencies.

1. Upload the data to Google Drive using the directory structure below.
2. Open `preference_analysis.ipynb` in Google Colab.
3. Select **Runtime → Run all**.
4. Authorize Google Drive access when prompted.

## Expected directory structure

```text
My Drive/
└── SocialiZe/
    ├── code/
    │   └── preference_analysis.ipynb
    ├── data/
    │   └── preference/
    │       ├── fish/
    │       │   ├── 3wpf/
    │       │   │   ├── left/
    │       │   │   │   ├── Fish01.csv
    │       │   │   │   └── Fish02.csv
    │       │   │   └── right/
    │       │   │       └── Fish03.csv
    │       │   ├── 4wpf/
    │       │   └── 5wpf/
    │       └── square/
    │           ├── 3wpf/
    │           ├── 4wpf/
    │           └── 5wpf/
    └── Figures/
```

Each stimulus condition follows the same directory structure, with recordings organized by age (weeks post-fertilization) and stimulus presentation side. Each CSV file corresponds to an individual fish.

## Data format

The analysis expects CSV files following the SocialiZe output format.

```csv
time,fish_x,fish_y,stimuli_x,stimuli_y
```

- `time` — Time in seconds from recording onset.
- `fish_x` — Horizontal position of the fish in pixels.
- `fish_y` — Vertical position of the fish in pixels.
- `stimuli_x` and `stimuli_y` — Stimulus coordinates, which are not required for this analysis.

## Coordinate standardization

**The analysis assumes that all trajectories have been spatially standardized prior to analysis.**

For experiments in which stimuli are presented on alternating sides of the arena, trajectories must be mirrored as necessary to ensure that the stimulus is consistently positioned on the right side of the standardized coordinate system.

The notebook does not automatically mirror trajectories based on the `left` and `right` directory names. These directories preserve information about the original stimulus presentation side.

The dataset provided with this repository has already been spatially standardized and does not require additional mirroring.

## Outputs

The notebook automatically creates a timestamped output directory within `SocialiZe/Figures/` containing:

- Representative trajectories
- Spatial occupancy heatmaps
- Preference indices
- Distance-to-stimulus traces
- Heading distributions
- Visit frequency, duration, and inter-visit intervals
- Regression analyses and statistical summaries
- Individual and combined figures in PDF and PNG formats

## Running locally

To run the notebook locally, remove the Google Drive mounting instructions and update the project directory path accordingly.

The following Python packages are required:

- NumPy
- pandas
- SciPy
- Matplotlib
- seaborn
- Pillow
- IPython
