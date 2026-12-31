# Repository structure plan

## Data

### Agreed layout (option D)

Group network data by circuit and experiment. Keep one `firing_rates.csv` per circuit, covering all its runs. Create an experiment directory alongside it only when the run has additional distributed files. Include the seed in the recording filename or the name of the directory containing a set of traces.

Use one flat `exp_*` directory per network experiment. Within each circuit, use the **exact same identifier, including `exp_`**, in the raw directory, the prepared directory where present, and the CSV `run` column. The circuit and run together identify an experiment. A seed identifies a trial within that experiment.

For example, look up `run = exp_ee_fading_corrected_20s_3seeds` and `seed = 1000` in `full_a1/firing_rates.csv` for the spike recording below. The 20 s, 15-seed run supplies the Fig. 6A distribution. The 20 s, three-seed run supplies Figs. 6B and 6C.

### Target release tree

The tree shows the full checkout with the optional raw archive extracted. Each `{cfg,results}/` expands to two sibling directories containing `cfg_*.json` and `result_*.json`, respectively. The current inventory contains 23 network experiments (332 pairs), 13 coarse groups (5,200 pairs) and 13 fine groups (4,786 pairs).

```text
data/
├── README.md
├── sim_params/
│   ├── README.md
│   ├── ibkg_mech1_verest_-70_thal_spkthr.json
│   ├── mech_changes_1.json
│   ├── target_sec_1.json
│   ├── target_state_1.csv
│   └── wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json
├── background_tuning/
│   ├── firing_rate_grids/
│   │   ├── coarse_scan.csv
│   │   └── fine_scan.csv
│   ├── fine_scan_regions/
│   │   ├── regions_ct.json
│   │   ├── regions_it2.json
│   │   ├── regions_it3.json
│   │   ├── regions_it4.json
│   │   ├── regions_it5.json
│   │   ├── regions_it6.json
│   │   ├── regions_ngf.json
│   │   ├── regions_pt5b.json
│   │   ├── regions_pv.json
│   │   ├── regions_som.json
│   │   ├── regions_tc_htc_tcm.json
│   │   ├── regions_ti_tim_ire_irem.json
│   │   └── regions_vip.json
│   └── selected_input_rates/
│       ├── background_input_rates_by_population.csv
│       └── it5a_rate_selection_details.json
├── cortex/
│   ├── firing_rates.csv
│   └── exp_unconnected_6s_10s/
│       └── spikes_it5a_seed_1000.npz
├── thalamus/
│   ├── firing_rates.csv
│   └── exp_feedback_correction/
│       ├── input_corrections.json
│       └── controller_traces_seed_1000/
│           ├── HTC.csv
│           ├── IRE.csv
│           ├── IREM.csv
│           ├── TC.csv
│           ├── TCM.csv
│           ├── TI.csv
│           └── TIM.csv
├── full_a1/
│   ├── firing_rates.csv
│   └── exp_ee_fading_corrected_20s_3seeds/
│       └── spikes_seed_1000.npz
└── sim_outputs_raw/
    ├── background_tuning/
    │   ├── coarse_scan/
    │   │   ├── ct/{cfg,results}/
    │   │   ├── it2/{cfg,results}/
    │   │   ├── it3/{cfg,results}/
    │   │   ├── it4/{cfg,results}/
    │   │   ├── it5/{cfg,results}/
    │   │   ├── it6/{cfg,results}/
    │   │   ├── ngf/{cfg,results}/
    │   │   ├── pt5b/{cfg,results}/
    │   │   ├── pv/{cfg,results}/
    │   │   ├── som/{cfg,results}/
    │   │   ├── tc_htc_tcm/{cfg,results}/
    │   │   ├── ti_tim_ire_irem/{cfg,results}/
    │   │   └── vip/{cfg,results}/
    │   └── fine_scan/
    │       ├── ct/{cfg,results}/
    │       ├── it2/{cfg,results}/
    │       ├── it3/{cfg,results}/
    │       ├── it4/{cfg,results}/
    │       ├── it5/{cfg,results}/
    │       ├── it6/{cfg,results}/
    │       ├── ngf/{cfg,results}/
    │       ├── pt5b/{cfg,results}/
    │       ├── pv/{cfg,results}/
    │       ├── som/{cfg,results}/
    │       ├── tc_htc_tcm/{cfg,results}/
    │       ├── ti_tim_ire_irem/{cfg,results}/
    │       └── vip/{cfg,results}/
    ├── cortex/
    │   ├── exp_unconnected/{cfg,results}/
    │   ├── exp_unconnected_6s_10s/{cfg,results}/
    │   ├── exp_connected/{cfg,results}/
    │   ├── exp_ee_surrogate/{cfg,results}/
    │   └── exp_ee_fading/{cfg,results}/
    ├── thalamus/
    │   ├── exp_unconnected/{cfg,results}/
    │   ├── exp_connected_10s/{cfg,results}/
    │   ├── exp_connected_220s/{cfg,results}/
    │   ├── exp_feedback_correction/{cfg,results}/
    │   ├── exp_static_correction/{cfg,results}/
    │   ├── exp_frozen_irem_ire/{cfg,results}/
    │   ├── exp_frozen_irem_ti/{cfg,results}/
    │   ├── exp_fading/{cfg,results}/
    │   ├── exp_fading_irem_ire/{cfg,results}/
    │   └── exp_fading_irem_ti/{cfg,results}/
    └── full_a1/
        ├── exp_connected/{cfg,results}/
        ├── exp_connected_corrected/{cfg,results}/
        ├── exp_ee_surrogate/{cfg,results}/
        ├── exp_ee_surrogate_corrected/{cfg,results}/
        ├── exp_ee_fading/{cfg,results}/
        ├── exp_ee_fading_corrected_15s_15seeds/{cfg,results}/
        ├── exp_ee_fading_corrected_20s_3seeds/{cfg,results}/
        └── exp_ee_fading_corrected_20s_15seeds/{cfg,results}/
```

