# Extract connected-circuit validation

[Historical procedure](tuning_data_flow_conn.md) · [Historical data flow](tuning_data_flow_conn_diagram.md) · [All-surrogate extraction](unconnected_extraction_plan.md)

Reproduce the firing-rate comparisons from saved measurements in a clean checkout. Start with Figs. 3C and 5D and the corresponding columns of Tables S5 and S6. Then add the recurrent series from Figs. S1 and S2. Extract the simulation presets separately.

## Shared inputs already in A1_tuning

| Input | Path | Use |
| --- | --- | --- |
| Target firing rates | [`saved_results/background_tuning/target_state_1.csv`](../../saved_results/background_tuning/target_state_1.csv) | Surrogate source rates and reference for the error calculation |
| Selected Poisson inputs | [`saved_results/background_tuning/select_rates/background_input_rates_by_population.csv`](../../saved_results/background_tuning/select_rates/background_input_rates_by_population.csv) | Rates, weights and sections for the active populations in new simulations |

Both CSVs are byte-identical to their counterparts in the two connected experiment folders. Use the existing paths for both connected and all-surrogate validation.

## Local sources and proposed run names

Sources below are relative to [`../A1_OUinp/dev_scratch/paper_figure_data_oct19/`](../../../A1_OUinp/dev_scratch/paper_figure_data_oct19/). The local source checkout was inspected at `2ca418a`. Each listed cohort has all 15 seeds, 1000–1014. The paths below start at `saved_results/`. The all-surrogate runs validate the selected inputs in the disconnected network. The connected runs restore recurrent pathways among active populations from the start.

| Destination under `saved_results/` | Historical run label | Local source and files to take | Rate window | Manuscript output |
| --- | --- | --- | --- | --- |
| `connected/cortex` | `ctx_ee_1` | `data/snapshots/ctx_full/`, 15 result JSONs | 7–10 s | 3C orange, 32/36 populations · S5 `Original`, 36/36 |
| `connected/thalamus_long` | `thal` | `data/snapshots/thal_orig/`, 15 result JSONs | 200–220 s | 5D orange and S6 `Original`, 7/7 |
| `background_tuning/validation/cortex` | `ctx_unconn` | `data/snapshots/ctx_surr/`, 15 result JSONs | 7–10 s | 3C blue, 32/36 · S5 `All-surr.`, 36/36 |
| `background_tuning/validation/thalamus` | `thal_unconn` | `data/snapshots/thal_surr/`, 15 result JSONs | 7–10 s | 5D blue and S6 `All-surr.`, 7/7 |
| `connected/thalamus_short` | `thal_ee_1` | `data/tables/thalamus_fading_rates_per_seed.csv`, 105 `Fully recurrent` rows | 7–10 s | S1 red, 7/7 |
| `connected/full_a1` | `a1_ee_full_ictrl_0` | `data/snapshots/supplementary/a1_no_fade_no_corr/`, 15 result JSONs | 10–15 s | S2A–D blue, no E–E fading or correction |

The two main comparisons need 60 result JSONs (about 190 KiB total). Each JSON cohort also has a seed-1000 configuration snapshot for checking the simulation preset. The short thalamus CSV is already sufficient for plotting. Its [source inventory](../../../A1_OUinp/dev_scratch/paper_figure_data_oct19/data/inventories/thalamus_fading_table_sources.json) records the historical rate cache and config paths. For full A1, the JSON rates and the 645 per-seed errors in `supplementary_a1_control_rates.csv` agree. Use the JSONs as the example input and the CSV as a reference.

### Historical archive mapping

The HPC paths below are provenance for saved files and optional explicit archive access. The default examples will read from the clean checkout.

`exp_results_hpc/batch_rxbkg_state1_mech1/<batch>/<run>/`

