# HPC data transfer to A1_tuning

Transfer complete. The release and outstanding figure sources are tracked separately. [Project checklist](../notes.md)

This inventory records the completed transfer of JSON files from the original runs and the sources of the full local dataset. Archive paths start with `data/sim_outputs/` and match the local layout. The script checks completeness and packs the files as stored.

| HPC root | Relative path when run from `A1_OUinp` | Path from the earlier inventory |
| --- | --- | --- |
| `MAIN` | `exp_results/` | `/ddn/niknovikov19/repo/A1_OUinp/exp_results` |
| `CODEX` | `../A1_OUinp_codex/exp_results/` | `/ddn/niknovikov19/repo/A1_OUinp_codex/exp_results` |

## Coarse and fine grids

The transfer included `cfg/` and `results/` from all 13 runs at each stage. The coarse grid has 5,200 JSON pairs and the fine grid has 4,786. The fine-grid count accounts for points skipped during the scan.

**Coarse grid.** The HPC directory is `MAIN/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/`. The run subdirectory is `exp_<label>_wx_psp_0.5_sz_20_20_rxmax_<E_I>_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`. The local destination is `data/sim_outputs/background_tuning/coarse_scan/<group>/{cfg,results}/`.

**Fine grid.** The HPC directory is `MAIN/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/`. The run subdirectory is `exp_<group>_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`. The local destination is `data/sim_outputs/background_tuning/fine_scan/<group>/{cfg,results}/`.

| `<group>` | Coarse `<label>` | `<E_I>` | Fine-grid points |
| --- | --- | --- | ---: |
| `it2` | `it2` | `20.0_4.0` | 400 |
| `it3` | `it3` | `25.0_5.0` | 391 |
| `it4` | `it4` | `25.0_5.0` | 378 |
| `it5` | `it5` | `25.0_5.0` | 366 |
| `it6` | `it6` | `25.0_5.0` | 372 |
| `ct` | `ct` | `25.0_5.0` | 376 |
| `pt5b` | `pt5b` | `25.0_4.0` | 349 |
| `pv` | `pv` | `15.0_2.5` | 335 |
| `som` | `som` | `10.0_5.0` | 346 |
| `vip` | `vip` | `10.0_5.0` | 296 |
| `ngf` | `ngf` | `15.0_3.0` | 384 |
| `tc_htc_tcm` | `tc_htc_tcm_ibkg_spkthr` | `15.0_3.0` | 393 |
| `ti_tim_ire_irem` | `ti_tim_ire_irem` | `15.0_1.5` | 400 |

## Imported `cfg/` for existing results

The `results/` directories for these 20 runs were already local. The transfer supplied each full `cfg/` directory, including the seed 1000 configuration already on disk. The final column is relative to `data/sim_outputs/`.

| HPC prefix | Path under `MAIN` |
| --- | --- |
| `FADE` | `MAIN/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed` |
| `CTRL` | `MAIN/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed` |
| `SEEDS` | `MAIN/batch_rxbkg_state1_mech1/net_newsec_var_seed` |