### Naming and provenance

- Move the five shared inputs and their README from `inputs/` to `data/sim_params/`. Rename `sim_outputs/` to `sim_outputs_raw/`.
- Replace `recurrent` with `connected`. For the short and long thalamic runs, use the duration in seconds. In `exp_unconnected_6s_10s`, the two times specify the measurement window. This cortex run supplies the IT5A example in Fig. 2D and the rates in Fig. 2E.
- Rename `individual_correction` to `exp_feedback_correction`. The controller adjusts the input separately in each trial. Store the seven seed-1000 traces for Figure 5—figure supplements 2 and 3 and the 15-trial export (formerly `ibkg_ctrl_1.json`) with this experiment.
- Rename `median_correction` to `exp_static_correction`. This run applies the fixed per-population `I_median` from the feedback experiment with feedback disabled. Corrected Full A1 runs also use these medians. Fig. 5E computes medians from `z_per_job` in Hz. Table S4 checks medians from `I_per_job` against `I_median` in nA.
- Flatten the three Full A1 fading batches into distinct identifiers including duration and seed count. Keep the seed count in the experiment name and the trial seed in the recording name.
- Background scans use `group` and `job_id`. Preserve the group names across raw scans, grids and region files. Region JSONs contain both fit parameters and fitted geometry. The selection code reproduces the chosen rates. The historical CSV also includes CV, weights and sections.

### Distribution and documentation

Keep all prepared data and simulation parameters in Git so the figures and tables work from a clean checkout. Supply the paired simulation JSONs through Zenodo. The proposed two Zenodo archives cover the tracked datasets and the raw JSONs separately, both with repository-relative paths. Keep scratch files outside the release and write regenerated results to `demo_outputs/`.

Use `data/README.md` to explain the circuit tables, run identifiers, recording sources and regeneration commands. Treat spike exports, controller traces and input corrections as supplied sources for this release.

### Migration decisions

Use `exp_connected` and `exp_connected_corrected` for Full A1. Use `firing_rate_grids/`, `fine_scan_regions/` and `selected_input_rates/` under background tuning. Consolidate the existing rate-table and raw-run guides in `data/README.md`.

