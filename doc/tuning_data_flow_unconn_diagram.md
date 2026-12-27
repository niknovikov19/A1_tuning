# Unconnected background tuning · A1_tuning

[Run the examples](../examples/unconnected/README.md) · [Original workflow](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn_diagram.md) · [Extraction plan](../dev_scratch/tuning_proc_cleanup/unconnected_extraction_plan.md)

| Data | Processing |
| --- | --- |
| ⬜ **GIT** · copied configuration | 🟩 **RUN** · runs with Git inputs |
| 🟢 **GIT · SAVED** · precomputed input or reference | 🟪 **REPLAY** · load a saved grid in place of batch processing |
| 🟦 **LOCAL** · generated under ignored `exp_results/` | 🟥 **TODO** · planned extraction or implementation |
| 🟧 **HPC** · originals stay on HPC | 🩶 **ORIGINAL** · historical producer in `A1_OUinp` |
| 🟨 **GIT · PLANNED** · small files to add | 🟡 **NEEDS DATA** · code present, inputs pending |
| 🔷 **ZENODO · PLANNED** · download and unpack locally | |
| **? OPEN** · distribution undecided | |
| **RAM** · intermediate values in memory | |
| **FIGURE** · rendered panel (document shape) | |

**Rectangles and hexagons** perform operations. **Capsules, cylinders, parallelograms and document shapes** hold data or outputs. Follow the solid arrows to trace each example.

**Solid →** available after cloning · **Purple dashes ⇢** historical origin · **Pink dashes ⇢** planned connection  
Paths start at the repository root. Both examples work offline. For optional raw inputs, [archive.py](../analysis/background_tuning/archive.py) resolves paths under the local archive root.

## 1–2 · Coarse scan → region fitting

**Example** · [examples/unconnected/replay_coarse_region_fit.py](../examples/unconnected/replay_coarse_region_fit.py) · **2/13 groups · 5/43 populations**

The default CSV reader and the optional JSON reader produce the same kind of input, one 20 × 20 firing-rate map per population.

| Field in each saved JSON | Role in this example |
| --- | --- |
| `params` | Select populations and set contour levels, margins and smoothing. |
| `regions` | Check the geometry after fitting. |

