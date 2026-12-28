# Boxplots for the A1 tuning study

All seven firing-rate panels are complete. Fig. 5E belongs to the deferred correction task. [Project checklist](../notes.md)

## Rate-boxplot implementation status

- [x] Located the manuscript artwork for all six rate panels and the historical plotting notebooks. Checked that the reference rate tables contain the planned runs and windows.
- [x] Shared rate plotting code and Fig. 3C. Rendered 3C and verified the three-run exploration example with nine boxes and three target markers.
- [x] Implemented and rendered Figs. 4C, 5D, S1, 6A and S2. Compared all six rate panels with the manuscript artwork.
- [x] Wrote the [reviewer README](../../../examples/boxplots/README.md). Verified the CSV-only CLI, an explicit custom table and validation errors.
- [x] Verified all 400 boxes against the selected rate rows, including seeds, windows, quartiles, medians, means, whiskers and outliers.
- [x] Ran both CSV builders without plotting packages. All five regenerated CSVs matched the tracked files byte for byte.
- [x] Rendered Fig. 2E with `NaN` for seed 1003 and verified the box statistics from the 14 measured rates.

Fig. 5E and the correction plotting code are deferred by request. Fig. 5D remains in scope because it compares firing rates from the reference table.

## Purpose and scope

This is the implementation brief for the developer or agent adding boxplots to `A1_tuning`. The three rate tables and the correction export already exist. The modules and commands below describe the reviewer-facing interface. The correction panel remains a separate implementation task.

Support two workflows with the same plotting functions.

1. **Reproduce a paper panel.** A reviewer runs one command from the repository root and gets the selected panel or all panels for one circuit. The script supplies the manuscript choices.
2. **Explore the data.** A reviewer supplies a table, ordered runs, ordered populations and a quantity. Sensible defaults produce a useful plot without copying a paper script. A compatible user CSV should work too.

Follow the [repository layout](../../../README.md). **READ REFERENCE DATA FROM `data/`. WRITE GENERATED FIGURES TO `demo_outputs/boxplots/` BY DEFAULT.** A rerun may replace the corresponding generated images. Leave tracked inputs untouched. Keep the plotting code independent of JSON extraction, HPC paths and simulation software.

This phase covers the rate distribution panels. Background tuning maps, fitting, contour selection, schematics, spike rasters and time series are separate tasks.

## Files and responsibilities

```text
analysis/
    boxplots.py
    plot_style.py
examples/
    boxplots/
        plot_cortex.py
        plot_thalamus.py
        plot_full_a1.py
        README.md
demo_outputs/
    boxplots/
        fig2e.png
        fig3c.png
        fig4c.png
        fig5d.png
        fig6a.png
        fig_s1.png
        fig_s2.png
```

| File | Responsibility |
| --- | --- |
| `analysis/boxplots.py` | Read a requested CSV, select observations, validate data, draw grouped vertical or horizontal boxes and return Matplotlib objects. The separate thalamic correction reader and plot function are deferred. Share box styling and saving code. |
| `analysis/plot_style.py` | Define ordered population groups, named palette colors and shared defaults for fonts, axes, line widths, boxes, means, medians, whiskers and outliers. |
| `examples/boxplots/plot_cortex.py` | Define `fig2e()`, `fig3c()` and `fig4c()`. |
| `examples/boxplots/plot_thalamus.py` | Define `fig5d()` and `fig_s1()`. The `fig5e()` function is deferred. |
| `examples/boxplots/plot_full_a1.py` | Define `fig6a()` and `fig_s2()`. Assemble the four parts of S2 in one figure. |
| `examples/boxplots/README.md` | Give installation instructions, commands, expected files, one custom comparison, input schema, interpretation, sample counts and any differences from the manuscript. Link to the data README. |

Use ordinary Python modules grouped by circuit. Give each panel its own short function. Keep paper choices next to the call that uses them. A small command-line entry point in each example selects functions by name. Imports must have no plotting, file-writing or command-line side effects.

Use Python dictionaries, lists and keyword arguments for the specifications. Avoid a parallel JSON/YAML configuration format. Keep the first version runnable without Jupyter. A later optional tutorial notebook can import the same functions and demonstrate changing runs, populations and quantities. Keep the implementation in the modules.

## Commands for reviewers

Run from the repository root. With no panel argument, generate all complete panels for that circuit. With a name, generate just that panel. List the accepted names in `--help` and reject unknown names before writing files.