## Source code

The following trees describe the agreed target layout. The commands below describe the interface after migration. Stage 4 replaces the old examples with the figure, table and exploration commands below.

### Target source tree

Keep all release code under `src/`. The tree shows the main modules and omits private helpers and the existing model and analyzer internals. Use the module names under `analysis/` and `plotting/` as a guide when moving shared functions.

```text
src/
├── model/
│   ├── exp_configs/
│   ├── subnet_builder/
│   ├── mod/
│   ├── run.py
│   ├── conn_fader.py
│   ├── rate_ctrl.py
│   └── ...
├── analysis/
│   ├── sim_data_analyzer/
│   ├── background_tuning/
│   │   ├── extract_rate_grids.py
│   │   ├── read_rate_grids.py
│   │   ├── fit_regions.py
│   │   ├── fit_regions_and_select_rates.py
│   │   └── select_rates.py
│   ├── batch_json.py
│   ├── firing_rates.py
│   ├── input_corrections.py
│   ├── spike_traces.py
│   ├── controller_traces.py
│   └── statistics.py
├── plotting/
│   ├── style.py
│   ├── boxplots.py
│   ├── firing_rate_maps.py
│   ├── spike_rasters.py
│   ├── firing_rate_traces.py
│   ├── controller_traces.py
│   └── save_png.py
├── data_preparation/
│   ├── _cli.py
│   ├── build_rate_tables.py
│   ├── build_rate_grids.py
│   └── fit_regions_and_select_rates.py
├── paper_figures/
│   ├── __main__.py
│   ├── fig2.py
│   ├── fig3.py
│   ├── fig4.py
│   ├── fig5.py
│   ├── fig5_s1.py
│   ├── fig5_s2.py
│   ├── fig5_s3.py
│   ├── fig6.py
│   ├── fig6_s1.py
│   ├── fig6_s2.py
│   └── fig6_s3.py
├── paper_tables/
│   └── build_tables.py
└── exploration/
    ├── plot_population_maps.py
    └── plot_rate_comparison.py
```

### Responsibilities

| Level | Directory | Responsibility |
| --- | --- | --- |
| Method implementation | `model/` | Keep the experiment configurations, runner, mechanisms and subnet builder together. Keep the toy demonstrations inside `model/subnet_builder/` so they travel with the toolbox. |
| Library | `analysis/` | Read source files, validate records and compute arrays, fitted regions, rates and statistics. Reuse the local `sim_data_analyzer` for spike processing. Return data to callers. |
| Library | `plotting/` | Draw reusable plot types from data and display options. Share styles and return Matplotlib figures and axes. |
| User commands | `data_preparation/` | Rebuild intermediate datasets from raw JSONs or prepared grids. Call the analysis functions and write the results. |
| User commands | `paper_figures/` | Reproduce the paper panels. Choose experiments, seeds, windows, populations, order, labels, annotations, panel styling and filenames here. |
| User commands | `paper_tables/` | Assemble Tables S4–S7 from the shared calculations. Define table-specific inputs, columns, units, formatting and filenames here. |
| User commands | `exploration/` | Provide independent analyses with user-selected inputs, starting with maps for any scanned population. |

Move repeated calculations into `analysis/` and repeated drawing code into `plotting/`, even when this leaves a short figure script. For example, the paper and exploration commands should share region fitting, rate selection and map drawing. Keep the IT5A annotations in `fig2.py`. Let the command choose the output destination. Keep paper identifiers, command-line parsing and default output paths out of reusable plotting functions.

### Paper figure entry points

Use one module per figure, including each supplementary figure. Group panels by their figure number across all plot types. Expose one function per reproduced panel and use its name as the CLI selector and PNG stem. Running a module without a selector should render every supported panel in that module.

