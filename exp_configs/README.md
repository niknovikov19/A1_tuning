# Experiment configurations

```text
exp_configs/
  background_tuning/
    coarse_scan/                  exp_cfg.py, batch_params.py
    fine_scan/                    exp_cfg.py, batch_params.py
  cortex/                         exp_cfg.py, batch_params.py, presets.py
  thalamus/                       exp_cfg.py, batch_params.py, presets.py
  full_a1/                        exp_cfg.py, batch_params.py, presets.py
```

The copied `exp_cfg.py` and network `batch_params.py` files are historical drafts. The experiment definitions read shared files from [inputs/](../inputs/). The drafts still use historical imports, paths to tuning outputs and experiment selection logic. The circuit `presets.py` files mark where to define conditions after checking the [source inventory for saved configuration snapshots](../dev_scratch/tuning_proc_cleanup/finished/hpc_data_transfer.md).

| Draft | Source under `A1_OUinp/exp_configs/` |
| --- | --- |
| Coarse `exp_cfg.py` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/` |
| Fine `exp_cfg.py` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/` |
| Cortex | `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/` |
| Thalamus | `batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/` for long runs. The short series uses the cortex source family. |
| Full A1 | `batch_rxbkg_state1_mech1/net_newsec_var_seed/` for Fig. 6. The 15 s supplementary series uses the thalamus source family. |

The two scan `batch_params.py` files came from the prior A1_tuning layout. The local `_legacy/` backup contains both original trees.

Keep these drafts for the later simulation setup. The [CSV builders](../dev_scratch/tuning_proc_cleanup/finished/rate_tables_and_grids.md#agreed-repository-layout) read saved per-job configurations directly from `data/sim_outputs/`.
