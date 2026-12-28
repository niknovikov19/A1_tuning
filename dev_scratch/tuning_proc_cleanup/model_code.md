# Experiment code for reviewers

Working plan for the agent preparing A1_tuning. **[Stage 1](#stage-1-implement-experiment-settings) is complete.** The two completed audits provide the source inventory and historical settings. The reviewer should eventually be able to follow an experiment from its settings through surrogate construction, fading and feedback without running a simulation.

## Completed audit A — Source inventory

This audit records the draft layout before Stage 1. In the table, `A1/` means the sibling checkout `../A1_OUinp/` and `ST/` means `../subnet_tuner/subnet_tuner/`. Destinations are relative to `model_code/`.

- [x] Check that each source below exists. Append a **Source findings** section to this file. Record missing files and additional dependencies there, with the importing file and symbol. Use relative paths so the next agent can repeat the lookup.
- [x] For each row, locate the listed definitions and their callers. Record where each experiment supplies the values used by the next step. A short chain of file names and function names is sufficient. Flag code that combines model logic with infrastructure for separate review in Stage 2.

| Source | Proposed destination | What to locate |
| --- | --- | --- |
| `exp_configs/` in A1_tuning | `exp_configs/` | Use the grouped layout in Stage 1. Read its [source table](../../model_code/exp_configs/README.md) before comparing drafts with original files. |
| `A1/run_exp.py` | `run.py` | Find the calls to `apply_exp_cfg`, `create_net_params`, `modify_net_params`, `SubnetParamBuilder2.build`, `modify_net_params_2`, network creation, input setup, `modify_network` and `runSim`. Record their order and the conditions guarding each call. |
| `A1/create_base_cfg.py`, `A1/create_net_params.py` | Same filenames | Identify defaults used by the selected experiments, the modulated synapse definitions and the creation of `NoiseIClampControlled2`. Identify which definitions would disappear if the whole network factory became a stub. |
| `ST/subnet_desc.py`, `ST/subnet_par_builder_2.py`, `ST/netpar_utils.py`, `ST/utils.py` | `subnet_tuner/` under the same filenames | Follow `SubnetDesc.prepare` and `SubnetParamBuilder2.build` through connection copying and frozen population creation. Check which helpers and imports are actually used. The version used for the original runs is still unknown. |
| `A1/conn_fader.py` | `conn_fader.py` | Follow `modify_net_params_2` and `modify_network` in the cortex draft into `ConnFader`. Locate the assignment of recurrent and surrogate connections, playback and pointer binding. |
| `A1/mod/{SharedVar,MyExp2SynBBModulated,MyExp2SynNMDABBModulated}.mod` | `mod/` under the same filenames | Trace the shared signal through `pmod` to its effect on each synapse. |
| `A1/rate_ctrl.py`, `A1/background_stim_new.py` | Same filenames | Follow `add_noise_iclamp_ctrl` and `make_rate_controller`. Locate spike delivery, population normalization, controller parameter assignment and the pointer from `z` to `pctrl`. |
| `A1/mod/{RateController2,NoiseIClampControlled2}.mod` | `mod/` under the same filenames | Locate the state updates, timing and conversion of feedback to injected current. Check the mechanism names against the Python constructors. |

## Completed audit B — Paper comparisons

- [x] Read the run keys in [fig3c and fig4c](../../examples/boxplots/plot_cortex.py) and [fig5d](../../examples/boxplots/plot_thalamus.py). Use the [transfer inventory](finished/hpc_data_transfer.md) to find the historical experiment directory for each key. The table below gives the initial scope.

| Panel | Circuit | Run keys | Draft to inspect |
| --- | --- | --- | --- |
| 3C | cortex | `unconnected`, `recurrent` | `model_code/exp_configs/network_experiments/cortex/` |
| 4C | cortex | `ee_surrogate`, `ee_fading` | `model_code/exp_configs/network_experiments/cortex/` |
| 5D | thalamus | `unconnected` | Short run from the same FADE family as the cortex draft |
| 5D | thalamus | `recurrent_long`, `individual_correction`, `median_correction` | `model_code/exp_configs/network_experiments/thalamus/` |

- [x] Open `data/sim_outputs/<circuit>/<run>/cfg/cfg_00000_seed_1000.json` for each row's run keys. Read `simConfig` as the reference for that job. Compare it with the settings assigned by `exp_cfg.py:apply_exp_cfg` and the seed selection in `batch_params.py`. Follow imported defaults where needed. Use the other seeds to check any setting proposed as constant across the run.
- [x] For 3C and 4C compare `subnet_params.pops_active`, `conns_frozen`, `conns_split`, `global_seed` and the source of the surrogate rates. Identify one concrete projection whose treatment changes in each comparison. Trace the fade schedule separately through `FADER_PTS` and `modify_network`. A split in the JSON alone cannot establish the playback times.
- [x] For 5D compare `duration`, `ou_ctrl_params` and `IClamp` across the four runs. Check the controller name, target rates, gains and timing where present. Compare the fixed offsets with `I_median` in `data/current_corrections/ibkg_ctrl_1.json`, accounting for any other clamps already present.
- [x] Append **Condition findings** to this file. Use one row per run with columns **Panel / run**, **JSON path and relevant values**, **Python file and symbol**, **Agreement or discrepancy**, **Decision needed**. Group long lists by their differences. Mark values found only in current code as unverified for the historical run. If a JSON is missing, record its path and continue with the other runs.

**Issues in the pre-Stage 1 drafts.** The cortex draft selected `thal_irem_ire_fade` and splits IREM to IRE. The thalamus draft selected `a1_ee_full_ictrl_0`. These are examples of stale switches. Derive each condition from its own saved job and matching source family. Leave ambiguous settings open for discussion.

## Stage 1. Implement experiment settings

**Implemented in A1_tuning.** See the [verification results](#stage-1-verification-results) below.

- [x] Agree on the configuration layout and shared seed logic.
- [x] Agree on the execution boundary. Build settings for one circuit, run key and seed. Stop before `create_net_params(cfg)`. The original `need_run=0` gate comes too late.

Treat `create_base_cfg()` as an existing provider of a fresh configuration. Start the experiment logic with a supplied `cfg`. Defer the base factory, its defaults and its dependencies to Stage 2. For the standalone command and verification, use a minimal in-memory object with only the containers needed for assignment (for example, `cfg.seeds`). Keep that temporary setup at the entry point so the real factory can replace it later. Leave inherited scientific defaults unspecified. The output covers experiment and seed settings only.

### Stage 1 layout

```text
model_code/
    run.py
    exp_configs/
        background_tuning/
            coarse_scan/
                exp_cfg.py
                batch_params.py
            fine_scan/
                exp_cfg.py
                batch_params.py
        network_experiments/
            apply_settings.py
            batch_params.py
            cortex/
                presets.py
                exp_cfg.py
            thalamus/
                presets.py
                exp_cfg.py
            full_a1/
                presets.py
                exp_cfg.py
```

### Implementation checklist

- [x] Move the existing `exp_configs/` drafts and their README into the tree above. Preserve both scan-specific batch files. Update relative paths, imports, the source mapping and links in active documentation, including this plan. Keep full A1 and both scans as drafts.
- [x] Consolidate the three equivalent network batch files into `network_experiments/batch_params.py`. Update all three network imports of `N_SEEDS`. Reuse `get_batch_params()` for seeds 1000–1014 and the existing `post_update(cfg)` formulas in [Common settings](#common-settings-checked-across-seeds). Apply the selected `seed_main` and derive all seeds after building the ordered background inputs. The agent may combine these operations in `apply_batch_params(cfg, seed)`.
- [x] Populate the cortex and thalamus `presets.py` files with the eight circuit/run combinations in [Condition findings](#condition-findings). Map each to its original FADE or CTRL settings. Preserve the cortical E–E pair selection, the two thalamic population orders and the short versus long clamp formats.
- [x] Adapt each circuit's `exp_cfg.py:apply_exp_cfg` to apply a selected preset to the supplied configuration. Reuse the historical setting assignments. Read shared inputs from `inputs/`, background parameters from [the combined table](../../data/background_tuning/select_rates/background_input_rates_by_population.csv) and fixed offsets from [the correction export](../../data/current_corrections/ibkg_ctrl_1.json). Isolate simulation-only imports and preserve deferred hooks for review. Keep saved jobs out of the configuration path.
- [x] Implement the settings portion of `model_code/run.py` following `A1/run_exp.py`. Resolve the circuit and run key, apply experiment settings, then apply the selected seed. Make the result available to the verification code. For this stage print the resulting fields to the console. Keep imports and execution independent of BatchTools, NetPyNE, NEURON, HPC files and network construction.
- [x] Document the available keys, seeds and partial output in the configuration README. From the A1_tuning root, exercise the command below and at least one condition from each of the other two panels.

```sh
python -m model_code.run cortex ee_fading --seed 1000
```

### One-time verification by the implementing agent

- [x] Build each of the 8 × 15 configurations through the same settings code as the command. Match each by circuit, run key and seed to `simConfig` in `data/sim_outputs/<circuit>/<run>/cfg/`. Use the saved JSONs only as references. Compare duration, analysis window, active population order, frozen and split pairs, gains, target rates, all derived seeds, background parameters, clamps, fader flags and feedback settings wherever assigned by the experiment or batch code. Compare file-backed values independently of historical absolute paths.
- [x] Record the number checked, matching cases, missing references, discrepancies and fields deferred to the base factory here. Verify that switching conditions does not carry over settings. Report unresolved discrepancies to the user. Leave the full configuration comparison for Stage 2.

### Stage 1 verification results

- Built 120 configurations through the command's settings code. All 15 seeds per run matched the assigned fields in the historical `simConfig` snapshots for all eight runs. No references were missing and no discrepancies were found within this scope.
- Checked duration and rate window, population order, frozen and split pairs, gains, target rates, background rate/weight/section/noise, resting and correction clamps, fader flags, feedback settings, and the main, stimulus, connection, subnet and background seeds. Verified the target CSV contents against both source families separately from the saved absolute paths.
- Ran the CLI for cortex `recurrent` (Fig. 3C), cortex `ee_fading` (Fig. 4C) and thalamus `individual_correction` (Fig. 5D). All three printed the same JSON as the settings builder. Verified that fresh builds after switching conditions do not inherit split pairs, clamps or feedback settings from earlier builds.
- Deferred base defaults include `dt`, `addConn`, cell and location seeds, base analysis options, and inherited label, caching and OU defaults where the experiment sets no override. The supplied-config path was checked separately for the raster population override and preservation of cell and location seeds. Runtime connection construction, the exact historical fade playback and controller wiring remain outside the snapshot comparison.

**Stop here for a Stage 1 request.** Keep network construction, simulation and component transfer for later review.

## Stage 2 — Review and transfer the remaining model code

Review one component at a time with the user. Before editing each component, record here the source symbols, destinations, blocks to keep, adapt or omit, and the inputs and outputs of any proposed stubs. Check each review box after recording the agreed decisions.

### Base configuration, factory and runner

- [ ] Review `A1/create_base_cfg.py` and the Stage 1 deferred fields. Identify defaults from `specs.SimConfig`, `data/cfg_base.json` and `conn/conn.pkl`. Agree on a self-contained implementation and the final settings output. Plan the replacement of the temporary entry-point object with `create_base_cfg()`.
- [ ] **Factory and runner hooks.** Follow the guarded calls from `create_net_params` through `runSim` in [Source findings](#source-findings). Locate the definitions of modulated synapses, background stimuli, `setupIClamp` and the controlled OU actuator in `A1/create_net_params.py`. Identify which definitions and hook bodies reviewers need to see and where to mark unavailable full-model operations.

### Surrogates

- [ ] Trace `IT2 → IT3` through the four cortical conditions. Start with the runner's target rates, noise and population seed calculation, then follow `SubnetDesc.prepare`, `SubnetParamBuilder2.build`, `_copy_conns` and `_create_frozen_pop`. Record the resulting sources and weights for each case. Check the active helper imports and package initializer for NetPyNE dependencies. Distinguish the current builder's full-weight copies from the historical split value 0.5. Record the unresolved historical revision. Defer the standalone NetParams test.

### Fader

- [ ] Follow both branches of the same projection through FADE's `syn_mech_relabel.py`, `modify_net_params_2`, `modify_network`, `get_2pop_conns` and `ConnFader`. Decide where the two helper modules or selected functions belong. Trace the complementary signals through `SharedVar` and both `pmod` mechanisms, including `ghk.inc`. Use the [timing evidence](#fig-4c-fade-schedule) to document the schedule's provenance. Resolve how to present or omit the recording of `g` labeled as `pmod`.

### Controller

- [ ] Follow TC through the four Fig. 5D conditions. Trace the factory actuator, `add_noise_iclamp_ctrl`, `make_rate_controller`, spike normalization, lock time, `z → pctrl` and current conversion in both MOD files. Compare the feedback path with the separate baseline and median clamps. Identify required wiring and optional trace collection, plotting and older controller code. Use the [verified currents](#fig-5d-controller-and-fixed-currents) as the numerical reference.

### Transfer after review

- [ ] Integrate the agreed base factory and repeat the 120 comparisons including the reviewed defaults. Record coverage and differences here.
- [ ] Transfer the reviewed model blocks using the source inventory. Show the sequence from `create_net_params` through `runSim` in `run.py` for inspection. Keep the settings command's stopping point before the network factory.
- [ ] Write `model_code/README.md` with a command per panel, the expected settings output and links to the relevant hooks, Python definitions and MOD equations. Run those commands and verify that importing the modules used to build settings and running the commands both stop short of network construction and simulation. Mark the full-model dependencies and the scope of the remaining drafts.

## Source findings

These findings describe the sources and drafts at the time of the audits, before Stage 1. `A1/` and `ST/` have the meanings defined above. To locate the original experiment directories under `A1/exp_configs/batch_rxbkg_state1_mech1/`, use `FADE = net_newsec_ee_fade_var_seed` and `CTRL = net_newsec_ctrl_var_seed`. These prefixes are also used in the transfer inventory.

| Component | Checked source and call chain | Dependencies and points to review |
| --- | --- | --- |
| Config drafts | The five `exp_cfg.py` copies match the corresponding sources in the [source table](../../model_code/exp_configs/README.md) apart from draft comments and path setup. The three network `batch_params.py` copies add draft comments. The cortex and thalamus `presets.py` files are TODOs. Both drafts apply settings in `apply_exp_cfg`, then apply seed-derived values in `batch_params.py:post_update`. | Both drafts import `get_2pop_conns` from `A1/analysis/model_utils/net_utils.py`, `sim_res_proc_utils` from `A1/analysis/ou_tuning/`, and `A1/diagnostics.py`. They require NumPy, pandas, Matplotlib and NEURON. The two batch source directories each contain `syn_mech_relabel.py` and `rx_bkg_mid_sm_ctx21_thal41.csv`, which are absent beside the drafts. The [combined background table](../../data/background_tuning/select_rates/background_input_rates_by_population.csv) is byte-identical to both source CSVs. The original CTRL directory contains `ibkg_ctrl_1.json`. Its A1_tuning copy is in `data/current_corrections/`, while the draft looks beside `exp_cfg.py`. The four common inputs used by these hooks are already in A1_tuning `inputs/`: target rates, resting currents, mechanism changes and target sections. |
| Runner | `A1/run_exp.py` loads the experiment with `A1/load_module.py:load_module`, calls `create_base_cfg` and `apply_exp_cfg` (passing `--par` if given), calls `cfg.update`, then calls `batch_mod.post_update` in batch mode if defined. Next it calls `create_net_params`, optional `modify_net_params`, the subnet builder when `subnet_build_flag` is true, then optional `modify_net_params_2`. | Both NetParams hooks are called only if defined. The drafts' first hook applies membrane edits and target sections. Their second hook returns immediately if `EE_FADER_ON` is false. The current runner mixes this sequence with BatchTools communication, import-time CLI handling, workflow overrides and outputs (`workflow_utils.py:make_job_record`), and HPC request validation (`hpc_preflight.py:read_tracked_request/resolve_result_subdir` and `hpc_job.py:validate_result_destination`). |
| Network and run | After saving configuration and NetParams, `run_exp.py` checks `cfg.need_run` (default true). It initializes NetPyNE, creates pops and cells, sets GID metadata, connects cells, adds stims, calls `collect_cell_gids.py:_collect_cell_gids` and sets up recording. If `add_ou_current` is set, it chooses `add_noise_iclamp_ctrl` when `ou_ctrl_params` exists and `add_noise_iclamp` otherwise. A separate `add_ou_conductance` guard calls `add_noise_gclamp`. Then it calls optional `modify_network` and `sim.runSim`. | `need_run=0` still builds and saves NetParams. The runner uses NetPyNE/BatchTools, plus MPI through NEURON/NetPyNE. The recording, output and post-run hooks need review alongside the scientific sequence. |
| Base configuration and network factory | `A1/create_base_cfg.py:create_base_cfg` loads `A1/data/cfg_base.json` and `A1/conn/conn.pkl`. Base defaults include `dt=0.05` ms, 5,000 ms duration, stim/conn seeds of 1, `wmult=1`, `EEGain=1`, `addIClamp=0`, and `addConn=addSubConn=1`. The cortex and thalamus draft hooks override duration, the batch seeds, `wmult=0.25`, `EEGain=0.5`, `addSubConn=0` and the resting clamps. | `A1/create_net_params.py:create_net_params` loads cell rules, `cells/cellDensity.pkl` and `conn/conn.pkl`, and reads `data/inputResistances.json` for OU scaling. Inspect its `SYN_MECH`/`SYN_MECH_NMDA` definitions (including the GABA label mappings), nested `setupIClamp` (single entries and lists), `NoiseOUParams` and `NoiseOU_source_*/NoiseOU_target_*` blocks before deciding what a factory stub would need to show. These define real connections or inputs and would disappear with the factory. |
| Surrogate builder | The runner populates `SubnetDesc` from `cfg.subnet_params` and the target CSV, then calls `SubnetParamBuilder2.build` with a NetParams dictionary. `SubnetDesc.prepare` normalizes comma-separated split keys. The builder copies rules with active postsynaptic populations, keeps eligible recurrent sources, substitutes frozen sources for inactive or frozen inputs, and creates both branches for split pairs. It creates each frozen source as a `<pop>frz` NetStim with the supplied rate, noise and seed. | `ST/netpar_utils.py:get_cond_pops/get_conn_pops_presyn/get_conn_pops_postsyn` resolve rule conditions using `ST/utils.py:to_list`. The builder directly uses `deepcopy2` and `lists_intersect`. Its direct `to_list` and `Network` imports are unused by the live builder. The package initializer also imports the older builder and a diagram helper. The local split block duplicates rules at full weight (`abdd3e4`, “Don't halve the weights of split conns”). The builder revision used for the historical jobs remains unknown. |
| Fader | `exp_configs/cortex/exp_cfg.py:modify_net_params_2` classifies base pre/post pairs with `_rule_kind_and_base_pops` and gives selected recurrent and frozen rules separate synapse labels via `_relabel_conn_synmech`. `modify_network` uses `get_2pop_conns` on each selected pair and on its `frz` source, then passes those rule-label groups and `FADER_PTS` into `A1/conn_fader.py:ConnFader`. | `ConnFader._generate_mod_signal` interpolates the points at `dt`; `_create_modulator` plays the signal and its complement into per-rank `h.SharedVar.z`. `connect_modulators` uses connection labels to set each synapse's `pmod` pointer to `z_shared` and enables `use_pmod`. The active recording code records synapse `g`, although the plot label says `pmod`. Review this separately from the playback wiring. |
| Fader mechanisms | `A1/mod/SharedVar.mod` forwards `z` to `z_shared` at each breakpoint. `MyExp2SynBBModulated.mod` multiplies the double-exponential conductance by `m` before saturation. `MyExp2SynNMDABBModulated.mod` scales `sNMDA` by `m` before saturation and magnesium block. Both read `pmod` when enabled and clamp negative modulation to zero. | The NMDA file includes `A1/mod/ghk.inc`, an additional source dependency. The current modulated synapse names match the factory definitions. |
| Controller wiring and mechanisms | `exp_configs/thalamus/exp_cfg.py:apply_exp_cfg` sets `ou_ctrl_params` and enables the OU-current path when `CTRL_ON` is set. The factory declares `NoiseIClampControlled2` when these params are present. `A1/background_stim_new.py:add_noise_iclamp_ctrl` calls `A1/rate_ctrl.py:make_rate_controller` per OU population, plays cell-specific unit OU noise into the existing actuator and binds `pctrl` to the controller's `z`. | `make_rate_controller` selects the NEURON constructor with `get_controller_spec`, maps parameters with `apply_ctrl_params`, gathers population GIDs across ranks, and attaches each spike source with weight `1/N` and 1 ms delay. `A1/mod/RateController2.mod` adds `w*1000/tau` to the rate estimator at each spike, returns `z0` before `t0`, returns slow plus fast feedback through `tlock`, then holds the slow term. `A1/mod/NoiseIClampControlled2.mod` computes `mu = mu0 + mu_gain*z`, clips `sigma0 + sigma_gain*z` at zero and sets `i = -(mu + sigma*noise)`. Both mechanism names agree with Python. The same Python module also has a legacy `RateController` spec and optional trace gathering. |

## Condition findings

The comparisons below record the pre-Stage 1 drafts alongside the saved jobs. The run keys come from `plot_cortex.py:fig3c/fig4c` and `plot_thalamus.py:fig5d`. JSON paths are relative to the A1_tuning root. The historical directory in each row is under the corresponding `FADE` or `CTRL` results root defined in the [transfer inventory](finished/hpc_data_transfer.md). `FADE/exp_cfg.py` and `CTRL/exp_cfg.py` refer to the source files under `A1/exp_configs/batch_rxbkg_state1_mech1/` identified above.

| Panel / run | JSON path and relevant values | Python file and symbol | Agreement or discrepancy | Decision needed |
| --- | --- | --- | --- | --- |
| 3C / `cortex/unconnected` | `data/sim_outputs/cortex/unconnected/cfg/cfg_00000_seed_1000.json`. FADE / `exp_ctx_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5`. 36 cortical populations, `conns_frozen='all'`, no split. | `FADE/exp_cfg.py:apply_exp_cfg`, `POPS_USED`, `CONNS_FROZEN`, `EE_FADER_ON`; `ST/subnet_par_builder_2.py:_copy_conns`. | The current draft selects thalamus and a split. Local A1 history at `800da17` contains an active `ctx_unconn` setting with cortex, frozen `'all'` and fader disabled, consistent with the saved job. | Use the cortex preset and Stage 1 runner. |
| 3C / `cortex/recurrent` | `data/sim_outputs/cortex/recurrent/cfg/cfg_00000_seed_1000.json`. FADE / `exp_ctx_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5`. Same 36 populations, `conns_frozen=[]`, no split. Incoming thalamic sources remain surrogates. | `FADE/exp_cfg.py:apply_exp_cfg`, `POPS_USED`, `CONNS_FROZEN`, `EE_FADER_ON`; `ST/subnet_par_builder_2.py:_copy_conns`. | The draft's empty freeze list matches. Its population list and split differ. `IT2 → IT3` is surrogate in `unconnected` and recurrent here. | Share the cortical population definition with the other cortical conditions when reviewing the presets. |
| 4C / `cortex/ee_surrogate` | `data/sim_outputs/cortex/ee_surrogate/cfg/cfg_00000_seed_1000.json`. FADE / `exp_ctx_ee_0_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5`. Same 36 populations, 121 frozen cortical E–E pairs, no split. | `FADE/exp_cfg.py:apply_exp_cfg`, `PYR_POPS`, `CONNS_FROZEN`; `ST/subnet_par_builder_2.py:_is_conn_active`. | The current draft freezes no pairs. The saved list is the Cartesian product of the 11 `PYR_POPS`. The draft's `CONNS_EE` also includes thalamic excitatory populations. | Decide where to define the cortical E–E pairs shared with `ee_fading`. |
| 4C / `cortex/ee_fading` | `data/sim_outputs/cortex/ee_fading/cfg/cfg_00000_seed_1000.json`. FADE / `exp_ctx_ee_fade_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5`. Same 36 populations, empty freeze list, the same 121 pairs in `conns_split` with value 0.5, `includeParamsLabel=True`, `cache_efficient=0`. | `FADE/exp_cfg.py:apply_exp_cfg/modify_net_params_2/modify_network`, `FADER_PTS`; `A1/conn_fader.py:ConnFader`. | Fader-related flags match the current fader-enabled draft. The draft applies them to `IREM → IRE`. For this comparison the saved `IT2 → IT3` treatment changes from surrogate-only to a split for cross-fading. See the timing evidence below. | Review how to expose the schedule and which builder code to transfer. Historical split-weight implementation remains unverified. |
| 5D / `thalamus/unconnected` | `data/sim_outputs/thalamus/unconnected/cfg/cfg_00000_seed_1000.json`. FADE / `exp_thal_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5`. 10,000 ms, analysis 7,000–10,000 ms, seven thalamic populations, all connections frozen, no split or feedback. One baseline IClamp per population with no explicit duration. | `FADE/exp_cfg.py:apply_exp_cfg`, `THAL_POPS`, `CONNS_FROZEN`, `USE_IBKG`; `A1/create_net_params.py:setupIClamp`. | FADE's timing, population order and baseline clamp format match. Its active draft enables the IREM→IRE split and leaves the freeze list empty. The current factory defaults an omitted clamp duration to 1,000,000 ms. | Decide how the short FADE and long CTRL conditions share the thalamus presets. |
| 5D / `thalamus/recurrent_long` | `data/sim_outputs/thalamus/recurrent_long/cfg/cfg_00000_seed_1000.json`. CTRL / `exp_thal_nseed_15_t_200.0_220.0_wmult_0.25_ee_0.5`. 220,000 ms, analysis 200,000–220,000 ms. Same seven populations in CTRL order, empty freeze list, no split or feedback. One baseline IClamp per population for 220,000 ms. | `CTRL/exp_cfg.py:apply_exp_cfg`, `SIM_DURATION`, `T0_CALC`, `THAL_POPS`, `CTRL_ON`, `USE_IBKG`, `USE_IBKG_CTRL`. | The draft's 15,000 ms duration and full-A1 population list differ. Its baseline clamp recipe and disabled correction flags agree when evaluated for the saved populations and duration. | Review long-condition defaults shared by the three CTRL runs. |
| 5D / `thalamus/individual_correction` | `data/sim_outputs/thalamus/individual_correction/cfg/cfg_00000_seed_1000.json`. CTRL / `exp_thal_nseed_15_t_200.0_220.0_kmu_0.005_ksigma_0.0_taur_100_taum_2500_tauu_100_tc0_10000_tlock_160000_ks_0.0001_ku_0.001_epsm_0.1_wmult_0.25_ee_0.5`. Same setup and baseline clamps as `recurrent_long`. `add_ou_current=1`, `cache_efficient=0` and populated `ou_ctrl_params`. | `CTRL/exp_cfg.py:apply_exp_cfg`, `CTRL_ON`, `CTRL_PARAMS`; `A1/rate_ctrl.py:make_rate_controller`; `A1/background_stim_new.py:add_noise_iclamp_ctrl`. | The saved controller settings match the values defined by `CTRL_PARAMS` and the target CSV. The current draft has `CTRL_ON=0`. The saved run learns a per-seed correction and holds it from 160 s through the 200–220 s measurement window. | Review how much of the feedback setup and trace handling to keep in the reviewer code. |
| 5D / `thalamus/median_correction` | `data/sim_outputs/thalamus/median_correction/cfg/cfg_00000_seed_1000.json`. CTRL / `exp_thal_nseed_15_t_200.0_220.0_ictrl_wmult_0.25_ee_0.5`. Same 220,000 ms setup and 200–220 s window. Two IClamps per population for the full duration, baseline first and the fixed correction second. No `ou_ctrl_params` and `add_ou_current=0`. | `CTRL/exp_cfg.py:apply_exp_cfg`, `USE_IBKG_CTRL`, `IBKG_CTRL_JSON_NAME`; `A1/create_net_params.py:setupIClamp`. | The draft contains the matching append-to-baseline logic with `USE_IBKG_CTRL=0`. Its lookup is beside the script. All saved offsets match the A1_tuning correction export under `data/current_corrections/`. | Decide how the config resolves the correction file from its eventual location. Preserve both clamp entries in the review. |

### Common settings checked across seeds

- All eight runs contain 15 configs with seeds 1000–1014, for 120 configs in total. Within each run, only `simLabel` and the seed fields vary, including derived seeds in `subnet_params` and `bkg_spike_inputs`. `batch_params.py:get_batch_params/post_update` agrees for all jobs: `stim=seed_main`, `conn=2*seed_main`, `global_seed=3*seed_main` (3000–3042). The per-population background seeds are `stim+10000+n` and `stim+20000+n`, where `n` follows the condition's active-population order.
- All eight use `dt=0.05` ms, `wmult=0.25`, `EEGain=0.5`, `addConn=1`, `addSubConn=0`, and `subnet_build_flag=1`. Both FADE and CTRL snapshots point to their original `target_state_1.csv`. Both current source-family copies match A1_tuning `inputs/target_state_1.csv` and agree with saved target rates. The CSV has no `target_cv` column. The current runner uses noise 1 for the surrogate inputs and derives each surrogate seed from the given `global_seed` and the sum of characters' code points in the population name. This runner logic comes from current source.
- For all eight runs, background input rates, weights and target sections in the seed-1000 configs match the corresponding source family's `rx_bkg_mid_sm_ctx21_thal41.csv` after the draft's lower rate bound of 0.001 Hz. FADE and CTRL order the same seven thalamic populations differently. Preserve each observed order when checking derived background seeds.

### Fig. 4C fade schedule

The saved split values identify which cortical E–E pairs are selected. The JSON contains no `FADER_PTS`. The current FADE code passes `[(0, 0), (3000, 0), (5000, 1), (10000, 1)]` (ms, recurrent multiplier) to `ConnFader` through `modify_network`. The recurrent signal rises linearly during 3–5 s, and the surrogate signal falls from 1 to 0 over the same interval. The manuscript text and the earlier [figure data map](../../../A1_OUinp/dev_scratch/paper_figure_data_oct19/figure_data_map.md) support the interval. The data map records a visual check of the seed-1000 modulation PNG. The PNG is absent at its recorded local path, and the exact historical Python schedule and builder revision remain unverified.

The current factory defines `EE_IT2_IT3_<layer>` for the representative projection. Its probability in the current `A1/conn/conn.pkl` is 0.1971. The current factory uses that value directly for the Allen_BBP source. Under the current builder, the frozen rule uses `IT2frz`, the original rule uses `IT2`, and a split creates both rules. The code path establishes how the current builder interprets the saved pair selections.

### Fig. 5D controller and fixed currents

- The saved feedback mechanism is `RateController2`. `t0=10000` ms, `tlock=160000` ms, `tau_rate_ctrl=100` ms, `taum_ctrl=2500` ms, `tauu_ctrl=100` ms, `ks_ctrl=0.0001`, `ku_ctrl=0.001`, `epsm_ctrl=0.1` Hz, `z0=0` Hz, `mu_gain=0.005` and `sigma_gain=0`. The seven active targets in Hz are TC and HTC 8, TCM 2, TI and IRE 15, TIM and IREM 10. The target dictionary retains all model populations. The seven active OU inputs have zero configured baseline mean and standard deviation, so the controlled stimulus supplies the feedback mean `mu_gain*z`.
- The baseline holding currents match `inputs/ibkg_mech1_verest_-70_thal_spkthr.json` in all four conditions. The fixed correction uses an additional clamp. For example, TC retains 4 nA and receives a separate −0.23506264738553814 nA at the soma. The second entries match `I_median` exactly for every population and seed.
- The A1_tuning correction JSON matches the copy in the original CTRL source directory. Its metadata identifies the individual-correction run and gain 0.005. Across seven populations and 15 jobs each, `I_per_job = 0.005 * z_per_job` and each exported `I_median` equals the median of that population's 15 values.