```mermaid
---
config:
  layout: elk
  elk:
    nodePlacementStrategy: LINEAR_SEGMENTS
  flowchart:
    nodeSpacing: 25
    rankSpacing: 62
    wrappingWidth: 470
  themeCSS: |
    path.flowchart-link {
      stroke: #91a9be !important;
      stroke-width: 5px !important;
      stroke-dasharray: none !important;
    }
    path.flowchart-link.edge-pattern-dotted,
    path.flowchart-link.edge-pattern-dashed {
      stroke-dasharray: 18 11 !important;
      stroke: #ce93fa !important;
      stroke-linecap: butt;
    }
    path.flowchart-link[id*="planned"] {
      stroke: #ff829b !important;
    }
    marker {
      overflow: visible !important;
    }
    marker path {
      transform-origin: 10px 5px;
      transform: scale(2.4);
      fill: #91a9be !important;
      stroke: #91a9be !important;
      stroke-width: 0.5px;
    }
    .node .nodeLabel, .node .nodeLabel * {
      color: #111827 !important;
      fill: #111827 !important;
    }
    .edgeLabel, .edgeLabel div, .edgeLabel span, .edgeLabel p {
      color: #111827 !important;
      background-color: #f8fafc !important;
    }
    .edgeLabel rect, .labelBkg {
      fill: #f8fafc !important;
      opacity: 1 !important;
    }
---
flowchart TD
    cfg(["<b>GIT · Coarse configuration</b><br/>exp_configs/background_tuning/coarse_scan/<br/><b>batch_params.py</b> + 5 inputs listed below"]):::config
    sim{{"<b>TODO · 1. Coarse scan</b><br/>Original <b>exp_cfg.py</b><br/>Configure and simulate the surrogate network<br/>Measure firing rates · 20 × 20 · 3–5 s"}}:::pending
    jobs[("<b>HPC ONLY · Coarse batches</b><br/>13 groups · 43 populations<br/>cfg/cfg_*.json + results/result_*.json<br/>400 pairs per group")]:::archive
    grids(["<b>GIT · SAVED · 2/13 groups · 5/43 populations</b><br/>examples/unconnected/data/<br/><b>coarse_it5_rates.csv</b><br/><b>coarse_tc_htc_tcm_rates.csv</b>"]):::saved
    sample[("<b>ZENODO · PLANNED · Coarse sample</b><br/>2/13 groups · 5/43 populations<br/>it5 + tc_htc_tcm · 800 JSON pairs<br/>Unpack under <b>exp_results/</b><br/>batch_rxbkg_unconn_state1_mech1/")]:::zenodo
    read["<b>NEEDS DATA · Join coarse job JSONs by ID</b><br/>replay_coarse_region_fit.py --archive-root<br/>batch_utils.py · <b>load_scan_maps()</b>"]:::waiting
    original{{"<b>ORIGINAL · Fit regions</b><br/>proc_batch.ipynb<br/>13 groups · 43 populations"}}:::original
    refs(["<b>GIT · SAVED · 13/13 files · 2 used</b><br/>exp_configs/background_tuning/fine_scan/regions/<br/><b>regions_it5.json</b><br/><b>regions_tc_htc_tcm.json</b>"]):::saved
    csv["<b>REPLAY · Read the two CSV grids</b><br/>replay_coarse_region_fit.py · default<br/>Index firing rates by rxe and rxi"]:::replay
    rates(["<b>RAM · Coarse firing-rate maps</b><br/>rates · 20 × 20 per population<br/>IT5A · IT5B · TC · HTC · TCM"]):::memory
    params(["<b>RAM · params · Fit settings</b><br/>pops · r_levels · r_margins<br/>smooth_sigma for TC, HTC and TCM"]):::memory
    fit["<b>RUN · 2. Fit fine-search regions</b><br/>Fit a parallelogram to two rate contours<br/>analysis/background_tuning/fit_regions.py<br/><b>fit_regions(rates, params)</b>"]:::run
    result(["<b>RAM · Newly calculated geometry</b><br/>result · 5/43 populations<br/><b>regions</b> · corner, width, height, slope<br/><b>params</b> · original settings"]):::memory
    check["<b>RUN · Compare all five regions</b><br/>replay_coarse_region_fit.py · <b>main()</b><br/>Write both JSONs only if all values match"]:::run
    out[/"<b>LOCAL · 2/13 files · 5/43 populations</b><br/>exp_results/background_tuning/fit_regions/<br/><b>regions_it5.json</b><br/><b>regions_tc_htc_tcm.json</b><br/>New geometry + original settings"/]:::output
    plot{{"<b>TODO · Plot the IT5A coarse scan</b><br/>Port the heatmap and region overlay<br/>from <b>proc_batch.ipynb</b> · 800da17"}}:::pending
    panel@{ shape: doc, label: "<b>FIGURE · PLANNED · IT5A coarse scan</b><br/>20 × 20 firing-rate heatmap + fine-search region<br/>rxe and rxi in kHz · Fig. 2B" }

    cfg planned_cfg_sim@-.-> sim
    sim -.->|original runs| jobs
    jobs -.->|extract grids| grids
    jobs planned_jobs_sample@-.->|package two runs| sample
    jobs -.-> original
    original -.->|copy fitted JSONs| refs
    grids -->|default| csv
    sample planned_sample_read@-.->|--archive-root exp_results| read
    refs -->|params| params
    params -->|pops| csv
    params planned_params_read@-.->|pops| read
    csv --> rates
    read planned_read_rates@-.->|alternative| rates
    rates --> fit
    params --> fit
    fit --> result
    result --> check
    refs -->|regions · comparison only| check
    check --> out
    grids planned_csv_plot@-.->|Option A · read IT5A from coarse_it5_rates.csv| plot
    rates planned_rates_plot@-.->|Option B · reuse the IT5A map in memory| plot
    result planned_result_plot@-.->|Required for both · regions.IT5A geometry| plot
    plot planned_plot_panel@-.-> panel

    class panel figure
    classDef config fill:#f1f5f9,stroke:#b6c9df,stroke-width:4px
    classDef saved fill:#e3ffc2,stroke:#9deb45,stroke-width:5px
    classDef archive fill:#ffd1aa,stroke:#ff833d,stroke-width:5px
    classDef output fill:#c7ebff,stroke:#36baff,stroke-width:5px
    classDef zenodo fill:#bcf4ff,stroke:#17cffa,stroke-width:5px,stroke-dasharray:18 9
    classDef waiting fill:#ffea85,stroke:#ffbd00,stroke-width:5px,stroke-dasharray:18 9
    classDef memory fill:#e0e7ff,stroke:#919aff,stroke-width:4px
    classDef run fill:#bcf8d6,stroke:#28cd87,stroke-width:5px
    classDef replay fill:#e7d6ff,stroke:#b68aff,stroke-width:5px
    classDef pending fill:#ffd2db,stroke:#ff5474,stroke-width:5px,stroke-dasharray:18 9
    classDef original fill:#e1e5ed,stroke:#bac5db,stroke-width:4px
    classDef figure fill:#fbe0fc,stroke:#ee81ec,stroke-width:5px,stroke-dasharray:18 9
```

