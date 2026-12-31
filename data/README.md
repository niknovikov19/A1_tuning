# Reference data

The files tracked under `data/` contain the inputs for all [paper figures](../src/paper_figures/README.md) and [tables](../src/paper_tables/README.md). Three circuit firing-rate CSVs, two scan grids, fitted regions and a rate-only background selection can be regenerated with the [data preparation commands](../src/data_preparation/README.md). The spike NPZs, controller trace CSVs, and thalamic input correction JSON are supplied inputs for this release.

## Shared simulation inputs

[Shared inputs](sim_params/README.md) describes the five files used by the experiment configurations. The [target table](sim_params/target_state_1.csv) lists `pop_name` and `target_rate` in Hz. Both CSV builders use it to retain biological populations of interest and exclude frozen surrogate inputs. The circuit builder also uses the targets to compute signed rate errors.

## Circuit firing-rate tables

| Circuit | Tracked CSV | Rows | Source JSON directory |
| --- | --- | ---: | --- |
| Isolated cortex | [cortex/firing_rates.csv](cortex/firing_rates.csv) | 2,664 | `sim_outputs_raw/cortex/` |
| Isolated thalamus | [thalamus/firing_rates.csv](thalamus/firing_rates.csv) | 1,050 | `sim_outputs_raw/thalamus/` |
| Full A1 | [full_a1/firing_rates.csv](full_a1/firing_rates.csv) | 4,644 | `sim_outputs_raw/full_a1/` |

Each row records a measured population in one trial. The `run` value matches the experiment directory relative to the circuit's raw JSON directory. Use `run`, `pop_name` and `seed` to identify a row within a circuit. Rows are sorted in that order, with numeric seed order. The table includes the measurement bounds `t_start` and `t_end` in seconds, the measured `rate`, `target_rate` and signed `rate_error` (measured minus target), all in Hz. A recorded zero remains a zero. A missing measurement has no row. These CSVs supply the firing-rate boxplots and Tables S5 and S6.

The cortex experiment `exp_unconnected_6s_10s` has a 6–10 s measurement window and supplies the IT5A measurements for Figure 2E. The thalamus experiment `exp_feedback_correction` adjusts inputs separately in each trial. The `exp_static_correction` experiment uses the resulting fixed medians. Figure 5D and Table S6 compare both with the surrogate and recurrent conditions.

| Full A1 batch with E–E fading and fixed thalamic corrections | Seeds | Rate window (s) | Use |
| --- | --- | --- | --- |
| `exp_ee_fading_corrected_15s_15seeds` | 1000–1014 | 10–15 | Figure 6—figure supplement 1 |
| `exp_ee_fading_corrected_20s_15seeds` | 1000–1014 | 15–20 | Figure 6A and Tables S5 and S6 |
| `exp_ee_fading_corrected_20s_3seeds` | 1000–1002 | 15–20 | Seed 1000 supplies the spike recording for Figures 6B, 6C and Figure 6—figure supplements 2 and 3 |

The 20 s batches have identical saved configurations at seed 1000. Their population rates differ for the three shared seeds. Use the experiment ID as well as the seed when matching the spike recording to the table.

## Spike recordings and thalamic feedback

| Supplied file | Experiment and seed | Contents and units | Use |
| --- | --- | --- | --- |
| [IT5A NPZ](cortex/exp_unconnected_6s_10s/spikes_it5a_seed_1000.npz) | Cortex, `exp_unconnected_6s_10s`, seed 1000 | Pooled IT5A spike times in seconds and population size | Figure 2D |
| [Full A1 NPZ](full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz) | Full A1, `exp_ee_fading_corrected_20s_3seeds`, seed 1000 | Per-cell spike times in seconds, cell identifiers and population sizes | Figures 6B, 6C and Figure 6—figure supplements 2 and 3 |
| [Controller trace CSVs](thalamus/exp_feedback_correction/controller_traces_seed_1000/) | Thalamus, `exp_feedback_correction`, seed 1000 | One CSV per population. `time_ms` in ms and `e`, `m`, `u`, `z` in Hz | Figure 5—figure supplements 2 and 3 |
| [Input correction JSON](thalamus/exp_feedback_correction/input_corrections.json) | Thalamus, `exp_feedback_correction`, seeds 1000–1014 | `z_per_job` in Hz and `I_per_job`, `I_median` in nA. The gain `metadata.mu_gain` converts `z` to current | Figure 5E, Table S4 and fixed correction settings |