| Module | Functions and PNG stems | Content |
| --- | --- | --- |
| `fig2.py` | `fig2b`, `fig2c`, `fig2d`, `fig2e` | IT5A maps, firing rate trace and cortical boxplot |
| `fig3.py` | `fig3c` | Cortical boxplot |
| `fig4.py` | `fig4c` | Cortical boxplot |
| `fig5.py` | `fig5d`, `fig5e` | Thalamic rates and input corrections |
| `fig6.py` | `fig6a`, `fig6b`, `fig6c` | Full A1 boxplot and spike panels |

### Figure supplement numbering

Follow the [eLife manuscript plan](elife_supplementary_materials.md). Number supplements within each main figure. Use the same stem for the module, function, CLI selector and PNG. For example, `fig5_s2.py` exposes `fig5_s2()` and writes `fig5_s2.png`.

| Previous label | eLife label | Repository stem | Content |
| --- | --- | --- | --- |
| Figure S1 | Figure 5—figure supplement 1 | `fig5_s1` | Surrogate-to-recurrent connection fading in the isolated thalamic circuit |
| Figure S5 | Figure 5—figure supplement 2 | `fig5_s2` | Second-stage tuning in excitatory thalamic populations |
| Figure S6 | Figure 5—figure supplement 3 | `fig5_s3` | Second-stage tuning in inhibitory thalamic populations |
| Figure S2 | Figure 6—figure supplement 1 | `fig6_s1` | Effects of E–E fading and thalamic current correction in the full A1 model |
| Figure S3 | Figure 6—figure supplement 2 | `fig6_s2` | Firing rate dynamics: thalamic and excitatory cortical populations |
| Figure S4 | Figure 6—figure supplement 3 | `fig6_s3` | Firing rate dynamics: inhibitory populations |

Retain Table S1 through Table S10 within Supplementary file 1. The repository generates individual CSVs for Tables S4–S7.

### Commands after migration

Run the following commands from the repository root after migration. The package entry point should call the same figure functions as the individual modules.

```sh
python -m src.data_preparation.build_rate_tables
python -m src.data_preparation.build_rate_grids
python -m src.data_preparation.fit_regions_and_select_rates

python -m src.paper_figures
python -m src.paper_figures.fig2
python -m src.paper_figures.fig2 fig2c
python -m src.paper_figures.fig5_s2
python -m src.paper_tables.build_tables
python -m src.exploration.plot_population_maps IT5B
```

## Generated outputs

Read distributed inputs from `data/`. Write generated files under the Git-ignored `demo_outputs/` by default. A clean checkout should reproduce all paper figures and tables directly from the distributed inputs. Rebuilding the rates and grids from JSON requires the optional raw archive.

- Mirror the relative paths of regenerated reference datasets under `demo_outputs/data/`. For example, compare `demo_outputs/data/cortex/firing_rates.csv` with `data/cortex/firing_rates.csv`. Keep the selected-rate export distinct from the historical CSV with additional fields.
- Save all 17 paper PNGs together in `paper_figures/`. Use `figN_sM.png` for supplement M of Figure N.
- Save the four manuscript tables together in `paper_tables/`.
- Group exploratory results by tool. The subnet builder demonstrations write here even though their code stays with the model.

### Target output tree

The tree shows the result of running all paper commands, the data preparation steps and example explorations for IT5B, TC, a custom boxplot and the subnet builder.

```text
demo_outputs/
├── data/
│   ├── cortex/
│   │   └── firing_rates.csv
│   ├── thalamus/
│   │   └── firing_rates.csv
│   ├── full_a1/
│   │   └── firing_rates.csv
│   └── background_tuning/
│       ├── firing_rate_grids/
│       │   ├── coarse_scan.csv
│       │   └── fine_scan.csv
│       ├── fine_scan_regions/
│       │   └── regions_<group>.json
│       └── selected_input_rates/
│           └── selected_rates.csv
├── paper_figures/
│   ├── fig2b.png
│   ├── fig2c.png
│   ├── fig2d.png
│   ├── fig2e.png
│   ├── fig3c.png
│   ├── fig4c.png
│   ├── fig5d.png
│   ├── fig5e.png
│   ├── fig5_s1.png
│   ├── fig5_s2.png
│   ├── fig5_s3.png
│   ├── fig6a.png
│   ├── fig6b.png
│   ├── fig6c.png
│   ├── fig6_s1.png
│   ├── fig6_s2.png
│   └── fig6_s3.png
├── paper_tables/
│   ├── table_s4.csv
│   ├── table_s5.csv
│   ├── table_s6.csv
│   └── table_s7.csv
└── exploration/
    ├── population_maps/
    │   ├── IT5B_maps.png
    │   └── TC_maps.png
    ├── boxplots/
    │   └── <custom_comparison>.png
    └── subnet_builder/
        └── ...
```

