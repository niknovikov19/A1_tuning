# First release — figures, tables and publication checks

This is an implementation plan for the agent working in A1_tuning. All paths are relative to that repository unless they start with `A1_OUinp/`, the sibling source repository. The reviewer workflow starts from portable data and runs locally.

**Agent instructions.** Work through the requested stage only. Mark each box after verification. Record sources, checks, discrepancies and unresolved decisions under that stage in this file. For code requirements, tick the box once the implementation passes its checks. Update the [project checklist](notes.md#project-checklist) when a panel or release task is complete. Keep source-machine paths and one-time procedures in these development notes.

## Stages 1 to 3. SpikeData migration

Follow [the detailed SpikeData plan](spike_data.md) for the source files, PKL stop rule, temporary tools, permanent code and verification. Record migration results there. Earlier CSV runs supply comparison data only. All three stages are complete for the NPZ workflow.

- [x] Transfer the three analyzer modules and export both recordings to NPZ. [Stage 1](spike_data.md#stage-1-local-analyzer-and-two-npz-exports)
- [x] Migrate the shared rate calculation and verify 6B, 6C, S3 and S4. [Stage 2](spike_data.md#stage-2-shared-calculation-and-full-a1-panels)
- [x] Redraw 2D from the selected seed, verify all five panels and retire the spike CSVs. [Stage 3](spike_data.md#stage-3-it5a-and-completion-of-the-migration)

### Existing evidence

- The captions in `A1_OUinp/doc/paper/Bkg_paper_Nov13_1.docx` identify a single realization for 6B, 6C and S3. S4 refers to the S3 legend. The Methods specify 5 ms bins and Gaussian smoothing with σ = 5 ms for 2D, 6C, S3 and S4.
- In `A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb`, zero-based cell 14 loads seed 1000 from the **three-seed** run. Cell 15 calls `analysis.ou_tuning.sim_res_proc_utils.calc_rate_dynamics` for IT3 over the full recording. Cell 16 draws the raster. The cells contain complementary active and commented limits of 6–7.5 s and 13–14.5 s. The [source inventory](finished/hpc_data_transfer.md#available-inputs-and-open-data-sources) lists a 78.6 MB file. The 15-seed rate table supplies Fig. 6A.

- The user selected IT5A seed 1000 from the Fig. 2E cortical validation batch for a new Fig. 2D. The panel displays 1 to 10 s with a 5 Hz target. The 6 to 10 s window applies to the 2E mean. The original-seed search is closed.

### Verified panel specifications

- **6B** displays 6 to 7.5 s and 13 to 14.5 s with 65,147 and 66,800 biological spikes respectively, using inclusive display limits. The notebook has this top-to-bottom order: NGF1, IT2/PV2/SOM2/VIP2/NGF2, IT3/PV3/SOM3/VIP3/NGF3, ITP4/ITS4/PV4/SOM4/VIP4/NGF4, IT5A/CT5A/PV5A/SOM5A/VIP5A/NGF5A, IT5B/CT5B/PT5B/PV5B/SOM5B/VIP5B/NGF5B, IT6/CT6/PV6/SOM6/VIP6/NGF6, IRE/TC/HTC/TI/IREM/TCM/TIM. The artwork labels L2 through L6 and Thal at the right. The narrow L1 strip is included. Rows use population order followed by GID, with one row per cell.
- **6C** uses the same windows, horizontal limits labeled in seconds, and a 0 to 4 Hz vertical range with a 2 Hz dashed target. The trace covers the full recording before either view is cropped.
- **S3** spans 6 to 14.5 s. The cortical axis has IT2, IT3, ITP4, ITS4, IT5A, CT5A, IT5B, CT5B, PT5B, IT6 and CT6, with a 1 Hz scale bar. The thalamic axis has TC, HTC, TCM, TI, IRE, TIM and IREM, with a 5 Hz scale bar.
- **S4** spans 6 to 14.5 s. The upper axis has PV2, PV3, PV4, PV5A, PV5B, PV6, VIP2 and VIP3, with a 10 Hz scale bar. The lower axis has NGF1, NGF2, NGF3, NGF4, NGF5A, NGF5B, NGF6, SOM2, SOM3, SOM4, SOM5A, SOM5B and SOM6, with a 5 Hz scale bar. Both supplements use colored dashed target lines with target values at the right, and shade 8 to 10 s. The plotting offsets are display coordinates estimated from the manuscript axes.
- The historical reader converts ms to seconds and rounds to six decimals in seconds before binning. The historical rate helper starts at 0 s, assigns each event to `floor(time_s / 0.005)`, drops indices outside the 4,000 bins and uses the left edge as the sample time. A spike assigned to the terminal edge at 20 s is outside the bins. Counts are divided by the complete population size and 0.005 s, then filtered with a Gaussian of sigma one bin (5 ms), radius four bins, and reflected recording boundaries. This agrees with the manuscript's bin width and smoothing specification.

## Stage 3A — Supplementary tables

Follow [the table implementation plan](manuscript_tables.md). Record the detailed results there. Stop before Stage 4 when assigned only the tables.

- [x] Implement and verify Tables S4–S7 against the manuscript, document the commands and test them from a clean copy. [Verification record](manuscript_tables.md#verification-record)

## Stage 4 — Prepare the first public version

### One-time tasks for the agent

- [ ] Update `examples/spike_traces/README.md`, `examples/README.md`, `data/README.md` and the root README. Include setup, dependencies, data availability, paths, units, commands and output filenames. Distinguish panels available immediately after checkout from those requiring a download. Document the 5 Hz choice for 2C and any unresolved panels. Describe the scope of the model examples and existing simulation stubs.
- [ ] Inventory tracked development files and public links to them. Preserve the working repository and its notes. Prepare a separate release snapshot that excludes `dev_scratch/`, `_legacy/`, temporary files, local paths and generated outputs. Move any essential reviewer instructions into public READMEs and check links in that snapshot. Confirm the publication destination and history policy with the user before publishing.
- [ ] Follow [the archive procedure](../../data/README.md#prepare-a-clean-checkout-before-publication) using the merged `data/sim_outputs/` tree. Verify all 10,318 configuration/result pairs and archive paths. Record the archive size and SHA-256 checksum. Verify both tracked spike NPZ files in the checkout.
- [ ] Test a clean copy of the release snapshot outside the source repositories. First run all examples documented as checkout-only. Then extract the proposed downloads, regenerate all five rate and grid CSVs, compare headers, row order and values with tracked references, and run all download-dependent examples. Verify the 43 selections, all documented figure paths, the four CSVs in `demo_outputs/tables/` and the absence of changes to tracked inputs. Record commands, environment and results here.
- [ ] Present the tested snapshot, dataset inventory and outstanding issues to the user. Obtain explicit authorization before uploading or publishing externally. After Zenodo publication, add the versioned DOI and extraction instructions to `data/README.md`, verify the actual download and repeat the clean-checkout checks. Publish the approved repository version only with authorization.

## Deferred beyond the first version

The [controller plan](current_corrections.md) tracks portable raw S5–S6 data, its CSV converter and the independent 15-seed 5E audit. The [2C cross-check](notes.md#fig-2c-cross-check) tracks the original artwork settings. Further [model code work](model_code.md) requires a separate decision. These items are outside the implementation stages above.