**Plot inputs.** The saved `coarse_it5_rates.csv` holds all 400 IT5A rates with their `rxe` and `rxi` coordinates. The planned plot can read that file directly or reuse the same map in memory. Both paths use the fitted IT5A geometry for the overlay.

The plotting source is `A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb` at `800da17`, code cell 31 (zero-based). It plots the IT5A rate map and overlays region sides computed from the 0.5 and 10 Hz contours. The planned port can draw the overlay from the fitted geometry already returned by `fit_regions()`. The notebook draws the sides before rounding the geometry for JSON. The final Fig. 2B export is still untraced.

## 3–4 · Fine scan → rate selection

**Example** · [examples/unconnected/replay_it5a_rate_selection.py](../examples/unconnected/replay_it5a_rate_selection.py) · **IT5A · 1/43 populations**

This example reads the **saved** IT5A geometry in [fine_scan/regions/regions_it5.json](../exp_configs/background_tuning/fine_scan/regions/regions_it5.json). The new stage 2 files are inputs to a future fine scan.

`fine_scan/` is under `exp_configs/background_tuning/`. Map construction, selection and writing use [analysis/background_tuning/select_rates.py](../analysis/background_tuning/select_rates.py).

```mermaid
---
config:
  layout: elk
  elk:
    nodePlacementStrategy: LINEAR_SEGMENTS
  flowchart:
    nodeSpacing: 25
    rankSpacing: 62
    wrappingWidth: 470
  themeCSS: |
    path.flowchart-link {
      stroke: #91a9be !important;
      stroke-width: 5px !important;
      stroke-dasharray: none !important;
    }
    path.flowchart-link.edge-pattern-dotted,
    path.flowchart-link.edge-pattern-dashed {
      stroke-dasharray: 18 11 !important;
      stroke: #ce93fa !important;
      stroke-linecap: butt;
    }
    path.flowchart-link[id*="planned"] {
      stroke: #ff829b !important;
    }
    marker {
      overflow: visible !important;
    }
    marker path {
      transform-origin: 10px 5px;
      transform: scale(2.4);
      fill: #91a9be !important;
      stroke: #91a9be !important;
      stroke-width: 0.5px;
    }
    .node .nodeLabel, .node .nodeLabel * {
      color: #111827 !important;
      fill: #111827 !important;
    }
    .edgeLabel, .edgeLabel div, .edgeLabel span, .edgeLabel p {
      color: #111827 !important;
      background-color: #f8fafc !important;
    }
    .edgeLabel rect, .labelBkg {
      fill: #f8fafc !important;
      opacity: 1 !important;
    }
---
flowchart TD
    regions(["<b>GIT · SAVED · Stage 2 · 13/13 files</b><br/>exp_configs/background_tuning/<br/>fine_scan/regions/<br/>regions_*.json"]):::saved
    cfg(["<b>GIT · Fine configuration</b><br/>exp_configs/background_tuning/fine_scan/<br/><b>batch_params.py</b> + 5 inputs listed below"]):::config
    fresh[/"<b>LOCAL · Stage 2 · 2/13 groups</b><br/>exp_results/background_tuning/fit_regions/<br/>regions_it5.json · regions_tc_htc_tcm.json"/]:::output
    sim{{"<b>TODO · 3. Fine scan</b><br/>Original <b>exp_cfg.py</b> · 20 × 20 per region<br/>Configure and simulate the surrogate network<br/>Measure rates, CV and voltage · 7–12 s"}}:::pending
    jobs[("<b>HPC ONLY · Fine batches</b><br/>13 groups · 43 populations<br/>cfg/cfg_*.json + results/result_*.json<br/>Up to 400 pairs per group")]:::archive
    sample[("<b>? OPEN · Fine batch sample</b><br/>Group coverage and distribution undecided<br/>cfg/cfg_*.json + results/result_*.json")]:::openData
    reader{{"<b>TODO · Build indexed grids from fine jobs</b><br/>Join jobs by ID and preserve skipped points"}}:::pending
    grid(["<b>GIT · SAVED · IT5A · 1/43 populations</b><br/>examples/unconnected/data/<br/><b>it5a_grid.csv</b><br/>366/400 grid positions"]):::saved
    csv["<b>REPLAY · Read IT5A measurements</b><br/>Index by drxe_pos and rxi_pos"]:::replay
    indexed(["<b>RAM · Indexed grid</b><br/>rate · cv · vavg"]):::memory
    region(["<b>GIT · SAVED · 1/43 populations</b><br/>fine_scan/regions/<b>regions_it5.json</b><br/>regions → IT5A"]):::saved
    settings(["<b>GIT · fine_scan/<br/>batch_params.py</b><br/>N_DRXE × N_RXI = 20 × 20"]):::config
    map["<b>RUN · Convert indices to input rates</b><br/>select_rates.py · <b>map_from_grid()</b>"]:::run
    rateMap(["<b>RAM · IT5A fine map</b><br/>rate_map · drxe and rxi in Hz<br/>20 × 20 · missing cells as NaN"]):::memory
    target(["<b>GIT · fine_scan/<br/>target_state_1.csv</b><br/>IT5A · 5 Hz"]):::config
    select["<b>RUN · 4. Select background rates</b><br/>Smooth the map and take the middle vertex<br/>of the 5 Hz contour · <b>select_rates()</b>"]:::run
    point(["<b>RAM · Newly selected IT5A point</b><br/>Contour index · coordinates · CV<br/>Excitatory and inhibitory rates"]):::memory
    original{{"<b>ORIGINAL · Select rates</b><br/>select_rx_points.ipynb<br/>36 cortical + 7 thalamic populations"}}:::original
    archive[("<b>HPC ONLY · Selection results</b><br/>rxsel_ctx_sm_21/ · rxsel_thal_sm_41/<br/><b>rx_sel_info.json</b> · <b>rx_sel.csv</b>")]:::archive
    expected(["<b>GIT · SAVED · 1/43 selections</b><br/>examples/unconnected/data/<br/><b>archived_selection.json</b>"]):::saved
    weights(["<b>GIT · fine_scan/</b><br/>wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json<br/>IT5A weights"]):::config
    write["<b>RUN · Check the point and write files</b><br/>Check settings, vertex, rates and CV<br/>Save with <b>write_selection()</b>"]:::run
    out[/"<b>LOCAL · IT5A · 1/43 populations</b><br/>exp_results/background_tuning/select_rates/it5a/<br/><b>rx_sel.csv</b> · <b>rx_sel_info.json</b><br/>8705 Hz excitatory · 2081 Hz inhibitory"/]:::output
    fresh planned_fresh_sim@-.->|Option B · use newly fitted regions| sim
    cfg planned_cfg_sim@-.-> sim
    regions -.->|Option A · use saved regions| sim
    sim -.->|original runs| jobs
    jobs planned_jobs_sample@-.-> sample
    sample planned_sample_reader@-.-> reader
    jobs -.->|extract IT5A| grid
    jobs -.-> original
    original -.-> archive
    archive -.->|IT5A from cortical JSON| expected
    reader planned_reader_indexed@-.-> indexed
    grid --> csv --> indexed
    indexed --> map
    settings --> map
    region --> map
    map --> rateMap
    rateMap --> select
    region -->|convert offset to rxe| select
    target --> select
    select --> point
    point --> write
    expected -->|comparison only| write
    weights -->|CSV weights| write
    write --> out

    classDef config fill:#f1f5f9,stroke:#b6c9df,stroke-width:4px
    classDef saved fill:#e3ffc2,stroke:#9deb45,stroke-width:5px
    classDef archive fill:#ffd1aa,stroke:#ff833d,stroke-width:5px
    classDef output fill:#c7ebff,stroke:#36baff,stroke-width:5px
    classDef openData fill:#f5e6fa,stroke:#eea8ff,stroke-width:5px,stroke-dasharray:6 7
    classDef memory fill:#e0e7ff,stroke:#919aff,stroke-width:4px
    classDef run fill:#bcf8d6,stroke:#28cd87,stroke-width:5px
    classDef replay fill:#e7d6ff,stroke:#b68aff,stroke-width:5px
    classDef pending fill:#ffd2db,stroke:#ff5474,stroke-width:5px,stroke-dasharray:18 9
    classDef original fill:#e1e5ed,stroke:#bac5db,stroke-width:4px
```

