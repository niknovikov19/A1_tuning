# Background tuning from rate grids

A **rate grid** stores firing rates at sampled pairs of excitatory and inhibitory input rates. A **rate map** displays those values as a heatmap. The fine grid is smoothed before contour selection and plotting.

Run the examples from the repository root. The [reference data guide](../../data/README.md) describes the tracked grids and the optional JSON-to-CSV workflow.

```sh
python -m pip install "numpy>=1.20" "scipy>=1.7" "matplotlib>=3.4"
```

Tested with Python 3.9.7, NumPy 1.20.3, SciPy 1.7.1 and Matplotlib 3.4.3. On a headless machine, set `MPLBACKEND=Agg` before running the examples. In PowerShell use `$env:MPLBACKEND = 'Agg'`.

## Reproduce the panels and tables

```sh
python -m examples.background_tuning.plot_it5a_maps
python -m src.data_preparation.fit_regions_and_select_rates
```

Pass `fig2b` or `fig2c` to the first command to produce a single panel. Each command prints its saved paths. A rerun can replace the generated files.

| Output relative to `demo_outputs/` | Contents |
| --- | --- |
| `background_tuning/fig2_bc/fig2b.png` | IT5A coarse firing-rate map and its fitted fine-scan region |
| `background_tuning/fig2_bc/fig2c.png` | IT5A smoothed fine map, 5 Hz target contour and chosen vertex |
| `data/background_tuning/fine_scan_regions/regions_<group>.json` | Fit settings and newly computed geometries for 13 scan groups |
| `data/background_tuning/selected_input_rates/selected_rates.csv` | `group,pop_name,target_rate,rxe,rxi`, sorted by group and population for all 43 populations |

In Python, `fig2b()` and `fig2c()` return the figure and axes. Pass a PNG basename as `filename` to save under `demo_outputs/background_tuning/fig2_bc/`.

Use `--output-root <directory>` with the fitting command to write regenerated background datasets under a different root.

The commands read `data/background_tuning/firing_rate_grids/coarse_scan.csv` and `fine_scan.csv`. The group JSONs in `data/background_tuning/fine_scan_regions/` supply the fit settings from their `params` blocks. The shared [target file](../../data/sim_params/target_state_1.csv) supplies the firing-rate targets. The examples compute the fitted geometries and selected rates from these inputs.

Coarse input axes are in kHz. Fine scan indices run from 0 to 19. The fitted region converts those indices to excitatory offsets and inhibitory inputs in Hz. The fine map displays those axes in kHz and preserves the footprint of missing samples. Both colorbars show simulated firing rates in Hz. The fine panel marks the middle vertex of the ordered target contour. The CSV records the target and physical input rates in Hz, with `rxe` and `rxi` rounded to integer Hz.

**Fig. 2C.** The example uses the 5 Hz target and Gaussian window of 21 from the simulation input selection. It reproduces the saved pair of 8705 and 2081 Hz after rounding. The manuscript raster is consistent with an approximately 2 Hz contour and different smoothing. The original artwork export settings remain unverified.

## Use grids rebuilt from JSON

With the paired JSONs extracted under `data/sim_outputs_raw/`, run the same examples on the rebuilt CSVs.

```sh
python -m src.data_preparation.build_rate_grids
python -m examples.background_tuning.plot_it5a_maps --grid-dir demo_outputs/data/background_tuning/firing_rate_grids
python -m src.data_preparation.fit_regions_and_select_rates --grid-dir demo_outputs/data/background_tuning/firing_rate_grids
```

## Plot both maps for any scanned population

Pass a population name exactly as it appears in the scan CSVs. This creates `demo_outputs/background_tuning/pop_figs/TC_maps.png` and prints its path.

```sh
python -m examples.background_tuning.plot_population_maps TC
```

The left panel shows the coarse firing-rate map and fitted search region. The right panel shows the smoothed fine map, the target firing-rate contour and the selected input point. The command finds the population's group in `coarse_scan.csv`, uses that group's fit settings and takes the target from `data/sim_params/target_state_1.csv`. It uses the same fine-grid smoothing as the numerical reproduction, with a window of 21 for cortex and 41 for thalamus. The `pop_name` column of the coarse CSV lists the available names.

For grids rebuilt from JSON, add `--grid-dir demo_outputs/data/background_tuning/firing_rate_grids`.

```python
from matplotlib import pyplot as plt

from examples.background_tuning.plot_population_maps import plot_population_maps

fig, (ax_coarse, ax_fine) = plot_population_maps('IT5B')
plt.show()
```

Pass `filename='IT5B_maps.png'` to save under `demo_outputs/background_tuning/pop_figs/` or `grid_dir=...` to use another directory containing the paired CSVs. For custom targets or smoothing, call [`select_rates()`](../../src/analysis/background_tuning/select_rates.py) and the [map functions](../../src/analysis/background_tuning/plot_maps.py) directly.
