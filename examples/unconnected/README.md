# Unconnected background tuning examples

Run from the repository root in the `netpyne_batch` environment or with Python 3.10, NumPy, pandas, SciPy, xarray, and Matplotlib. Both examples were verified with xarray 2023.6.0 and Matplotlib 3.9.0.

Both examples run offline. [Saved results](../../saved_results/background_tuning/) are grouped by the stage that produced them. [Experiment settings](../../exp_configs/background_tuning/) and new outputs under `exp_results/` live separately. See the [data-flow diagram](../../doc/tuning_data_flow_unconn_diagram.md) for the inputs and outputs of each step.

## Fit fine-search regions from coarse grids

```sh
python -B -m examples.unconnected.fit_regions_from_coarse_scan
```

The example reads [coarse_it5_rates.csv](../../saved_results/background_tuning/coarse_scan/coarse_it5_rates.csv) and [coarse_tc_htc_tcm_rates.csv](../../saved_results/background_tuning/coarse_scan/coarse_tc_htc_tcm_rates.csv). Each CSV contains the 400 job IDs, input-rate coordinates, and population firing rates for one archived coarse run over the 3–5 s window. Grid coordinates were checked against every job filename and nine saved configs per run. The [region reference files](../../saved_results/background_tuning/fit_regions/) identify the source runs and provide the contour levels, margins, and smoothing settings.

The script writes `regions_it5.json` and `regions_tc_htc_tcm.json` to `exp_results/background_tuning/fit_regions/`. It checks IT5A, IT5B, TC, HTC, and TCM against the saved regions. All five also match manuscript Table S7. The JSONs use the format consumed by the fine scan.

To read the original batches from a local archive, pass `--archive-root PATH` with the directory containing `batch_rxbkg_unconn_state1_mech1/`. The loader joins each run's `cfg/` and `results/` files by job ID. Use `--output PATH` to choose a different output directory.

## Select IT5A rates from a fine grid

```sh
python -B -m examples.unconnected.select_it5a_rates_from_fine_scan
```

The example reads the [IT5A fine-scan grid](../../saved_results/background_tuning/fine_scan/it5a_grid.csv) and the IT5A region from the same [regions_it5.json](../../saved_results/background_tuning/fit_regions/regions_it5.json) that the region fitting script uses as its reference. The [shared target table](../../saved_results/background_tuning/target_state_1.csv) sets the IT5A target at 5 Hz. Grid dimensions and weights come from the [fine-scan configuration](../../exp_configs/background_tuning/fine_scan/).

The script checks the contour vertex, settings, and full-precision selection against [it5a_rate_selection_details.json](../../saved_results/background_tuning/select_rates/it5a_rate_selection_details.json). It then compares the generated IT5A model-input row, including weights and sections, against [background_input_rates_by_population.csv](../../saved_results/background_tuning/select_rates/background_input_rates_by_population.csv), which contains all 43 populations.

Expected rates are **8705 Hz excitatory** and **2081 Hz inhibitory**. The example writes `rx_sel.csv` and `rx_sel_info.json` to `exp_results/background_tuning/select_rates/it5a/`. Use `--output` to choose a different directory.