See the [spike trace guide](../src/paper_figures/spike_traces.md) for display windows and firing-rate calculations. The [controller trace guide](../src/paper_figures/controller_traces.md) describes the recorded signals and how each is plotted.

### Match a spike recording to a rate-table row

The IT5A recording for Figure 2D is in `cortex/exp_unconnected_6s_10s/spikes_it5a_seed_1000.npz`. In [cortex/firing_rates.csv](cortex/firing_rates.csv), filter to `run = exp_unconnected_6s_10s`, `pop_name = IT5A` and `seed = 1000`. The matching row gives 4.924791 Hz over 6–10 s and a 5 Hz target. Figure 2E uses that rate as one trial observation. Figure 2D uses the spike train to plot a time-varying rate from 1–10 s.

If you have the optional JSONs, the same trial appears under `sim_outputs_raw/cortex/exp_unconnected_6s_10s/`. Its configuration is `cfg/cfg_00000_seed_1000.json`. Its result is `results/result_00000_seed_1000.json`, with the rate in `rates.IT5A` and the measurement window in `t_limits_r`.

## Background tuning

| Tracked dataset | Source and essential fields | Use |
| --- | --- | --- |
| [Coarse grid](background_tuning/firing_rate_grids/coarse_scan.csv), 17,200 rows | `sim_outputs_raw/background_tuning/coarse_scan/<group>/`. Each row stores `group`, `job_id`, `pop_name`, sampled excitatory and inhibitory inputs `rxe` and `rxi` in kHz, and firing `rate` in Hz. | Fitting fine-scan regions, Figure 2B and Table S7 |
| [Fine grid](background_tuning/firing_rate_grids/fine_scan.csv), 14,289 rows | `sim_outputs_raw/background_tuning/fine_scan/<group>/`. Each row stores `group`, `job_id`, `pop_name`, integer positions `drxe_pos` and `rxi_pos`, and firing `rate` in Hz. | Input-rate selection and Figure 2C |
| [Fitted regions and fit settings](background_tuning/fine_scan_regions/) | One `regions_<group>.json` per coarse-scan group. `params` stores the fit inputs, including contour levels in Hz and dimensionless margins. `regions` stores the fitted origin and dimensions in Hz and a dimensionless slope for each population. | Fine scan coordinates, Figure 2B and 2C, and Table S7 |
| [Background inputs by population](background_tuning/selected_input_rates/background_input_rates_by_population.csv) | Historical input table from fine-scan selections. Includes target and selected input rates in Hz, CV, synaptic weights and target section names. | [Experiment settings](../src/model/exp_configs/README.md) |
| [IT5A selection details](background_tuning/selected_input_rates/it5a_rate_selection_details.json) | Saved IT5A target, smoothing window, selected contour vertex and input rates in Hz. | Reference for the [Figure 2C selection](../src/exploration/background_tuning.md#reproduce-the-panels-and-tables) |

Each grid row identifies a measured population at a scan point. Recorded zeros are retained and unmeasured population-point combinations have no row. The fitting command uses both grids, the saved `params` for each group and the target table. It writes regenerated region JSONs and `selected_rates.csv` with one selected excitatory and inhibitory input pair per population. The historical background input table also carries simulation parameters such as weights and target sections.

## Optional raw simulation JSONs

The optional tree under `data/sim_outputs_raw/` contains paired job configurations and rate results. Git ignores this tree. Circuit pairs live under `<circuit>/<experiment>/`, and scan pairs under `background_tuning/<coarse_scan or fine_scan>/<group>/`. Within each directory the two files share a suffix, with `cfg/cfg_<suffix>.json` holding `simConfig` and `results/result_<suffix>.json` holding the measured `rates`.

Use the [data preparation guide](../src/data_preparation/README.md) to rebuild the CSVs if you have these JSONs, or to fit regions and select rates from the grids supplied in Git. Default commands write under `demo_outputs/data/`.