## Implementation plan

### Instructions for the implementing agent

Work through stages 0–6 in order. Each checkbox describes a one-time migration or verification task. Mark it in this file as soon as the check passes. Record the evidence and any unresolved discrepancy under the relevant stage. The target trees, responsibilities and commands above define the behavior of the released code. Keep migration helpers and comparison reports in ignored scratch space.

Preserve the analysis algorithms, model behavior, parameters, units, plot appearance and existing user options. Limit refactoring to moving code, sharing repeated logic, updating names, paths and imports, and implementing the entry points above. Leave model completion, simulation runs, new data extraction, archive creation and Zenodo publication for separate work. Stop and ask the user if a source is missing, a mapping is ambiguous, a destination conflicts with existing data or a result changes unexpectedly.

### Stage 0 — Capture the baseline

- [x] Record the starting Git revision, local changes, Python environment and package versions. Protect existing work. Save baseline artifacts in a fresh ignored directory under `data/_temp/` outside the trees being moved.
- [x] Inventory `inputs/`, tracked data and local `data/sim_outputs/`. Record relative paths, sizes and checksums. Pair configs and results by circuit and run or scan and group, then job ID. Verify 332 network pairs across 23 runs, 5,200 coarse pairs and 4,786 fine pairs across 13 groups each. Resolve any mismatch before moving files.
- [x] Save the three rate tables, two grids and the results of the current region fitting and rate selection command. Record any existing differences between regenerated and distributed data. Use the historical selected-input CSV only for the fields reproduced by the command.
- [x] Preserve existing demo files before running commands that overwrite them. Run the current modules under `examples/{background_tuning,boxplots,spike_traces,controller_traces,tables}/` using their local guides. Include IT5A maps, both spike scripts and all three boxplot scripts. Capture 17 paper PNGs and four table CSVs from fresh runs. Use the supplement mapping above for comparisons, including the old `figS5.png` and `figS6.png` spellings.
- [x] Capture settings from `python -m model_code.run <circuit> <run_key> --seed 1000` for each of the eight conditions in `model_code/exp_configs/README.md`. Record the existing subnet demonstration commands from `model_code/subnet_builder/README.md`.

#### Stage 0 results

The baseline is in the Git-ignored directory `data/_temp/repository_structure_baseline_f74fe41/`. Use its `checkout/demo_outputs/` as the reference for Stage 5. The generated files and their logs came from an isolated copy of the starting checkout. All 56 preexisting demo files matched the backup in `previous_demo_outputs/` by SHA-256.

- `starting_state.json` records the clean starting revision `f74fe41c432ae278a1207a22f12ab081dfbd47d2` and the installed packages. Use the existing `netpyne_batch` environment with Python 3.10.14, NumPy 1.26.4, SciPy 1.15.1 and Matplotlib 3.9.0 with the Agg backend for figure comparisons.
- `inputs.csv`, `tracked_data.csv` and `raw_files.csv` record each path, size and SHA-256. `pairs.csv` and `inventory_summary.json` record 74 cortex pairs across five runs, 150 thalamus pairs across ten runs, 108 Full A1 pairs across eight runs, 5,200 coarse pairs across 13 groups and 4,786 fine pairs across 13 groups. The raw inventory also includes three readme files.
- `data_comparison.json` records exact CSV header and row matches for all three rate tables and both grids. All 13 fitted region JSONs match by content. The 43 selected-rate rows match the historical input table on population, target rate, excitatory input rate and inhibitory input rate.
- `paper_artifacts.json` maps the 17 original PNG paths to their target names and records image dimensions and decoded RGBA hashes. It also records the four table headers, row counts and SHA-256 hashes.
- `settings/` contains the eight seed-1000 JSONs. The absolute target-rate path in each JSON points into the baseline checkout. `subnet_commands.txt` records the three commands from the subnet builder guide.