## 4–5 · Model inputs → validation

**Final check in** [examples/unconnected/replay_it5a_rate_selection.py](../examples/unconnected/replay_it5a_rate_selection.py) · **1/43 rows**

```mermaid
---
config:
  layout: elk
  elk:
    nodePlacementStrategy: LINEAR_SEGMENTS
  flowchart:
    nodeSpacing: 25
    rankSpacing: 62
    wrappingWidth: 470
  themeCSS: |
    path.flowchart-link {
      stroke: #91a9be !important;
      stroke-width: 5px !important;
      stroke-dasharray: none !important;
    }
    path.flowchart-link.edge-pattern-dotted,
    path.flowchart-link.edge-pattern-dashed {
      stroke-dasharray: 18 11 !important;
      stroke: #ce93fa !important;
      stroke-linecap: butt;
    }
    path.flowchart-link[id*="planned"] {
      stroke: #ff829b !important;
    }
    marker {
      overflow: visible !important;
    }
    marker path {
      transform-origin: 10px 5px;
      transform: scale(2.4);
      fill: #91a9be !important;
      stroke: #91a9be !important;
      stroke-width: 0.5px;
    }
    .node .nodeLabel, .node .nodeLabel * {
      color: #111827 !important;
      fill: #111827 !important;
    }
    .edgeLabel, .edgeLabel div, .edgeLabel span, .edgeLabel p {
      color: #111827 !important;
      background-color: #f8fafc !important;
    }
    .edgeLabel rect, .labelBkg {
      fill: #f8fafc !important;
      opacity: 1 !important;
    }
---
flowchart TD
    archive[("<b>HPC ONLY · Stage 4 · 43/43 rows</b><br/>rxsel_ctx_sm_21/rx_sel.csv<br/>rxsel_thal_sm_41/rx_sel.csv")]:::archive
    out[/"<b>LOCAL · Stage 4 · 1/43 rows</b><br/>exp_results/background_tuning/<br/>select_rates/it5a/<b>rx_sel.csv</b>"/]:::output
    rows(["<b>GIT · PLANNED · 2/2 selection tables</b><br/>examples/unconnected/data/<br/>rxsel_ctx_sm_21/rx_sel.csv · 36 rows<br/>rxsel_thal_sm_41/rx_sel.csv · 7 rows"]):::futureGit
    merge{{"<b>TODO · Combine 36 + 7 rows</b><br/>analysis/background_tuning/<br/>assemble_inputs.py"}}:::pending
    merged[/"<b>LOCAL · PLANNED · Combined CSV</b><br/>43 population rows · path pending"/]:::futureOutput
    combined(["<b>GIT · SAVED · 43/43 rows</b><br/>exp_configs/background_tuning/<br/>validation/<br/><b>rx_bkg_mid_sm_ctx21_thal41.csv</b>"]):::saved
    check["<b>RUN · Verify IT5A · 1/43 rows</b><br/>Compare every field in the CSV row"]:::run
    verified(["<b>Console · IT5A verification</b><br/>Matched row · 8705 Hz and 2081 Hz<br/>Mismatch raises an error"]):::memory
    targets(["<b>GIT · Validation targets</b><br/>exp_configs/background_tuning/<br/>validation/<b>target_state_1.csv</b>"]):::config
    sim{{"<b>TODO · 5. All-surrogate validation</b><br/>validation/exp_cfg.py + batch_params.py<br/>Simulate cortex and thalamus · 15 seeds each"}}:::pending
    trials[("<b>HPC ONLY · Validation · 2 runs × 15 trials</b><br/>ctx_unconn · thal_unconn<br/>results/result_*_seed_*.json · 7–10 s")]:::archive
    summaries(["<b>GIT · PLANNED · 30/30 trial summaries</b><br/>examples/unconnected/data/<br/>ctx_surr/ · thal_surr/<br/>15 result JSONs each"]):::futureGit
    compare{{"<b>TODO · Compare firing rates with targets</b><br/>analysis/background_tuning/<br/>validate_rates.py<br/>Measured rate − target rate"}}:::pending
    errors[/"<b>PLANNED · Validation statistics</b><br/>Per-population trial errors · mean ± sample SD"/]:::futureOutput
    archive -.->|original merge untraced| combined
    archive planned_archive_rows@-.-> rows
    rows planned_rows_merge@-.-> merge
    out --> check
    combined -->|IT5A reference| check
    check --> verified
    merge planned_merge_merged@-.-> merged
    merged planned_merged_sim@-.-> sim
    combined -.->|original input| sim
    targets planned_targets_sim@-.-> sim
    sim -.->|original runs| trials
    trials planned_trials_summaries@-.-> summaries
    summaries planned_summaries_compare@-.-> compare
    targets planned_targets_compare@-.-> compare
    compare planned_compare_errors@-.-> errors

    classDef config fill:#f1f5f9,stroke:#b6c9df,stroke-width:4px
    classDef saved fill:#e3ffc2,stroke:#9deb45,stroke-width:5px
    classDef archive fill:#ffd1aa,stroke:#ff833d,stroke-width:5px
    classDef output fill:#c7ebff,stroke:#36baff,stroke-width:5px
    classDef futureGit fill:#fff0ac,stroke:#ffcc28,stroke-width:5px,stroke-dasharray:18 9
    classDef memory fill:#e0e7ff,stroke:#919aff,stroke-width:4px
    classDef futureOutput fill:#c7ebff,stroke:#36baff,stroke-width:5px,stroke-dasharray:18 9
    classDef run fill:#bcf8d6,stroke:#28cd87,stroke-width:5px
    classDef pending fill:#ffd2db,stroke:#ff5474,stroke-width:5px,stroke-dasharray:18 9
```

