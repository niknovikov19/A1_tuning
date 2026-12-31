# A1 tuning

## REPOSITORY RULE FOR ALL ANALYSIS SCRIPTS AND EXAMPLES

**READ REFERENCE DATA FROM `data/`. WRITE GENERATED RESULTS TO `demo_outputs/` BY DEFAULT.**

Every new script must follow this layout. Mirror each reference file's relative path under `demo_outputs/data/` so readers can compare the two copies directly. Default runs may replace earlier generated results. Only use `--output-root data` when deliberately updating the tracked references.

```text
A1_tuning/
|-- src/
|   |-- analysis/                   Reusable data loading and calculations
|   |-- plotting/                   Reusable drawing functions
|   |-- data_preparation/           Commands to rebuild intermediate datasets
|   |-- paper_figures/              Figure and panel commands
|   |-- paper_tables/               Manuscript table commands
|   |-- exploration/                Custom analyses
|   `-- model/                      Experiment settings, subnet builder and configuration drafts
|-- data/
|   |-- sim_params/                 Shared simulation inputs and population targets
|   |-- cortex/                     Firing rates and IT5A spikes
|   |-- thalamus/                   Firing rates, input corrections and controller traces
|   |-- full_a1/                    Firing rates and full A1 spikes
|   |-- background_tuning/
|   |   |-- firing_rate_grids/             Tracked reference grids
|   |   |-- fine_scan_regions/            Fitted regions for the fine scan
|   |   `-- selected_input_rates/           Selected background rates
|   |-- sim_outputs_raw/                Extracted source JSONs (ignored)
|   `-- _temp/                      Archives and temporary development files (ignored)
|-- demo_outputs/                   Default destination for generated results (ignored)
|   |-- data/                       Rebuilt datasets, arranged as under data/
|   |-- paper_figures/              Paper panels and supplements
|   |-- paper_tables/               Tables S4–S7
|   `-- exploration/                Population maps, custom boxplots and subnet builder demos
|-- dev_scratch/                    Development notes and utilities
|-- doc/                            Project documentation
`-- _legacy/                        Retired code and data (ignored)
```

## Reproduce paper figures and tables

Run both commands from the repository root. The distributed inputs under `data/` suffice.

```sh
python -m src.paper_figures
python -m src.paper_tables.build_tables
```

See the [paper figure guide](src/paper_figures/README.md) and [paper table guide](src/paper_tables/README.md) for dependencies and selectors.

## Reproduce the five reference CSVs

The reference CSVs are ready to use after checkout. To rebuild them, follow the [source data instructions](data/README.md#regenerate-the-csvs) and run both commands from the repository root with Python 3. The builders use only the standard library.

```sh
python -m src.data_preparation.build_rate_tables
python -m src.data_preparation.build_rate_grids
```

For example, compare `demo_outputs/data/cortex/firing_rates.csv` with `data/cortex/firing_rates.csv`. The other four files follow the same rule.

## Reproduce the background-tuning maps and input rates

The Figure 2 map functions and numerical command use the tracked CSV grids to compute regions and select input rates. The [background-tuning guide](src/exploration/background_tuning.md) also shows how to generate maps for any scanned population.

## Inspect experiment settings

Use the settings command to see the population selections, input parameters and seeds for Figs. 3C, 4C and 5D. Follow the [experiment configuration guide](src/model/exp_configs/README.md).

See the [subnet builder examples](src/model/subnet_builder/README.md) to inspect surrogate connection rules and generate before and after diagrams.
