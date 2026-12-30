# Thalamic current corrections and controller traces

This working note records the data audit for Figs. 5E, S5 and S6. Panel numbering and artwork follow the November 13 manuscript.

## Fig. 5E

- [x] Verify the repository export in [ibkg_ctrl_1.json](../../data/current_corrections/ibkg_ctrl_1.json). It contains 15 realizations per population for seven populations. All 105 values satisfy `I_per_job = 0.005 * z_per_job` in nA, and all seven `I_median` values equal the medians recomputed from `I_per_job`.
- [x] Identify the historical workflow. The source-model notebook `exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb` reads final values with `zvec[-1]` in cell 7, plots them using `plot_z()` in cells 8–9, and exports the corrections and medians in cell 10 (zero-based cell numbers). The saved notebook has no final red median overlay.
- [x] Reproduce the green distributions and red population medians from the verified JSON. Run `python -m examples.boxplots.plot_thalamus fig5e` to write `demo_outputs/boxplots/fig5e.png`. Both layers use `z` in Hz. The manuscript panel labels the axis “Correction” and hides numeric tick labels. Verified the 105 plotted values and seven medians and compared the standalone panel with the manuscript.
- [ ] When the raw controller files are available, independently regenerate and verify the export. Use the seed from each filename and match it to the saved configuration. Check final `z`, the gain and baseline current, and the seven medians against the JSON.

## Figs. S5 and S6

### Findings from the manuscript and source code

- [x] In order from top to bottom, the panels show `evec` (target minus the filtered rate), `mvec` (slow error), `uvec` (fast feedback), and `zvec` (controller output). The recording code stores `tvec` in ms. The figures show seconds. The manuscript specifies a 25 ms sample interval, consistent with saving every 500 samples at simulation `dt=0.05` ms. The artwork shows `z` in panel D. The caption gives the conversion to current, `I = 0.005 * z` nA.
- [x] Seed 1000 was the closest match for both figures. The two embedded PNGs (`word/media/image11.png` and `image12.png` in `Bkg_paper_Nov13_1.docx`) show post-lock plateaus near −70.55, −65.5 and −41.8 for TC, HTC and TCM, and −0.32, −4.3, −0.32 and −6.4 for TI, IRE, TIM and IREM. Matching the three excitatory and four inhibitory plateaus independently to the 15 exported sets of final `z` values selects seed 1000 in both cases. The later CSV export and comparison below verified that the recorded time courses match both figures.
- [x] The source-model `rate_ctrl.py` records the required fields and contains a diagnostic function, `plot_save_ctrl_traces()`, which draws one population at a time. The final four-panel assembly script was not found in the local source.

The local Conda interpreter exists at `%USERPROFILE%\.conda\envs\netpyne_batch\python.exe`. It opened the original pickle locally with Python 3.10.14. Git already ignores `data/_temp/` in A1_tuning.

### One-time tasks for the implementing agent

**Stop rule for every controller PKL, including the separate Fig. 5E check:** If the interpreter fails to start, the pickle fails to load, or the loaded object cannot be read as expected, stop immediately. Report the filename, interpreter, exact error or unexpected structure, and last successful step to the user. Wait for instructions. Do not install, upgrade or downgrade packages, change environments, try a different interpreter, or work around deserialization errors.

- [x] For S5 and S6, copy only `ctrl_00000_seed_1000.pkl` from the HPC directory below to `data/_temp/` in A1_tuning. Compare its size with the inventory. Perform all subsequent steps locally.
- [x] Open the file with the existing `netpyne_batch` interpreter above. Inspect the seven population records and apply the stop rule before proceeding.
- [x] Check that `tvec`, `evec`, `mvec`, `uvec` and `zvec` are finite and aligned across all seven populations. Check the time range and sampling interval against the manuscript. Compare final `z` values with the seed-1000 JSON export and all four traces with the manuscript artwork.
- [x] Keep any temporary conversion script in `data/_temp/`. Export one CSV per population to `data/controller_traces/seed_1000/<pop_name>.csv` with columns `time_ms,e,m,u,z` in the vector order above. Preserve full precision, the recorded sampling grid and all post-lock samples. Read back each CSV and compare every column with the source array.
- [x] Include the seven verified CSVs in the repository. Keep the pickle and temporary conversion code out of Git and Zenodo. The independent Fig. 5E check requires all 15 seeds and is a separate task.
- [x] Implement the two modules specified below. Document the CSV units, seed, sampling interval and plotting commands in `examples/controller_traces/README.md`. Run the commands using the CSVs alone and compare both figures with the manuscript.

### Required behavior of the reviewer-facing code

- [x] `analysis/controller_traces.py` must read the population CSVs and provide a reusable plotting function for a selectable group of populations. It must plot e, m, u and z in four stacked panels, convert recorded times from ms to seconds and apply no additional smoothing.
- [x] `examples/controller_traces/plot_thalamus.py` must use that function for S5 (TC, HTC, TCM) and S6 (TI, IRE, TIM, IREM). It must show 0–220 s, mark onset at 10 s and lock at 160 s, display e and z throughout, and stop drawing m and u at lock. It must save `figS5.png` and `figS6.png` under `demo_outputs/controller_traces/`.


### Verification results

- Copied only the seed-1000 pickle from the existing Windows HPC mount. Its local size matched the inventory (4,437,798 bytes).
- Verified seven aligned, finite records of 8,801 samples on a nominal 25 ms grid running from 0 to 220 s. Each final `z` exactly matched the seed-1000 entry in [the correction export](../../data/current_corrections/ibkg_ctrl_1.json).
- Read back all seven [population CSVs](../../data/controller_traces/seed_1000/) (5,975,738 bytes total) and verified exact round-trip equality for all five fields. The original recorded times and the samples after lock are included. The local PKL and temporary converter are in the ignored `data/_temp/` directory.
- Generated both figures with the [reviewer command](../../examples/controller_traces/README.md) using the CSVs. Checked the plotted points against those files, including the cutoff of `m` and `u` at 160 s, and visually compared all four time courses with the November manuscript. The error panels use the manuscript's vertical range, which clips some early extrema without changing the data.

### Deferred work for S5 and S6

- [ ] Prepare the raw seed-1000 controller records for reviewers. Decide on a portable format and distribution location. Keep the original PKL and the one-off converter out of Git and Zenodo.
- [ ] Add a documented converter under `analysis/` that reads the distributed records and regenerates the seven population CSVs in `demo_outputs/controller_traces/seed_1000/` by default. Verify every column against `data/controller_traces/seed_1000/`, including samples after lock.

## Raw source

The correction export records the run under `/ddn/niknovikov19/repo/A1_OUinp/exp_results/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/`.

```text
exp_thal_nseed_15_t_200.0_220.0_kmu_0.005_ksigma_0.0_taur_100_taum_2500_tauu_100_tc0_10000_tlock_160000_ks_0.0001_ku_0.001_epsm_0.1_wmult_0.25_ee_0.5/
    ctrl/ctrl_00000_seed_1000.pkl
    ...
    ctrl/ctrl_00014_seed_1014.pkl
```

The previous inventory verified the 15 filenames and recorded 4,437,798 bytes for the first file. The seed-1000 file was retrieved through the existing Windows mount at `A1_OUinp/exp_results_hpc/`. The other 14 files remain on HPC for the independent Fig. 5E audit.
