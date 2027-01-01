# A1 tuning

This repository accompanies the study of firing-rate tuning in a model of primary auditory cortex (A1) and its thalamic circuitry. The experiments use surrogate inputs, gradual restoration of recurrent connections, and feedback correction of thalamic input. The supplied data reproduce 17 figure panels and supplements and four supplementary tables from the paper.

## Quick start

Open a terminal in the repository root (the directory containing `src/` and `data/`). The figure and table commands use the data included in this repository. You can reproduce the results without downloading raw simulations or running the model.

The commands were tested with Python 3.10.14. With Python 3.10 active, install the dependencies and generate the figures and tables.

```sh
python -m pip install numpy==1.26.4 scipy==1.15.1 matplotlib==3.9.0
python -m src.paper_figures
python -m src.paper_tables.build_tables
```

| Results | Output directory |
| --- | --- |
| [17 figure panels and supplements](src/paper_figures/README.md) | `demo_outputs/paper_figures/` (PNG) |
| [Tables S4–S7](src/paper_tables/README.md) | `demo_outputs/paper_tables/` (CSV) |

**The figure and table commands read from `data/` and write to `demo_outputs/`.** Running a command again can replace its previous results.

On a machine without a display, set `MPLBACKEND` to `Agg` before generating figures.

## Guides

| To… | See |
| --- | --- |
| Reproduce a specific panel or table | [Figure index](src/paper_figures/README.md) · [Table index](src/paper_tables/README.md) |
| Identify the experiment behind a dataset | [Data guide](data/README.md) |
| Rebuild rate tables, grids or fitted regions | [Data preparation](src/data_preparation/README.md) |
| Explore other populations or conditions | [Population maps](src/exploration/background_tuning.md) · [Rate comparisons](src/exploration/boxplots.md) |
| Inspect the experiment settings, surrogate inputs, fader and controller | [Model guide](src/model/README.md) |

<details>
<summary>Repository layout</summary>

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
|   |-- sim_params/                  Shared simulation inputs and target firing rates
|   |-- cortex/                      Firing rates and IT5A spikes
|   |-- thalamus/                    Firing rates, input corrections and controller traces
|   |-- full_a1/                     Firing rates and full A1 spikes
|   |-- background_tuning/
|   |   |-- firing_rate_grids/       Population firing rates across background input pairs
|   |   |-- fine_scan_regions/       Fitted regions for the fine scan
|   |   `-- selected_input_rates/    Selected background rates
|   |-- sim_outputs_raw/             One example trial and instructions for the full dataset
`-- demo_outputs/                    Default destination for generated results (ignored)
    |-- data/                        Rebuilt datasets, arranged as under data/
    |-- paper_figures/               Paper panels and supplements
    |-- paper_tables/                Tables S4–S7
    `-- exploration/                 Population maps, custom boxplots and subnet builder demos
```

</details>