### Scan configuration

These files have been copied into both the [coarse scan directory](../exp_configs/background_tuning/coarse_scan/) and the [fine scan directory](../exp_configs/background_tuning/fine_scan/).

| File | Role in the scan |
| --- | --- |
| `batch_params.py` | Defines the 20 × 20 grid and sets the background input rates for each job. |
| `target_state_1.csv` | Sets target firing rates by population, also used as the rates of Poisson sources that replace recurrent inputs. |
| `target_sec_1.json` | Specifies postsynaptic sections by pathway. |
| `mech_changes_1.json` | Specifies multipliers for cell mechanism parameters. |
| `ibkg_mech1_verest_-70_thal_spkthr.json` | Supplies tonic somatic currents for the listed populations. |
| `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Supplies excitatory and inhibitory background synaptic weights. |

For both scans, the original `exp_cfg.py` configures the model and simulation, applies changes to the network, and processes each job’s output in `post_run()`. It saves the population measurements as JSON. Both files are pending [extraction](../dev_scratch/tuning_proc_cleanup/unconnected_extraction_plan.md#3-isolate-the-a1-simulation-setup).

### File origins

| A1_tuning destination | Source under `A1_OUinp/exp_configs/` |
| --- | --- |
| `exp_configs/background_tuning/coarse_scan/` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/` |
| `exp_configs/background_tuning/fine_scan/` including `regions/` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/` |
| `exp_configs/background_tuning/validation/` | `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/` |

The two IT5A files in `examples/unconnected/data/` came via `A1_OUinp/dev_scratch/tuning_proc_cleanup/fig2c_replay/data/`. The original script that combined the cortical and thalamic CSVs remains unidentified.

[Coarse archive directories](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#coarse-scan-run-directories) · [Fine archive directories](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#fine-scan-run-directories) · [Selection directories](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#tables-and-model-handoff)
