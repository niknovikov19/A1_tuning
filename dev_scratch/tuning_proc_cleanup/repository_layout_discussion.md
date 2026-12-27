# A1 tuning repository layout

**Working proposal · 2026-12-27**

The [saved results layout](saved_results_proposal.md) documents the first extraction. The [connected extraction plan](connected_extraction_plan.md) lists the local sources and historical run names. Its destination paths reflect an earlier proposal. The trees below are under discussion.

## How to group experiments

| Top-level grouping | What it makes easy | Where it becomes ambiguous |
| --- | --- | --- |
| Method, e.g. `background_tuning/`, `connection_fading/`, `rate_control/` | Follow successive tuning steps | A full A1 run can combine fading and a learned current correction. |
| Connectivity, e.g. `unconnected/`, `connected/` | Compare the same circuit before and after restoring recurrence | Some runs restore only selected pathways or change connectivity during the simulation. |
| **Circuit**, e.g. `cortex/`, `thalamus/`, `full_a1/` | Keep the conditions compared in each figure and table together | Background tuning spans circuits and needs its own directory. |

The current preference is to group **saved network measurements by circuit and condition**. Keep the background search together by stage. Use `unconnected` for the 15-seed all-surrogate runs with the selected inputs. The term `validation` applies to several comparisons, and `baseline` describes the subject of the whole paper.

## Proposed saved results

```text
saved_results/
  background_tuning/
    coarse_scan/
    fit_regions/
    fine_scan/
    select_rates/
      background_input_rates_by_population.csv
  cortex/
    unconnected/
    recurrent/
    ee_surrogate/
    ee_fading/
  thalamus/
    unconnected/
    recurrent_short/          # 10 s, rates at 7–10 s
    recurrent_long/           # 220 s, rates at 200–220 s
    fading/
    frozen_irem_ti/
    frozen_irem_ire/
    individual_correction/
    median_correction/
  full_a1/
    recurrent/
    recurrent_corrected/
    ee_surrogate/
    ee_surrogate_corrected/
    ee_fading/
    ee_fading_corrected/
```

- **Cortex and thalamus.** The local `ctx_surr` and `thal_surr` snapshots each contain 15 distinct result JSONs with the same filenames and seeds 1000–1014. Their active populations are disjoint, 36 cortical and 7 thalamic. All 105 thalamic measurements in the Fig. S1 all-surrogate series match the Fig. 5D inputs exactly. Store that cohort once.
- **Full A1.** The six conditions cover three E–E settings with and without a fixed thalamic correction. A condition may have multiple runs. Under `ee_fading_corrected/`, distinguish the 15 s supplementary run from both 20 s runs used for Fig. 6. The 15-seed and 3-seed Fig. 6 runs give different rates even for shared seeds. Possible run names are `15s_15seeds/`, `20s_15seeds/` and `20s_3seeds/`.
- **Within a run.** Keep `results/result_<JOB>_seed_<SEED>.json` for saved measurements and `cfg/cfg_<JOB>_seed_<SEED>.json` for any retained snapshots. Document partial coverage, such as one seed-1000 config for 15 results. The short thalamic series is available locally as a per-seed CSV.

## Proposed experiment definitions

Group `exp_configs/` by the code needed to run an experiment. A preset selects the circuit, active populations, frozen or fading pathways, correction mode, duration and rate window. Several presets can use the same simulation code.

```text
exp_configs/
  common/
    mech_changes.json
    target_sections.json
  background_tuning/
    coarse_scan/
      exp_cfg.py
      batch_params.py
    fine_scan/
      exp_cfg.py
      batch_params.py
  network/
    exp_cfg.py                # apply a preset, configure the model, process each trial
    batch_params.py           # seed list and per-trial seed assignment
    cortex.py                 # unconnected, recurrent, ee_surrogate, ee_fading
    thalamus.py
    full_a1.py
```

**Alternative under review.** Give each circuit its own `exp_cfg.py`, `batch_params.py` and `presets.py` if their simulation procedures require separate implementations. First compare the historical `net_newsec_ee_fade_var_seed/`, `net_newsec_ctrl_var_seed/` and `net_newsec_var_seed/` under `A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/`. Check the order of subnet construction, fading, controller setup and post-processing against saved configurations. Preserve population order where it determines background seeds.

## Which files belong where?

| File or role | Proposed home | Reason |
| --- | --- | --- |
| `exp_cfg.py`, `batch_params.py`, presets | `exp_configs/` | Define how to run an experiment. |
| `mech_changes_1.json`, `target_sec_1.json` | `exp_configs/common/` | Shared model specifications. Shorter names are shown above. |
| `target_state_1.csv` | Currently `saved_results/background_tuning/` | One shared reference for scans, surrogate inputs and rate errors. Final location open. |
| `ibkg_mech1_verest_-70_thal_spkthr.json`, `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Open | Trace how tonic currents and synaptic weights were obtained. |
| `regions_*.json`, selected background CSV | `saved_results/background_tuning/{fit_regions,select_rates}/` | Keep outputs with the step that produced them. Later simulations read the same files. |
| `ibkg_ctrl_1.json` | `saved_results/thalamus/individual_correction/` | The controller export supplies the median currents used in later runs. |
| Saved trial settings and measurements | `saved_results/<circuit>/<condition>/` | Record what ran and what it produced. Add a run directory when needed. |
| New simulation and analysis outputs | `exp_results/` | Writable local output, ignored by Git. |
| Shared calculations and runnable examples | `analysis/` and `examples/` | Reuse one error calculation across circuits, plots and tables. |

## Decisions before moving files

1. Choose between a shared `network/` implementation and circuit-specific implementations after comparing the three historical experiment families.
2. Decide whether to introduce `inputs/` for quantities supplied at the start of the method. The alternatives for the target table are `inputs/target_state_1.csv` and `saved_results/target_state_1.csv`. Keep one copy and update all readers together.
3. Choose a home for the surrogate builder, fader and rate controller after checking what the separate A1 model already provides.
4. Once names are settled, align the extraction plans, archive mapping, example paths and diagrams. Keep historical paths in the provenance mapping. Offline examples should run from repository files alone.
