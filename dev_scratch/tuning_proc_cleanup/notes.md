# A1 tuning cleanup

**Next steps** The [SpikeData migration](spike_data.md) is complete for all five panels. [Tables S4–S7](manuscript_tables.md) have been verified against the manuscript. The next stage is [release preparation](first_release.md#stage-4--prepare-the-first-public-version). The [original Fig. 2C export](#fig-2c-cross-check) remains open.

The goal is to let reviewers reproduce the tuning steps from the manuscript locally with precomputed data. Full simulations require HPC. Keep simulation management outside this repository.

## Project checklist

- [x] Map the experiments, code and data flow in the [pipeline trace](pipeline_trace.md).
- [x] Merge HPC and local results into 10,318 configuration/result pairs. [Transfer inventory](finished/hpc_data_transfer.md)
- [x] Establish the [repository layout](../../README.md) and verify the three rate tables and two scan grids. [CSV specifications](finished/rate_tables_and_grids.md)
- [x] Implement and verify firing-rate boxplots for 2E, 3C, 4C, 5D, 6A, S1 and S2. [Completed brief](finished/boxplot.md) and [reviewer examples](../../examples/boxplots/README.md)
- [x] **Fig. 2B.** Fit the coarse region and reproduce the IT5A map with the computed overlay. [Coarse scan](background_tuning.md#coarse-scan-and-fig-2b)
- [x] **Fig. 2C.** Reproduce the IT5A fine map, contour and selected point using the simulation target. [Fine scan](background_tuning.md#fine-scan-and-fig-2c)
- [x] Reproduce the fitted regions and selected input rates for all 43 populations. [Verification](background_tuning.md#verification-results)
- [ ] Resolve the exact manuscript Fig. 2C artwork settings. [Cross-check](#fig-2c-cross-check)
- [x] Reproduce Fig. 5E from the verified correction export. [Panel and checks](current_corrections.md#fig-5e)
- [x] Reproduce supplementary controller traces S5–S6 from the verified seed-1000 recording. [Data audit](current_corrections.md#figs-s5-and-s6) and [reviewer example](../../examples/controller_traces/README.md)
- [ ] Prepare raw S5–S6 controller data for reviewers and add a reproducible CSV converter. [Deferred work](current_corrections.md#deferred-work-for-s5-and-s6)
- [ ] Independently regenerate the Fig. 5E correction export from all 15 raw controller recordings. [Remaining checks](current_corrections.md#fig-5e)
- [x] Transfer the three analyzer modules and export both recordings to NPZ. [Stage 1](spike_data.md#stage-1-local-analyzer-and-two-npz-exports)
- [x] Migrate the shared rate calculation and verify 6B, 6C, S3 and S4. [Stage 2](spike_data.md#stage-2-shared-calculation-and-full-a1-panels)
- [x] Redraw 2D from the selected seed, verify all five panels and retire the spike CSVs. [Stage 3](spike_data.md#stage-3-it5a-and-completion-of-the-migration)
- [x] Generate and verify supplementary Tables S4–S7 from tracked inputs. [Stage 3A](manuscript_tables.md)
- [ ] Prepare reviewer documentation, a public snapshot and a tested dataset archive. [Stage 4](first_release.md#stage-4--prepare-the-first-public-version)
- [ ] Prepare the [experiment code for reviewers](model_code.md), including the surrogate network builder, fader and rate controller. Document their inputs, outputs and A1 model dependencies. Finish the [simulation presets](../../model_code/exp_configs/README.md).
- [ ] Publish the merged JSON dataset on Zenodo and add its versioned DOI to the [data README](../../data/README.md).
- [ ] Verify the reviewer workflow from a clean checkout with the published dataset and compare the documented procedure with the manuscript.

Figure numbers follow the captions in `Bkg_paper_Nov13_1.docx`. S3 covers thalamic and excitatory cortical firing rates, S4 inhibitory firing rates, S5 excitatory thalamic controllers and S6 inhibitory thalamic controllers. The October simulation inventory used S1–S6 as task IDs.

Update this checklist when a stage changes. Keep active plans here and move completed briefs into `finished/`. Keep the pipeline trace available for looking up historical scripts and checking unresolved sources.

## Data and reproduction

- Reviewers can use the committed reference CSVs directly. With the merged JSON dataset they can also rebuild the same CSVs with the two repository commands specified in the [rate table and grid plan](finished/rate_tables_and_grids.md).
- Keep per-job configurations and results in the ignored `data/sim_outputs/` tree, by circuit and run for seeded experiments and by stage and group for scans. Keep the downloaded transfer archive in the ignored `data/_temp/` directory. The [transfer inventory](finished/hpc_data_transfer.md) records the HPC sources, earlier local results, and completed merge.
- Use Zenodo for the release dataset and preserve the same `data/sim_outputs/` layout inside its archive. Build the release archive from the merged JSON tree.
- The JSON-to-CSV commands use the Python standard library and repository code. Use `sim_data_analyzer` as a source reference for the shared reader. Existing historical replays are documented with their own dependencies.

The [agreed repository layout](finished/rate_tables_and_grids.md#agreed-repository-layout) records the archived code, the retained files and the later demo work. The repository root `_legacy/` holds retired code and data. Earlier planning notes live in `dev_scratch/tuning_proc_cleanup/_legacy/`.

### Fig. 2C cross-check

| Source | IT5A `rxe`, `rxi` (Hz) |
| --- | --- |
| `rxsel_ctx_sm_21/rx_sel_info.json` | 8705.23, 2081.26 before rounding |
| `rxsel_ctx_sm_21/rx_sel.csv`, local and HPC | 8705, 2081 |
| Table S3 and all 18 experiment copies of `rx_bkg_mid_sm_ctx21_thal41.csv` | 8705, 2081 |
| Four older `rx_bkg_mid_sm_21.csv` files containing IT5A | 8705, 2081 |
| [Saved configs](../../../A1_OUinp/dev_scratch/paper_figure_data_oct19/data/snapshots/) for `ctx_surr`, `ctx_full`, `ctx_ee_surr`, `ctx_ee_fade`, `a1_errors`, and `a1_example` | 8705, 2081 in `simConfig.bkg_spike_inputs.IT5A` |

- **Population check** The manuscript panel spans about −6.1 to 0 kHz in horizontal offset and 0 to 5.0 kHz in inhibitory rate. Measured horizontal positions of the four missing-data steps are approximately −5.28, −3.99, −3.05, and −1.77 kHz. The IT5A geometry and 20 × 20 grid predict −5.30, −4.01, −3.05, and −1.77 kHz. IT5B has a 6.73 kHz width, and IT6 and SOM4 have different mask boundaries.
- **Notebook replay** The original selector reproduces the archived 5 Hz contour midpoint at `(δe, rxi) = (−2.572, 2.081)` kHz. The manuscript dot is at about `(−3.620, 2.279)` kHz, where the smoothed selection map gives 1.74 Hz.
- **Figure reconstruction** The manuscript colorbar gives about 2 Hz along the plotted line. The same IT5A grid with the notebook's box filter, `sm_win = 71`, and a 2 Hz contour reproduces the raster contour and marker to about one pixel. See the [replay and comparison](../../../A1_OUinp/dev_scratch/tuning_proc_cleanup/fig2c_replay/README.md). ***The original Fig. 2C export has yet to be traced.***
