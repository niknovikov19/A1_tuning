# Build the reference rate tables and grids

Both builders are complete. All five regenerated CSVs matched the references. [Project checklist](../notes.md)

This brief records the implementation decisions for the two permanent Python commands and the five reference CSVs they generate. The initial build uses the complete local JSON collection.

## Agreed repository layout

**Follow the [repository layout and output rules](../../../README.md) for every analysis script and example.** All paths are relative to the `A1_tuning` root.

| Directory | Decision |
| --- | --- |
| `model_code/exp_configs/` | Keep the simulation definitions and draft presets. Finish the simulation setup in a later step. The CSV builders read each job's saved configuration from `data/sim_outputs/`. |
| `inputs/` | Keep the [five shared inputs](../../../inputs/README.md) in Git. Both builders select populations by name from `target_state_1.csv`. The simulations also use the mechanism changes, target sections, tonic currents and synaptic weights. |
| `analysis/` | Move the existing `analysis/background_tuning/` to `_legacy/analysis/background_tuning/`. Keep `analysis/` for reusable processing code. Add the shared reader and both builders at the paths below, recreating `analysis/background_tuning/` for the grid builder. |
| `examples/` | Move the current `examples/unconnected/` scripts and README together to `_legacy/examples/unconnected/`. Later, rebuild the demos around the combined CSV grids and write generated files to the ignored `demo_outputs/` directory. |

Use the Git-ignored `_legacy/` at the repository root for these code archives. The separate `dev_scratch/tuning_proc_cleanup/_legacy/` holds historical notes. Keep development utilities in `dev_scratch/`.

Retire `archive.py` with its historical HPC path mapping. The shared `analysis/batch_json.py` reader replaces `batch_utils.py` for CSV extraction. Preserve `fit_regions.py` and `select_rates.py` as sources for the later region-fitting and rate-selection work. Both CSV commands must run with the standard library and checked-in code alone.

## Two ways to use the data

| Path | Inputs and result |
| --- | --- |
| Use the reference CSVs | A clean checkout supplies all five CSVs. Read them directly for downstream analysis. |
| Rebuild the same CSVs | Save the release archive in `data/_temp/` and extract it from the repository root so it populates `data/sim_outputs/`. Run the two checked-in commands below. Both paths use the same CSV schemas. |

