# A1 tuning

## REPOSITORY RULE FOR ALL ANALYSIS SCRIPTS AND EXAMPLES

**READ REFERENCE DATA FROM `data/`. WRITE GENERATED RESULTS TO `demo_outputs/` BY DEFAULT.**

Every new script must follow this layout. Mirror each reference file's relative path under `demo_outputs/` so readers can compare the two copies directly. Default runs may replace earlier generated results. Only use `--output-root data` when deliberately updating the tracked references.

```text
A1_tuning/
|-- analysis/                       Reusable analysis code and CSV builders
|-- examples/                       Paper panels and analysis examples
|-- model_code/                     Experiment settings, subnet builder and configuration drafts
|-- inputs/                         Shared simulation inputs and population targets
|-- data/
|   |-- rate_tables/                Tracked reference tables
|   |-- background_tuning/
|   |   |-- rate_grids/             Tracked reference grids
|   |   |-- fit_regions/            Fitted regions for the fine scan
|   |   `-- select_rates/           Selected background rates
|   |-- current_corrections/        Controller correction exports
|   |-- controller_traces/          Seed-1000 controller trace CSVs
|   |-- sim_outputs/                Extracted source JSONs (ignored)
|   `-- _temp/                      Archives and temporary development files (ignored)
|-- demo_outputs/                   Default destination for generated results (ignored)
|   |-- rate_tables/
|   |-- boxplots/                   Paper panels and custom comparisons
|   |-- controller_traces/          Figs. S5 and S6
|   |-- subnet_builder/             Toy surrogate-input examples
|   `-- background_tuning/
|       |-- rate_grids/
|       |-- fit_regions/
|       |-- select_rates/
|       |-- fig2_bc/                Panels 2B and 2C
|       `-- pop_figs/               Maps by population
|-- dev_scratch/                    Development notes and utilities
|-- doc/                            Project documentation
`-- _legacy/                        Retired code and data (ignored)
```

See the [paper panel index](examples/README.md) for plotting commands and PNG paths.

## Reproduce the five reference CSVs

The reference CSVs are ready to use after checkout. To rebuild them, follow the [source data instructions](data/README.md#regenerate-the-csvs) and run both commands from the repository root with Python 3. The builders use only the standard library.

```sh
python -m analysis.build_rate_tables
python -m analysis.background_tuning.build_rate_grids
```

For example, compare `demo_outputs/rate_tables/cortex.csv` with `data/rate_tables/cortex.csv`. The other four files follow the same rule.

## Reproduce the background-tuning maps and input rates

The Fig. 2 examples and numerical command compute the regions and input rates from the tracked CSV grids. Follow the [background-tuning examples](examples/background_tuning/README.md) for setup, commands and output paths.

## Inspect experiment settings

Use the settings command to see the population selections, input parameters and seeds for Figs. 3C, 4C and 5D. Follow the [experiment configuration guide](model_code/exp_configs/README.md).

See the [subnet builder examples](model_code/subnet_builder/README.md) to inspect surrogate connection rules and generate before and after diagrams.