| Prefix | HPC run directory supplying `cfg/` | Local directory |
| --- | --- | --- |
| `FADE` | `exp_ctx_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `cortex/unconnected/cfg/` |
| `FADE` | `exp_ctx_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `cortex/recurrent/cfg/` |
| `FADE` | `exp_ctx_ee_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `cortex/ee_surrogate/cfg/` |
| `FADE` | `exp_ctx_ee_fade_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `cortex/ee_fading/cfg/` |
| `FADE` | `exp_thal_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `thalamus/unconnected/cfg/` |
| `FADE` | `exp_thal_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `thalamus/recurrent_short/cfg/` |
| `FADE` | `exp_thal_all_fade_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `thalamus/fading/cfg/` |
| `FADE` | `exp_irem_ti_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `thalamus/frozen_irem_ti/cfg/` |
| `FADE` | `exp_irem_ire_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` | `thalamus/frozen_irem_ire/cfg/` |
| `CTRL` | `exp_thal_nseed_15_t_200.0_220.0_wmult_0.25_ee_0.5` | `thalamus/recurrent_long/cfg/` |
| `CTRL` | `exp_thal_nseed_15_t_200.0_220.0_kmu_0.005_ksigma_0.0_taur_100_taum_2500_tauu_100_tc0_10000_tlock_160000_ks_0.0001_ku_0.001_epsm_0.1_wmult_0.25_ee_0.5` | `thalamus/individual_correction/cfg/` |
| `CTRL` | `exp_thal_nseed_15_t_200.0_220.0_ictrl_wmult_0.25_ee_0.5` | `thalamus/median_correction/cfg/` |
| `CTRL` | `exp_a1_ee_full_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5` | `full_a1/recurrent/cfg/` |
| `CTRL` | `exp_a1_full_nseed_15_t_10.0_15.0_ictrl_wmult_0.25_ee_0.5` | `full_a1/recurrent_corrected/cfg/` |
| `CTRL` | `exp_a1_ee_0_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5` | `full_a1/ee_surrogate/cfg/` |
| `CTRL` | `exp_a1_ee_0_nseed_15_t_10.0_15.0_ictrl_wmult_0.25_ee_0.5` | `full_a1/ee_surrogate_corrected/cfg/` |
| `CTRL` | `exp_a1_ee_fade_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5` | `full_a1/ee_fading/cfg/` |
| `CTRL` | `exp_a1_ee_fade_nseed_15_t_10.0_15.0_ictrl_wmult_0.25_ee_0.5` | `full_a1/ee_fading_corrected/15s_15seeds/cfg/` |
| `SEEDS` | `exp_a1_ee_fade_nseed_15_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5` | `full_a1/ee_fading_corrected/20s_15seeds/cfg/` |
| `SEEDS` | `exp_a1_ee_fade_nseed_3_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5` | `full_a1/ee_fading_corrected/20s_3seeds/cfg/` |

## Additional runs for Figs. 2E and S1

The transfer included both `cfg/` and `results/` from each run. Paths in the final column are relative to `data/sim_outputs/`.

| Panel | HPC run directory | Local directory | JSON pairs |
| --- | --- | --- | ---: |
| Fig. 2E, IT5A, 6–10 s window | `MAIN/batch_rxbkg_unconn_state1_mech1/net_newsec_var_seed/exp_ctx_unconn_nseed_15_t_6.0_10.0_wmult_0.25_ee_0.5/` | `cortex/unconnected_6s_10s/` | 14 |
| Fig. S1, IREM→TI fading | `CODEX/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/exp_thal_irem_ti_fade_r2_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5/` | `thalamus/irem_ti_fading/` | 15 |
| Fig. S1, IREM→IRE fading | `CODEX/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/exp_thal_irem_ire_fade_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5/` | `thalamus/irem_ire_fading/` | 15 |

The Fig. 2E run lacks seed 1003. Fig. 3C uses the separate local run `cortex/unconnected/`, with 15 seeds and a 7–10 s window.

## Earlier local results

The archive supplied configurations for the 20 runs listed above. Their 288 `result_*.json` files were already in `A1_tuning/data/sim_outputs/<circuit>/<run>/results/`. The configuration table gives the destinations. The table below records the original sources.

