# Experiment code for reviewers

Working plan for the agent preparing A1_tuning. **[Stage 1](#stage-1-implement-experiment-settings) is complete.** **[Stage 1.5](#stage-15--clean-up-experiment-configurations) is complete.** **[Stage 2A](#stage-2a--surrogate-inputs-and-subnet-builder) is implemented and tested. Review and cleanup items remain open.** Stages 2B and 2C are complete. Stage 2D is implemented and verified through the settings CLI and runner call-order checks. Full model integration is deferred to Stage 3. The two completed audits provide the source inventory and historical settings. The reviewer should eventually be able to follow an experiment from its settings through surrogate construction, fading and feedback without running a simulation.

## Completed audit A — Source inventory

This audit records the draft layout before Stage 1. In the table, `A1/` means the sibling checkout `../A1_OUinp/` and `ST/` means `../subnet_tuner/subnet_tuner/`. Destinations are relative to `model_code/`.

- [x] Check that each source below exists. Append a **Source findings** section to this file. Record missing files and additional dependencies there, with the importing file and symbol. Use relative paths so the next agent can repeat the lookup.
- [x] For each row, locate the listed definitions and their callers. Record where each experiment supplies the values used by the next step. A short chain of file names and function names is sufficient. Flag code that combines model logic with infrastructure for separate review in Stage 2.

| Source | Proposed destination | What to locate |
| --- | --- | --- |
| `exp_configs/` in A1_tuning | `exp_configs/` | Use the grouped layout in Stage 1. Read its [source table](../../model_code/exp_configs/README.md) before comparing drafts with original files. |
| `A1/run_exp.py` | `run.py` | Find the calls to `apply_exp_cfg`, `create_net_params`, `modify_net_params`, `SubnetParamBuilder2.build`, `modify_net_params_2`, network creation, input setup, `modify_network` and `runSim`. Record their order and the conditions guarding each call. |
| `A1/create_base_cfg.py`, `A1/create_net_params.py` | Same filenames | Identify defaults used by the selected experiments, the modulated synapse definitions and the creation of `NoiseIClampControlled2`. Identify which definitions would disappear if the whole network factory became a stub. |
| `ST/subnet_desc.py`, `ST/subnet_par_builder_2.py`, `ST/netpar_utils.py`, `ST/utils.py` | `subnet_builder/` (see Stage 2A) | Follow `SubnetDesc.prepare` and `SubnetParamBuilder2.build` through connection copying and frozen population creation. Check which helpers and imports are actually used. The version used for the original runs is still unknown. |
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

Treat `create_base_cfg()` as an existing provider of a fresh configuration. Start the experiment logic with a supplied `cfg`. Defer the base factory, its defaults and its dependencies to Stage 3. For the standalone command and verification, use a minimal in-memory object with only the containers needed for assignment (for example, `cfg.seeds`). Keep that temporary setup at the entry point so the real factory can replace it later. Leave inherited scientific defaults unspecified. The output covers experiment and seed settings only.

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
- [x] Record the number checked, matching cases, missing references, discrepancies and fields deferred to the base factory here. Verify that switching conditions does not carry over settings. Report unresolved discrepancies to the user. Leave the full configuration comparison for Stage 3.

### Stage 1 verification results

- Built 120 configurations through the command's settings code. All 15 seeds per run matched the assigned fields in the historical `simConfig` snapshots for all eight runs. No references were missing and no discrepancies were found within this scope.
- Checked duration and rate window, population order, frozen and split pairs, gains, target rates, background rate/weight/section/noise, resting and correction clamps, fader flags, feedback settings, and the main, stimulus, connection, subnet and background seeds. Verified the target CSV contents against both source families separately from the saved absolute paths.
- Ran the CLI for cortex `recurrent` (Fig. 3C), cortex `ee_fading` (Fig. 4C) and thalamus `individual_correction` (Fig. 5D). All three printed the same JSON as the settings builder. Verified that fresh builds after switching conditions do not inherit split pairs, clamps or feedback settings from earlier builds.
- Deferred base defaults include `dt`, `addConn`, cell and location seeds, base analysis options, and inherited label, caching and OU defaults where the experiment sets no override. The supplied-config path was checked separately for the raster population override and preservation of cell and location seeds. Runtime connection construction, the exact historical fade playback and controller wiring remain outside the snapshot comparison.

**Stop here for a Stage 1 request.** Keep network construction, simulation and component transfer for later review.

## Stage 1.5 — Clean up experiment configurations

A reviewer can inspect each cortex or thalamus condition through its preset and its circuit's `apply_exp_cfg`. The shared NetParams operations have separate modules.

### Review checklist for the agent

- [x] Review the cortex and thalamus `exp_cfg.py` files against their callers in `model_code/run.py` and `A1/run_exp.py`. Use the [source table](../../model_code/exp_configs/README.md) to locate originals. Include imports, switches and constants used only by deferred hooks.
- [x] Review `network_experiments/full_a1/exp_cfg.py` separately. Identify the purpose of runtime overrides, weight changes, recording and exports. Flag unresolved experiment choices.
- [x] Compare `background_tuning/{coarse_scan,fine_scan}/exp_cfg.py` side by side. Identify shared setup, scan-specific inputs and region handling, and missing scan group settings. Keep both scans and full A1 marked as drafts.
- [x] Review the shared network and two scan `batch_params.py` files and all three network `presets.py` files. Preserve seed derivation and scan-specific parameter generation. Check that each setting has one owner.
- [x] Add a decision table here grouped by source file and function or block. Record callers, purpose, proposed action (keep, remove, share or move), exact destination and any unresolved dependency. For moved hooks include inputs, outputs and call order. Ask the user to agree on the layout before cleanup.

### Review results and cleanup decisions

Paths in these tables are relative to `model_code/`. FADE and CTRL refer to the two historical source families in the configuration README.

The settings command calls `apply_exp_cfg` and then `batch_params.py:post_update`. `A1/run_exp.py` calls `modify_net_params` after the factory, `modify_net_params_2` after the subnet builder, and `modify_network` after creating the network and adding inputs. It calls `post_run` during output collection. Its `final` call is commented out.

| Cortex and thalamus source | Caller and purpose | Cleanup decision and destination |
| --- | --- | --- |
| `exp_cfg.py:apply_exp_cfg` and `presets.py` | The settings command selects from `PRESETS`. Cortex shares the cortical population order and the same 121 E–E pairs for freezing and splitting. Thalamus distinguishes FADE and CTRL population orders, the short and long clamp formats, feedback, and the fixed correction. | Keep these assignments in each circuit's `exp_cfg.py` and condition values in its `presets.py`. Keep `FADER_PTS` in `cortex/presets.py` with its provenance note. Keep shared assignments and input loading in `network_experiments/apply_settings.py`. |
| `exp_cfg.py:gen_exp_name_sub` and preset `exp_label` | Local `post_run` builds HPC-style result directories. Historical `A1/hpc_preflight.py` can call the original naming function when it resolves an output directory. | Remove both local naming functions and their now-unused `exp_label` fields. Use the transfer inventory and Condition findings below for the published run names. |
| `cortex/exp_cfg.py:get_batch_completion_files` | `A1/grid_search_slurm_local.py` expects this hook when checking result JSONs and raster PNGs for HPC batch completion. | Remove the hook from the reviewer config. |
| `exp_cfg.py:modify_net_params` | The two copies multiply and then add to membrane parameters using `cfg.mech_changes` and resolve each connection's target section from `inputs/target_sec_1.json`. | Move one copy to `apply_net_params.py:apply_net_params(cfg, params)`. It mutates `cellParams` and `connParams` in place. In Stage 2, run it after `create_net_params` and before subnet construction. Preserve first-match section selection and errors for missing rules. |
| `exp_cfg.py:modify_net_params_2` | Both copies classify recurrent and surrogate branches, then relabel only selected split pairs. The FADE source includes `syn_mech_relabel.py`. | Move one copy and its needed FADE helpers to `conn_fader.py:relabel_split_synapses(params, conns_split)`. It mutates `connParams` and creates independent entries in `synMechParams`, including when a connection has a list of mechanisms. In Stage 2, run it after subnet construction and before network creation. Keep the empty-split guard and leave weights to the subnet builder. |
| `exp_cfg.py:modify_network` | Both copies group recurrent and frozen connection labels, create complementary playback, bind pointers and attach the fader to `sim`. Cortex reads `FADER_PTS` from its preset. The thalamus copy constructs the same ramp shape with `cfg.duration` but has no active split among its four presets. | Remove the duplicate hooks. Use `FADE/exp_cfg.py:modify_network` as the Stage 2 source. Add `conn_fader.py:wire_fader(sim, conns_split, fader_pts)` after reviewing `ConnFader` and `get_2pop_conns`. It attaches `sim.ee_fader` after inputs are installed and before `runSim`. The runner passes the selected pairs and the cortex schedule explicitly. Review recording with the fader. |
| `exp_cfg.py:post_run`, `final` and hook-only imports and switches | Historical `post_run` sorts output files and computes rates, CVs and optional voltage statistics. Thalamus moves controller files generated by `A1/run_exp.py`. The duplicate diagnostics use an example cortical pair and are disabled. | Remove these hooks and their unused imports, path aliases, group constants and `REC_TRACES`, `PLOT_RATE_DYNAMICS` and `DIAG` switches from both reviewer configs. The historical rate is population spike count divided by population size and elapsed seconds, with both window endpoints included. `analysis/build_rate_tables.py` and `analysis/background_tuning/build_rate_grids.py` read the archived rates from result JSONs. Use the existing correction export and its provenance for `I_median`. |
| `network_experiments/batch_params.py` and `run.py` | `get_batch_params` owns the seed range. `post_update` derives simulation, surrogate and per-population background seeds after `apply_exp_cfg` fixes population order. | Keep the module and call order. Remove the `N_SEEDS` imports in the two live configs when removing their naming functions. The batch and the full A1 draft use `N_SEEDS`. The CLI returns before network construction. |

| Draft source and block | Caller and finding | Proposed ownership and open work |
| --- | --- | --- |
| `network_experiments/full_a1/exp_cfg.py` settings and runtime overrides | The original runner calls `apply_runtime_overrides` before building the network. The draft validates and expands a runtime payload for population order, split pairs, timing, pulses, clamps, recording and outputs. At seed 1000 the six 15 s CTRL series use a 10–15 s window and lack `runtime_params`. The two 20 s SEEDS series use a 15–20 s window and contain `runtime_params`. | Keep the draft in place. When full A1 enters scope, populate `full_a1/presets.py` from the respective saved families. Keep derivation in `full_a1/exp_cfg.py`. Compare correction sources, schedule and seed membership independently. Resolve whether reviewer code needs a generic workflow override API. |
| `full_a1/exp_cfg.py:_apply_wmat_multipliers` and the three network hooks | The first hook applies optional per-pair weight scaling after the membrane and section edits. The later hooks relabel and wire fader pairs selected by runtime data. | Keep in the draft for this pass. Reuse `apply_net_params.py` and `conn_fader.py` when full A1 is reviewed. Keep weight scaling in the full A1 draft until representative configured pairs are identified. It runs before subnet construction. |
| `full_a1/exp_cfg.py` recording, `post_run_parallel`, `post_run`, export helpers, naming and diagnostics | Recording configures soma voltage and optional LFP/CSD. The parallel hook collects per-cell input statistics before data gathering. The output hook organizes files and can export rate, LFP and input statistics to NetCDF. | Keep the draft as the source for separate inspection. Select recording and output fields needed for the figures before choosing destinations. Leave xarray and HPC exports outside the live settings path. |
| Scan `exp_cfg.py:apply_exp_cfg` and `get_mech_changes` | Both drafts create all-frozen subnets and configure PSP-based background weights, resting clamps, target locations and optional voltage traces. Coarse uses a 3–5 s window and supports optional manual weights and mechanism multipliers. Fine uses a 7–12 s window and loads group-specific regions. | Keep both drafts in place for this pass. When implementing scan settings, use `background_tuning/apply_settings.py` for common assignments and the corresponding `exp_cfg.py` for timing, populations and input choices. The existing shared inputs are in `inputs/`. Fine regions are at `data/background_tuning/fit_regions/regions_<group>.json`. Use their `regions` block when replaying historical scan geometry. |
| Scan `batch_params.py` | Coarse builds an absolute 20 × 20 rate grid. Its hard-coded 15,000/1,500 Hz limits describe the active TI/TIM/IRE/IREM draft only. Fine turns two indices into rates using each population's region, substitutes 0.001 Hz for exact zero and removes populations with nonpositive rates. It skips the job when none remain. | Keep separate files as owners of coordinate generation. Use the transfer inventory and saved configs to derive explicit populations and coarse bounds for each of the 13 local groups. In fine, preserve filtering and index semantics against the tracked region geometry. |
| Scan `exp_cfg.py:modify_net_params`, naming, `post_run` and diagnostics | Both hooks apply membrane multipliers without the additive step used in the network experiments, select target sections and create output directories. The remaining hooks name, sort and summarize runs. Both drafts carry unused NumPy and `split_conn_by_sections` imports. | Preserve the draft copies for separate scan review. Reuse the common target-section selection when implementing the scans, preserving multiplier-only behavior. Use the transfer inventory for historical output names. Leave old file management and diagnostics outside the future settings interface. |

### Cleanup and verification

- [x] Reduced the cortex and thalamus configs to the circuit-specific settings. Removed the obsolete HPC naming, result collection and diagnostics hooks. Extracted the shared NetParams edits and split synapse relabeling.
- [x] Updated the [configuration README](../../model_code/exp_configs/README.md) with the source mapping and integration order.
- [x] Compared all 120 condition and seed combinations with `078cbcb`. Every field matched for both fresh configs and configs supplied by the caller. Repeated the three panel commands and checked fresh builds immediately after the fading and controller conditions.
- [x] Compared the extracted operations with the Stage 1 hooks on in-memory NetParams. Checked additive and multiplicative membrane updates, section selection and missing-section errors, empty split handling, recurrent and surrogate labels, and connections with multiple mechanisms.

Stage 2 connects the two extracted operations to the runner. It adds the fader playback and pointer wiring after creating the network and installing inputs.

## Stage 2 — Transfer the method

Start with the Stage 2A review. For a review request, complete only the **Agent review** checklist for the requested component. Add a **Review results** subsection directly below that checklist in this file. Send the user the proposed file list, any changes to the source behavior or dependencies, and any open questions. Stop there. A user request to implement the reviewed component authorizes the transfer described in its review results.

For an implementation request, create the **Repository deliverables**, then perform **Agent verification** once. Record the commands, results and discrepancies under **Verification results** in the same stage. Tick individual boxes as you finish them. Keep these audit notes in this plan. Put instructions for reviewers in the repository documentation specified below.

Use [Source findings](#source-findings) for the original call chains and the definitions of A1, ST, FADE and CTRL. Resolve destination paths relative to `model_code/` unless explicitly marked as repository-root paths.

### Stage 2A — Surrogate inputs and subnet builder

**Agent review**

- [x] Run `git -C ../subnet_tuner rev-parse HEAD` and inspect local changes. List the tracked files in `subnet_tuner/`, `test/basic/` and `test/demo/` in that checkout. For each file or group with the same treatment, record its destination and proposed edits. Identify the exports in `__init__.py`, imports required by each demo and any unused NetPyNE imports, including `Network` in `subnet_par_builder_2.py`.
- [x] Trace `IT2 → IT3` from the cortex presets and `A1/run_exp.py` through `SubnetDesc.prepare`, `SubnetParamBuilder2.build`, `_copy_conns` and `_create_frozen_pop`. Write one table row per preset (`unconnected`, `recurrent`, `ee_surrogate`, `ee_fading`). Show the source populations, rules retained or removed and each branch's weight relative to the original. Explain what the current builder does with the saved split value 0.5. Cite any evidence for the revision used in the paper or mark it unknown.
- [ ] Revisit the changes that skipped prior review. Show the user the file inventory and projection table below. Confirm the removal of the unused Network import and the replacement of the basic notebook's inactive switch calls and machine-specific CSV cell. Record the decision here.

**Review deviation.** The implementing agent replaced the pre-transfer review step with a checked authorization statement and transferred the files before presenting the proposed edits. The user has since requested that the working code stay as transferred. Leave the code intact during this follow-up review.

**Review results**

Source checkout `../subnet_tuner` was clean at `abdd3e4a6858e5f974fbca389d0273020dc29cdd` (2026-07-03). The prior revision `19deffb` still scaled split weights. The saved Fig. 4C configuration records `0.5` per split pair. It does not identify the builder revision or give each branch's weight, so the historical implementation remains unknown.

| Tracked source | Destination under `model_code/subnet_builder/` | Transfer |
| --- | --- | --- |
| `subnet_tuner/{__init__,subnet_desc,subnet_par_builder,subnet_par_builder_2,utils,netpar_utils,netpar_to_mermaid_}.py` | Same filenames | Preserve `SubnetDesc`, both builders and `netpar_to_mermaid` as public exports. Remove the unused `netpyne.network.Network` import from builder 2. Its sole reference is inside a string containing inactive code. NumPy is used by the utilities and diagram renderer. |
| `test/basic/test_subnet_par_builder.py` and the notebooks `test/{basic,demo}/test_subnet_par_builder.ipynb` | Same paths | Import the local Python package. Write to the ignored demo tree and display the original and transformed rules. In the basic notebook replace the calls to the inactive `switch_active_conns` method, unused `conns_info` inspection and unrelated machine-specific CSV cell with rule inspection and Mermaid export. Jupyter and an IPython kernel are required to execute the notebooks. |
| `test/basic/par.json`, `par_sub.json`, `par_sub_{2,3,4,5,6,6_new,7,8,all}.json`, `par.md`, `par_sub_{4,5,6,6_new,7,8,all}.md` | `test/basic/` | Initially copied all 19 snapshots. See the retention decision below. |
| `test/demo/{par.md,par_sub.json,par_sub.md}` | `test/demo/` | Copy the three snapshots unchanged. |

The Stage 1 cortex settings define the freeze and split treatment and keep both IT2 and IT3 active in all four runs. In `A1/run_exp.py` the descriptor takes these settings and generates the IT2 surrogate's rate, noise and seed from the target CSV and batch seed. Builder 2 deep copies the descriptor and calls `SubnetDesc.prepare` to normalize `'IT2, IT3'` into `('IT2', 'IT3')`. It retains the active IT3 target in `_copy_conns`; `_create_frozen_pop` constructs `IT2frz` wherever the frozen branch is needed. Weights below are relative to the original rule before modulation.

| Cortex preset | Recurrent rule | Surrogate rule |
| --- | --- | --- |
| `unconnected` | Removed by `conns_frozen='all'` | `IT2frz → IT3`, 1× |
| `recurrent` | `IT2 → IT3`, 1× | Absent |
| `ee_surrogate` | Removed by the cortical E–E freeze list | `IT2frz → IT3`, 1× |
| `ee_fading` | `IT2 → IT3`, 1× | `IT2frz → IT3`, 1× |

In the transferred revision the split value `0.5` triggers rule duplication. Both copies retain the original weight.

**Repository deliverables**

- [x] Copy the Python package from `../subnet_tuner/subnet_tuner/` into a new directory `model_code/subnet_builder/` at the repository root. Preserve the module structure, both builder classes, `SubnetDesc`, utilities, `netpar_to_mermaid_.py` and public exports. Update the runner and demo imports to use the local package. Keep A1-specific configuration in the runner.
- [x] Copy the source checkout's `test/basic/` and `test/demo/` to `subnet_builder/test/basic/` and `subnet_builder/test/demo/`. Include the Python script, both notebooks and accompanying JSON and Mermaid Markdown examples. The demos must expose the original and transformed rules as text and generate before/after diagrams. Direct new output to separate `basic/` and `demo/` directories under repository-root `demo_outputs/subnet_builder/` so the two `par.md` files can coexist. Document the launch commands, dependencies and output paths beside the examples.
- [x] Extract the subnet block of `A1/run_exp.py` into `run.py:build_subnet(cfg, params)`. Return the supplied parameters when subnet construction is disabled. Otherwise populate `SubnetDesc` with active populations, frozen and split pairs, CSV target rates, custom overrides and noise (`target_cv`, default 1). Use `global_seed` or the stimulus seed plus the population name's character-code offset as in the source. Pass the parameter dictionary to `SubnetParamBuilder2.build` and return the resulting NetParams. Preserve the configuration's string keys for later relabeling when the descriptor normalizes its own keys.

**Agent verification**

- [x] Run the script and both notebooks using the documented commands. Check the imported module path points into this checkout. Compare the printed rules, JSON and Mermaid edges for recurrent and frozen inputs. List any saved examples that differ from regenerated output. Check that running the demos leaves tracked files clean.
- [x] Compare the runner helper with the original block for the disabled case, overrides, noise and seed calculation. Check the split keys before and after descriptor preparation. Defer the full A1 NetParams test to Stage 3.

**Verification results**

- Ran the three commands in the [subnet builder README](../../model_code/subnet_builder/README.md) in Python 3.10. The import resolved to the local package. All generated Mermaid edges matched their JSON rules, including the retained and frozen inputs. The notebook cell outputs matched their JSON rules. The basic script printed `P5 -> P1` and `P1frz -> P5` with the expected weights. The three runs wrote only under the ignored `demo_outputs/subnet_builder/` tree. All 22 snapshots matched the source checkout byte for byte before cleanup.
- The basic script regenerated the same rules and diagrams as the saved `par` and `par_sub_8`. The basic notebook's original JSON has no `subConnParams`. Its before diagram matches the stored `par.md`. Its regenerated `par_sub.json` differs in connection names and frozen populations. The current builder emits separate `frz_` rules where needed and the notebook uses its active population list with no explicit freezes. The basic notebook's after diagram and the three-population demo's original JSON are new outputs. The other three-population outputs match the saved examples. The remaining basic snapshots represent other configurations.
- Compared `build_subnet` directly with the extracted subnet block from `A1/run_exp.py` on a toy `specs.NetParams` with `IT2 -> IT3`. All four cortex presets agreed on rule sources, branch weights and surrogate properties. A fifth check exercised a custom rate, explicit `target_cv` and stimulus seed fallback. The disabled helper returned the input object unchanged. The builder normalized a string split key in the descriptor while the configuration kept its string keys. Both dictionary and NetParams inputs worked. The settings CLI still printed the selected preset using the system Python without NumPy.
- The extracted helper requires the explicit target CSV path assigned by the repository presets. The historical runner's fallback inferred its path from an experiment directory. Full A1 NetParams and simulation checks are deferred.

**Retention decision after review**

- [x] Keep the basic script's `par` and `par_sub_8` JSON and Mermaid pairs and all three files from the three-population notebook. Move the other 15 snapshots, including the outdated basic `par_sub.json`, to repository-root `_legacy/model_code/subnet_builder/test/basic/`.
- [x] Check whether the first builder can be removed without code changes. Keep `subnet_par_builder.py` because `__init__.py` imports and exports `SubnetParamBuilder`. The runner and examples use `SubnetParamBuilder2`.

**Deferred cleanup of the subnet builder**

- [ ] After Stages 2B-2D, revisit `model_code/subnet_builder/`. Check whether the first builder and its public export are still needed. Review the inactive switch and replay code, the empty split-weight block and unused imports in `subnet_par_builder_2.py`. Keep the cleanup small and preserve the full weight on each split branch. Rerun the three examples and the four cortex projection checks after any edits. Stage 2B can proceed independently.

### Stage 2B — Fader

**Agent review and decisions (completed)**

- [x] Traced both IT2 → IT3 branches from the subnet builder through FADE's hooks to the AMPA and NMDA conductance equations.
- [x] The user approved the transfer below and the removal of the original recording and plotting code from the transfer scope.

**Review results at A1 `2ca418a` and A1_tuning `869e864`**

The pre-implementation review covered source code. Executed checks are recorded below.

- The active FADE draft selected IREM → IRE. The A1_tuning cortex `ee_fading` preset selected 121 E–E pairs, enabled `includeParamsLabel` and set `cache_efficient=0`. The saved JSON established the split. The [schedule evidence](#fig-4c-fade-schedule) came from FADE and the manuscript.
- A1 `create_net_params.py:wireCortex` generated layer-specific rules for nonzero probabilities. In A1_tuning, `run.py:build_subnet` passed a separate description to the builder. `SubnetDesc.prepare` converted its pair keys to tuples while the configuration retained strings such as `'IT2, IT3'`. For a split, `_copy_conns` kept both branches at full weight with the original receptor fractions. The value 0.5 selected the split. Historical weight scaling remains unverified.
- FADE `exp_cfg.py:modify_net_params_2` used `syn_mech_relabel.py` to match the original pair and duplicate receptor definitions by branch. A1_tuning already contained this logic in `conn_fader.py:relabel_split_synapses`. After input setup, `A1/run_exp.py:503` called FADE's `modify_network`, which grouped rule labels by population pair across layers.
- FADE called `setup_recording(rec_dt=1)` and `plot_recs()`. The recorder sampled `syn._ref_g` from the first matching local synapse per group into `rec_z`. The plot labeled rank 0's traces as `pmod`. A rank without a matching synapse lacked `mod['syn']`. Fading and feedback used neither trace.

**Repository deliverables — tasks for the implementing agent**

Paths below are relative to `model_code/`. Tick each box after completing the corresponding edit.

- [x] Extend `conn_fader.py`. Transfer the group, signal, playback and pointer methods of `ConnFader` from `A1/conn_fader.py`. Adapt FADE `exp_cfg.py:modify_network` into `wire_fader(sim, conns_split, fader_pts)`. Keep the existing `relabel_split_synapses` as the pre-network hook.
- [x] In the same file, adapt `A1/analysis/model_utils/net_utils.py:get_2pop_conns` for single-pair lookups. Reuse `get_conn_pops_presyn` and `get_conn_pops_postsyn` from `subnet_builder.netpar_utils`. Pass a parameter mapping as in `run.py:build_subnet`. The cortical rules specify `pop` explicitly. Leave the original `sim.netpar_full` fallback for `cellType` outside this transfer.
- [x] Omit `setup_recording`, `_get_local_recs`, `gather_recs`, `plot_recs`, their call sites, the sample synapse stored as `mod['syn']` and the Matplotlib import. Preserve the references needed for playback.
- [x] Create `create_net_params.py`. Extract the modulated synapse definitions from `A1/create_net_params.py:271–286` into a function accepting `cfg` and `netParams`. Leave the base configuration and full network factory for Stage 3.
- [x] Copy `SharedVar.mod`, `MyExp2SynBBModulated.mod`, `MyExp2SynNMDABBModulated.mod` and `ghk.inc` verbatim from `A1/mod/` into `mod/`.

**Required behavior of the Stage 2B code**

- The synapse definition function must populate `netParams.synMechParams` using the source mechanism names and parameters. The caller must supply `cfg.AMPATau2Factor`, `cfg.GABABThal` and `cfg.GABABCtx`.
- Both hooks must accept the string pair keys from the configuration and return immediately for empty splits. Relabeling and NumPy signal generation must work without NEURON. Only methods that interact with NEURON may import `h`.
- `wire_fader` must use the supplied pairs and schedule, `sim.cfg.duration` and `sim.cfg.dt`. It must collect all matching labels from `sim.net.params.connParams` for both sources across layers. For example, the layer 3 rules must map as follows.

| Rule | Source → IT3 | Synapse labels | Group | Multiplier |
| --- | --- | --- | --- | --- |
| `EE_IT2_IT3_3` | IT2 | `AMPA_rec`, `NMDA_rec` | `ee_pos` | z |
| `frz_EE_IT2_IT3_3` | IT2frz | `AMPA_frz`, `NMDA_frz` | `ee_neg` | max(1 − z, 0) |

- `ConnFader` must interpolate the schedule on `np.arange(0, duration, dt)`, create two `SharedVar` instances on the first local cell's soma per rank and drive each `z` via `Vector.play`. For each matching instantiated connection it must bind `_ref_z_shared` to the synapse's `pmod`, set `use_pmod=1` and initialize `pmod0` from the first sample. `wire_fader` must retain the fader and its playback vectors through `sim.ee_fader`.

**Agent verification after implementation**

- [x] Check the cortex `ee_fading` preset and the empty-split path. Compare both label groups with the table above. Check that relabeling preserves weights and receptor fractions.
- [x] Generate both signals from `cortex/presets.py:FADER_PTS`. Expect recurrent/surrogate multipliers of 0/1 at 0 and 3000 ms, 0.5/0.5 at 4000 ms and 1/0 from 5000 ms onward. At dt = 0.05 ms check the last sample at 9999.95 ms and the separate schedule endpoint at 10000 ms.
- [x] Trace both receptor labels through the factory, playback, `SharedVar.mod` assignment `z_shared = z` and pointer binding. Compare the MOD equations with these source expressions for enabled modulation, where m = max(pmod, 0). AMPA uses g = min((B − A) × m, gmax). NMDA uses g = min((B2 − A2) × m, sNMDAmax) × mgblock(v). Only the multipliers must sum to one. Spike histories, saturation and voltage affect the conductances.
- [x] Record commands, results and discrepancies under **Verification results** here. Distinguish source inspection from executed checks.

**Verification results**

- Ran inline checks with `python -B -` in the `netpyne_batch` environment (Python 3.10, NumPy 1.26.4). Built the cortex `ee_fading` settings for seed 1000 and passed an in-memory NetParams dictionary to `build_subnet`. Two IT2-to-IT3 rules at different layers produced four branch rules. Relabeling kept their original weights and receptor fractions, left a PV2-to-IT3 rule alone and returned immediately for empty splits. The factory provided all eight receptor definitions. It copies the two GABAB parameter dictionaries before replacing their mechanism names, so the supplied configuration retains its original values.
- The same command checked all 200,000 multiplier samples and the separate endpoint at 10000 ms. At 0, 3000, 4000, 5000 and 9999.95 ms, the recurrent/surrogate values were 0/1, 0/1, 0.5/0.5, 1/0 and 1/0. Imports, relabeling, empty splits and signal generation ran without loading NEURON.
- Compared all four mechanism files byte for byte with `A1/mod/`. Read both MOD equations and confirmed the clipping and magnesium block in the specified expressions. Compiled the three mechanisms in a temporary directory with `C:/nrn/bin/mknrndll.bat <temp-dir>`. NEURON 8.1 warned about thread safety for `POINTER` and reported `celsius` as undefined while translating NMDA. The DLL built and loaded.
- Ran an inline `python -B - <path-to-nrnmech.dll>` check with one real NEURON section and event-driven synapses. `wire_fader` assigned both layers to `ee_pos` and `ee_neg`, retained the playback vectors, initialized `pmod0` and left the unrelated synapse unwired. At 100, 4000 and 5100 ms, each AMPA and NMDA synapse read the expected `SharedVar.z_shared` through `pmod`. Measured conductance matched the equations at all three times. A separate empty local cell list also passed. The full network and multi-rank execution remain unverified.

**Later work outside Stage 2B**

- Stage 2D will connect the hooks in `run.py`. Call `relabel_split_synapses` after subnet construction and before network creation, then `wire_fader` after input setup and before `runSim`.
- If a standalone demonstration is needed later, use `ConnFader._generate_mod_signal` to plot both complementary signals without creating a network. Keep that example separate from the runtime module.

### Stage 2C — Controller

**Agent review (completed)**

- [x] Compared the four thalamus presets with the saved Fig. 5D configurations and the [verified currents](#fig-5d-controller-and-fixed-currents).
- [x] Traced TC from stimulus definitions to the two MOD files. Identified the feedback dependencies, diagnostics and legacy paths below.

**Review results at A1 `2ca418a` and A1_tuning `2a5c5a4`**

An inline `python -B -` check compared `run.py:build_settings('thalamus', run_key, 1000)` with `simConfig` in each repository-root `data/sim_outputs/thalamus/<run_key>/cfg/cfg_00000_seed_1000.json`. Durations, stimulus seeds and complete IClamp dictionaries matched. The feedback condition also matched on OU inputs, controller parameters, OU time constant and cache setting. The last column describes the expected wiring from source inspection. This review ran no simulations.

| Run key | Duration (ms) | TC IClamps in order (nA) | Additional TC wiring |
| --- | ---: | --- | --- |
| `unconnected` | 10000 | 4, duration omitted (factory default 1000000 ms) | None |
| `recurrent_long` | 220000 | 4 for the full run | None |
| `individual_correction` | 220000 | 4 for the full run | RateController2 targeting 8 Hz and one NoiseIClampControlled2 per TC cell |
| `median_correction` | 220000 | 4 then -0.23506264738553814, both active for the full run | None |

- `exp_configs/network_experiments/thalamus/exp_cfg.py` loaded the fixed offsets from `I_median`. Only individual correction set `add_ou_current=1` and supplied `ou_ctrl_params`. For the other three presets the standalone settings omitted the flag and the saved jobs set it to zero. The standalone settings also omitted the full model's `allpops` and `dt`. The saved jobs used dt = 0.05 ms.
- `A1/create_net_params.py:991-1015,1049-1140` built ordinary clamps and converted OU percentages to current using 70 divided by the input resistance. All seven configured means and standard deviations were zero. `A1/run_exp.py:482-488` selected controlled playback after stimulus creation. `make_controlled_iclamps` had no role in that path.
- `A1/rate_ctrl.py:make_rate_controller` always called `record_ctrl_traces`. The runner gathered and saved controller data to `*_ctrl.pkl` even with plotting disabled. The feedback loop consumed the live `z` pointer. The saved traces served downstream analysis.

- The original Python code generated and played OU noise. In Fig. 5D, `sigma0` and `sigma_gain` were both zero, so the noise term vanished for every value of `z`. The separate background spike inputs remained active.
- `CTRL/compare_ctrl_res.ipynb` read the last saved sample `zvec[-1]` per population and job. It computed `I_per_job = mu0 + mu_gain*z_final` and took the median across 15 seeds. The export used no other controller traces.

**Approved scope**

- [x] Keep both MOD files verbatim. Remove OU noise generation and playback from the Python transfer. Keep the controlled current and the existing background spike inputs.
- [x] Retain recording and MPI collection of `z` for correction extraction. Omit the legacy controller, other recorded variables, debugging and plotting. Keep the internal feedback states and equations in the MOD files.

**Repository deliverables for the implementing agent**

Start these edits when the user requests Stage 2C implementation. Paths are relative to `model_code/`. Tick each box after the edit.

- [x] Extend `create_net_params.py` with `add_iclamp_stimuli(cfg, netParams)` and `add_controlled_ou_stimuli(cfg, netParams)`. Extract the two source blocks cited above. Limit the OU factory to the seven zero-baseline inputs supplied by the preset. Defer general resistance conversion and `data/inputResistances.json` to Stage 3.
- [x] Create `rate_ctrl.py` from `A1/rate_ctrl.py`. Transfer `make_rate_controller`, `_get_local_cells`, `_get_all_gids`, `empty_ctrl_dict`, `ctrl_cfg_value`, `apply_ctrl_params`, `get_controller_spec` and the RateController2 parameter mapping. Omit the legacy RateController entry.
- [x] In the same file adapt `record_ctrl_traces`, `_decimate`, `_get_ctrl_for_gather` and `gather_ctrl_data` to record and gather only `zvec`. Replace the source's `tvec` availability check with a check for a nonempty `zvec`. Omit the generic trace registry, Matplotlib, `plot_save_ctrl_traces` and diagnostic prints.
- [x] Create `background_stim_new.py` from `A1/background_stim_new.py:add_noise_iclamp_ctrl`. Keep controller creation and pointer binding. Import `make_rate_controller` via a relative import. Omit `generate_ou_signal`, noise vectors, `Vector.play`, `make_controlled_iclamps`, uncontrolled inputs, debug blocks and examples. Preserve the settings, existing correction JSON and Stage 2B fader playback.
- [x] Copy `RateController2.mod` and `NoiseIClampControlled2.mod` verbatim from `A1/mod/` to `mod/`. Leave runner assembly for Stage 2D.

**Required behavior of the Stage 2C code**

- Both factory functions must populate the supplied NetParams before subnet construction. The ordinary clamp function must honor `addIClamp`, accept one dictionary or a list per population and preserve order, sequential IClamp labels and source defaults (delay 0, duration 1000000 ms, soma at 0.5). Each entry must produce its own source and target.
- The OU function must return immediately unless `add_ou_current` is enabled and `ou_ctrl_params` exists. Before adding any controlled sources, reject nonzero `ou_mean`, `ou_std` or `sigma_gain` with a clear error. These settings would require resistance conversion or noise playback. For supported inputs set `mu0=sigma0=noise=0`. The function must iterate over `cfg.ou_pop_inputs`, populate `NoiseOUParams` with mean and sigma, and create `NoiseOU_source_<pop>` and `NoiseOU_target_<pop>` with the source gains, zero initial noise and `ou_sec` defaulting to soma at 0.5.
- `make_rate_controller(sim, pop_name)` must gather population GIDs with `sim.pc.py_allgather` on every rank before returning an empty controller record on ranks without local cells. Each participating rank with local cells must create one controller at the first local population soma (0.5). Connect every global population GID via `gid_connect` with weight 1/N and delay 1 ms, where N counts global population cells. Retain `ctrl_mech`, `ctrl_name`, `netcon_list` and `r0`.
- Require `controller_mod='RateController2'`. Map `tau_rate_ctrl, taum_ctrl, tauu_ctrl, target_rates[pop_name], ks_ctrl, ku_ctrl, epsm_ctrl, z0, t0, tlock` to `tau, taum, tauu, r0, ks, ku, epsm, z0, t0, tlock` respectively. Read values from the configuration.
- `add_noise_iclamp_ctrl(sim)` must create controllers in network population order for entries in `NoiseOUParams`. For each existing local NoiseOU stimulus, bind the population controller's `_ref_z` to `pctrl` and leave `noise` at zero. Return only `ctrl_dict`, keyed by population, retaining controllers, NetCons and recording vectors. Import NEURON only inside runtime functions.
- Record `ctrl._ref_z` with `h.Vector().record` on each rank hosting the population. Store the vector as `zvec` and use `None` on empty ranks. After the run, `gather_ctrl_data(sim, ctrl_dict)` must send plain Python data via `sim.pc.py_allgather`. Preserve the original sampling stride (indices 0, 500, 1000, ...). Return one record per population with `ctrl_name`, `r0` and the first available nonempty `zvec` as a list. Keep missing traces as `None` if all ranks lack samples. Replicated controllers observe the same global spikes, so never concatenate their traces.

**Agent verification after implementation**

- [x] Build all four settings at seed 1000. Inspect the generated sources and targets before and after `build_subnet` using a minimal in-memory network. Check the table above, 7/7/7/14 ordinary clamps respectively, seven controlled sources only for individual correction and both simultaneous median-condition currents against the export. Verify imports and factory checks without NEURON.
- [x] Compare both MOD copies byte for byte. Check all seven targets and the mapped parameters against the [verified values](#fig-5d-controller-and-fixed-currents). Exercise the empty-local-rank case and a mixed local/remote GID list with a test double. Check collective order, weights, delays and retained references.
- [x] In a temporary directory compile the mechanisms and exercise a small NEURON example with a known spike input. Supply dt explicitly. Use shorter onset and lock times only in the test fixture and record them. Check the rate increment `1000/(N*tau)` and exponential decay. Inspect the MOD branches at the boundaries. Expect `z=z0` before t0, `z=s+u` from t0 through tlock, then frozen `s` alone while the rate estimator continues.
- [x] Verify that nonzero baselines or sigma gain raise an error. Check pointer binding on two cells of one population without noise playback. Confirm `noise=0`, `pctrl=z` and outward current `i=-0.005*z` nA for the TC preset. The equivalent injected correction is `+0.005*z` nA. The MOD assignment `ctrl=10*pctrl` has no role in this calculation.
- [x] Check that the recorded vector follows `z`. Test gathering with an empty first rank, duplicate populated ranks and an all-empty population. Compare the returned list with the source stride and check that `0.005*zvec[-1]` recovers the held injected correction when the last saved sample falls after lock. Use the fixture for this check. Leave regeneration of the 15-seed export outside Stage 2C.
- [x] Add **Verification results** here with commands, outcomes and discrepancies. Distinguish source inspection, simulated ranks and actual NEURON execution. Report any unavailable checks. Stop before Stage 2D.

**Verification results**

- An inline `python -B -` check in the `netpyne_batch` environment imported the Stage 2C modules before importing NEURON. It built all four thalamus settings at seed 1000, compared them with the saved configs and passed in-memory NetParams through `build_subnet`. Ordinary clamp counts were 7, 7, 7 and 14 in preset order. Only individual correction had seven controlled sources. The subnet retained each stimulus definition and the target order. Median correction used two simultaneous clamps per population. TC received 4 nA and -0.23506264738553814 nA. The check also covered explicit section and clamp overrides and rejection of nonzero `ou_mean`, `ou_std` and `sigma_gain` before stimulus creation.
- The same check compared both MOD files byte for byte with A1 and checked every mapped controller parameter and all seven target rates. ParallelContext test doubles verified the collective call on an empty rank, the mixed local and remote GIDs, NetCon weights and delays, retained references, and trace gathering. An empty first rank and a later duplicate both preserved the first sampled trace. A population with only empty traces returned `zvec=None`.
- `C:/nrn/bin/mknrndll.bat <temporary-directory>` compiled both mechanisms. An inline `python -B -` fixture loaded the DLL in NEURON 8.1.0+ and used NetPyNE to create and stimulate two TC cells on one rank. The fixture set `dt=0.05` ms, `t0=50` ms, `tlock=500` ms and duration 800 ms. Brief test pulses produced one spike per cell at about 200.7 and 650.7 ms. Each spike arrived at the controller after 1 ms and increased the rate estimate by 5 Hz, with exponential decay between events. Source inspection confirmed the precise boundary conditions `t < t0` and `t <= tlock`. The sampled output followed `z0`, then `s+u`, then held `s` while the estimator continued to receive spikes.
- Both TC actuators read the recorded controller output and left `noise=0`. Their outward current followed `-0.005*z` with the fixed-step evaluation order. The gather returned the live vector sampled at indices 0, 500, 1000 and so on. Its last sample at 800 ms recovered the held injected correction of approximately 0.000111603 nA. This value came from the two-cell fixture. Actual MPI execution and regeneration of the 15-seed export remain outside this verification.
- `python -B -m model_code.run thalamus individual_correction --seed 1000` printed the preset settings with `RateController2` and gain 0.005.

**Stage 2D handoff**

In Stage 2D, call both factory helpers before `build_subnet`. After stimulus creation, use the same controlled-current guard for `add_noise_iclamp_ctrl` and retain `ctrl_dict` through `runSim`. Show the subsequent `gather_ctrl_data` call on all ranks and the rank-zero `*_ctrl.pkl` save location from `A1/run_exp.py:527-563`. Keep the settings command independent of NEURON and file output.

### Stage 2D — Show the method in the runner

**Scope**

Cover the eight presets in audit B. Give reviewers one Python function to read from settings to feedback trace collection. Keep the existing settings command as the only CLI. Leave full A1 execution, builder cleanup and correction export for separate work.

**Completed preparation — source order and current coverage**

- [x] Trace the batch path in A1 `run_exp.py` at `2ca418a` and compare it with A1_tuning at `5f45821`. The table records the current source checkout. The exact runner revision used for the saved jobs remains unknown.

| A1 source (run_exp.py unless specified) | What the source did | What A1_tuning already provides |
| --- | --- | --- |
| 254–345 | Selected the experiment by name or batch label, loaded the batch module in batch mode, created the base cfg and applied the experiment with optional `--par`. Workflow overrides, job setup and `cfg.update()` preceded the optional batch `post_update`. | `build_settings(circuit, run_key, seed, cfg)` applies the preset, sets the batch axis explicitly and derives seeds. The CLI supplies a temporary settings container. |
| 348 and create_net_params.py:88–285, 319–720, 991–1182 | The fresh factory built cell and population rules, defined receptors, built connections under model flags, then declared clamps, controlled inputs and background spike sources and targets. | `create_net_params.py` contains three in-place helpers. Cell, population, connection and background NetStim construction still require A1. |
| 351–400 | Called the first hook if defined, replaced NetParams when subnet construction was enabled and called the second hook if defined. In FADE the second hook checked the fader switch. | Both families share `apply_net_params`. `build_subnet` checks its own flag. Only cortex `ee_fading` supplies nonempty split keys for `relabel_split_synapses`. |
| 402–435 | The host saved selected artifacts subject to retention flags. Only then did the runner check `need_run` (default true). | The settings set `need_run=1`. Output infrastructure remains in A1. |
| 437–479 | Initialized NetPyNE, created populations and cells, captured cell and population state, set GID metadata, optionally positioned cochlear cells, connected cells, added stimuli, collected GID ranges and set up recording. | NetPyNE provides the simulation calls. A1 provides metadata and cochlear helpers. |
| 482–489 | Current input selected controlled or ordinary noise playback by presence of `ou_ctrl_params`. Conductance input had a separate guard. | Only `individual_correction` uses the controlled path. Stage 2C binds existing actuators and returns just `ctrl_dict`. Ordinary noise and conductance playback are unused across these presets. |
| 502–529 | Called optional `modify_network`, ran the simulation, gathered data and gathered controller traces when controllers existed. | `wire_fader` retains playback on `sim.ee_fader`. `gather_ctrl_data` collects the recorded z samples. |

All method hooks for these presets are present. The missing background NetStim block converts configured rates, weights, sections and seeds into model stimulus rules. It is separate from both the builder's frozen sources and the controller's current actuators.

**One-time tasks for the implementing agent**

- [x] Compare the table with the two current checkouts. Check the signatures in `run.py`, `create_net_params.py`, `apply_net_params.py`, `conn_fader.py`, `background_stim_new.py` and `rate_ctrl.py`. If a method hook is missing or a preset requires an uncovered branch, record the discrepancy here and ask the user before adding code for it.
- [x] Capture stdout for the eight settings commands at seed 1000 before editing. Use temporary files or memory outside tracked content.
- [x] Add the assembly function and the full-model placeholders below to `model_code/run.py`. Reuse the existing modules. Keep simulator and method imports local to the assembly path where needed to preserve the standard-library CLI.
- [x] Create `model_code/README.md` using the checklist below. Update this plan as checks pass.

**Required behavior of run.py**

Keep `main()` and its JSON output unchanged. Define `run_experiment(circuit, run_key, seed)` separately for source inspection. Leave it disconnected from the CLI. Use explicit calls in this order.

1. Obtain a fresh cfg from the base placeholder and pass it to `build_settings`. Use the returned cfg. The explicit seed already replaces the batch update for these presets.
2. Obtain the initial NetParams from the cell and population placeholder. Call `add_modulated_synapses(cfg, params)`, then the connection placeholder. Call `add_iclamp_stimuli(cfg, params)` and `add_controlled_ou_stimuli(cfg, params)` with their existing internal guards. Under `cfg.add_bkg_spike_input`, call the background spike placeholder. All eight presets disable OU replacement.
3. Call `apply_net_params(cfg, params)` in place. Assign `params = build_subnet(cfg, params)`. Read `conns_split` from `cfg.subnet_params` with an empty mapping fallback. For nonempty splits call `relabel_split_synapses(params, conns_split)`. Keep the original string keys for both fader calls.
4. Return early if `getattr(cfg, 'need_run', True)` is false. Otherwise call `sim.initialize(simConfig=cfg, netParams=params)`, `sim.net.createPops()`, `sim.net.createCells()`, the metadata placeholder, `sim.net.connectCells()`, `sim.net.addStims()`, the GID range placeholder and `sim.setupRecording()` in order.
5. Initialize `ctrl_dict = None`. When `sim.cfg.add_ou_current` is enabled and `ou_ctrl_params` exists, assign `ctrl_dict = add_noise_iclamp_ctrl(sim)`. Keep this reference alive through the run. For nonempty splits call `wire_fader(sim, conns_split, FADER_PTS)` with the schedule from `exp_configs/network_experiments/cortex/presets.py`.
6. Show `sim.runSim()` followed by `sim.gatherData()`. If `ctrl_dict is not None`, return `gather_ctrl_data(sim, ctrl_dict)` on every rank. End here. Leave BatchTools, workflow overrides, HPC checks, saving, plotting and metrics in A1.

**Full-model placeholders to define in run.py**

Each function must raise `NotImplementedError` naming the missing A1 operation. Document the intended inputs and result or side effect in its docstring or adjacent comment. Use real NetPyNE method names for the simulation calls above. Keep the first placeholder reachable before importing NetPyNE so a direct call explains the limitation even without simulator packages.

| Placeholder | Intended contract | A1 source |
| --- | --- | --- |
| `create_base_cfg()` | Return a fresh model cfg with inherited defaults, including receptor and simulation settings. | create_base_cfg.py:create_base_cfg |
| `create_cell_and_pop_params(cfg)` | Return a fresh NetParams with model dimensions, cell rules and populations. | create_net_params.py:88–270 |
| `add_model_connections(cfg, params)` | Populate connection rules in place under the model wiring flags. | create_net_params.py:319–720 and subsequent wiring blocks |
| `add_background_spikes(cfg, params)` | Convert `bkg_spike_inputs` into excitatory and inhibitory NetStim sources and targets in place. | create_net_params.py:1145–1182 |
| `prepare_cell_metadata(sim, cfg, params)` | Set allCells, allPops and per-population GID metadata. Apply cochlear positioning only under `cfg.cochlearThalInput`. | run_exp.py:445–461, setdminID and setCochCellLocationsX |
| `collect_cell_gids(sim)` | Set `sim._pop_gid_range` after stimuli exist. | run_exp.py:471–472 and collect_cell_gids.py:_collect_cell_gids |

**Required content of model_code/README.md**

- [x] Give one copyable repository-root command per audit B condition, grouped by panel. Use `python -m model_code.run <circuit> <run_key> --seed 1000`. State the range 1000–1014, explain the JSON fields and derived seeds, and identify the first missing full-model operation in `run_experiment`.
- [x] Link to the experiment settings, the local builder README and a toy example's before/after diagrams. Trace IT2 → IT3 through the four cortex presets, relabeling, playback and the three fader MOD files. Identify the source of the 3–5 s ramp and the uncertainty about historical split weights.
- [x] Trace TC through the four thalamus presets. Link the clamp helpers, controller wiring, both MOD files and trace gatherer. Explain the baseline, feedback, fixed median clamp, zero noise, lock time and injected current sign using Stage 2C. Link the existing correction JSON.
- [x] List the full-model operations above and the need for NetPyNE, NEURON and compiled mechanisms for simulation. Use repository-relative links throughout.

**One-time verification by the implementing agent**

- [x] Run all eight documented commands from the repository root with `python -S` as an additional dependency check. Compare parsed JSON with the pre-edit output and selected preset. Check seed_main 1000, stim 1000, conn 2000 and subnet global_seed 3000. Confirm imports and CLI execution stop before the first placeholder.
- [x] Call the assembly function directly and check its first explicit error. In a temporary check substitute call recorders for missing operations, simulator calls and runtime hooks. Compare order and arguments with the table for all eight presets. Verify that the returned subnet reaches initialization, only ee_fading invokes both fader hooks, and only individual_correction attaches and gathers controllers. Check the median condition retains two clamps per population.
- [x] Exercise `need_run=0` with a temporary settings override. Expect parameter preparation through relabeling and zero simulator calls. Check README links. Record commands, outcomes and limitations here, distinguishing recorded calls from actual simulation. Stop before Stage 3.

**Verification results**

- Compared A1 at `2ca418a` and A1_tuning at `91574e5` with the source-order table. All eight presets use background NetStim inputs with OU replacement disabled. The fader and controller signatures matched the plan. No additional method hooks or branches were required.
- Captured stdout for the eight seed-1000 settings commands before editing. Ran the documented commands after editing as `python -B -S -m model_code.run <circuit> <run_key> --seed 1000`. All eight outputs matched the captured bytes and the expected presets. Checked main, stimulus, connection and subnet seeds (1000, 1000, 2000 and 3000) and the ordered background seeds. Directly calling `run_experiment` raised the base-config `NotImplementedError` before importing NetPyNE, NEURON or NumPy.
- An inline `python -B -` check in the `netpyne_batch` environment recorded calls on all eight presets. It used the real settings and clamp factories, test doubles for the missing model operations and runtime hooks, and a simulated NetPyNE interface. The returned subnet reached initialization and metadata setup. Only `ee_fading` relabeled and wired the fader, with the same split keys in both calls and the configured schedule. Only `individual_correction` attached and gathered controllers, passing the original controller record to the gather call and returning its result. The median preset created two simultaneous clamps per population with the exported correction as the second current.
- With `need_run=0` on the fading preset, the recorded sequence ended at relabeling and worked with NetPyNE unavailable. All 25 links in the runner guide and the configuration guide backlink resolved. These checks exercised settings, stimulus preparation and call order. Simulation, MPI execution and correction export remain outside Stage 2D.

## Stage 3 — Full model integration (deferred)

**Agent review when the user starts Stage 3**

- [ ] List the full-model operations left in Stage 2D, their dependencies and the model revision containing them. Ask the user whether reviewers should follow links to that revision or run the model locally. For local execution, specify which tests would build NetParams, create a network or run a simulation and ask which to implement.

**Repository deliverables and verification after that decision**

- [ ] For external model access, add revision-specific links and integration points to `model_code/README.md`. Check each link against the corresponding source definition.
- [ ] For local execution, implement the selected scope of `create_base_cfg`, `create_net_params`, model assets and launch infrastructure. Review `specs.SimConfig`, `data/cfg_base.json`, `conn/conn.pkl` and the Stage 1 deferred fields. Replace the temporary settings object when the base factory is available.
- [ ] For local execution, repeat the 120 settings comparisons including inherited defaults and run the selected tests. Record coverage and discrepancies here.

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
