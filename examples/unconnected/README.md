# Replay unconnected background tuning

Run from the repository root in the `netpyne_batch` environment or with Python 3.10, NumPy, pandas, SciPy, xarray, and Matplotlib. Both examples were verified with xarray 2023.6.0 and Matplotlib 3.9.0.

## Fit fine-search regions from coarse grids

```sh
python -B -m examples.unconnected.replay_coarse_region_fit
```

The example reads `data/coarse_it5_rates.csv` and `data/coarse_tc_htc_tcm_rates.csv`. Each CSV contains the 400 job IDs, input-rate coordinates, and population firing rates for one archived coarse run over the 3–5 s window. Grid coordinates were checked against every job filename and nine saved configs per run. The [region reference files](../../exp_configs/background_tuning/fine_scan/regions/) identify the source runs and provide the contour levels, margins, and smoothing settings.

The replay writes `regions_it5.json` and `regions_tc_htc_tcm.json` to `exp_results/background_tuning/fit_regions/`. It checks IT5A, IT5B, TC, HTC, and TCM against the saved regions. All five also match manuscript Table S7. The JSONs use the format consumed by the fine scan.

The example runs offline. To read the original batches from a local archive, pass `--archive-root PATH` with the directory containing `batch_rxbkg_unconn_state1_mech1/`. The loader joins each run's `cfg/` and `results/` files by job ID. Use `--output PATH` to choose a different output directory.

## Select IT5A rates from a fine grid

```sh
python -B -m examples.unconnected.replay_it5a_rate_selection
```

The example uses the saved fine-scan grid in `data/it5a_grid.csv` and the IT5A region, target rate, and weights in [fine_scan](../../exp_configs/background_tuning/fine_scan/). It checks the chosen contour vertex against `data/archived_selection.json` and the output row against the [validation input CSV](../../exp_configs/background_tuning/validation/rx_bkg_mid_sm_ctx21_thal41.csv). The replay runs locally with these files.

Expected rates are **8705 Hz excitatory** and **2081 Hz inhibitory**. The example writes `rx_sel.csv` and `rx_sel_info.json` to `exp_results/background_tuning/select_rates/it5a/`. Use `--output` to choose a different directory.
