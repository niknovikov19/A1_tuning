# Full A1 spike rasters and firing-rate traces

Run from the repository root with Python, NumPy, SciPy and Matplotlib. The example was checked with Python 3.10, NumPy 1.26, SciPy 1.15 and Matplotlib 3.9.

```sh
python -m pip install numpy scipy matplotlib
python -m examples.spike_traces.plot_full_a1
```

The command writes four PNGs under `demo_outputs/spike_traces/`.

| Figure | Output | Contents |
| --- | --- | --- |
| 6B | `fig6b.png` | One row per cell, grouped by population and layer, for 6 to 7.5 s and 13 to 14.5 s |
| 6C | `fig6c.png` | IT3 rates in the raster windows, with a dashed 2 Hz target line |
| S3 | `fig_s3.png` | Cortical excitatory and thalamic rates from 6 to 14.5 s |
| S4 | `fig_s4.png` | Cortical inhibitory rates from 6 to 14.5 s |

Append a filename stem such as `fig_s3` to render just that panel. Set `MPLBACKEND=Agg` for headless rendering.

All four panels use the same 20 s full A1 realization, seed 1000. The [spike tables](../../data/spikes/full_a1/seed_1000/) ship with the repository. `events.csv.gz` has 908,125 events with columns `time_ms,gid`. `cells.csv` has all 12,908 biological cells from the 43 active populations, with columns `gid,pop_name`. GIDs are the original recorded identifiers. The target lines use [the shared target file](../../inputs/target_state_1.csv).

For rates, the code converts spike times to seconds and rounds to six decimal places to match the historical reader. It counts spikes in 5 ms bins from the start of the recording, divides by the bin duration and full population size, and applies a 5 ms Gaussian standard deviation before displaying a time window. Sample times mark bin left edges. S3 and S4 show rates vertically offset around each population's target line. Their scale bars apply to an entire axis, and shading marks the 8 to 10 s transition from surrogate to recurrent input.