These paths follow the [project decisions](../notes.md#data-and-reproduction). The release dataset goes on Zenodo. A versioned dataset URL or DOI still needs to be recorded when the archive is published. From a clean checkout, test the unpack-and-rebuild path with a local copy of the assembled dataset. Document the actual Python version and commands needed to reproduce that check in [data/README.md](../../../data/README.md).

## Inputs available to the implementing agent

Use the merged tree at `A1_tuning/data/sim_outputs/`. The [.gitignore](../../../.gitignore) already excludes this tree and the staging directory `data/_temp/`. Keep the five CSVs and [the shared targets](../../../inputs/target_state_1.csv) in Git.

The [transfer inventory](hpc_data_transfer.md) records the source and destination of every scan group and seeded run. It also records the [earlier result sources](hpc_data_transfer.md#earlier-local-results) and the [completed transfer](hpc_data_transfer.md#completed-transfer). In brief:

- `data/_temp/a1_tuning_hpc_data.tar.gz` is the archive already built on HPC by [collect_hpc_data.py](../collect_hpc_data.py), downloaded and unpacked. Its 20,348 JSONs supplied both files for the scan jobs and three added seeded runs, plus the configurations for the 20 runs whose results were already local.
- The merged tree adds the 288 result JSONs from those 20 runs. The complete input is 20,636 JSONs in 10,318 cfg/result pairs. This tree is the source for the Zenodo dataset, with the same `data/sim_outputs/` paths inside the release archive. The HPC transfer archive is a record of the import step.

## Permanent Python commands

Run from the repository root. Use the permanent command interface:

```sh
python -m analysis.build_rate_tables
python -m analysis.background_tuning.build_rate_grids
```

Both commands read `data/sim_outputs/` and write to `demo_outputs/` by default. Mirror the reference paths under the output root. Use `--sim-outputs PATH` or `--output-root PATH` to override either location. Reserve `--output-root data` for intentional reference updates. Both commands use the tracked `inputs/target_state_1.csv`. Verify the commands with Python 3 and its standard library alone.

### Shared JSON reading

Create a small shared reader in `analysis/batch_json.py` and use it from both commands. Keep it in the repository. Read one cfg/result pair at a time using `pathlib` and `json`. Use the filename contract already implemented by [`job_files()` in the archive builder](../collect_hpc_data.py). Index files in `cfg/` and `results/` by the full suffix after their respective prefixes. Check for matching sets and report missing counterparts or invalid records with paths. Expose `simConfig` and the result dictionary to the caller. Keep the archive's historic file counts and path mappings in the inventory.

Use [`sim_data_analyzer/batch_xr.py`](../../../../sim_data_analyzer/batch_xr.py) as a development reference. `load_job_json()` shows UTF-8 decoding and single-file resolution. The first loop in `extract_batch_params_to_xr()` shows how to read values from `simConfig` while keeping their job identity. The [IT5A replay](../../../../A1_OUinp/dev_scratch/tuning_proc_cleanup/fig2c_replay/replay.py) shows how to select a result by exact suffix. Adapt just the file-reading logic needed by the shared reader. The runtime uses ordinary dictionaries and CSV via the standard library.

Use these historical implementations to check field selection and units. Notebook cell indices are zero-based.

| Historical source | What to inspect |
| --- | --- |
| [Cortex and full A1 notebook](../../../../A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb) and [thalamus notebook](../../../../A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb), cells 1–2 | Load target-population names, then read rates for each available population and trial. |
| [Coarse notebook](../../../../A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb), cells 3 and 6, and [fine notebook](../../../../A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/select_rx_points.ipynb), cells 5–6 | Join parameter coordinates to result rates via job IDs. See the original [`batch_utils.py`](../../../../A1_OUinp/analysis/ou_tuning/batch_utils.py) for the join. |

### Circuit tables

Read `<circuit>/<run>/{cfg,results}/` under the JSON root. Write `rate_tables/cortex.csv`, `rate_tables/thalamus.csv` and `rate_tables/full_a1.csv` under the output root.

```csv
run,seed,pop_name,t_start,t_end,rate,target_rate,rate_error
```

1. Discover run directories by their `cfg/` and `results/` subdirectories. Set `run` to the full path relative to the circuit, with forward slashes. Preserve nested names such as `ee_fading_corrected/20s_3seeds`.
2. Pair `cfg_<job>_seed_<seed>.json` and `result_<job>_seed_<seed>.json` within the run. Parse `seed` as an integer and check it against `simConfig.seed_main`.
3. Take `t_start` and `t_end` from the result's `t_limits_r` in seconds. Check the values against `simConfig.t0_calc` and `simConfig.duration`, converted from milliseconds.
4. For each target population present in the result's `rates`, write one row with its measured `rate` in Hz. Use the notebook's target-name lookup so frozen surrogate keys do not enter the comparison table. Require unique `pop_name` keys in the target CSV and calculate `rate_error = rate - target_rate` in Hz. Keep zero rates and source precision.
5. Require a unique `(run, pop_name, seed)` key within each CSV. Sort by `run` alphabetically, then `pop_name` alphabetically, then `seed` numerically.

### Scan grids

Read `background_tuning/<stage>/<group>/{cfg,results}/` under the JSON root. Combine the groups into one CSV per stage.

| Path under the output root | CSV header |
| --- | --- |
| `background_tuning/rate_grids/coarse_scan.csv` | `group,job_id,pop_name,rxe,rxi,rate` |
| `background_tuning/rate_grids/fine_scan.csv` | `group,job_id,pop_name,drxe_pos,rxi_pos,rate` |

1. Use the directory name for `group`. Pair files within the group by their full suffix and extract the numeric job ID from its first field. Require each job ID to identify one pair within the group.
2. In the coarse grid, read `simConfig.rxe` and `simConfig.rxi` and divide by 1,000 to convert Hz to kHz. In the fine grid, write the integer `simConfig.drxe_num` and `simConfig.rxi_num` as `drxe_pos` and `rxi_pos`.
3. Write one row per population present in both the result's `rates` and `inputs/target_state_1.csv`. Apply the same filter as the circuit tables before validating rates. Preserve zero rates and require finite values for selected populations. Preserve absent population–point combinations as absent rows. The sole measurement column is `rate` in Hz.
4. Require a unique `(group, job_id, pop_name)` key within each CSV. Sort by that key, with numeric `job_id`.

## Initial verification

- Use the [import inventory and verified counts](hpc_data_transfer.md#completed-transfer) for the first build. Distinguish cortex `unconnected_6s_10s` (Fig. 2E, 6–10 s, 14 seeds, missing 1003) from `unconnected` (Fig. 3C and Table S5, 7–10 s, 15 seeds). Retain the separate three-seed full A1 run.
- The combined grids matched the IT5 and TC/HTC/TCM coarse subsets and the IT5A fine subset during initial verification. The three comparison CSVs are archived locally under `_legacy/saved_results/background_tuning/{coarse_scan,fine_scan}/`.
- From a clean checkout with the unpacked JSON tree, run both commands without arguments and verify that they write to `demo_outputs/`. Compare the resulting five files against the reference CSVs by key and value. Record the commands, row counts and any discrepancies. Keep these migration checks out of the reader.