### Stage 1 — Migrate data

- [x] Add `/data/sim_outputs_raw/` to `.gitignore` before moving JSONs. Keep the old ignore rule until the move is verified. Preserve ignored scratch and demo files. Check that Git tracks no raw jobs.
- [x] Move shared inputs, the two spike exports, seven controller traces, correction JSON and background datasets to the exact paths in the target release tree. Preserve their bytes. Keep the feedback export with the experiment that produced it.
- [x] Move the raw scan directories and network runs. Apply the mapping below within each circuit to raw directories, prepared experiment directories and the CSV `run` column. Preserve raw JSON contents and job filenames. Check for duplicate destinations before moving anything.

| Circuit | Current run | Target run |
| --- | --- | --- |
| Cortex and Full A1 | `recurrent` | `exp_connected` |
| Full A1 | `recurrent_corrected` | `exp_connected_corrected` |
| Full A1 | `ee_fading_corrected/<batch>` | `exp_ee_fading_corrected_<batch>` for each of the three batches listed above |
| Thalamus | `recurrent_short`, `recurrent_long` | `exp_connected_10s`, `exp_connected_220s` respectively |
| Thalamus | `individual_correction`, `median_correction` | `exp_feedback_correction`, `exp_static_correction` respectively |
| Thalamus | `irem_ire_fading`, `irem_ti_fading` | `exp_fading_irem_ire`, `exp_fading_irem_ti` respectively |
| All circuits | Every other network run | Prefix the existing name with `exp_` once |

- [x] Move each circuit CSV to `data/<circuit>/firing_rates.csv`. Sort by new run ID, population name (`pop_name`), then numeric seed. Compare every row against the mapped baseline, including windows, missing values and targets. Verify 5 cortex, 10 thalamus and 8 Full A1 runs.
- [x] Verify all 10,318 pairs by mapped path and checksum. Confirm the new raw tree is ignored and remove the obsolete ignore rule once the old raw directory is retired.

#### Stage 1 results

- Verified all 10,318 config/result pairs at their mapped paths against the Stage 0 sizes and SHA-256 hashes. This covers 332 network pairs across 23 runs, 5,200 coarse pairs and 4,786 fine pairs. Git ignores the new raw tree and tracks no raw jobs.
- Verified byte-for-byte moves of the six shared input files and 27 prepared files, including the two spike exports, seven controller traces, feedback correction export and 17 background tuning files. The 56 existing demo files also matched their baseline hashes.
- Compared every field after mapping the run column and sorting by run, population and numeric seed. The cortex table has 2,664 rows across five runs, the thalamus table has 1,050 rows across ten runs and the Full A1 table has 4,644 rows across eight runs.
- Preserved the three historical raw READMEs. The Full A1 batch overview now lives at `data/sim_outputs_raw/full_a1/README.md`. Update the release documentation in Stage 6. The migration report and original circuit CSVs are in `data/_temp/repository_structure_stage_1/`.

### Stage 2 — Move code and update references

- [x] Move `model_code/` to `src/model/` and `analysis/` to `src/analysis/`. Use the existing examples as sources for stages 3 and 4. Update package imports, repository-root calculations, default paths, notebook imports and data references as files move.
- [x] Apply the stage 1 mapping to the four cortex and four thalamus preset keys, command arguments and all callers. Preserve biological terminology such as recurrent connections and historical JSON fields. Full A1 currently has a draft presets file. Keep the existing coverage.
- [x] Run `python -m src.model.run thalamus exp_feedback_correction --seed 1000` and the other seven mapped commands. Compare settings against stage 0 allowing only intended identifier and path changes. Verify referenced files exist and the command exits before network creation.

#### Stage 2 results

