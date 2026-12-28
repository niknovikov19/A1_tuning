# Background tuning from rate grids

Run the examples from the repository root. The [reference data guide](../../data/README.md) describes the tracked grids and the optional JSON-to-CSV workflow.

```sh
python -m pip install "numpy>=1.20" "scipy>=1.7" "matplotlib>=3.4"
```

Tested with Python 3.9.7, NumPy 1.20.3, SciPy 1.7.1 and Matplotlib 3.4.3. On a headless machine, set `MPLBACKEND=Agg` before running the examples. In PowerShell use `$env:MPLBACKEND = 'Agg'`.

## Reproduce the panels and tables

```sh
python -m examples.background_tuning.fig2
python -m examples.background_tuning.reproduce
```

Pass `fig2b` or `fig2c` to the first command to produce a single panel. Each command prints its saved paths. A rerun can replace the generated files under `demo_outputs/background_tuning/`.

| Output relative to that directory | Contents |
| --- | --- |
| `fig2b.png` | IT5A coarse firing-rate map and its fitted fine-scan region |
| `fig2c.png` | IT5A smoothed fine map, 5 Hz target contour and chosen vertex |
| `fit_regions/regions_<group>.json` | Fit settings and newly computed geometries for 13 scan groups |
| `select_rates/selected_rates.csv` | `group,pop_name,target_rate,rxe,rxi`, sorted by group and population for all 43 populations |

The commands read `data/background_tuning/rate_grids/coarse_scan.csv` and `fine_scan.csv`. The group JSONs in `data/background_tuning/fit_regions/` supply the fit settings from their `params` blocks. The shared [target file](../../inputs/target_state_1.csv) supplies the firing-rate targets. The examples compute the fitted geometries and selected rates from these inputs.

Coarse input axes are in kHz. Fine scan indices run from 0 to 19. The fitted region converts those indices to excitatory offsets and inhibitory inputs in Hz. The fine map displays those axes in kHz and preserves the footprint of missing samples. Both colorbars show simulated firing rates in Hz. The fine panel marks the middle vertex of the ordered target contour. The CSV records the target and physical input rates in Hz, with `rxe` and `rxi` rounded to integer Hz.

**Fig. 2C.** The example uses the 5 Hz target and Gaussian window of 21 from the simulation input selection. It reproduces the saved pair of 8705 and 2081 Hz after rounding. The manuscript raster is consistent with an approximately 2 Hz contour and different smoothing. The original artwork export settings remain unverified.

## Use grids rebuilt from JSON

With the paired JSONs extracted under `data/sim_outputs/`, run the same examples on the rebuilt CSVs.

```sh
python -m analysis.background_tuning.build_rate_grids
python -m examples.background_tuning.fig2 --grid-dir demo_outputs/background_tuning/rate_grids
python -m examples.background_tuning.reproduce --grid-dir demo_outputs/background_tuning/rate_grids
```

## Inspect another population in Python

This example fits IT5B and draws both maps on caller-supplied axes. The selector takes the target and smoothing window explicitly, keeps the coordinates and selection in Hz, and returns the full-precision input pair.

```python
from matplotlib import pyplot as plt

from analysis.batch_json import TARGET_CSV, read_targets
from analysis.background_tuning.fit_regions import fit_regions, read_fit_params
from analysis.background_tuning.plot_maps import plot_coarse_map, plot_fine_map
from analysis.background_tuning.read_rate_grids import DEFAULT_GRID_DIR, read_rate_grids
from analysis.background_tuning.select_rates import select_rates

grid_dir = DEFAULT_GRID_DIR
group, pop = 'it5', 'IT5B'
coarse = read_rate_grids('coarse_scan', grid_dir, group=group, pop_name=pop)[group]
fine = read_rate_grids('fine_scan', grid_dir, group=group, pop_name=pop)[group][pop]
fit = fit_regions(group, coarse, read_fit_params(group), pop_name=pop)
region = fit['regions'][pop]
target = read_targets(TARGET_CSV)[pop]
selection = select_rates(fine, region, target, sm_win=21)

print(region)
print(selection.rxe, selection.rxi)
fig, (ax_coarse, ax_fine) = plt.subplots(1, 2, figsize=(9, 4), constrained_layout=True)
plot_coarse_map(coarse[pop], region, ax=ax_coarse)
plot_fine_map(selection, ax=ax_fine)
plt.show()
```

Use `sm_win=41` for the study's thalamic populations. For a rebuilt grid, set `grid_dir` to its directory. The map functions and `fig2b()` / `fig2c()` return `(fig, ax)`. Pass a PNG basename such as `filename='my_map.png'` to save under `demo_outputs/background_tuning/`. Omit `filename` to work in memory.