```sh
python -m examples.boxplots.plot_cortex
python -m examples.boxplots.plot_thalamus
python -m examples.boxplots.plot_full_a1

python -m examples.boxplots.plot_cortex fig2e
python -m examples.boxplots.plot_cortex fig3c
python -m examples.boxplots.plot_thalamus fig5d
python -m examples.boxplots.plot_full_a1 fig_s2
```

Print the paths of saved files. Use the panel names above as PNG basenames. Run without a display on a headless machine and close completed figures in the command-line scripts. Interactive Python callers should be able to modify the returned figure and axes before showing or saving them.

## Existing inputs

Use the [reference data](../../../data/README.md) directly. Reviewers who want to start from raw simulations can first follow the [CSV build instructions](rate_tables_and_grids.md). The resulting tables under `demo_outputs/rate_tables/` can be passed by explicit path to the same plotting function. Generating a plot never requires rebuilding a table.

| File | Contents |
| --- | --- |
| [cortex.csv](../../../data/rate_tables/cortex.csv) | 2,664 rows, 36 cortical populations, five runs |
| [thalamus.csv](../../../data/rate_tables/thalamus.csv) | 1,050 rows, seven thalamic populations, ten runs |
| [full_a1.csv](../../../data/rate_tables/full_a1.csv) | 4,644 rows, 43 populations, eight runs |
| [ibkg_ctrl_1.json](../../../data/current_corrections/ibkg_ctrl_1.json) | Per-trial locked controller outputs, physical current corrections, median currents and metadata |
| [target_state_1.csv](../../../inputs/target_state_1.csv) | Population names and target rates used by the builders. The rate tables already contain the targets and signed errors. |

The reference CSV header is `run,seed,pop_name,t_start,t_end,rate,target_rate,rate_error`. Each row represents one population mean for one trial. Times are seconds. Rate columns are in Hz. The key is `(run, pop_name, seed)`. Files are sorted by run, population name and numeric seed. The display order comes from the plotting call.

- For `value='rate_error'`, plot the signed difference `rate - target_rate`. Use the stored column directly. A negative value means the simulated population fired below target. Draw a zero reference line.
- For `value='rate'`, plot the recorded rate. Allow target markers at each population's own target. Do not subtract the target again or divide by it.
- Give each seed equal weight within a box. Keep observed zeros. Never pool seeds across runs, collapse a distribution to its mean, or add frozen surrogate populations.
- Validate the requested fields, exact run names, populations, unique keys and finite values. Report missing combinations and unexpected windows with enough context to identify the affected series. Check target consistency when showing targets. Allow exploratory tables to have different sample counts. Enforce paper-specific counts in the panel scripts or their checks.

## Panel specifications

The order in each row is the plotting and legend order. Unless stated otherwise, each condition has 15 trials per population, seeds 1000 through 1014. All rate panels below use `rate_error` except Fig. 2E, which uses the absolute rate. Use the run IDs verbatim, including slashes. The named colors refer to the manuscript palette. Verify precise shades, population order and layout against the source artwork before finalizing the functions.

| Panel | Table | Ordered conditions and colors | Averaging window |
| --- | --- | --- | --- |
| 2E | Cortex | `unconnected_6s_10s`, IT5A (blue), 14 measured seeds | 6-10 s |
| 3C | Cortex | `unconnected` fully decoupled (blue), `recurrent` recurrent (orange) | 7-10 s |
| 4C | Cortex | `ee_surrogate` frozen E-E (green), `ee_fading` restored E-E (red) | 7-10 s |
| 5D | Thalamus | `unconnected` fully decoupled (blue), `recurrent_long` recurrent (orange), `individual_correction` corr_own (green), `median_correction` corr_med (red) | 7-10 s for the first condition, 200-220 s for the other three |
| 5E | Correction JSON | Individual corrections (green), population medians (red horizontal marks) | Locked controller values, 15 per population |
| 6A | Full A1 | `ee_fading_corrected/20s_15seeds`, horizontal boxes colored by population group | 15-20 s |
| S1 | Thalamus | `unconnected` (blue), `frozen_irem_ti` (orange), `frozen_irem_ire` (green), `recurrent_short` (red), `fading` (purple), `irem_ti_fading` (brown), `irem_ire_fading` (pink) | 7-10 s |
| S2 | Full A1 | `recurrent` (blue), `recurrent_corrected` (orange), `ee_fading` (green), `ee_fading_corrected/15s_15seeds` (red) | 10-15 s |

### Panel-specific checks

