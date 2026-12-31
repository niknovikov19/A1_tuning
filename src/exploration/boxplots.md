# Firing-rate and correction boxplots

Run the commands from the repository root. They read the three circuit firing-rate CSVs and the [thalamic feedback correction JSON](../../data/thalamus/exp_feedback_correction/input_corrections.json). Paper commands write PNGs to `demo_outputs/paper_figures/`. Each command prints the paths of the generated figures. A rerun can replace the corresponding PNGs.

```sh
python -m pip install "matplotlib>=3.4"
```

Tested with Python 3.9, Matplotlib 3.4.3 and NumPy 1.20.3. Boxplots use Matplotlib and the standard library. See the [reference data guide](../../data/README.md) for the CSVs and the separate JSON-to-CSV workflow.

## Reproduce the panels

```sh
python -m src.paper_figures.fig2 fig2e
python -m src.paper_figures.fig3
python -m src.paper_figures.fig4
python -m src.paper_figures.fig5
python -m src.paper_figures.fig5_s1
python -m src.paper_figures.fig6 fig6a
python -m src.paper_figures.fig6_s1
```

Pass a panel name such as `fig5e` to the relevant module to generate just that PNG. Use `--help` for the available panel names.

On a headless machine, use the Agg backend. Set `MPLBACKEND=Agg` in the environment before running the commands (in PowerShell, `$env:MPLBACKEND = 'Agg'`).

| Module | PNG | Displayed populations and rate window |
| --- | --- | --- |
| `fig2` | `fig2e.png` | IT5A absolute firing rate, 6–10 s, 14 measured seeds and a 5 Hz target. |
| `fig3` | `fig3c.png` | Pyramidal + NGF, PV + SOM, and VIP2 + VIP3. Surrogate and recurrent runs, 7–10 s. |
| `fig4` | `fig4c.png` | Same populations. Frozen and restored E–E runs, 7–10 s. |
| `fig5` | `fig5d.png` | Seven thalamic populations. The surrogate baseline uses 7–10 s. The recurrent, individual-correction and median-correction runs use 200–220 s. |
| `fig5` | `fig5e.png` | Learned corrections from 15 realizations for each of seven thalamic populations. |
| `fig5_s1` | `fig5_s1.png` | Seven thalamic populations and seven conditions, 7–10 s. |
| `fig6` | `fig6a.png` | Six horizontal groups from the corrected E–E fading run, 15–20 s. |
| `fig6_s1` | `fig6_s1.png` | Four groups showing E–E fading and correction conditions, 10–15 s. |

The six error panels use `rate_error = rate - target_rate` in Hz. Each of their boxes contains 15 population means from seeds 1000–1014. Fig. 2E uses the absolute rate in Hz and labels its 14 measured observations. Seed 1003 is represented by `NaN` in the plot input and excluded from the box statistics. The box spans the first and third quartiles, the line marks the median, and the white circle marks the arithmetic mean. Whiskers end at the most extreme observations within 1.5 interquartile ranges of the box. The remaining observations appear as colored points.

The PNGs reproduce the rate axes as standalone figures, with margins and typography adjusted for that layout. Fig. 6A uses colors matched to the artwork.

Fig. 5E uses `z_per_job` from `data/thalamus/exp_feedback_correction/input_corrections.json`. Green points show individual realizations, green boxes summarize their distributions, and each red mark is the population median on the same scale. The manuscript panel labels the axis “Correction” and hides numeric tick labels. The underlying controller output `z` is in Hz. [Table S4](../paper_tables/README.md#table-s4) reports physical input currents from `I_per_job` in nA, using `I = 0.005 × z`.

## Make a custom comparison

```python
from src.exploration.plot_rate_comparison import plot_rates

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

`plot_rates()` returns a Matplotlib figure and the axes. Pass `filename='my_comparison.png'` to save in `demo_outputs/exploration/boxplots/`. The paper boxplot functions accept a PNG basename and save under `demo_outputs/paper_figures/`. To save a figure returned by [`plot_corrections()`](../plotting/boxplots.py), pass the path to `fig.savefig()`.