| Destination under `data/sim_outputs/` | Result source | Seeds per run |
| --- | --- | ---: |
| `cortex/{unconnected,recurrent,ee_surrogate,ee_fading}/` | Snapshots `ctx_surr`, `ctx_full`, `ctx_ee_surr` and `ctx_ee_fade`, respectively | 15 |
| `thalamus/unconnected/` | Snapshot `thal_surr` | 15 |
| `thalamus/{recurrent_long,individual_correction,median_correction}/` | Snapshots `thal_orig`, `thal_own` and `thal_med`, respectively | 15 |
| `thalamus/{recurrent_short,fading,frozen_irem_ti,frozen_irem_ire}/` | `results/` from the same four `FADE` run directories listed in the configuration table | 15 |
| `full_a1/{recurrent,recurrent_corrected,ee_surrogate,ee_surrogate_corrected,ee_fading}/` | Snapshots `supplementary/{a1_no_fade_no_corr,a1_no_fade_corr,a1_ee_surr_no_corr,a1_ee_surr_corr,a1_fade_no_corr}/`, respectively | 15 |
| `full_a1/ee_fading_corrected/15s_15seeds/` | Snapshot `supplementary/a1_fade_corr` | 15 |
| `full_a1/ee_fading_corrected/20s_15seeds/` | Snapshot `a1_errors` | 15 |
| `full_a1/ee_fading_corrected/20s_3seeds/` | Snapshot `a1_example` | 3 |

The snapshots are under `A1_OUinp/dev_scratch/paper_figure_data_oct19/data/snapshots/`. The configuration table lists the exact historical run names. The original connected and unconnected workflow notes are archived locally in `_legacy/`. They trace the manuscript panels and their measurement windows.

## Completed transfer

The archive at `/ddn/niknovikov19/repo/A1_OUinp/a1_tuning_hpc_data.tar.gz` was downloaded to `A1_tuning/data/_temp/a1_tuning_hpc_data.tar.gz` and unpacked. Both CSV builders use the merged local tree at `A1_tuning/data/sim_outputs/`. Configuration and result filenames were matched across all directories.

| Local directory | Runs or groups | cfg/result pairs |
| --- | ---: | ---: |
| `background_tuning/coarse_scan/` | 13 | 5 200 |
| `background_tuning/fine_scan/` | 13 | 4 786 |
| `cortex/` | 5 | 74 |
| `thalamus/` | 10 | 150 |
| `full_a1/` | 8 | 108 |
| **Total** | **49** | **10,318** |

The transfer archive contains 20,348 JSON files. The merged tree contains 20,636, including the 288 earlier results listed above. Use the merged tree to build the CSVs.

Build the reviewer dataset from the merged tree and retain the `data/sim_outputs/` paths inside the release archive. The [data and reproduction notes](../notes.md#data-and-reproduction) specify Zenodo for distribution. Once published, add the versioned URL or DOI to the [data README](../../../data/README.md).

## Available inputs and open data sources

- The example maps, fitted regions and selected background rates are in [`data/background_tuning/`](../../../data/background_tuning/). Target rates are in [`inputs/`](../../../inputs/), and current corrections for Fig. 5E are in [`data/current_corrections/`](../../../data/current_corrections/).
- The source for Figs. 6B–C is `SEEDS/exp_a1_ee_fade_nseed_3_t_15.0_20.0_ictrl_wmult_0.25_ee_0.5/pkl/data_00000_seed_1000.pkl` (78.6 MB). The directories checked contained no compact spike export or numerical IT3 trace. The PKL remains on HPC.
- The source and seed for the original IT5A trace in Fig. 2D are still open. The original study has a PNG for the conductance panel. A numerical source file has yet to be located.

## How the HPC archive was built

On HPC, copy [`collect_hpc_data.py`](../collect_hpc_data.py) to the root of the `A1_OUinp` checkout and run it there with Python 3. The first command checks paths, file counts and total size. By default, the script creates `a1_tuning_hpc_data.tar.gz` in the working directory. The second command shows how to specify another output path.

```bash
python3 collect_hpc_data.py --check
python3 collect_hpc_data.py --output "$HOME/a1_tuning_hpc_data.tar.gz"
```

For other source locations, pass `--results-root` and `--codex-results-root` with the respective `exp_results/` paths. The script expects 20,348 JSON files and lists directories that differ from the expected inventory.
