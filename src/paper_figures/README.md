# Reproduce paper figures

Install the packages in the [quick start](../../README.md#quick-start). Run commands from the repository root. Each command saves PNGs in `demo_outputs/paper_figures/` and may replace earlier images.

| What to render | Command |
| --- | --- |
| All 17 images | `python -m src.paper_figures` |
| Figure 2B–E | `python -m src.paper_figures.fig2` |
| Figure 2C only | `python -m src.paper_figures.fig2 fig2c` |

To render any single image, append its selector to `python -m src.paper_figures`, for example `python -m src.paper_figures fig2c`. Each publication label links to the Python file that draws the image.

[Figure 2](#figure-2) · [Figures 3 and 4](#figures-3-and-4) · [Figure 5](#figure-5) · [Figure 6](#figure-6)

## Figure 2

| Panel or supplement | What it shows | Inputs | Selector → output |
| --- | --- | --- | --- |
| [Figure 2B](fig2.py) | IT5A coarse rate map and fitted fine-scan region | [Coarse grid](../../data/background_tuning/firing_rate_grids/coarse_scan.csv), [IT5 fit settings](../../data/background_tuning/fine_scan_regions/regions_it5.json) | `fig2b` → `fig2b.png` |
| [Figure 2C](fig2.py) | IT5A fine rate map, 5 Hz contour and selected point. [Contour and manuscript notes](../exploration/background_tuning.md#reproduce-the-panels-and-tables) | [Coarse and fine grids](../../data/background_tuning/firing_rate_grids/), [IT5 fit settings](../../data/background_tuning/fine_scan_regions/regions_it5.json), [target firing rates](../../data/sim_params/target_state_1.csv) | `fig2c` → `fig2c.png` |
| [Figure 2D](fig2.py) | IT5A firing-rate trace. [Recording and window](spike_traces.md) | [IT5A spikes](../../data/cortex/exp_unconnected_6s_10s/spikes_it5a_seed_1000.npz), [target firing rates](../../data/sim_params/target_state_1.csv) | `fig2d` → `fig2d.png` |
| [Figure 2E](fig2.py) | IT5A firing-rate distribution across seeds. [Missing measurement for seed 1003](../exploration/boxplots.md#reproduce-the-panels) | [Cortex rates](../../data/cortex/firing_rates.csv) | `fig2e` → `fig2e.png` |

## Figures 3 and 4

Figure 3C compares surrogate and recurrent inputs across all cortical projections. Figure 4C changes only excitatory-to-excitatory (E–E) projections. See the [model guide](../model/README.md) for the four conditions.

| Panel or supplement | What it shows | Inputs | Selector → output |
| --- | --- | --- | --- |
| [Figure 3C](fig3.py) | Cortical firing-rate errors with surrogate and recurrent inputs | [Cortex rates](../../data/cortex/firing_rates.csv) | `fig3c` → `fig3c.png` |
| [Figure 4C](fig4.py) | Firing-rate errors with surrogate E–E input or gradual restoration of recurrent E–E input | [Cortex rates](../../data/cortex/firing_rates.csv) | `fig4c` → `fig4c.png` |

## Figure 5

| Panel or supplement | What it shows | Inputs | Selector → output |
| --- | --- | --- | --- |
| [Figure 5D](fig5.py) | Thalamic firing-rate errors with surrogate inputs and with recurrent inputs under three conditions (no correction, feedback or fixed correction) | [Thalamus rates](../../data/thalamus/firing_rates.csv) | `fig5d` → `fig5d.png` |
| [Figure 5E](fig5.py) | Trial-level thalamic controller outputs and population medians. [Scale and nA conversion](../exploration/boxplots.md#reproduce-the-panels) | [Input corrections](../../data/thalamus/exp_feedback_correction/input_corrections.json) | `fig5e` → `fig5e.png` |
| [Figure 5—figure supplement 1](fig5_s1.py) | Thalamic firing-rate errors across seven surrogate, recurrent and fading conditions | [Thalamus rates](../../data/thalamus/firing_rates.csv) | `fig5_s1` → `fig5_s1.png` |
| [Figure 5—figure supplement 2](fig5_s2.py) | Controller traces for TC, HTC and TCM. [Recording and signals](controller_traces.md) | [Controller CSVs](../../data/thalamus/exp_feedback_correction/controller_traces_seed_1000/) | `fig5_s2` → `fig5_s2.png` |
| [Figure 5—figure supplement 3](fig5_s3.py) | Controller traces for TI, IRE, TIM and IREM. [Recording and signals](controller_traces.md) | [Controller CSVs](../../data/thalamus/exp_feedback_correction/controller_traces_seed_1000/) | `fig5_s3` → `fig5_s3.png` |

## Figure 6

| Panel or supplement | What it shows | Inputs | Selector → output |
| --- | --- | --- | --- |
| [Figure 6A](fig6.py) | Full A1 firing-rate errors after E–E fading with thalamic input correction | [Full A1 rates](../../data/full_a1/firing_rates.csv) | `fig6a` → `fig6a.png` |
| [Figure 6B](fig6.py) | Full A1 spike rasters in two time windows. [Recording and windows](spike_traces.md) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz) | `fig6b` → `fig6b.png` |
| [Figure 6C](fig6.py) | IT3 firing-rate traces in the raster windows. [Recording and windows](spike_traces.md) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz), [target firing rates](../../data/sim_params/target_state_1.csv) | `fig6c` → `fig6c.png` |
| [Figure 6—figure supplement 1](fig6_s1.py) | Full A1 firing-rate errors with and without E–E fading and thalamic input correction | [Full A1 rates](../../data/full_a1/firing_rates.csv) | `fig6_s1` → `fig6_s1.png` |
| [Figure 6—figure supplement 2](fig6_s2.py) | Thalamic and cortical excitatory firing-rate traces. [Recording and window](spike_traces.md) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz), [target firing rates](../../data/sim_params/target_state_1.csv) | `fig6_s2` → `fig6_s2.png` |
| [Figure 6—figure supplement 3](fig6_s3.py) | Cortical inhibitory firing-rate traces. [Recording and window](spike_traces.md) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz), [target firing rates](../../data/sim_params/target_state_1.csv) | `fig6_s3` → `fig6_s3.png` |

Each panel function has the same name as its selector and returns a Matplotlib figure and axes. See the [table guide](../paper_tables/README.md) for Tables S4–S7.
