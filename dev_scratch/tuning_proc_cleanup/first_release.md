# First release — remaining figures and publication checks

This is an implementation plan for the agent working in A1_tuning. All paths are relative to that repository unless they start with `A1_OUinp/`, the sibling source repository. The reviewer workflow starts from portable data and runs locally.

**Agent instructions.** Work through the requested stage only. Mark each box after verification. Record sources, checks, discrepancies and unresolved decisions under that stage in this file. For code requirements, tick the box once the implementation passes its checks. Update the [project checklist](notes.md#project-checklist) when a panel or release task is complete. Keep source-machine paths and one-time procedures in these development notes.

## Stage 1 — Identify and extract the full A1 recording

### Existing evidence

- The captions in `A1_OUinp/doc/paper/Bkg_paper_Nov13_1.docx` identify a single realization for 6B, 6C and S3. S4 refers to the S3 legend. The Methods specify 5 ms bins and Gaussian smoothing with σ = 5 ms for 2D, 6C, S3 and S4.
- In `A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb`, zero-based cell 14 loads seed 1000 from the **three-seed** run. Cell 15 calls `analysis.ou_tuning.sim_res_proc_utils.calc_rate_dynamics` for IT3 over the full recording. Cell 16 draws the raster. The cells contain complementary active and commented limits of 6–7.5 s and 13–14.5 s. The [source inventory](finished/hpc_data_transfer.md#available-inputs-and-open-data-sources) lists a 78.6 MB file. The 15-seed rate table supplies Fig. 6A.
- The original PKL path relative to the existing `A1_OUinp/exp_results_hpc/` mount is

```text
batch_rxbkg_state1_mech1/net_newsec_var_seed/exp_a1_ee_fade_nseed_3_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5/pkl/data_00000_seed_1000.pkl
```

### One-time tasks for the agent

**PKL stop rule for all stages.** Use the existing `%USERPROFILE%\.conda\envs\netpyne_batch\python.exe` locally. If it fails to start, a PKL fails to load or the object cannot be read as expected, stop immediately. Report the file, interpreter, exact error or unexpected structure and last successful step. Wait for the user. Do not install packages, change versions or environments, switch interpreters or attempt deserialization workarounds.

- [ ] Copy only the file above to `data/_temp/full_a1/`. Check the byte count against the mounted file. Keep PKLs and one-off extraction scripts under ignored `data/_temp/` and exclude them from both Git and Zenodo.
- [ ] Check the recording against the corresponding configuration under `data/sim_outputs/full_a1/ee_fading_corrected/20s_3seeds/cfg/`. Verify seed, duration, fade interval, targets and population identities. Compare the notebook limits and population order against the embedded manuscript figures. Record each panel's population list, grouping, time limits and scales here.
- [ ] Inspect spike times, cell IDs and population membership. Account for silent cells, surrogate inputs and any unmapped IDs. Verify time units, array lengths, finite values and population sizes. Trace the historical rate function and its helpers. Record bin origin, edge inclusion, timestamp placement, normalization, kernel width, truncation and boundary handling. If these conflict with the Methods or the recording does not match the artwork, report the evidence and ask before selecting a substitute or changing the calculation.
- [ ] Export a temporary full-duration event table (`time_ms,gid`) and cell table (`gid,pop_name`, including silent cells) for the biological populations. Preserve the original IDs and precision. Read back both tables and compare membership, event counts and times with the source. Record sizes, including compressed sizes. Use the same recording for all four panels.
- [ ] Decide with the user where to distribute the portable tables after reporting sizes. Propose `data/spikes/full_a1/seed_1000/` with `events.csv.gz` and `cells.csv` in Git if practical. For a large export propose a Zenodo archive with the same extracted layout. Record the agreed paths and exact format here before implementing the reader. Keep a local copy for release testing.

## Stage 2 — Reproduce 6B, 6C, S3 and S4

### One-time tasks for the agent

- [ ] Review the existing [Fig. 6A example](../../examples/boxplots/plot_full_a1.py) for colors and the [controller example](../../examples/controller_traces/README.md) for command and output conventions. Implement the requirements below. Keep the historical notebook and model libraries out of the reviewer runtime.
- [ ] Compare per-population counts and unsmoothed rates with an independent count over the same bins. Check that the integrated unsmoothed rate times population size recovers the included spike count. Compare the IT3 time axis and smoothed values with the historical calculation. Record maximum differences and explain any discrepancies before accepting the result.
- [ ] Run the example from the repository root using only the portable inputs. Check raster counts and row ordering in both windows. Check that 6C and S3 use identical IT3 values over matching times before display offsets. Compare each PNG with its manuscript panel, including axes, scale bars, targets, colors and fade markers. Record any differences here.

### Required behavior of the permanent reviewer code

- [ ] `analysis/spike_traces.py` must read the agreed event and cell tables, associate each spike with its population and expose reusable raster and population rate functions. It must use all recorded cells in each population as the denominator and return rates in Hz per cell. It must apply the verified 5 ms binning and Gaussian smoothing to the full recording before cropping. It must keep display offsets separate from calculated rates.
- [ ] `examples/spike_traces/plot_full_a1.py` must expose `fig6b`, `fig6c`, `fig_s3` and `fig_s4`. Running `python -m examples.spike_traces.plot_full_a1` must generate all four PNGs under `demo_outputs/spike_traces/`, named after the functions. Passing one function name must generate only that panel.
- [ ] 6B must plot individual spikes in the two verified 1.5 s windows with consistent cell rows, population order and Fig. 6A colors. 6C must show IT3 rates over the same windows with a dashed target line.
- [ ] S3 must show thalamic and excitatory cortical populations. S4 must show the inhibitory groupings verified in Stage 1. Both must use the manuscript's vertical offsets, colored dashed targets, shared scale bars within each panel and shading during the 8–10 s fade. The code must read targets from the verified repository inputs.

## Stage 3 — Resolve and reproduce Fig. 2D

### One-time tasks for the agent

- [ ] Inspect the IT5A panel and caption in the November manuscript. Search `A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/net_newsec_var_seed/compare_rates.ipynb`, related single-run notebooks and the [transfer inventory](finished/hpc_data_transfer.md#available-inputs-and-open-data-sources). Trace the selected background inputs using the [2C cross-check](notes.md#fig-2c-cross-check). The original 2D seed and numerical source are unresolved. The 2E summaries alone cannot recover a time series.
- [ ] Establish the exact run, seed, input rates, time interval, target and numerical source. Verify them against the configuration and artwork. If the source remains ambiguous, stop this panel and report the candidates to the user. Leave the panel unchecked. Never substitute an arbitrary seed or digitize the curve.
- [ ] Once confirmed, apply the Stage 1 PKL rule and export checks to any spike recording. Store the verified portable input under `data/spikes/it5a/seed_<verified_seed>/`. If only a precomputed trace exists, report its provenance and ask the user to decide the input format before writing panel code.
- [ ] Run the example, check the time axis and rates against the source and visually compare the result with 2D. Document the verified seed, input path and command.

### Required behavior of the permanent reviewer code for a verified spike source

- [ ] `examples/spike_traces/plot_it5a.py` must reuse the Stage 2 calculation for IT5A, display the verified target and time range, and save `demo_outputs/spike_traces/fig2d.png` when run as `python -m examples.spike_traces.plot_it5a`.

## Stage 4 — Prepare the first public version

### One-time tasks for the agent

- [ ] Update `examples/spike_traces/README.md`, `examples/README.md`, `data/README.md` and the root README. Include setup, dependencies, data availability, paths, units, commands and output filenames. Distinguish panels available immediately after checkout from those requiring a download. Document the 5 Hz choice for 2C and any unresolved panels. Describe the scope of the model examples and existing simulation stubs.
- [ ] Inventory tracked development files and public links to them. Preserve the working repository and its notes. Prepare a separate release snapshot that excludes `dev_scratch/`, `_legacy/`, temporary files, local paths and generated outputs. Move any essential reviewer instructions into public READMEs and check links in that snapshot. Confirm the publication destination and history policy with the user before publishing.
- [ ] Follow [the archive procedure](../../data/README.md#prepare-a-clean-checkout-before-publication) using the merged `data/sim_outputs/` tree. Verify all 10,318 configuration/result pairs and archive paths. Record the archive size and SHA-256 checksum. Include any separately agreed spike download in the release inventory.
- [ ] Test a clean copy of the release snapshot outside the source repositories. First run all examples documented as checkout-only. Then extract the proposed downloads, regenerate all five rate and grid CSVs, compare headers, row order and values with tracked references, and run all download-dependent examples. Verify the 43 selections, all documented figure paths and the absence of changes to tracked inputs. Record commands, environment and results here.
- [ ] Present the tested snapshot, dataset inventory and outstanding issues to the user. Obtain explicit authorization before uploading or publishing externally. After Zenodo publication, add the versioned DOI and extraction instructions to `data/README.md`, verify the actual download and repeat the clean-checkout checks. Publish the approved repository version only with authorization.

## Deferred beyond the first version

The [controller plan](current_corrections.md) tracks portable raw S5–S6 data, its CSV converter and the independent 15-seed 5E audit. The [2C cross-check](notes.md#fig-2c-cross-check) tracks the original artwork settings. Further [model code work](model_code.md) requires a separate decision. These items are outside the implementation stages above.
