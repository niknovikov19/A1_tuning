# Repository structure plan

## Data

### Agreed layout (option D)

Group network data by circuit and experiment. Keep one `firing_rates.csv` per circuit, covering all its runs. Create an experiment directory alongside it only when the run has additional distributed files. Include the seed in the recording filename or the name of the directory containing a set of traces.

Use one flat `exp_*` directory per network experiment. Within each circuit, use the **exact same identifier, including `exp_`**, in the raw directory, the prepared directory where present, and the CSV `run` column. The circuit and run together identify an experiment. A seed identifies a trial within that experiment.

For example, look up `run = exp_ee_fading_corrected_20s_3seeds` and `seed = 1000` in `full_a1/firing_rates.csv` for the spike recording below. The 20 s, 15-seed run supplies the Fig. 6A distribution. The 20 s, three-seed run supplies Figs. 6B and 6C.

### Target release tree

This is a design for review. The tree shows the full checkout with the optional raw archive extracted. Each `{cfg,results}/` expands to two sibling directories containing `cfg_*.json` and `result_*.json`, respectively. The current inventory contains 23 network experiments (332 pairs), 13 coarse groups (5,200 pairs) and 13 fine groups (4,786 pairs).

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
- Rename `individual_correction` to `exp_feedback_correction`. The controller adjusts the input separately in each trial. Store the seven seed-1000 traces for Figs. S5 and S6 and the 15-trial export (formerly `ibkg_ctrl_1.json`) with this experiment.
- Rename `median_correction` to `exp_static_correction`. This run applies the fixed per-population `I_median` from the feedback experiment with feedback disabled. Corrected Full A1 runs also use these medians. Fig. 5E computes medians from `z_per_job` in Hz. Table S4 checks medians from `I_per_job` against `I_median` in nA.
- Flatten the three Full A1 fading batches into distinct identifiers including duration and seed count. Keep the seed count in the experiment name and the trial seed in the recording name.
- Background scans use `group` and `job_id`. Preserve the group names across raw scans, grids and region files. Region JSONs contain both fit parameters and fitted geometry. The selection code reproduces the chosen rates. The historical CSV also includes CV, weights and sections.

### Distribution and documentation

Keep all prepared data and simulation parameters in Git so the figures and tables work from a clean checkout. Supply the paired simulation JSONs through Zenodo. The proposed two Zenodo archives cover the tracked datasets and the raw JSONs separately, both with repository-relative paths. Keep scratch files outside the release and write regenerated results to `demo_outputs/`.

Use `data/README.md` to explain the circuit tables, run identifiers, recording sources and regeneration commands. Treat spike exports, controller traces and input corrections as supplied sources for this release.

### Details for review

The tree applies the connected naming rule to Full A1 (`exp_connected`, `exp_connected_corrected`) and shows the proposed background directory names. It assumes the existing rate-table and raw-run README content will be consolidated into the data guide.

## Source code

The following trees describe the agreed target layout. The commands below describe the interface after migration. The current checkout still uses `model_code/`, `analysis/` and `examples/` at the repository root.

### Target source tree

Keep all release code under `src/`. The tree shows the planned modules and collapses the existing model and analyzer internals. Use the module names under `analysis/` and `plotting/` as a guide when moving shared functions.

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
│   │   ├── read_rate_grids.py
│   │   ├── fit_regions.py
│   │   └── select_rates.py
│   ├── batch_json.py
│   ├── firing_rates.py
│   ├── spike_traces.py
│   ├── controller_traces.py
│   └── statistics.py
├── plotting/
│   ├── style.py
│   ├── boxplots.py
│   ├── firing_rate_maps.py
│   ├── spike_rasters.py
│   ├── firing_rate_traces.py
│   └── controller_traces.py
├── data_preparation/
│   ├── build_rate_tables.py
│   ├── build_rate_grids.py
│   └── fit_regions_and_select_rates.py
├── paper_figures/
│   ├── __main__.py
│   ├── fig2.py
│   ├── fig3.py
│   ├── fig4.py
│   ├── fig5.py
│   ├── fig6.py
│   ├── fig_s1.py
│   ├── fig_s2.py
│   ├── fig_s3.py
│   ├── fig_s4.py
│   ├── fig_s5.py
│   └── fig_s6.py
├── paper_tables/
│   └── build_tables.py
└── exploration/
    └── plot_population_maps.py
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
| `fig_s1.py` | `fig_s1` | Thalamic boxplot |
| `fig_s2.py` | `fig_s2` | Full A1 boxplot |
| `fig_s3.py` | `fig_s3` | Full A1 firing rate traces |
| `fig_s4.py` | `fig_s4` | Full A1 firing rate traces |
| `fig_s5.py` | `fig_s5` | Thalamic controller traces |
| `fig_s6.py` | `fig_s6` | Thalamic controller traces |

Run the following commands from the repository root after migration. The package entry point should call the same figure functions as the individual modules.

```sh
python -m src.data_preparation.build_rate_tables
python -m src.data_preparation.build_rate_grids
python -m src.data_preparation.fit_regions_and_select_rates

python -m src.paper_figures
python -m src.paper_figures.fig2
python -m src.paper_figures.fig2 fig2c
python -m src.paper_figures.fig_s5
python -m src.paper_tables.build_tables
python -m src.exploration.plot_population_maps IT5B
```

## Generated outputs

Read distributed inputs from `data/`. Write generated files under the Git-ignored `demo_outputs/` by default. A clean checkout should reproduce all paper figures and tables directly from the distributed inputs. Rebuilding the rates and grids from JSON requires the optional raw archive.

- Mirror the relative paths of regenerated reference datasets under `demo_outputs/data/`. For example, compare `demo_outputs/data/cortex/firing_rates.csv` with `data/cortex/firing_rates.csv`. Keep the selected-rate export distinct from the historical CSV with additional fields.
- Save all 17 paper PNGs together in `paper_figures/`. Use lowercase `fig_sN` consistently for supplementary figures, including S5 and S6.
- Save the four manuscript tables together in `paper_tables/`.
- Group exploratory results by tool. The subnet builder demonstrations write here even though their code stays with the model.

### Target output tree

The tree shows the result of running all paper commands, the data preparation steps and example explorations for IT5B, TC and the subnet builder.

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
│   ├── fig6a.png
│   ├── fig6b.png
│   ├── fig6c.png
│   ├── fig_s1.png
│   ├── fig_s2.png
│   ├── fig_s3.png
│   ├── fig_s4.png
│   ├── fig_s5.png
│   └── fig_s6.png
├── paper_tables/
│   ├── table_s4.csv
│   ├── table_s5.csv
│   ├── table_s6.csv
│   └── table_s7.csv
└── exploration/
    ├── population_maps/
    │   ├── IT5B_maps.png
    │   └── TC_maps.png
    └── subnet_builder/
        └── ...
```
