# Firing-rate and correction boxplots

Run the examples from the repository root. They read the three circuit firing-rate CSVs and the [thalamic feedback correction JSON](../../data/thalamus/exp_feedback_correction/input_corrections.json). They write PNGs to `demo_outputs/boxplots/`. Each command prints the paths of the generated figures. A rerun can replace the corresponding PNGs.

```sh
python -m pip install "matplotlib>=3.4"
```

Tested with Python 3.9, Matplotlib 3.4.3 and NumPy 1.20.3. The examples use Matplotlib and the standard library. See the [reference data guide](../../data/README.md) for the CSVs and the separate JSON-to-CSV workflow.

## Reproduce the panels

```sh
python -m examples.boxplots.plot_cortex
python -m examples.boxplots.plot_thalamus
python -m examples.boxplots.plot_full_a1
```

Pass a panel name to generate just that PNG, or `--help` to see the available names.

```sh
python -m examples.boxplots.plot_cortex fig2e
python -m examples.boxplots.plot_cortex fig3c
python -m examples.boxplots.plot_thalamus fig5d
python -m examples.boxplots.plot_thalamus fig5e
python -m examples.boxplots.plot_full_a1 fig_s2
```

On a headless machine, use the Agg backend. Set `MPLBACKEND=Agg` in the environment before running the commands (in PowerShell, `$env:MPLBACKEND = 'Agg'`).

| Module | PNG | Displayed populations and rate window |
| --- | --- | --- |
| `plot_cortex` | `fig2e.png` | IT5A absolute firing rate, 6–10 s, 14 measured seeds and a 5 Hz target. |
| `plot_cortex` | `fig3c.png` | Pyramidal + NGF, PV + SOM, and VIP2 + VIP3. Surrogate and recurrent runs, 7–10 s. |
| `plot_cortex` | `fig4c.png` | Same populations. Frozen and restored E–E runs, 7–10 s. |
| `plot_thalamus` | `fig5d.png` | Seven thalamic populations. The surrogate baseline uses 7–10 s. The recurrent, individual-correction and median-correction runs use 200–220 s. |
| `plot_thalamus` | `fig5e.png` | Learned corrections from 15 realizations for each of seven thalamic populations. |
| `plot_thalamus` | `fig_s1.png` | Seven thalamic populations and seven conditions, 7–10 s. |
| `plot_full_a1` | `fig6a.png` | Six horizontal groups from the corrected E–E fading run, 15–20 s. |
| `plot_full_a1` | `fig_s2.png` | Four groups showing E–E fading and correction conditions, 10–15 s. |

The six error panels use `rate_error = rate - target_rate` in Hz. Each of their boxes contains 15 population means from seeds 1000–1014. Fig. 2E uses the absolute rate in Hz and labels its 14 measured observations. Seed 1003 is represented by `NaN` in the plot input and excluded from the box statistics. The box spans the first and third quartiles, the line marks the median, and the white circle marks the arithmetic mean. Whiskers end at the most extreme observations within 1.5 interquartile ranges of the box. The remaining observations appear as colored points.

The PNGs reproduce the rate axes as standalone figures, with margins and typography adjusted for that layout. Fig. 6A uses colors matched to the artwork.

Fig. 5E uses `z_per_job` from `data/thalamus/exp_feedback_correction/input_corrections.json`. Green points show individual realizations, green boxes summarize their distributions, and each red mark is the population median on the same scale. The manuscript panel labels the axis “Correction” and hides numeric tick labels. The underlying controller output `z` is in Hz, with `I = 0.005 × z` in nA.

## Make a custom comparison

```python
from examples.boxplots._common import plot_rates

fig, ax = plot_rates(
    table='cortex.csv',
    runs=['exp_unconnected', 'exp_connected', 'exp_ee_fading'],
    populations=['IT2', 'IT3', 'IT5A'],
    value='rate',
    show_target=True,
)
fig.show()
```

This draws nine boxes with 15 observations each. Set `value='rate_error'` for errors about zero. The run and population lists control display order. To specify legend labels and colors, pass an ordered dictionary such as `{'exp_unconnected': ('Surrogate', 'tab:blue')}` for `runs`. Set `horizontal=True` for horizontal boxes, or pass an existing `ax` to use the function in a multi-axis figure.

The names `cortex.csv`, `thalamus.csv` and `full_a1.csv` select tracked tables. For a rebuilt or custom CSV, pass an explicit path such as `demo_outputs/data/cortex/firing_rates.csv`. A compatible file has the following header.

```csv
run,seed,pop_name,t_start,t_end,rate,target_rate,rate_error
```

Each `(run, pop_name, seed)` identifies one observation. Windows are in seconds. All rate fields are in Hz. A custom comparison can use a different number of seeds. Recorded zeros and negative rate errors are included in the boxes.

`plot_rates()`, `plot_corrections()` and the panel functions return a Matplotlib figure and the axes. For `plot_rates()` and the panel functions, pass `filename='my_comparison.png'` to save in `demo_outputs/boxplots/`. Pass the path to `fig.savefig()` to save a figure returned by `plot_corrections()`.
