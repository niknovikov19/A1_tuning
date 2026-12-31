# Spike rasters and firing-rate traces

Run from the repository root with Python, NumPy, SciPy and Matplotlib. The plots were checked with Python 3.10, NumPy 1.26, SciPy 1.15 and Matplotlib 3.9.

```sh
python -m pip install numpy scipy matplotlib
python -m src.paper_figures.fig2 fig2d
python -m src.paper_figures.fig6 fig6b
python -m src.paper_figures.fig6 fig6c
python -m src.paper_figures.fig6_s2
python -m src.paper_figures.fig6_s3
```

The commands write PNGs to `demo_outputs/paper_figures/`. Set `MPLBACKEND=Agg` for headless rendering.

| Figure | Output | Contents |
| --- | --- | --- |
| 2D | `fig2d.png` | IT5A rate from 1 to 10 s with a dashed 5 Hz target line |
| 6B | `fig6b.png` | One row per cell, grouped by population and layer, for 6 to 7.5 s and 13 to 14.5 s |
| 6C | `fig6c.png` | IT3 rates in the raster windows, with a dashed 2 Hz target line |
| Figure 6—figure supplement 2 | `fig6_s2.png` | Cortical excitatory and thalamic rates from 6 to 14.5 s |
| Figure 6—figure supplement 3 | `fig6_s3.png` | Cortical inhibitory rates from 6 to 14.5 s |

- Figures 6B, 6C and Figure 6 supplements 2 and 3 use one 20 s full A1 realization, seed 1000. The NPZ stores 908,125 spikes in per-cell trains for all 12,908 biological cells in 43 populations. Figure 6B orders raster rows by population and original cell GID. The other panels pool trains by population. [Full A1 NPZ](../../data/full_a1/exp_ee_fading_corrected_20s_3seeds/spikes_seed_1000.npz)
- Figure 2D is a new rendering using seed 1000 from the separate cortical validation run used for Figure 2E. The NPZ stores one pooled IT5A train with 18,792 spikes and a population size of 359. [IT5A NPZ](../../data/cortex/exp_unconnected_6s_10s/spikes_it5a_seed_1000.npz)

Both NPZ files store spike times in seconds rounded to six decimal places and can be read without pickle. The local analyzer counts spikes in 5 ms bins from the start of each full recording, divides by bin duration and population size, and smooths with a 5 ms Gaussian standard deviation before displaying a time window. Sample times mark bin left edges. Figure 6 supplements 2 and 3 show rates in Hz per cell, vertically offset around the target line for each population. The scale bars apply to an entire axis, and shading marks the 8 to 10 s transition from surrogate to recurrent input. [Target rates](../../data/sim_params/target_state_1.csv)