- Moved the model and analysis packages to `src/model/` and `src/analysis/`. The existing examples remain the working entry points. The CSV builders mirror reference paths under `demo_outputs/data/`, and both subnet notebooks resolve the moved toolbox.
- Ran all eight mapped seed-1000 settings commands in `netpyne_batch` with Python site initialization disabled. Each command printed JSON and exited before network creation. Every settings field matched Stage 0 after substituting the new absolute target CSV path. Verified all referenced inputs exist.
- Loaded the migrated inputs through the existing boxplot, map, controller trace, spike and table examples. The scan and Full A1 simulation configurations still depend on the original model environment. Full A1 has no new presets or settings commands.

### Stage 3 — Separate libraries and data preparation

- [x] Move the executable parts of `src/analysis/build_rate_tables.py`, `src/analysis/background_tuning/build_rate_grids.py` and `examples/background_tuning/fit_regions_and_select_rates.py` into the three target preparation modules. Keep reading, validation, calculations and statistics in `src/analysis/`. Preserve the standard-library-only CSV builders, explicit output overrides and grid directory option.
- [x] Split `src/analysis/boxplots.py`, `src/analysis/controller_traces.py` and `src/analysis/background_tuning/plot_maps.py` by responsibility. Move shared drawing and style code to `src/plotting/`. Extract reusable raster and rate trace drawing from the spike examples. Keep the local spike analyzer and existing calculation routines.
- [x] Verify the libraries can be imported without running commands or writing results. Check that paper and exploration commands can share the map routines and that output destinations are controlled by their callers.

#### Stage 3 results

- Moved all three preparation commands to `src/data_preparation/`. Both JSON-to-CSV commands ran with Python site initialization disabled and explicit input and output roots. The five CSV exports from a sample of paired JSONs matched their reference rows. The fitting command accepted a separate grid directory and output root, reproduced all 13 region JSONs by content and wrote the 43 selected-rate rows.
- Moved reusable drawing and style code to `src/plotting/`. The examples supply panel choices, prepared inputs and output paths. The IT5A and population-map examples share the same region fitting, rate selection and map drawing functions. Checked exploration for IT5B and TC.
- Compiled and imported the analysis, plotting, preparation and example modules without generating outputs or opening figures. The 17 panels produced through the existing example functions matched the Stage 0 decoded pixels in the baseline environment. The four table examples matched their baseline CSVs byte for byte.

### Stage 4 — Assemble release commands

- [x] Build the figure modules from the current examples. Use IT5A maps for 2B–C, IT5A spikes for 2D, cortical boxplots for 2E, 3C and 4C, thalamic boxplots for 5D–E and Full A1 examples for 6A–C. Assign all six supplements by the eLife mapping above. Keep panel choices in the figure modules.
- [x] Preserve the existing 5 Hz contour in 2C, the missing seed 1003 as NaN in the 2E plotting input, the Hz median overlay in 5E and the distinct Full A1 batches for 6A, 6B–C and the supplements.
- [x] Implement individual panel selection, whole-figure commands and the package entry point using the same functions. Preserve existing custom plotting options. Move table assembly from `examples/tables/build_tables.py` to `src/paper_tables/build_tables.py` and use the calculations in `src/analysis/statistics.py`. Preserve individual table selection and the nA median check for Table S4.
- [x] Move the population map command to `src/exploration/`. Keep the subnet script and notebooks in the toolbox. Route their generated files to the exploration directories above. Retire superseded entry points after checking that all functions, documentation and examples have destinations.

#### Stage 4 results