| Destination under `saved_results/` | Historical batch | Historical run directory |
| --- | --- | --- |
| `connected/cortex` | `net_newsec_ee_fade_var_seed` | `exp_ctx_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` |
| `connected/thalamus_long` | `net_newsec_ctrl_var_seed` | `exp_thal_nseed_15_t_200.0_220.0_wmult_0.25_ee_0.5` |
| `background_tuning/validation/cortex` | `net_newsec_ee_fade_var_seed` | `exp_ctx_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` |
| `background_tuning/validation/thalamus` | `net_newsec_ee_fade_var_seed` | `exp_thal_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` |
| `connected/thalamus_short` | `net_newsec_ee_fade_var_seed` | `exp_thal_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` |
| `connected/full_a1` | `net_newsec_ctrl_var_seed` | `exp_a1_ee_full_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5` |

Put the name-to-path mapping in [`analysis/background_tuning/archive.py`](../../analysis/background_tuning/archive.py) when adding archive-backed reading. Keep the existing `archive_path('validation', 'cortex')` and `'thalamus'` lookups working. Keep the original `result_<JOB>_seed_<SEED>.json` filenames.

## Proposed additions to A1_tuning

```text
saved_results/background_tuning/validation/
  cortex/results/result_*.json
  thalamus/results/result_*.json
saved_results/connected/
  cortex/results/result_*.json
  thalamus_long/results/result_*.json
  thalamus_short/rates_per_seed.csv
  full_a1/results/result_*.json
analysis/background_tuning/validate_rates.py
examples/connected/
  plot_validation_boxplots.py
  write_validation_tables.py
  README.md
exp_configs/background_tuning/validation/     # all-surrogate presets
exp_configs/connected/                       # recurrent presets
doc/tuning_data_flow_conn_diagram.md
exp_results/background_tuning/validation/     # new all-surrogate runs
exp_results/connected/                       # new connected runs and comparison outputs
```

## Transfer order

1. **Copy the four main cohorts.** Create the first four `results/` directories above and copy the 15 `result_*.json` files into each. Record each local source, historical run, averaging window and expected population set in the example README. This also supplies the blue series pending in the unconnected diagram.
2. **Extract one rate-error calculation and two output scripts.** Use the centered `plot_rates()` in `net_newsec_ee_fade_var_seed/compare_rates.ipynb` and `net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb` for box order and styling. Use `code/build_population_error_table.py` in the source investigation for the table calculation. In `validate_rates.py`, read `rates` and `t_limits_r`, check the 15 seeds and active population keys, exclude `*frz` source populations, and subtract the shared target from the measured rate. Pass the same errors to both scripts. Compare means and sample SDs with the cached `population_error_table_{cortex,thalamus}.csv` columns `Fully recurrent` and `All-surrogate`, corresponding to `Original` and `All-surr.` in the manuscript.
3. **Add the supplementary series.** Write the 105 selected CSV rows to `saved_results/connected/thalamus_short/rates_per_seed.csv` and copy the 15 full A1 result JSONs. Use the same error calculation to reproduce the S1 red and S2 blue series. Track original S1/S2 plotting and final assembly as open provenance items. Add the extracted diagram and link the shared data and analysis from the unconnected diagram. Distinguish files in Git, historical sources, and pending simulation or plotting steps.
4. **Extract simulation presets.** From the two historical experiment folders under `../A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/`, use `exp_cfg.py`, `batch_params.py` and the saved configs to recover each run. The current short-batch `exp_cfg.py` selects `thal_irem_ire_fade`, so verify each preset against its saved settings. Preserve active populations, split and frozen pathways, tonic currents, duration, averaging window, and the per-population seed assignment. Compare the old `run_exp.py` subnet build order with the clean `../A1/netParams.py` before defining the interface. The two source folders share byte-identical `ibkg_mech1_verest_-70_thal_spkthr.json`, `mech_changes_1.json` and `target_sec_1.json` with the existing coarse-scan configs. Give these one shared config location and update their readers when extracting the simulator.

### Checked and pending

- **Checked locally** Full seed sets, averaging windows and active populations for the five JSON cohorts. All 36 cortical and seven thalamic rows match both cached table columns to two decimal places. Short-thalamus CSV coverage and targets match the shared target table.
- **Pending** Import, executable examples and the new diagram. Full job archives, raw spikes, fader/controller conditions, and figures beyond these comparisons can be handled in their own stages. Revisit an HPC or Zenodo dataset only for a named missing input.
