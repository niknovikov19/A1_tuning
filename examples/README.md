# Reproduce paper panels

Run commands from the repository root. Each module groups related plots. Each function draws one panel. Use the function name without parentheses to select a panel on the command line.

```sh
python -m examples.background_tuning.plot_it5a_maps fig2b
python -m examples.boxplots.plot_cortex fig2e
```

Omit the panel name to generate all panels in that module. PNG paths below are relative to `demo_outputs/`.

| Panel | Module under `examples` | Function | PNG |
| --- | --- | --- | --- |
| 2B | [`background_tuning.plot_it5a_maps`](background_tuning/plot_it5a_maps.py) | `fig2b()` | `background_tuning/fig2_bc/fig2b.png` |
| 2C | [`background_tuning.plot_it5a_maps`](background_tuning/plot_it5a_maps.py) | `fig2c()` | `background_tuning/fig2_bc/fig2c.png` |
| 2E | [`boxplots.plot_cortex`](boxplots/plot_cortex.py) | `fig2e()` | `boxplots/fig2e.png` |
| 3C | [`boxplots.plot_cortex`](boxplots/plot_cortex.py) | `fig3c()` | `boxplots/fig3c.png` |
| 4C | [`boxplots.plot_cortex`](boxplots/plot_cortex.py) | `fig4c()` | `boxplots/fig4c.png` |
| 5D | [`boxplots.plot_thalamus`](boxplots/plot_thalamus.py) | `fig5d()` | `boxplots/fig5d.png` |
| 6A | [`boxplots.plot_full_a1`](boxplots/plot_full_a1.py) | `fig6a()` | `boxplots/fig6a.png` |
| S1 | [`boxplots.plot_thalamus`](boxplots/plot_thalamus.py) | `fig_s1()` | `boxplots/fig_s1.png` |
| S2 | [`boxplots.plot_full_a1`](boxplots/plot_full_a1.py) | `fig_s2()` | `boxplots/fig_s2.png` |
| S5 | [`controller_traces.plot_thalamus`](controller_traces/plot_thalamus.py) | `figS5()` | `controller_traces/figS5.png` |
| S6 | [`controller_traces.plot_thalamus`](controller_traces/plot_thalamus.py) | `figS6()` | `controller_traces/figS6.png` |

See [background tuning](background_tuning/README.md) for dependencies, the 5 Hz contour used in Fig. 2C, and maps for any scanned population. See [boxplots](boxplots/README.md) for dependencies, rate windows, and custom comparisons. See [controller traces](controller_traces/README.md) for the seed-1000 inputs and the controller signals plotted in S5 and S6.

## Supplementary tables

Run `python -m examples.tables.build_tables` from the repository root to generate Tables S4–S7 in `demo_outputs/tables/`. The tracked data suffice for all four tables. See the [table guide](tables/README.md) for individual commands, sources and units.
