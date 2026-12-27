# Proposal · One home for saved tuning results in Git

**Status** · Under discussion. The [current diagram](../../doc/tuning_data_flow_unconn_diagram.md) shows the existing layout.

Store each saved result under the **stage that produced it**. Every consumer reads the same file. An example that needs one population selects it at read time.

## Proposed layout

```text
saved_results/background_tuning/
    coarse_scan/
        coarse_it5_rates.csv
        coarse_tc_htc_tcm_rates.csv
    fit_regions/
        regions_*.json                 (13 files)
    fine_scan/
        it5a_grid.csv
    select_rates/
        it5a_rate_selection_details.json
        background_input_rates_by_population.csv
    validation/                        (future validation summaries)
```

The combined CSV groups the cortical and thalamic selections under `select_rates/`. Validation consumes this table. Its own outputs are the measurements obtained with those inputs.

## What moves

| Current location | Files | Destination under `saved_results/background_tuning/` |
| --- | --- | --- |
| `examples/unconnected/data/` | `coarse_*_rates.csv` | `coarse_scan/` |
| `exp_configs/background_tuning/fine_scan/regions/` | All 13 `regions_*.json` | `fit_regions/` |
| `examples/unconnected/data/` | `it5a_grid.csv` | `fine_scan/` |
| `examples/unconnected/data/` | `archived_selection.json` | `select_rates/it5a_rate_selection_details.json` |
| `exp_configs/background_tuning/validation/` | `rx_bkg_mid_sm_ctx21_thal41.csv` | `select_rates/background_input_rates_by_population.csv` |

`exp_configs/` holds experiment settings and fixed inputs such as targets, weights and mechanism parameters. `examples/unconnected/` holds the replay scripts and their README.

## How to show shared results

**One file, several uses.** Give `fit_regions/regions_it5.json` the same **GIT · SAVED** label and path in both diagram sections. Label each arrow with the field the consumer reads.

| Field | Consumer | Purpose |
| --- | --- | --- |
| `params` | Coarse replay | Set contour levels and margins for IT5A and IT5B |
| `regions` | Coarse replay | Check both fitted geometries |
| `regions.IT5A` | Rate selection replay | Convert fine-grid indices to physical coordinates |

**One selection, two representations.** Group both files under **GIT · SAVED · Selected background rates**. Draw the arrows from the individual files. The replay uses both checks.

| File | IT5A example | What the replay checks |
| --- | --- | --- |
| `it5a_rate_selection_details.json` | Vertex 130, rates ≈ 8705.229 and 2081.256 Hz | Selected vertex, settings, coordinates, CV and full-precision rates |
| `background_input_rates_by_population.csv` | IT5A row among 43 populations, rates 8705 and 2081 Hz | Complete model input row, including rounded rates and weights |

Keep the IT5A JSON as a reference for the algorithm. Two selections can round to the same CSV row. Only the JSON records the contour vertex, the smoothing window and the full-precision values needed to detect that difference.

## Migration if adopted

1. Move the 18 tracked files according to the table. Include both renames and all reader updates in the same commit.
2. In [replay_coarse_region_fit.py](../../examples/unconnected/replay_coarse_region_fit.py), read the two maps from `coarse_scan/` and the reference JSONs from `fit_regions/`.
3. In [replay_it5a_rate_selection.py](../../examples/unconnected/replay_it5a_rate_selection.py), read the grid from `fine_scan/`, geometry from `fit_regions/` and both renamed files from `select_rates/`. Read targets and weights from `exp_configs/`.
4. Update the [example README](../../examples/unconnected/README.md) and diagram. Search active scripts and documentation for stale paths and filenames.
5. Run both examples from a clean checkout. Verify all five fitted geometries, IT5A vertex 130, the full-precision selection and the complete IT5A model row.
