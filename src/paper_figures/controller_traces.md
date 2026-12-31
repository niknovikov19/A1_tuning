# Thalamic controller traces

Run from the repository root with Python 3 and Matplotlib (the same setup as the [boxplot guide](../exploration/boxplots.md)).

```sh
python -m src.paper_figures.fig5_s2
python -m src.paper_figures.fig5_s3
```

The commands write `fig5_s2.png` (Figure 5—figure supplement 2, TC, HTC and TCM) and `fig5_s3.png` (Figure 5—figure supplement 3, TI, IRE, TIM and IREM) to `demo_outputs/paper_figures/`. Set `MPLBACKEND=Agg` for headless rendering.

The inputs are seven [population CSVs](../../data/thalamus/exp_feedback_correction/controller_traces_seed_1000/) from seed 1000 of the isolated-thalamus experiment `exp_feedback_correction`. Each contains 8,801 recorded samples from 0 to 220 s at a nominal interval of 25 ms. `time_ms` is the recorded time in milliseconds. The four signal columns are in Hz.

| Column | Recorded signal |
| --- | --- |
| `e` | Target firing rate minus the filtered rate |
| `m` | Slow error estimate |
| `u` | Fast feedback |
| `z` | Controller output on the recorded scale |

The plots convert time to seconds and show the recorded values without smoothing. The dashed line at 10 s marks controller onset. The dotted line at 160 s marks lock. The CSVs retain all samples after lock. The plots display only the active portions of `m` and `u`, while `e` and `z` continue to the end. To express `z` as a physical current correction, use `I = 0.005 * z` in nA. Panel A uses the manuscript's vertical range. The earliest error extrema can extend beyond the frame and are preserved in the CSVs. The plotting command needs only the CSVs and Matplotlib.
