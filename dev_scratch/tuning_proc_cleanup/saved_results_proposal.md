# Saved tuning results in Git

The [data-flow diagram](../../doc/tuning_data_flow_unconn_diagram.md) shows where the saved results come from and which steps read them.

Both scans, rate selection and validation share one target table. Store each stage output under the **stage that produced it**. Every consumer reads the same file. An example that needs one population selects it at read time.

## Layout

```text
saved_results/background_tuning/
    target_state_1.csv                (shared by both scans and validation)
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

## Migration from the extraction layout

| Previous location | Files | Destination under `saved_results/background_tuning/` |
| --- | --- | --- |
| `examples/unconnected/data/` | `coarse_*_rates.csv` | `coarse_scan/` |
| `exp_configs/background_tuning/fine_scan/regions/` | All 13 `regions_*.json` | `fit_regions/` |
| `examples/unconnected/data/` | `it5a_grid.csv` | `fine_scan/` |
| `examples/unconnected/data/` | `archived_selection.json` | `select_rates/it5a_rate_selection_details.json` |
| `exp_configs/background_tuning/validation/` | `rx_bkg_mid_sm_ctx21_thal41.csv` | `select_rates/background_input_rates_by_population.csv` |

`exp_configs/` holds experiment settings and fixed inputs such as weights and mechanism parameters. `examples/unconnected/` holds the example scripts and their README.

## Shared results

The same `fit_regions/regions_it5.json` feeds both examples.

| Field | Consumer | Purpose |
| --- | --- | --- |
| `params` | Region fitting | Set contour levels and margins for IT5A and IT5B |
| `regions` | Region fitting | Check both fitted geometries |
| `regions.IT5A` | IT5A rate selection | Convert fine-grid indices to physical coordinates |

The files in `select_rates/` support two checks of the IT5A selection.

| File | IT5A example | What the script checks |
| --- | --- | --- |
| `it5a_rate_selection_details.json` | Vertex 130, rates ≈ 8705.229 and 2081.256 Hz | Selected vertex, settings, coordinates, CV and full-precision rates |
| `background_input_rates_by_population.csv` | IT5A row among 43 populations, rates 8705 and 2081 Hz | Complete model input row, including rounded rates and weights |

Two selections can round to the same CSV row. The JSON records the contour vertex, the smoothing window, and the full-precision values needed to detect that difference.
