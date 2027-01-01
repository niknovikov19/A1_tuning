# Data for the paper

All inputs for the [figures](../src/paper_figures/README.md) and [tables](../src/paper_tables/README.md) are included here. Each circuit has one firing-rate table. Recordings from individual experiments sit alongside it in folders named after the experiment.

| Paper results | Dataset | What was measured |
| --- | --- | --- |
| Fig. 2B–C, Table S7 | [Background tuning](#background-tuning) | Population responses to excitatory and inhibitory input rates |
| Fig. 2D–E, 3C, 4C, Table S5 | [Isolated cortex](#isolated-cortex) | IT5A spike times and cortical population rates |
| Fig. 5D–E, Fig. 5 supplements 1–3, Tables S4 and S6 | [Isolated thalamus](#isolated-thalamus) | Population rates, controller signals and learned input corrections |
| Fig. 6A–C, Fig. 6 supplements 1–3, Tables S5 and S6 | [Full A1](#full-a1) | Population rates and individual cell spike times |

The [shared simulation inputs](sim_params/README.md) include the [target firing rates](sim_params/target_state_1.csv) for all three circuits. To trace a result back to simulation files, see [Rebuilding datasets](#rebuilding-datasets).

## Background tuning

For each of 43 populations, the simulations varied the rates of excitatory and inhibitory background input and measured the population's firing rate. The coarse scan locates a region of input pairs to explore more densely in the fine scan. The fine scan guides the choice of a pair that gives the target firing rate. Figures 2B–C illustrate these steps for IT5A.

| Step | Data in `background_tuning/` | Paper result |
| --- | --- | --- |
| Measure responses over a broad range | [Coarse grid](background_tuning/firing_rate_grids/coarse_scan.csv) | Fig. 2B, Table S7 |
| Fit a region for each population | [Fit settings and regions](background_tuning/fine_scan_regions/) | Fig. 2B–C, Table S7 |
| Measure responses inside each region | [Fine grid](background_tuning/firing_rate_grids/fine_scan.csv) | Fig. 2C |

<details>
<summary>Grid coordinates, units and saved input selections</summary>

Both grids identify a measurement by `group`, `job_id` and `pop_name`. The response is `rate` in Hz.

- **Coarse grid.** `rxe` and `rxi` are excitatory and inhibitory input rates in kHz.
- **Region files.** Each `regions_<group>.json` stores contour levels (Hz) and dimensionless margins in `params`. The fitted `regions` give the origin and dimensions in Hz and a dimensionless slope.
- **Fine grid.** `drxe_pos` and `rxi_pos` are integer positions within the fitted region.

The [IT5A selection record](background_tuning/selected_input_rates/it5a_rate_selection_details.json) gives the target, smoothing window, contour vertex and selected rates in Hz. See the [Fig. 2C contour comparison](../src/exploration/background_tuning.md#reproduce-the-panels-and-tables) for the difference from the manuscript image.

The [simulation input table](background_tuning/selected_input_rates/background_input_rates_by_population.csv) combines the selected rates and targets in Hz with coefficients of variation, synaptic weights and target sections used by the [experiment configurations](../src/model/exp_configs/README.md).

</details>

## Circuit firing rates

To find a trial, choose the circuit’s `firing_rates.csv` and filter by experiment ID (`run`), population (`pop_name`) and trial (`seed`). Several circuits share experiment IDs. Only experiments with additional recordings or correction data have their own folders alongside the CSV.

<details>
<summary>CSV columns, units and missing values</summary>

| Columns | Meaning |
| --- | --- |
| `run`, `pop_name`, `seed` | Experiment, population and trial identifier, in sort order |
| `t_start`, `t_end` | Measurement window in seconds |
| `rate`, `target_rate` | Measured and target firing rates in Hz |
| `rate_error` | Measured rate minus target rate in Hz |

In both circuit tables and scan grids, zero means a measured rate of zero. Missing measurements have no row.

</details>

### Isolated cortex

[Population rates by trial](cortex/firing_rates.csv) / [IT5A spikes](cortex/exp_unconnected_6s_10s/spikes_it5a_seed_1000.npz) (pooled times in seconds and cell count)

| Paper result | Measurement | Experiment |
| --- | --- | --- |
| Fig. 2D | IT5A rate trace | `exp_unconnected_6s_10s`, seed 1000 |
| Fig. 2E | IT5A trial means | `exp_unconnected_6s_10s`, [14 measured trials](../src/exploration/boxplots.md#reproduce-the-panels) |
| Fig. 3C, Table S5 | Surrogate vs. recurrent inputs | `exp_unconnected` and `exp_connected` |
| Fig. 4C, Table S5 | Surrogate input vs. gradual restoration of recurrent excitatory-to-excitatory (E–E) input | `exp_ee_surrogate` and `exp_ee_fading` |

<details>
<summary>Worked example — find the Fig. 2D trial in Fig. 2E</summary>

1. Open [cortex/firing_rates.csv](cortex/firing_rates.csv).
2. Select `run = exp_unconnected_6s_10s`, `pop_name = IT5A` and `seed = 1000`.
3. Read the mean rate of **4.924791 Hz** over 6–10 s, against a target of 5 Hz. This is one observation in Fig. 2E. Fig. 2D shows the [time-varying rate](../src/paper_figures/spike_traces.md) from 1–10 s for the same trial.

Under `sim_outputs_raw/cortex/exp_unconnected_6s_10s/`, pair `cfg/cfg_00000_seed_1000.json` with `results/result_00000_seed_1000.json`. Check `rates.IT5A` and `t_limits_r` in the result.

</details>

### Isolated thalamus

In `exp_feedback_correction`, the controller learns a correction for each population in each trial. In `exp_static_correction`, every trial uses the population medians learned across 15 trials.

| Paper result | File in `thalamus/` | Measurements |
| --- | --- | --- |
| Fig. 5D, Table S6 | [Firing rates](thalamus/firing_rates.csv) | Surrogate, recurrent, feedback and static conditions. [Experiment IDs and windows](../src/paper_tables/README.md#tables-s5-and-s6) |
| Fig. 5 supplement 1 | [Firing rates](thalamus/firing_rates.csv) | [Seven connectivity conditions](../src/paper_figures/fig5_s1.py) |
| Fig. 5E, Table S4 | [Input corrections](thalamus/exp_feedback_correction/input_corrections.json) | Controller outputs and corresponding currents, seeds 1000–1014 |
| Fig. 5 supplements 2–3 | [Controller traces](thalamus/exp_feedback_correction/controller_traces_seed_1000/) | One time series per population, seed 1000 |

<details>
<summary>Controller signals and conversion from Hz to nA</summary>

Both exports come from `exp_feedback_correction`. The [trace CSVs](../src/paper_figures/controller_traces.md) record `time_ms` in milliseconds and `e`, `m`, `u`, `z` in Hz.

Fig. 5E shows `z_per_job` and its population medians in Hz. Table S4 uses `I_per_job` and `I_median` in nA. The conversion is `I = metadata.mu_gain × z`, with a gain of 0.005 nA/Hz.

</details>

### Full A1

Use the full experiment ID when looking up a trial in [full_a1/firing_rates.csv](full_a1/firing_rates.csv). The two 20 s experiments give different rates for seeds 1000–1002, even though the saved configurations for seed 1000 are identical.

| Paper result | Source | Measurement window |
| --- | --- | --- |
| Fig. 6A, Tables S5 and S6 | Firing rates from `exp_ee_fading_corrected_20s_15seeds` | 15–20 s |
| Fig. 6B–C, Fig. 6 supplements 2–3 | Spike recording from `exp_ee_fading_corrected_20s_3seeds`, seed 1000 | [Panel-specific windows](../src/paper_figures/spike_traces.md) |
| Fig. 6 supplement 1 | Firing rates from the four conditions below | 10–15 s |

[Figure 6 supplement 1](../src/paper_figures/fig6_s1.py) combines two interventions in the full network. E–E fading gradually restores recurrent cortical excitation. The fixed correction adds a population-specific current to thalamic cells.

| Cortical E–E inputs | No thalamic correction | Fixed thalamic correction |
| --- | --- | --- |
| Recurrent throughout | `exp_connected` | `exp_connected_corrected` |
| Gradually restored | `exp_ee_fading` | `exp_ee_fading_corrected_15s_15seeds` |

The [full A1 recording](full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz) contains per-cell spike times in seconds, cell IDs and population sizes for seed 1000 of the three-seed experiment. The [raster and trace panels](../src/paper_figures/spike_traces.md) use different portions of the full 20 s recording.

## Rebuilding datasets

| To regenerate | Required inputs |
| --- | --- |
| Circuit firing-rate tables and scan grids | Optional raw JSON pairs and the table of target firing rates |
| Fitted regions and selected input rates | Included grids, fit settings and the table of target firing rates |

The [preparation commands](../src/data_preparation/README.md) write to `demo_outputs/data/`. The selection step produces `selected_rates.csv` with one input pair per population. The repository supplies the spike recordings, controller traces and input corrections directly.

### Optional raw simulation JSONs

The optional files belong under `data/sim_outputs_raw/` (ignored by Git).

| Simulation | Directory |
| --- | --- |
| Circuit experiment | `<circuit>/<run>/` |
| Background scan | `background_tuning/<coarse_scan or fine_scan>/<group>/` |

Within each directory, pair `cfg/cfg_<suffix>.json` (configuration in `simConfig`) with `results/result_<suffix>.json` (measurements in `rates`) by matching the suffix.
