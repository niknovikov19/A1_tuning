# Thalamic current corrections and controller traces

This working note records the data audit for Figs. 5E, S5 and S6. Panel numbering and artwork follow the November 13 manuscript.

## Fig. 5E

- [x] Verify the repository export in [ibkg_ctrl_1.json](../../data/current_corrections/ibkg_ctrl_1.json). It contains 15 realizations per population for seven populations. All 105 values satisfy `I_per_job = 0.005 * z_per_job` in nA, and all seven `I_median` values equal the medians recomputed from `I_per_job`.
- [x] Identify the historical workflow. The source-model notebook `exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb` reads final values with `zvec[-1]` in cell 7, plots them using `plot_z()` in cells 8–9, and exports the corrections and medians in cell 10 (zero-based cell numbers). The saved notebook has no final red median overlay.
- [x] Reproduce the green distributions and red population medians from the verified JSON. Run `python -m examples.boxplots.plot_thalamus fig5e` to write `demo_outputs/boxplots/fig5e.png`. Both layers use `z` in Hz. The manuscript panel labels the axis “Correction” and hides numeric tick labels. Verified the 105 plotted values and seven medians and compared the standalone panel with the manuscript.
- [ ] When the raw controller files are available, independently regenerate and verify the export. Use the seed from each filename and match it to the saved configuration. Check final `z`, the gain and baseline current, and the seven medians against the JSON.

## Figs. S5 and S6

- [x] Identify the fields from the manuscript artwork and the historical trace-recording code. In order from top to bottom, the panels show `evec` (target minus the filtered rate), `mvec` (slow error), `uvec` (fast feedback), and `zvec` (controller output). Use the stored `tvec` in ms, converted to seconds for the figure. The manuscript specifies a 25 ms sample interval, consistent with saving every 500 samples at simulation `dt=0.05` ms. The artwork shows `z` in panel D. The caption gives the conversion to current, `I = 0.005 * z` nA.
- [x] Identify seed 1000 as the best match for both figures. The two embedded PNGs (`word/media/image11.png` and `image12.png` in `Bkg_paper_Nov13_1.docx`) show post-lock plateaus near −70.55, −65.5 and −41.8 for TC, HTC and TCM, and −0.32, −4.3, −0.32 and −6.4 for TI, IRE, TIM and IREM. Matching the three excitatory and four inhibitory plateaus independently to the 15 exported sets of final `z` values selects seed 1000 in both cases. This is a match to the raster. Verify the numerical time courses after obtaining the source pickle.
- [x] Inspect the available plotting code. The source-model `rate_ctrl.py` records the required fields and contains a diagnostic function, `plot_save_ctrl_traces()`, which draws one population at a time. The final four-panel assembly script was not found in the local source.
- [ ] Retrieve and open `ctrl_00000_seed_1000.pkl`. Check that all seven populations have finite, aligned records for the five fields listed above. Check sample spacing, the time range, and the plateau against the final-value export. Compare representative parts of all four traces against both manuscript panels.
- [ ] Export the verified seed-1000 arrays to a compact CSV for figure reproduction. A suitable schema is one row per population and sample with `seed,pop_name,time_ms,e,m,u,z`. Use the recorded grid and values. Use 0–220 s for the artwork, mark control onset at 10 s and lock at 160 s, and apply no additional smoothing. The artwork displays `e` and `z` through 220 s and stops the `m` and `u` lines at the lock. S5 uses TC, HTC and TCM. S6 uses TI, IRE, TIM and IREM.

## Raw source

The correction export records the run under `/ddn/niknovikov19/repo/A1_OUinp/exp_results/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/`.

```text
exp_thal_nseed_15_t_200.0_220.0_kmu_0.005_ksigma_0.0_taur_100_taum_2500_tauu_100_tc0_10000_tlock_160000_ks_0.0001_ku_0.001_epsm_0.1_wmult_0.25_ee_0.5/
    ctrl/ctrl_00000_seed_1000.pkl
    ...
    ctrl/ctrl_00014_seed_1014.pkl
```

The previous inventory verified the 15 filenames and recorded 4,437,798 bytes for the first file. Windows result directories checked in this audit yielded no controller pickles. The WSL startup timed out during the check for an existing HPC mount, so the pickle schema and sample contents remain to be verified against the actual files.