- **3C and 4C.** Check the cortical group splits, labels and order in the manuscript. The older notebooks contain several alternative selections. Their active or commented lists alone cannot establish final panel composition.
- **5D and S1.** Keep the two recurrent baselines distinct. The mixed windows in 5D are intentional. In S1 the two frozen projections are IREM to TI and IREM to IRE, followed later by the corresponding fading conditions.
- **5E.** Use a dedicated `plot_corrections()` function. The historical `plot_z()` draws `z_per_job` in Hz. For that scale overlay the median of each population's 15 z values. For physical currents use `I_per_job` and `I_median` in nA. Check `I = metadata.mu_gain * z` with gain 0.005 and verify the exported medians. Keep both layers in the same units. The original artwork labels the axis “Correction” without numerical ticks. Document the chosen scale and label physical units in exploratory plots. The red overlay needs explicit implementation. The saved notebook does not contain the final assembly step.
- **6A.** Use horizontal boxes and a vertical zero line. Reproduce the original population groups, colors and axis ranges. The separate `ee_fading_corrected/20s_3seeds` run supplied illustrative activity data. Its samples must stay out of this distribution.
- **S2.** Use the same four conditions in A through D. Group A contains pyramidal and NGF populations, B contains PV and SOM, C contains VIP, and D contains the thalamic populations. Use the 15 s series throughout.
- **2E.** Plot IT5A `rate` from cortex `unconnected_6s_10s` over 6-10 s with a 5 Hz target mark. Represent seed 1003 as `NaN` in the plot input, exclude it from the box statistics and label the 14 measured observations. The reference CSV contains the measured rows.

## Plotting interface

The examples below describe the intended API. Keep it small enough to use directly in a Python session.

### A custom comparison

```python
from analysis.boxplots import plot_rates

fig, ax = plot_rates(
    table='cortex.csv',
    runs=['unconnected', 'recurrent', 'ee_fading'],
    populations=['IT2', 'IT3', 'IT5A'],
    value='rate',
)
fig.show()
```

Resolve the three known bare filenames under `data/rate_tables/`. Accept explicit paths such as `demo_outputs/rate_tables/cortex.csv` and `my_results/rates.csv` for rebuilt or user-supplied tables with the same schema. Use the given run order, readable default legend labels, automatic colors and a size appropriate to the number of groups. For this example expect nine boxes, each with 15 observations. Omit `filename` to work in memory.

### A manuscript panel

This sketch demonstrates the configuration pattern. The population subset and dimensions are illustrative. Confirm the complete grouping and layout of 3C from the manuscript before implementing it.

```python
from analysis.boxplots import plot_rates
from analysis.plot_style import BLUE, ORANGE, PYR_POPS, NGF_POPS, VIP_POPS


def fig3c():
    """Reproduce the cortical rate error comparison. """
    runs = {
        'unconnected': ('Fully decoupled', BLUE),
        'recurrent': ('Recurrent', ORANGE),
    }

    return plot_rates(
        table='cortex.csv',
        runs=runs,
        populations=PYR_POPS + NGF_POPS + VIP_POPS,
        value='rate_error',
        figsize=(10, 3),
        filename='fig3c.png',
    )
```

A run dictionary maps each exact run ID to a display label and color. Preserve insertion order. A list of IDs selects automatic labels and colors. Use the supplied population list in order. Keep colors explicit for paper panels so a subset cannot accidentally change a condition's color.

Support an existing Matplotlib `ax` for multi-axis figures. If none is supplied, create a figure and axis. Return `(fig, ax)` in both cases. With a filename, save under the default figure directory. For multi-axis panels, let the panel function arrange the axes, call the plotting function on each axis and save the completed figure once.

Keep the quantity, group order, run selection, orientation, axis limits, ticks, figure dimensions, legend placement and any panel-specific style overrides visible in each panel function. Provide options for a zero line, target markers and population colors where needed. Avoid copying every exploratory switch from the notebooks.

## Population order and shared styles

Start from the historical notebook definitions below. Check them against the artwork and the names in each table. Preserve differences between panels explicitly. Do not sort labels alphabetically or infer layer order from the CSV.

| Group | Starting order from the grouped boxplot code |
| --- | --- |
| `PYR_POPS` | IT2, IT3, ITP4, ITS4, IT5A, IT5B, IT6, CT5A, CT5B, CT6, PT5B |
| `PV_POPS` | PV2, PV3, PV4, PV5A, PV5B, PV6 |
| `SOM_POPS` | SOM2, SOM3, SOM4, SOM5A, SOM5B, SOM6 |
| `VIP_POPS` | VIP2, VIP3, VIP4, VIP5A, VIP5B, VIP6 |
| `NGF_POPS` | NGF1, NGF2, NGF3, NGF4, NGF5A, NGF5B, NGF6 |
| `THAL_POPS` | Core (TC, HTC, TI, IRE), then matrix (TCM, TIM, IREM) |

