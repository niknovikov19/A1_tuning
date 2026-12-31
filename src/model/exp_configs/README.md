# Experiment configurations

From the repository root, use Python 3 to inspect one condition and seed.

```sh
python -m src.model.run cortex exp_connected --seed 1000
python -m src.model.run cortex exp_ee_fading --seed 1000
python -m src.model.run thalamus exp_feedback_correction --seed 1000
```

| Panel | Circuit | Condition keys |
| --- | --- | --- |
| 3C | cortex | `exp_unconnected`, `exp_connected` |
| 4C | cortex | `exp_ee_surrogate`, `exp_ee_fading` |
| 5D | thalamus | `exp_unconnected`, `exp_connected_220s`, `exp_feedback_correction`, `exp_static_correction` |

Every condition accepts seeds 1000 through 1014. The command prints JSON to standard output. It shows the duration and rate window in milliseconds, selected populations and connection treatments, experiment overrides, assigned seeds, background stimuli, and any clamps and feedback settings. `fpath_frozen_rates` points to the target rate CSV in your checkout. The command uses the Python standard library and returns before NetParams creation. The historical `need_run` field is included as part of the experiment settings. See the [experiment runner guide](../README.md) for simulation wiring and the remaining A1 operations.

The settings code reads [shared inputs](../../../data/sim_params/), the [background input table](../../../data/background_tuning/selected_input_rates/background_input_rates_by_population.csv), and, for thalamic median correction, the [median current export](../../../data/thalamus/exp_feedback_correction/input_corrections.json). The [CSV builders](../../../dev_scratch/tuning_proc_cleanup/finished/rate_tables_and_grids.md#agreed-repository-layout) use archived per-job configs from `data/sim_outputs_raw/`. Those archives are also the reference for the [settings checks](../../../dev_scratch/tuning_proc_cleanup/model_code.md#stage-1-verification-results).

```text
src/model/
  run.py                   Experiment settings command
  apply_net_params.py      Membrane edits and connection target sections
  conn_fader.py            Synapse relabeling for selected split pairs
  exp_configs/
    background_tuning/
      coarse_scan/           exp_cfg.py, batch_params.py
      fine_scan/             exp_cfg.py, batch_params.py
    network_experiments/
      apply_settings.py      Shared FADE and CTRL assignments and input loading
      batch_params.py        Shared seed selection and derivation
      cortex/                exp_cfg.py, presets.py
      thalamus/              exp_cfg.py, presets.py
      full_a1/               exp_cfg.py, presets.py
```

The two scan folders and full A1 are historical drafts that still refer to the original simulation environment. Each scan retains its own batch settings. Cortex and thalamus each expose `apply_exp_cfg` and their condition presets.

The assembly function in [run.py](../run.py) calls `apply_net_params` after parameter construction and `relabel_split_synapses` after subnet construction for split projections. Both helpers operate on NetParams in place. Fader playback and pointer wiring follow network and input creation. The cortex fade schedule comes from the current FADE source. [Timing evidence](../../../dev_scratch/tuning_proc_cleanup/model_code.md#fig-4c-fade-schedule)

| Local configuration | Source under `A1_OUinp/exp_configs/` |
| --- | --- |
| [Coarse scan](background_tuning/coarse_scan/) | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/` |
| [Fine scan](background_tuning/fine_scan/) | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/` |
| [Cortex](network_experiments/cortex/) | `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/` (FADE) |
| [Thalamus](network_experiments/thalamus/) | FADE for `exp_unconnected`. `batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/` (CTRL) for the long runs. |
| [Full A1](network_experiments/full_a1/) | `batch_rxbkg_state1_mech1/net_newsec_var_seed/` for Fig. 6. CTRL for the 15 s supplementary series. |

See the [transfer inventory](../../../dev_scratch/tuning_proc_cleanup/finished/hpc_data_transfer.md) for the historical outputs. The scan batch files came from the prior A1_tuning layout. The local `_legacy/` backup contains both original trees.

The shared NetParams edits came from FADE and CTRL `exp_cfg.py:modify_net_params`. Split synapse relabeling came from FADE `exp_cfg.py:modify_net_params_2` and `syn_mech_relabel.py`. See the [Stage 1.5 verification](../../../dev_scratch/tuning_proc_cleanup/model_code.md#cleanup-and-verification) for the settings and NetParams comparisons.
