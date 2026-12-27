# Extract all-surrogate A1 tuning

[Verified settings and run list](tuning_data_flow_unconn.md) · [Original data flow](tuning_data_flow_unconn_diagram.md) · [Extracted data flow](../../doc/tuning_data_flow_unconn_diagram.md) · [Data access](notes.md#agreed-data-workflow-for-migration)

Copy from `../A1_OUinp/exp_configs/` into `A1_tuning/exp_configs/`. Scans refers to the parent directory in each tree.

| Name | Source | Destination |
| --- | --- | --- |
| Scans | `batch_rxbkg_unconn_state1_mech1/` | `background_tuning/` |
| Coarse | `Scans/pops_inpsur_newsec_var_rxe_rxi/` | `background_tuning/coarse_scan/` |
| Fine | `Scans/pops_inpsur_newsec_var_drxe_rxi/` | `background_tuning/fine_scan/` |
| Validation | `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/` | `background_tuning/validation/` |

## 1. Create the working tree and copy fixed inputs

- [x] Map short names to historical inputs in [archive.py](../../analysis/background_tuning/archive.py). Use `archive_path('fine_scan', 'it5')` for local inputs. Pass `root=` at the entry point for an external archive.
- [x] Create Coarse, Fine, Validation and `examples/unconnected/`. Add `/exp_results/` to `.gitignore` before staging any batch data.
- [x] Copy each scan's `batch_params.py`, `target_sec_1.json`, `mech_changes_1.json`, `ibkg_mech1_verest_-70_thal_spkthr.json` and `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` into its matching directory.
- [x] Copy the 13 `Fine/regions/regions_*.json` files into `saved_results/background_tuning/fit_regions/`. Keep one shared target CSV at `saved_results/background_tuning/target_state_1.csv` and the combined input table into `saved_results/background_tuning/select_rates/background_input_rates_by_population.csv`. Write new outputs to local `exp_results/background_tuning/<stage>/`.

## 2. Extract the analysis code

Create these modules in `analysis/background_tuning/`. Resolve archived inputs once per run and pass the directory to the readers. Keep plots in the examples.

| New file | Source and operation |
| --- | --- |
| `batch_utils.py` | Retain `extract_batch_params_to_xr()` and its dependencies from the original module. Extract the config/result join from both scan notebooks. |
| `select_rates.py` | From `Scans/select_rx_points.ipynb`, extract map allocation, loading, `prepare_maps()`, `calc_rxe()` and the CSV/JSON writers. Allow the selector to accept an existing map. |
| `fit_regions.py` | Extract the map loader and fit from `Scans/proc_batch.ipynb`, section `2D batch (rxe, rxi)`. Keep the thalamic fit. Recover the cortical variant from history or implement the [documented rule](tuning_data_flow_unconn.md#fit-the-fine-search-region). |
| Validation outputs | Plot the blue series in Figs. 3C and 5D and report the All-surr. columns of Tables S5 and S6 from the same per-seed errors. |
| `validate_rates.py` | Extract the all-surrogate error and summary calculations from `Validation/compare_rates.ipynb` and the sibling `net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb`. |

- [x] Extract the [coarse batch reader](../../analysis/background_tuning/batch_utils.py) and [region fitting](../../analysis/background_tuning/fit_regions.py). The cortical fit comes from `proc_batch.ipynb` at `800da17` and the thalamic fit from the same notebook at `0a89485`.
- [x] Extract the [rate selector](../../analysis/background_tuning/select_rates.py) for prepared fine maps and both selection files.
- [ ] Connect the shared batch reader to fine-map construction.

## 3. Isolate the A1 simulation setup

- [ ] Create trimmed `exp_cfg.py` files in Coarse and Fine. Keep `get_mech_changes()`, `apply_exp_cfg()` and `modify_net_params()`. Extract the rate calculation used by `post_run()` from `analysis/ou_tuning/sim_res_proc_utils.py`.
- [ ] Rebuild the 13 group presets from the [saved scan settings](tuning_data_flow_unconn.md#saved-results). Select the group and grid limits by preset.
- [ ] Extract the surrogate setup from `run_exp.py` into `Scans/build_subnet.py`. Compare the builder inputs with `../A1/netParams.py` before reusing `../A1/subnet_builder/`. Document the model revision and call order in `Scans/README.md`.
- [ ] Extract only `ctx_unconn` and `thal_unconn` settings and seed handling into Validation's `exp_cfg.py` and `batch_params.py`. Copy their required fixed inputs.

## 4. Add local examples and check the transfer

- [x] Create `examples/unconnected/select_it5a_rates_from_fine_scan.py`. Keep `it5a_grid.csv` under `saved_results/background_tuning/fine_scan/` and `it5a_rate_selection_details.json` under `saved_results/background_tuning/select_rates/`. Check for 8705 and 2081 Hz.
- [x] Add `examples/unconnected/fit_regions_from_coarse_scan.py` with compact maps for IT5 and thalamic relay populations under `saved_results/background_tuning/coarse_scan/`. Verify all five fitted regions against the saved JSONs and Table S7. Document inputs, outputs, and usage in [the example README](../../examples/unconnected/README.md).
- [ ] Add a `validate_rates.py` example with the saved `ctx_surr` and `thal_surr` summaries.
- [ ] Extend the grid and region checks to the remaining groups, including skipped points. Compare all 43 selected rows with the reference CSV and Table S3, and validation statistics with Tables S5–S6.
- [x] Run both examples in an isolated copy using only repository files. Both default commands run offline.
- [ ] Record any external archives needed for the additional release workflows.