The horizontal Fig. 6A notebook also defines a layer-oriented pyramidal order of IT2, IT3, ITP4, ITS4, IT5A, CT5A, IT5B, CT5B, PT5B, IT6, CT6. Check the final group calls and colors separately. Keep shared ordered groups in `plot_style.py` and choose or combine them in the panel functions.

### Statistical and visual conventions

- Each box spans the 25th to 75th percentiles. Draw the median as a line and the arithmetic mean as a white circle.
- Compute IQR as Q3 minus Q1. Place whiskers at the most extreme observed values within Q1 minus 1.5 IQR and Q3 plus 1.5 IQR. Show remaining observations as colored outliers. Include all observations in the mean.
- Match the orientation, group spacing, box widths, fill opacity, reference lines, labels, legend, limits, ticks and aspect ratio of each original panel. Ensure outliers and text remain visible. Verify whether a panel has additional individual trial markers, especially 5E.
- Aim for the same scientific content and a close visual match at publication size. Pixel identity and manual assembly of a full figure with schematics or traces are outside this phase. Record unresolved differences in the examples README.

## Sources for the implementer

Use these sources to port existing code and verify panel choices. The historical files live in the sibling `A1_OUinp` checkout. The finished scripts must run from `A1_tuning` alone.

| Source | What to inspect |
| --- | --- |
| [Rate tables and grids](rate_tables_and_grids.md) and [transfer inventory](hpc_data_transfer.md) | Schemas, run provenance, seed counts, time windows and the missing 2E trial |
| `A1_OUinp/doc/paper/Bkg_paper_Nov13_1.docx` | Panel images and captions, especially the layout, displayed populations and statistical conventions |
| `A1_OUinp/dev_scratch/paper_figure_data_oct19/figure_data_map.md` | Main figure experiment mapping, notebook cells, correction units and distinct full A1 runs |
| `A1_OUinp/dev_scratch/paper_figure_data_oct19/supplementary_simulations.md` | Supplementary conditions and source experiments |
| `A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb` | Grouped `plot_rates()` around cells 4-5, horizontal variant, groups, colors and 6A calls around cells 8-12 |
| `A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb` | Thalamic `plot_rates()`, `plot_z()`, correction export and gain conversion around cells 4-10 |

Locate functions by name if cell numbering changes. Compare the variants of `plot_rates()` before extracting their common behavior. The older `net_newsec_var_seed/compare_rates.ipynb` contains exploratory selections across batches. Use the figure mapping to resolve provenance.

## Dependencies and implementation order

Use the Python standard library for CSV, JSON and command-line handling. Start with Matplotlib and NumPy for plotting and numerical operations. Use NumPy directly only where needed. Avoid adding pandas, seaborn, xarray, Jupyter, NetPyNE or `sim_data_analyzer` as runtime requirements. Keep the standard-library CSV builders usable without plotting packages. Document the Python and plotting package versions actually tested.

1. Inspect the source panels and notebooks. Record exact presentation choices in the relevant functions. Verify unresolved choices against the manuscript.
2. Implement the shared reader, style definitions and grouped plot using 3C as the first end-to-end test. Check the custom three-run example with the same function.
3. Add 4C, 5D and S1. Handle 5E in the later correction phase using the correction export. Add horizontal 6A and multi-axis S2.
4. Document the commands and exploration examples in the reviewer README. Run the checks below before declaring reproduction complete.

## Acceptance checks

- Run all three modules from a clean checkout using only tracked data and the documented plotting dependencies. Verify that the seven rate PNGs appear under `demo_outputs/boxplots/`. Run a single-panel command separately and check that it only writes that panel.
- Check each displayed run, population, time window and sample count against the input rows. Compare representative means, quartiles, medians, whiskers and outliers to independently calculated values. Include a negative error, a recorded zero and a case with outliers where available.
- Verify the Fig. 5D long baseline, S1 short baseline and the distinct 6A and S2 full A1 selections. In the later correction phase, check all seven correction arrays and their medians in both units.
- Compare rendered panels side by side with the manuscript. Inspect ordering, colors, scales, legends, missing or clipped points and labels. Record any unresolved differences and the status of 2E.
- Try a custom CSV path and the interactive example. Check that an unknown run, a missing population, duplicate observations and nonfinite values produce useful errors.
- Confirm that running the examples leaves tracked data unchanged and generated outputs ignored by Git. Verify that both CSV builders still work independently of plotting imports.
