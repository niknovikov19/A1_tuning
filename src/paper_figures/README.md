# Reproduce paper figures

Install the packages in the [quick start](../../README.md#quick-start) and run the commands from the repository root.

```sh
python -m src.paper_figures
python -m src.paper_figures.fig2
python -m src.paper_figures.fig2 fig2c
```

The first command renders all 17 PNGs. The second renders all four supported Figure 2 panels. The third renders Figure 2C alone. To render any single image through the package, append its selector from the index to `python -m src.paper_figures`, for example `python -m src.paper_figures fig2c`. The commands save the listed filenames under `demo_outputs/paper_figures/` and can replace earlier outputs.

| Publication label | Image | Module | Supplied inputs | Selector | PNG filename |
| --- | --- | --- | --- | --- | --- |
| Figure 2B | IT5A coarse rate map and fitted fine-scan region | [`fig2`](fig2.py) | [Coarse grid](../../data/background_tuning/firing_rate_grids/coarse_scan.csv), [IT5 fit settings](../../data/background_tuning/fine_scan_regions/regions_it5.json) | `fig2b` | `fig2b.png` |
| Figure 2C | IT5A fine rate map, 5 Hz contour and selected point. [Contour and manuscript notes](../exploration/background_tuning.md#reproduce-the-panels-and-tables) | [`fig2`](fig2.py) | [Coarse and fine grids](../../data/background_tuning/firing_rate_grids/), [IT5 fit settings](../../data/background_tuning/fine_scan_regions/regions_it5.json), [targets](../../data/sim_params/target_state_1.csv) | `fig2c` | `fig2c.png` |
| Figure 2D | IT5A firing-rate trace. [Recording and window](spike_traces.md) | [`fig2`](fig2.py) | [IT5A spikes](../../data/cortex/exp_unconnected_6s_10s/spikes_it5a_seed_1000.npz), [targets](../../data/sim_params/target_state_1.csv) | `fig2d` | `fig2d.png` |
| Figure 2E | IT5A firing-rate distribution across seeds. [Missing seed 1003](../exploration/boxplots.md#reproduce-the-panels) | [`fig2`](fig2.py) | [Cortex rates](../../data/cortex/firing_rates.csv) | `fig2e` | `fig2e.png` |
| Figure 3C | Cortical firing-rate errors with surrogate and recurrent inputs | [`fig3`](fig3.py) | [Cortex rates](../../data/cortex/firing_rates.csv) | `fig3c` | `fig3c.png` |
| Figure 4C | Cortical firing-rate errors with surrogate and faded E–E inputs | [`fig4`](fig4.py) | [Cortex rates](../../data/cortex/firing_rates.csv) | `fig4c` | `fig4c.png` |
| Figure 5D | Thalamic firing-rate errors for surrogate, recurrent, feedback and static correction conditions | [`fig5`](fig5.py) | [Thalamus rates](../../data/thalamus/firing_rates.csv) | `fig5d` | `fig5d.png` |
| Figure 5E | Trial-level thalamic controller outputs and population medians. [Scale and nA conversion](../exploration/boxplots.md#reproduce-the-panels) | [`fig5`](fig5.py) | [Input corrections](../../data/thalamus/exp_feedback_correction/input_corrections.json) | `fig5e` | `fig5e.png` |
| Figure 5—figure supplement 1 | Thalamic firing-rate errors across seven surrogate, recurrent and fading conditions | [`fig5_s1`](fig5_s1.py) | [Thalamus rates](../../data/thalamus/firing_rates.csv) | `fig5_s1` | `fig5_s1.png` |
| Figure 5—figure supplement 2 | Controller traces for TC, HTC and TCM. [Recording and signals](controller_traces.md) | [`fig5_s2`](fig5_s2.py) | [Controller CSVs](../../data/thalamus/exp_feedback_correction/controller_traces_seed_1000/) | `fig5_s2` | `fig5_s2.png` |
| Figure 5—figure supplement 3 | Controller traces for TI, IRE, TIM and IREM. [Recording and signals](controller_traces.md) | [`fig5_s3`](fig5_s3.py) | [Controller CSVs](../../data/thalamus/exp_feedback_correction/controller_traces_seed_1000/) | `fig5_s3` | `fig5_s3.png` |
| Figure 6A | Full A1 firing-rate errors after E–E fading with thalamic input correction | [`fig6`](fig6.py) | [Full A1 rates](../../data/full_a1/firing_rates.csv) | `fig6a` | `fig6a.png` |
| Figure 6B | Full A1 spike rasters in two time windows. [Recording and windows](spike_traces.md) | [`fig6`](fig6.py) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz) | `fig6b` | `fig6b.png` |
| Figure 6C | IT3 firing-rate traces in the raster windows. [Recording and windows](spike_traces.md) | [`fig6`](fig6.py) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz), [targets](../../data/sim_params/target_state_1.csv) | `fig6c` | `fig6c.png` |
| Figure 6—figure supplement 1 | Full A1 firing-rate errors with and without E–E fading and thalamic input correction | [`fig6_s1`](fig6_s1.py) | [Full A1 rates](../../data/full_a1/firing_rates.csv) | `fig6_s1` | `fig6_s1.png` |
| Figure 6—figure supplement 2 | Thalamic and cortical excitatory firing-rate traces. [Recording and window](spike_traces.md) | [`fig6_s2`](fig6_s2.py) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz), [targets](../../data/sim_params/target_state_1.csv) | `fig6_s2` | `fig6_s2.png` |
| Figure 6—figure supplement 3 | Cortical inhibitory firing-rate traces. [Recording and window](spike_traces.md) | [`fig6_s3`](fig6_s3.py) | [Full A1 spikes](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz), [targets](../../data/sim_params/target_state_1.csv) | `fig6_s3` | `fig6_s3.png` |

Each panel function has the same name as its selector and returns a Matplotlib figure and axes. See the [table guide](../paper_tables/README.md) for Tables S4–S7.
