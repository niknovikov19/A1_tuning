# SpikeData migration for Figs. 2D, 6B, 6C, S3 and S4

**Plan for review.** Begin implementation only when the user requests it. This file defines [first release](first_release.md) Stages 1 to 3. Work in A1_tuning. Mark tasks as verified here, then update the matching stage in first_release.md and [notes.md](notes.md#project-checklist). Stop at the requested stage. Record actual commands, file sizes, results and discrepancies at the end of this file.

## Decisions and current state

The user accepted seed 1000 from the Fig. 2E batch for a new 2D rendering. The original seed remains unknown. The search is closed. The full A1 seed 1000 recording comes from a separate three-seed experiment. Keep these two recordings separate.

The existing full A1 example reads tracked CSVs. The working tree also contains an untracked IT5A example and CSVs. Earlier checks describe those versions only. Use them as regression references. Generate both new inputs directly from their PKLs with the analyzer's standard rounding. The final checkout will contain two native SpikeData NPZ files. Only the raster needs separate cell trains. Population rates need pooled times and the full population size.

## Stage 1. Local analyzer and two NPZ exports

### Agent tasks in execution order

- [ ] Before editing, inspect Git status and preserve the IT5A draft. Save the current five PNGs and numerical baselines under ignored `data/_temp/spike_migration/`. Use a one-time `check_spikes.py` there to call the current `analysis/spike_traces.py` functions `read_spikes`, `population_rate` and `raster_points`. Capture full time axes, raw and smoothed rates for all 43 full A1 populations and separate IT5A, plus the two raster windows as row/time pairs. Use CSVs only for these comparisons. If a reference is unavailable, report which comparison is blocked.
- [ ] Copy exactly `spike_data.py`, `netpyne_res_parse_utils.py` and `data_proc_utils.py` from sibling `../sim_data_analyzer/` into `analysis/sim_data_analyzer/`. The inspected revision was `c9eea731f0d6140907909b19558934eb8ff709e3`. Add an empty local `__init__.py`. In `spike_data.py` change the parser import to `from . import netpyne_res_parse_utils as parse_utils`. Preserve the upstream APIs, algorithms, defaults and NPZ layout. Check the copies against the source. Exclude the upstream package initializer, xarray adapters, cache machinery, tests and notebooks.
- [ ] Locate the two local PKLs below. Verify byte counts and compare embedded configuration, duration, seed and experiment settings with the matching job JSONs. If a temporary copy is missing, copy only the specified PKL from the mounted run into the corresponding ignored `data/_temp/` subdirectory. If the source or configuration is ambiguous, stop and report it.
- [ ] Write one temporary `data/_temp/spike_migration/export_spikes.py` for both recordings. Run it from the repository root in the specified environment, with the root on the Python import path. Load one PKL at a time with `pickle.load`. Call the local `SpikeData.from_sim_result` with the arguments below and then `save()` to separate temporary NPZ files. Use the same local package for extraction and reviewer code. Keep both temporary scripts, PKLs and comparison artifacts out of Git and Zenodo.
- [ ] Reload each temporary NPZ with `SpikeData.load()`. Compare metadata, population order, sizes and every returned spike train against the object before saving. For full A1 also compare cell GIDs and the number of trains per population, including empty trains. Check finite times, recording bounds and totals below. Record sizes. On a mismatch stop before replacing any reference. Copy verified files to the exact Git paths below and check that Git sees both. Keep CSV baselines available through Stage 3.

**PKL stop rule.** Use only `%USERPROFILE%\.conda\envs\netpyne_batch\python.exe` for loading PKLs. If it fails to start, a PKL fails to load or the structure is unexpected, stop immediately. Report the file, interpreter, exact error or unexpected structure and last successful step. Wait for the user. Do not install packages, change environments or try deserialization workarounds.

### Fixed inputs and extraction calls

Both run directories below are relative to `../A1_OUinp/exp_results_hpc/`. Both use `pkl/data_00000_seed_1000.pkl` and `cfg/cfg_00000_seed_1000.json`. Use `t0=0, subtract_t0=True, ms=False, ndigits=6` throughout. Times are in seconds. Leave extraction, rounding, cell membership and serialization to SpikeData. Avoid direct filtering of `spkt` or `spkid`, custom GID tables and precision adjustments.

| Setting | Full A1 | IT5A |
| --- | --- | --- |
| Run | `batch_rxbkg_state1_mech1/net_newsec_var_seed/exp_a1_ee_fade_nseed_3_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5/` | `batch_rxbkg_unconn_state1_mech1/net_newsec_var_seed/exp_ctx_unconn_nseed_15_t_6.0_10.0_wmult_0.25_ee_0.5/` |
| Local PKL directory | `data/_temp/full_a1/` | `%TEMP%\a1_tuning_it5a_seed_1000/` |
| Bytes | 78,647,384 | 378,827,867 |
| Configuration | 20 s, E-E fade 8 to 10 s | 10 s, all recurrent inputs frozen, IT5A excitation 8705 Hz and inhibition 2081 Hz |
| `pop_names` | Flatten `RASTER_GROUPS` from `plot_full_a1.py` in display order. Check against `simConfig.pops_used` and exclude surrogate populations | `['IT5A']` |
| `combine`, `tmax` | `False, 20` | `True, 10` |
| Expected totals | 43 populations, 12,908 cells, 908,125 spikes | 1 population, 359 cells, 18,792 spikes |
| Git path | `data/spikes/full_a1/seed_1000/spikes.npz` | `data/spikes/it5a/seed_1000/spikes.npz` |

### Permanent code requirements

- [ ] The three local modules must import from the checkout using NumPy and SciPy alone. Verify the imported paths. Native `SpikeData.save()` and `SpikeData.load()` must round-trip both representations using the existing pickle-free NPZ reader. Reviewers will start from these files.

## Stage 2. Shared calculation and full A1 panels

### Permanent code requirements

- [ ] Replace the CSV reader, custom population container and duplicated rate algorithm in `analysis/spike_traces.py` with minimal glue for the local analyzer and raster display. Each plotting entry point must load its NPZ once with `SpikeData.load()`. Keep the per-cell object for 6B. For rate panels use `pooled = spikes if spikes.combine_mode else spikes.combine()` once per recording. Calling `combine()` on pooled data raises an error.
- [ ] For requested populations, pass `pooled.get_net_spikes(pop_names)` to `data_proc_utils.calc_net_rate_dynamics` with `time_range=(0, pooled.metadata['tmax'])`, `dt_bin=0.005`, `tau_smooth=0.005` and `ncells={p: pooled.get_pop_size(p) for p in pop_names}`. Use returned seconds and Hz per cell directly. Compute over the entire recording before cropping. Use `tau_smooth=None` for validation of raw rates. Preserve the existing target reader and plot styling.
- [ ] In `examples/spike_traces/plot_full_a1.py`, retain `fig6b`, `fig6c`, `fig_s3`, `fig_s4`, the optional panel argument and existing output filenames. For 6B use `get_pop_spikes(pop)` in ascending order of the corresponding `get_pop_cell_gids(pop)`. Give each train one consecutive row including silent cells. Use GIDs only to preserve the prior row ordering. Keep both windows inclusive. Follow the [panel specifications](first_release.md#verified-panel-specifications) for grouping, axes, colors, targets and fade shading. Apply display offsets only while drawing S3 and S4.

### Agent verification

- [ ] Extend the temporary check script to compare full A1 times, raw rates and smoothed rates to the Stage 1 baselines. Check all 4,000 samples per population, integrated raw counts and shared IT3 samples between 6C and S3. Compare raster row membership and times at analyzer precision. Expected window counts are 65,146 and 66,800. Investigate differences before accepting them. Report unresolved discrepancies without changing analyzer precision.
- [ ] Run `python -m examples.spike_traces.plot_full_a1` and repeat with `fig6c` as the only argument. Verify all four PNGs under `demo_outputs/spike_traces/`, single-panel selection and visual agreement with the saved baselines.

## Stage 3. IT5A and completion of the migration

### Permanent code requirements

- [ ] Adapt the existing `examples/spike_traces/plot_it5a.py` draft. Its `fig2d()` must use the pooled IT5A NPZ and the same Stage 2 rate path. Show 1 to 10 s and a dashed 5 Hz target from `inputs/target_state_1.csv`. Label seconds and Hz. Include the entire visible rate range. Keep the Methods smoothing even though the earlier manuscript curve looks smoother.
- [ ] `python -m examples.spike_traces.plot_it5a` must write `demo_outputs/spike_traces/fig2d.png`. All five panels must work with Python, NumPy, SciPy and Matplotlib after checkout, independently of external analyzer installations, NetPyNE, NEURON, xarray, PKLs and source JSONs.

### Agent verification and cleanup

- [ ] Compare all 2,000 IT5A time and rate samples to the saved baseline. Use `calc_pop_rate` with the pooled spike list, `time_limits=(6, 10)` and `ncells=359` to check the inclusive Fig. 2E mean of 4.924791086350975 Hz against `results/result_00000_seed_1000.json` and the matching cortex table row. Run the 2D command and inspect the PNG for clipping, axes and target.
- [ ] Once all five panels pass, retire only `cells.csv` and `events.csv.gz` in each of the two seed directories. Move the old copies to ignored `_legacy/` preserving relative paths. Remove obsolete CSV-only code and references from the spike workflow. Preserve the shared target CSV and all unrelated datasets.
- [ ] Update `examples/spike_traces/README.md` with the two NPZ paths, extraction modes, units, realization choices, dependencies, commands and PNGs. Describe 2D as the new seed-1000 example. In a temporary clean copy containing the proposed release files, run both commands with no legacy data or sibling packages available. Check all five outputs. Record results and stop before Stage 4. Publication, manuscript edits and changes to other analyses are separate tasks.

## Implementation results

Record verified results here as each stage runs.
