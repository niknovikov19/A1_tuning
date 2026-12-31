# Reproduce paper figures

Run from the repository root with Python, NumPy, SciPy and Matplotlib. Set `MPLBACKEND=Agg` for headless rendering (in PowerShell, `$env:MPLBACKEND = 'Agg'`).

```sh
python -m src.paper_figures
python -m src.paper_figures.fig2
python -m src.paper_figures.fig2 fig2c
```

The package command renders all 17 PNGs. Each figure module renders its own panels by default. Pass a panel name to either command to render that panel alone. PNGs go to `demo_outputs/paper_figures/`.

| Publication label | Module | PNG stems |
| --- | --- | --- |
| Figure 2 | [`fig2`](fig2.py) | `fig2b`, `fig2c`, `fig2d`, `fig2e` |
| Figure 3 | [`fig3`](fig3.py) | `fig3c` |
| Figure 4 | [`fig4`](fig4.py) | `fig4c` |
| Figure 5 | [`fig5`](fig5.py) | `fig5d`, `fig5e` |
| Figure 5—figure supplement 1 | [`fig5_s1`](fig5_s1.py) | `fig5_s1` |
| Figure 5—figure supplement 2 | [`fig5_s2`](fig5_s2.py) | `fig5_s2` |
| Figure 5—figure supplement 3 | [`fig5_s3`](fig5_s3.py) | `fig5_s3` |
| Figure 6 | [`fig6`](fig6.py) | `fig6a`, `fig6b`, `fig6c` |
| Figure 6—figure supplement 1 | [`fig6_s1`](fig6_s1.py) | `fig6_s1` |
| Figure 6—figure supplement 2 | [`fig6_s2`](fig6_s2.py) | `fig6_s2` |
| Figure 6—figure supplement 3 | [`fig6_s3`](fig6_s3.py) | `fig6_s3` |

Each panel function has the same name as its stem and returns a Matplotlib figure and axes. See the guides for [background tuning](../exploration/background_tuning.md), [boxplots](../exploration/boxplots.md), [spike rasters and firing-rate traces](spike_traces.md) and [thalamic controller traces](controller_traces.md). The [table guide](../paper_tables/README.md) covers Tables S4–S7.
