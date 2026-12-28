# Experiment configurations

From the repository root, use Python 3 to inspect one condition and seed.

```sh
python -m model_code.run cortex recurrent --seed 1000
python -m model_code.run cortex ee_fading --seed 1000
python -m model_code.run thalamus individual_correction --seed 1000
```

| Panel | Circuit | Condition keys |
| --- | --- | --- |
| 3C | cortex | `unconnected`, `recurrent` |
| 4C | cortex | `ee_surrogate`, `ee_fading` |
| 5D | thalamus | `unconnected`, `recurrent_long`, `individual_correction`, `median_correction` |

Every condition accepts seeds 1000 through 1014. The command prints JSON to standard output. It shows the duration and rate window in milliseconds, selected populations and connection treatments, experiment overrides, assigned seeds, background stimuli, and any clamps and feedback settings. `fpath_frozen_rates` points to the target rate CSV in your checkout. The command uses the Python standard library and returns before NetParams creation. The historical `need_run` field is included as part of the experiment settings. Base model defaults and simulation hooks are part of the pending model code review.

The settings code reads [shared inputs](../../inputs/), the [background input table](../../data/background_tuning/select_rates/background_input_rates_by_population.csv), and, for thalamic median correction, the [median current export](../../data/current_corrections/ibkg_ctrl_1.json). The [CSV builders](../../dev_scratch/tuning_proc_cleanup/finished/rate_tables_and_grids.md#agreed-repository-layout) use archived per-job configs from `data/sim_outputs/`. Those archives are also the reference for the [settings checks](../../dev_scratch/tuning_proc_cleanup/model_code.md#stage-1-verification-results).

```text
model_code/
  run.py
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

The two scan folders and full A1 are historical drafts that still refer to the original simulation environment. Each scan retains its own batch settings. The cortex and thalamus modules keep their simulation hooks for later review. The hook code may refer to helpers in the original repository. The cortex fade schedule is documented from the current FADE source and the [timing evidence](../../dev_scratch/tuning_proc_cleanup/model_code.md#fig-4c-fade-schedule).

| Local configuration | Source under `A1_OUinp/exp_configs/` |
| --- | --- |
| [Coarse scan](background_tuning/coarse_scan/) | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/` |
| [Fine scan](background_tuning/fine_scan/) | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/` |
| [Cortex](network_experiments/cortex/) | `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/` (FADE) |
| [Thalamus](network_experiments/thalamus/) | FADE for `unconnected`. `batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/` (CTRL) for the long runs. |
| [Full A1](network_experiments/full_a1/) | `batch_rxbkg_state1_mech1/net_newsec_var_seed/` for Fig. 6. CTRL for the 15 s supplementary series. |

See the [transfer inventory](../../dev_scratch/tuning_proc_cleanup/finished/hpc_data_transfer.md) for the historical outputs. The scan batch files came from the prior A1_tuning layout. The local `_legacy/` backup contains both original trees.