- Moved all paper panels into 11 figure modules. The package and figure commands call the same panel functions. The six supplement names follow the eLife mapping above. Generated 17 PNGs under `demo_outputs/paper_figures/` and confirmed that their decoded pixels match Stage 0.
- Moved table assembly to `src/paper_tables/build_tables.py`. With Python site initialization disabled, the command generated all four CSVs under `demo_outputs/paper_tables/` and matched Stage 0 byte for byte. Checked that the Figure 2C selector with `--grid-dir`, the standalone Figure 5 supplement 2 command and the Table S4 selector each update only the requested file.
- Preserved custom CSV boxplots through `src.exploration.plot_rate_comparison.plot_rates()`. It shares table loading and plotting with the paper boxplots and saves optional PNGs under `demo_outputs/exploration/boxplots/`. The population map command preserves the alternate grid option. Verified an IT5B map under `demo_outputs/exploration/population_maps/`.
- Updated the subnet script, both notebooks and their documented commands to use `demo_outputs/exploration/subnet_builder/`. Ran the basic script and verified its four output files. Checked the notebook paths against the guide. Notebook execution remains a Stage 5 check.
- Moved the active guides alongside the new entry points, including the corrected firing-rate map link, and retired the superseded `examples/` entry points. Preserved previous ignored demo files for the Stage 5 backup.

### Stage 5 — Regenerate and compare

- [x] Start with a fresh `demo_outputs/` after preserving previous results. Run all three preparation commands above. Compare rebuilt circuit tables and grids with the migrated references, including row order, keys and numeric fields. Repeat fitting and selection with `--grid-dir demo_outputs/data/background_tuning/firing_rate_grids`. Compare all 13 region outputs and selected rates with stage 0.
- [x] Run the full figure and table commands. Check the exact set of 17 PNGs and four CSVs in the output tree. Compare decoded image dimensions and pixels in the baseline environment, and compare table headers, row order and values. Investigate any difference before marking this complete.
- [x] Exercise the individual figure, panel, supplement and table selectors in fresh output locations or verify which files were rewritten. Check that each selection generates only the requested results.
- [x] Generate IT5B and TC maps. Run the subnet builder script and both demonstration notebooks using their migrated commands. Check the before/after JSON and Mermaid outputs and their destinations.

#### Stage 5 results

- Preserved the previous output tree at `data/_temp/repository_structure_stage_5/previous_demo_outputs/`. Rebuilt the three circuit CSVs from raw JSONs and matched their headers and every row against the migrated data (2,664 cortex, 1,050 thalamus and 4,644 Full A1 rows). Both rebuilt grids matched the migrated headers and rows (17,200 coarse and 14,289 fine).
- Ran region fitting and rate selection with both the distributed grids and the rebuilt grids. In both runs all 13 region JSONs matched Stage 0 by content, and all 43 selected-rate rows matched Stage 0 in order and value. The population, target rate and two selected input rates also matched the distributed historical table.

- Regenerated the exact set of 17 paper PNGs and four CSVs in the fresh default output tree. The PNG dimensions and decoded RGBA hashes matched Stage 0. The CSV headers, row counts and byte hashes also matched.
- Verified that the whole Figure 2 command, the Figure 2C module selector with an explicit grid directory, the package Figure 2E selector, the standalone Figure 5 supplement 2 command and the Table S4 selector rewrote only their expected files. All 21 paper artifacts still matched Stage 0 after these checks.
- Generated the IT5B and TC maps in `demo_outputs/exploration/population_maps/`. Ran the subnet builder script and executed both notebooks with the documented nbconvert commands. Verified the before and after JSON dictionaries and Mermaid diagrams, and both executed notebooks in their documented output directories.

### Stage 6 — Documentation and release verification

- [ ] Update the root README, data guide, module guides, notebook instructions and links. Consolidate rate-table and raw-run documentation in `data/README.md`. Document dependencies, optional raw inputs, defaults, selectors and output paths. Index all 17 PNGs and Tables S4–S7 using the publication labels above.
- [ ] Search release code and documentation for obsolete imports, paths, run IDs and old supplement labels. Check links and commands from the repository root. Keep historical development notes as records of the earlier layout.
- [ ] Test a clean copy of the intended release files with no ignored data, old modules or prior outputs. Run `python -m src.paper_figures` and `python -m src.paper_tables.build_tables` there. Verify all 21 results against stage 5 and confirm default commands leave distributed inputs intact.
- [ ] Review the Git diff, run `git diff --check` and verify ignored files and tracked data. Record the final counts, comparisons and any outstanding work here. Prepare Zenodo archives in a later release task.
