# A1 tuning

This repository accompanies the study of firing-rate tuning in a model of primary auditory cortex (A1) and its thalamic circuitry. The experiments use surrogate inputs, gradual restoration of recurrent connections, and feedback correction of thalamic input. The supplied data reproduce 17 figure panels and supplements and four supplementary tables from the paper.

## Quick start

Open a terminal in the repository directory that contains this README, `src/` and `data/`. The reproduction commands were tested with Python 3.10.14. With Python 3.10 active, install the figure dependencies and run the two commands.

```sh
python -m pip install numpy==1.26.4 scipy==1.15.1 matplotlib==3.9.0
python -m src.paper_figures
python -m src.paper_tables.build_tables
```

| Command | Output |
| --- | --- |
| `python -m src.paper_figures` | 17 PNG files in `demo_outputs/paper_figures/` |
| `python -m src.paper_tables.build_tables` | Four CSV files in `demo_outputs/paper_tables/` |

Both commands read the files included under `data/`. You can run them immediately after installing the packages. The included datasets are ready to use. To render figures on a machine without a display, set the environment variable `MPLBACKEND` to `Agg` before running the figure command.

## Guides

- [Paper figure index](src/paper_figures/README.md) and [paper table index](src/paper_tables/README.md) list the inputs, selectors and output filenames for each result.
- [Dataset guide](data/README.md) describes the supplied files and their source experiments. [Data preparation](src/data_preparation/README.md) shows how to rebuild circuit firing-rate tables, scan grids and background tuning results.
- [Population maps](src/exploration/background_tuning.md) and [custom rate comparisons](src/exploration/boxplots.md) show how to reuse the plotting code.
- [Model guide](src/model/README.md) explains the experiment settings, surrogate inputs, fader and controller.

## REPOSITORY RULE FOR ALL ANALYSIS SCRIPTS AND EXAMPLES

**READ REFERENCE DATA FROM `data/`. WRITE GENERATED RESULTS TO `demo_outputs/` BY DEFAULT.**

Every new script must follow this layout. Mirror each reference file's relative path under `demo_outputs/data/` so readers can compare the two copies directly. Default runs may replace earlier generated results. Only use `--output-root data` when deliberately updating the tracked references.

```text
A1_tuning/
|-- src/
|   |-- analysis/                    Reusable data loading and calculations
|   |-- plotting/                    Reusable drawing functions
|   |-- data_preparation/            Commands to rebuild intermediate datasets
|   |-- paper_figures/               Figure and panel commands
|   |-- paper_tables/                Manuscript table commands
|   |-- exploration/                 Custom analyses
|   `-- model/                       Experiment settings, subnet builder and configuration drafts
|-- data/
|   |-- sim_params/                  Shared simulation inputs and population targets
|   |-- cortex/                      Firing rates and IT5A spikes
|   |-- thalamus/                    Firing rates, input corrections and controller traces
|   |-- full_a1/                     Firing rates and full A1 spikes
|   |-- background_tuning/
|   |   |-- firing_rate_grids/       Tracked reference grids
|   |   |-- fine_scan_regions/       Fitted regions for the fine scan
|   |   `-- selected_input_rates/    Selected background rates
|   |-- sim_outputs_raw/             Extracted source JSONs (ignored)
|   `-- _temp/                       Archives and temporary development files (ignored)
`-- demo_outputs/                    Default destination for generated results (ignored)
    |-- data/                        Rebuilt datasets, arranged as under data/
    |-- paper_figures/               Paper panels and supplements
    |-- paper_tables/                Tables S4–S7
    `-- exploration/                 Population maps, custom boxplots and subnet builder demos
```
