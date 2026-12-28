# Background tuning from rate grids

**Deliverable for the implementing agent:** commit-ready Python modules and runnable reviewer examples in `A1_tuning`. A reviewer must be able to compute the fits and selections from the tracked grids, reproduce the IT5A panels and inspect another population using the same functions. A rendered image alone does not complete a task.

[Project checklist](notes.md) | [Repository layout](../../README.md) | [Boxplot example](../../examples/boxplots/plot_cortex.py) | [Historical pipeline](pipeline_trace.md#1-search-for-background-rates)

## Files to deliver

Paths below are relative to the repository root. Create the following files. Keep the existing grid builder alongside them.

| Permanent file | Responsibility |
| --- | --- |
| `analysis/background_tuning/read_rate_grids.py` | Read the two CSV formats, select one group and population, validate coordinates and return ordered arrays and masks in memory. This module writes no files. |
| `analysis/background_tuning/fit_regions.py` | Read fit settings, fit one region and apply the same function to a group. Return geometry in the fine-scan format. |
| `analysis/background_tuning/select_rates.py` | Reconstruct coordinates, smooth rates, extract the target contour, select a vertex and convert it to physical background rates. |
| `analysis/background_tuning/plot_maps.py` | Draw a coarse map with its fitted region or a fine map with its computed contour and point. Accept an optional Matplotlib axis and return `(fig, ax)`. |
| `examples/background_tuning/plot_it5a_maps.py` | Define `fig2b()`, `fig2c()` and the paper-panel CLI. Keep the IT5A choice, panel layout, labels, limits, colors and filenames here. |
| `examples/background_tuning/fit_regions_and_select_rates.py` | Run the same calculations across the scan groups and write the numerical results listed below. Keep group and study-specific smoothing choices available to both examples. |
| `examples/background_tuning/plot_population_maps.py` | Draw both maps for one population with the fitted region, target contour and selected point. |
| `examples/background_tuning/README.md` | Explain installation, input paths, commands, expected outputs, units, interpretation, one worked Python example for another population and the Fig. 2C caveat. Link to the [data instructions](../../data/README.md). |

Follow the [boxplot pattern](finished/boxplot.md#files-and-responsibilities). Use ordinary importable modules. Imports perform no I/O, plotting or argument parsing. Keep scientific calculations in `analysis/`. All three example modules call them. Use NumPy, SciPy and Matplotlib for this work and document the tested versions. Keep the existing standard-library JSON builders independently runnable. The examples must run without Jupyter, xarray, sim_data_analyzer, simulation packages, HPC access or an archive checkout.

## Inputs already in Git

**Read reference data from `data/`. Write generated results to `demo_outputs/` by default.** The shared targets live in `inputs/`. No new reference dataset is required.

| File | What the permanent code reads |
| --- | --- |
| [coarse_scan.csv](../../data/background_tuning/rate_grids/coarse_scan.csv) | `group,job_id,pop_name,rxe,rxi,rate`. The two input axes are in kHz and the firing rate is in Hz. |
| [fine_scan.csv](../../data/background_tuning/rate_grids/fine_scan.csv) | `group,job_id,pop_name,drxe_pos,rxi_pos,rate`. The positions are zero-based indices. Rates are in Hz. |
| [fit_regions/regions_<group>.json](../../data/background_tuning/fit_regions/) | Use only `params` for computation. Read contour levels, margins, optional smoothing and population order. Ignore historical path strings. The `regions` block contains expected answers for the agent's checks. |
| [target_state_1.csv](../../inputs/target_state_1.csv) | Look up `target_rate` in Hz by unique `pop_name`. |

The [saved IT5A selection](../../data/background_tuning/select_rates/it5a_rate_selection_details.json) and [43 model-input rows](../../data/background_tuning/select_rates/background_input_rates_by_population.csv) are comparison references for the agent. The scripts compute all plotted coordinates and selected rates from the grids. Keep the tracked files intact.

## Reviewer commands and outputs

Implement these entry points. Run them from the repository root. All output paths in this table are relative to `demo_outputs/background_tuning/`.

| Command | Files written |
| --- | --- |
| `python -m examples.background_tuning.plot_it5a_maps fig2b` | `fig2_bc/fig2b.png` |
| `python -m examples.background_tuning.plot_it5a_maps fig2c` | `fig2_bc/fig2c.png`. Fit IT5A from the coarse grid in memory first. |
| `python -m examples.background_tuning.plot_it5a_maps` | Both PNGs, sharing the IT5A fit. |
| `python -m examples.background_tuning.plot_population_maps TC` | `pop_figs/TC_maps.png` |
| `python -m examples.background_tuning.fit_regions_and_select_rates` | `fit_regions/regions_<group>.json` for each group and `select_rates/selected_rates.csv` for the 43 populations. |

Each command must work with an empty output directory. Create needed directories, print saved paths, support `--help`, reject unknown panels before writing and close CLI figures on headless runs. A rerun may replace its own generated files.

Follow the [boxplot saving convention](../../examples/boxplots/README.md). Resolve the output directory from the repository root. The plotting commands save PNGs automatically. Python plotting functions return the figure and axes in memory by default. Pass a PNG basename as `filename` to save paper panels under `fig2_bc/` and population maps under `pop_figs/`. The numerical functions return their results in memory. The `fit_regions_and_select_rates` CLI writes the JSON and CSV files listed above.

All three CLIs accept `--grid-dir PATH` in place of the default `data/background_tuning/rate_grids/`. Keep targets and fit settings at their tracked paths. The optional JSON workflow uses the [existing builder](../../analysis/background_tuning/build_rate_grids.py) and the same example code.

```sh
python -m analysis.background_tuning.build_rate_grids
python -m examples.background_tuning.plot_it5a_maps --grid-dir demo_outputs/background_tuning/rate_grids
python -m examples.background_tuning.fit_regions_and_select_rates --grid-dir demo_outputs/background_tuning/rate_grids
```

Write group JSONs with `params` and newly computed `regions` keyed by population, matching the [IT5 format](../../data/background_tuning/fit_regions/regions_it5.json). Write the rate-only CSV with header `group,pop_name,target_rate,rxe,rxi`, sorted by group and population. Use Hz and round the two selected inputs to integer Hz. Retain full precision in the Python result. The historical model-input CSV also contains CV, weights and sections, which are outside this calculation. Report the group and population on a failed fit or selection. Compute all rows successfully before publishing the complete table.

## Permanent calculation and plotting behavior

Expose the following operations for a single population. The README example should show how to pass a grid directory, group and population, inspect numerical results and draw on a caller-supplied axis. Keep study defaults in Python. Make the target and smoothing window explicit selector arguments.

### Coarse scan and Fig. 2B

1. Read the coarse rows for the requested group and population. Build the map by coordinate, with rows along inhibitory input and columns along excitatory input. Reject missing populations, duplicate coordinates and nonfinite observations. Preserve measured zeros.
2. Resolve the low and high contours from `params.r_levels`. A scalar high level applies to the whole group. For a list, pair the values with `params.pops` in saved order. The single-population IT2 file omits `pops`. Use its sole grid population. Default `smooth_sigma` to zero.
3. Adapt the archived `fit_region()` contour choice, margins, slope rounding and geometry truncation. The CSV already supplies kHz. Perform the fit in kHz and convert geometry to Hz once. Return `rxe0, rxi0, drxe, drxi, rxi_rxe_slope`.
4. For Fig. 2B use group `it5`, population `IT5A`. Plot the firing rate in Hz against the two input axes in kHz. Overlay the parallelogram from the computed fit. Pass the same geometry to the fine step.

### Fine scan and Fig. 2C

1. Reindex the requested fine grid over positions 0 through 19 on each axis. Reject duplicates and out-of-range indices. Mask absent points and retain zeros. Use the fitted geometry to span horizontal offsets from `-drxe` to zero and inhibitory inputs from `rxi0` to `rxi0 + drxi` in Hz.
2. Interpolate onto a 200 by 200 grid. Apply normalized Gaussian smoothing with `sigma = sm_win / 3.5` and restore the nearest-neighbor validity mask. Use `sm_win = 21` for cortex and 41 for thalamus. Reuse the [thalamic population list](../../analysis/plot_style.py).
3. Extract contour segments at the population target. Preserve their order, concatenate the vertices and select index `len(points) // 2`. Fail clearly for an empty contour. Compute `rxe = max(0, rxe0 + (rxi - rxi0) / rxi_rxe_slope + offset)`.
4. Return the smoothed map with axes and mask, contour segments, chosen index, offset, inhibitory rate and excitatory rate. Draw Fig. 2C from that single IT5A result. Display offset and inhibitory input in kHz, firing rate in Hz and the actual target. The plotting function draws the returned contour and marker directly.

## One-time work for the implementing agent

Use this checklist to track implementation. Tick items here as they pass. Keep exploratory comparisons, manuscript inspection and historical source lookups out of the reviewer commands. Record verification results and discrepancies in this section. Keep temporary checks out of Git.

- [x] Inspect the [historical sources](#sources-for-implementation) and original panels. Reuse the fitting and selection logic with the current CSV readers. Remove dependencies on the archived loaders, xarray and the CV field.
- [x] Implement the coarse path and Fig. 2B. Verify 400 IT5A points. Compare the five fitted fields against the IT5 reference in the order above: 1730, 0, 6100, 4990 and 0.218. Inspect the rendered axes, colorbar and region.
- [x] Implement the fine path and Fig. 2C. Verify 366 measured IT5A points and 34 masked cells, horizontal range -6.10 to 0 kHz and vertical range 0 to 4.99 kHz. At 5 Hz verify vertex 130 near (-2.572, 2.081) kHz and check that the marker lies on the contour. Compare the physical inputs with the saved full-precision selection (about 8705.23 and 2081.26 Hz) and the rounded pair (8705, 2081 Hz).
- [x] Document the [Fig. 2C discrepancy](notes.md#fig-2c-cross-check) in the reviewer README. The original artwork appears consistent with a 2 Hz contour and different smoothing. The simulation used a 5 Hz target. Preserve the simulation settings and leave exact artwork reproduction open pending a decision.

### Verification across populations

- [x] Implement the numerical command. Check IT5B, TC, HTC and TCM first, then all 13 groups. Compare every fitted field by group and population. Join the 43 rounded rate pairs to the historical CSV by `pop_name` against `pop` and compare `rxe` and `rxi`. Record any unmatched population or value here. Investigate discrepancies before marking the step complete.
- [x] Run each CLI independently from a clean output directory, then repeat with rebuilt grids. Compare numerical results and inspect the panels against the manuscript. Check that tracked data are unchanged and the default examples run with only the tracked inputs and documented packages.
- [x] Run the README example for a second population. Verify imports and calls without filenames produce no files. Update the [project checklist](notes.md) for completed work. Record unresolved choices there before handing off.

### Verification results

- Reused the coarse fit and fine selector from the archived code and notebooks. Inspected the embedded Fig. 2 artwork and the standalone PNGs.
- IT5A has 400 coarse observations. Its region is `rxe0=1730`, `rxi0=0`, `drxe=6100`, `drxi=4990` Hz with slope `0.218`. Fig. 2B draws this region on kHz axes with a Hz colorbar.
- The IT5A fine grid has 366 observed and 34 masked cells. Its displayed bounds are -6.10 to 0 kHz and 0 to 4.99 kHz. The 5 Hz contour gives vertex 130 at `(-2571.818036616161, 2081.256281407035)` Hz in offset coordinates. The plotted marker is that vertex. The computed inputs are `(8705.229125801432, 2081.256281407035)` Hz and round to `(8705, 2081)` Hz.
- IT5B, TC, HTC and TCM passed first. All five region fields for all 43 populations and all 43 rounded rate pairs matched the archived values across 13 groups. There were no unmatched populations or values.
- Ran both single-panel modes, the combined figure mode and the numerical command in clean copies containing the tracked inputs. The builder regenerated both grids byte for byte from the paired JSONs. Both reviewer commands ran on the rebuilt grids, with identical numerical exports.
- Ran the IT5B README example. Verified that imports and calls without filenames create no repository outputs, and that a failed population selection leaves the output directory empty. See the [reviewer README](../../examples/background_tuning/README.md) for package versions and the Fig. 2C artwork caveat.

## Sources for implementation

- The original [coarse notebook](../../../A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb) covers fitting in cells 29-38. The [fine notebook](../../../A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/select_rx_points.ipynb) covers selection in cells 5-9 and 14-16.
- Local archived implementations are `_legacy/analysis/background_tuning/fit_regions.py` and `select_rates.py`. See `_legacy/examples/unconnected/` for the earlier checks and example scripts. Adapt the algorithms to the combined CSVs and current output paths.
- Use the [manuscript](../../../A1_OUinp/doc/paper/Bkg_paper_Nov13_1.docx) for panel appearance and the [figure data map](../../../A1_OUinp/dev_scratch/paper_figure_data_oct19/figure_data_map.md) for source experiments.
