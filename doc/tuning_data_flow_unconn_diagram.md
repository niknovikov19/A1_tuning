# Unconnected background tuning · A1_tuning

[Run the examples](../examples/unconnected/README.md) · [Original workflow](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn_diagram.md) · [Extraction plan](../dev_scratch/tuning_proc_cleanup/unconnected_extraction_plan.md)

| Data | Processing |
| --- | --- |
| ⬜ **GIT** · copied configuration | 🟩 **RUN** · runs with Git inputs |
| 🟢 **GIT · SAVED** · precomputed input or reference | 🟪 **READ CSV** · build a grid from saved measurements in Git |
| 🟦 **LOCAL** · generated under ignored `exp_results/` | 🟥 **TODO** · planned extraction or implementation |
| 🟧 **HPC** · originals stay on HPC | 🩶 **ORIGINAL** · historical producer in `A1_OUinp` |
| 🟨 **GIT · PLANNED** · small files to add | 🟡 **READ JSON** · optional reader requires external batch files |
| 🔷 **ZENODO · PLANNED** · download and unpack locally | |
| **? OPEN** · distribution undecided | |
| **RAM** · intermediate values in memory | |
| **FIGURE / TABLE** · planned manuscript output (document shape) | |

**Rectangles and hexagons** perform operations. **Capsules, cylinders, parallelograms and document shapes** hold data or outputs. Follow the solid arrows to trace each example.

**Solid →** available after cloning · **Purple dashes ⇢** historical origin · **Pink dashes ⇢** planned connection  
Paths start at the repository root. Both examples work offline. For optional raw inputs, [archive.py](../analysis/background_tuning/archive.py) resolves paths under the local archive root.

[saved_results/background_tuning/](../saved_results/background_tuning/) holds precomputed results by producing stage. A result used in several sections has the same path in each. `exp_configs/` supplies experiment settings. `exp_results/` holds new outputs.

## 1–2 · Coarse scan → region fitting

**Example** · [examples/unconnected/fit_regions_from_coarse_scan.py](../examples/unconnected/fit_regions_from_coarse_scan.py) · **2/13 groups · 5/43 populations**

Both examples run the analysis using saved simulation measurements and compare the new result with a reference.

The coarse example builds one 20 × 20 firing-rate map per population. Each cell holds the measured firing rate at a pair of excitatory and inhibitory input rates (`rxe`, `rxi`). The CSVs already pair inputs with measurements. With `--archive-root PATH`, the same script matches each job’s configuration to its result by ID.

Both readers use `params.pops` to select populations. The fit uses the following settings from the same JSON files. The script reads the saved geometry in `regions` for the final comparison.

| Population | Contours (Hz) · `r_levels` | Margins · `r_margins` | Gaussian smoothing · `smooth_sigma` |
| --- | --- | --- | --- |
| IT5A, IT5B | 0.5 and 10 | 0.3, 0.1 | Off (field absent, default 0) |
| TC, HTC | 0.5 and 8 | 0.8, 0.8 | σ = 1 grid step |
| TCM | 0.5 and 2 | 0.8, 0.8 | σ = 1 grid step |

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
    cfg(["<b>GIT · Coarse configuration</b><br/>exp_configs/background_tuning/coarse_scan/<br/><b>batch_params.py</b> + 4 inputs listed below"]):::config
    targets(["<b>GIT · SAVED · Target firing rates · 43/43</b><br/>saved_results/background_tuning/<br/><b>target_state_1.csv</b>"]):::saved
    sim{{"<b>TODO · 1. Coarse scan</b><br/>Original <b>exp_cfg.py</b><br/>Configure and simulate the surrogate network<br/>Measure firing rates · 20 × 20 · 3–5 s"}}:::pending
    jobs[("<b>HPC ONLY · Coarse batches</b><br/>13 groups · 43 populations<br/>cfg/cfg_*.json + results/result_*.json<br/>400 pairs per group")]:::archive
    grids(["<b>GIT · SAVED · 2/13 groups · 5/43 populations</b><br/>saved_results/background_tuning/<br/>coarse_scan/<br/><b>coarse_it5_rates.csv</b><br/><b>coarse_tc_htc_tcm_rates.csv</b>"]):::saved
    sample[("<b>ZENODO · PLANNED · Coarse sample</b><br/>2/13 groups · 5/43 populations<br/>it5 + tc_htc_tcm · 800 JSON pairs<br/>Unpack under <b>exp_results/</b><br/>batch_rxbkg_unconn_state1_mech1/")]:::zenodo
    read["<b>READ JSON · Build maps from batch files</b><br/>Match each job’s input rates in cfg_*.json<br/>to its firing rates in result_*.json by job ID<br/>batch_utils.py · <b>load_scan_maps()</b>"]:::waiting
    original{{"<b>ORIGINAL · Fit regions</b><br/>proc_batch.ipynb<br/>13 groups · 43 populations"}}:::original
    refs(["<b>GIT · SAVED · Stage 2 · 13/13 region files</b><br/>saved_results/background_tuning/<br/>fit_regions/<b>regions_*.json</b><br/>Example uses <b>regions_it5.json</b><br/>and <b>regions_tc_htc_tcm.json</b>"]):::saved
    csv["<b>READ CSV · Build maps from saved tables</b><br/>Place each population’s firing rate<br/>at the row’s input pair (rxe, rxi)<br/>fit_regions_from_coarse_scan.py · <b>main()</b>"]:::csvReader
    rates(["<b>RAM · Coarse firing-rate maps</b><br/>rates · 20 × 20 per population<br/>IT5A · IT5B · TC · HTC · TCM"]):::memory
    pops(["<b>RAM · Populations in each group</b><br/>it5 → IT5A, IT5B<br/>tc_htc_tcm → TC, HTC, TCM"]):::memory
    params(["<b>RAM · Contour levels, margins and smoothing</b><br/>IT5A, IT5B · use raw maps<br/>TC, HTC, TCM · Gaussian σ = 1 grid step"]):::memory
    fit["<b>RUN · 2. Fit fine-search regions</b><br/>Fit a parallelogram to two rate contours<br/>analysis/background_tuning/fit_regions.py<br/><b>fit_regions(rates, params)</b>"]:::run
    result(["<b>RAM · Newly calculated geometry</b><br/>result · 5/43 populations<br/><b>regions</b> · corner, width, height, slope<br/><b>params</b> · original settings"]):::memory
    check["<b>RUN · Compare all five regions</b><br/>fit_regions_from_coarse_scan.py · <b>main()</b><br/>Write both JSONs only if all values match"]:::run
    out[/"<b>LOCAL · 2/13 files · 5/43 populations</b><br/>exp_results/background_tuning/fit_regions/<br/><b>regions_it5.json</b><br/><b>regions_tc_htc_tcm.json</b><br/>New geometry + original settings"/]:::output
    plot{{"<b>TODO · Plot the IT5A coarse scan</b><br/>Port the heatmap and region overlay<br/>from <b>proc_batch.ipynb</b> · 800da17"}}:::pending
    panel@{ shape: doc, label: "<b>FIGURE · PLANNED · IT5A coarse scan</b><br/>20 × 20 firing-rate heatmap + fine-search region<br/>rxe and rxi in kHz · Fig. 2B" }

    cfg planned_cfg_sim@-.-> sim
    targets planned_targets_sim@-.->|surrogate source rates| sim
    sim -.->|original runs| jobs
    jobs -.->|extract grids| grids
    jobs planned_jobs_sample@-.->|package two runs| sample
    jobs -.-> original
    original -.->|copy fitted JSONs| refs
    grids -->|Option A · default| csv
    sample planned_sample_read@-.->|Option B · --archive-root exp_results| read
    refs -->|params.pops| pops
    refs -->|r_levels · r_margins · smooth_sigma| params
    pops -->|CSV columns| csv
    pops planned_pops_read@-.->|population keys in rates| read
    csv --> rates
    read planned_read_rates@-.-> rates
    rates --> fit
    pops -->|population order| fit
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
    classDef csvReader fill:#e7d6ff,stroke:#b68aff,stroke-width:5px
    classDef pending fill:#ffd2db,stroke:#ff5474,stroke-width:5px,stroke-dasharray:18 9
    classDef original fill:#e1e5ed,stroke:#bac5db,stroke-width:4px
    classDef figure fill:#fbe0fc,stroke:#ee81ec,stroke-width:5px,stroke-dasharray:18 9
```

**Plot inputs.** The saved `coarse_it5_rates.csv` holds all 400 IT5A rates with their `rxe` and `rxi` coordinates. The planned plot can read that file directly or reuse the same map in memory. Both paths use the fitted IT5A geometry for the overlay.

The plotting source is `A1_OUinp/exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb` at `800da17`, code cell 31 (zero-based). It plots the IT5A rate map and overlays region sides computed from the 0.5 and 10 Hz contours. The planned port can draw the overlay from the fitted geometry already returned by `fit_regions()`. The notebook draws the sides before rounding the geometry for JSON. The final Fig. 2B export is still untraced.

## 3–4 · Fine scan → rate selection

**Example** · [examples/unconnected/select_it5a_rates_from_fine_scan.py](../examples/unconnected/select_it5a_rates_from_fine_scan.py) · **IT5A · 1/43 populations**

This example reads `regions.IT5A` from the same saved [fit_regions/regions_it5.json](../saved_results/background_tuning/fit_regions/regions_it5.json) used by the region fitting script. A future fine scan can also consume newly fitted regions from `exp_results/`.

The [fine-scan configuration](../exp_configs/background_tuning/fine_scan/) supplies grid dimensions and fixed synaptic weights. The [shared target table](../saved_results/background_tuning/target_state_1.csv) sets the contour level. After selection, `write_selection()` copies the weights into `wxe` and `wxi` for the model input row.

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
    regions(["<b>GIT · SAVED · Stage 2 · 13/13 region files</b><br/>saved_results/background_tuning/<br/>fit_regions/<b>regions_*.json</b><br/>Example uses <b>regions_it5.json</b>"]):::saved
    cfg(["<b>GIT · Fine-scan configuration</b><br/>exp_configs/background_tuning/fine_scan/<br/><b>batch_params.py</b> · grid dimensions<br/><b>wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json</b><br/>Fixed synaptic weights"]):::config
    targets(["<b>GIT · SAVED · Target firing rates · 43/43</b><br/>saved_results/background_tuning/<br/><b>target_state_1.csv</b>"]):::saved
    fresh[/"<b>LOCAL · Stage 2 · 2/13 groups</b><br/>exp_results/background_tuning/fit_regions/<br/>regions_it5.json · regions_tc_htc_tcm.json"/]:::output
    sim{{"<b>TODO · 3. Fine scan</b><br/>Original <b>exp_cfg.py</b> · 20 × 20 per region<br/>Configure and simulate the surrogate network<br/>Measure rates, CV and voltage · 7–12 s"}}:::pending
    jobs[("<b>HPC ONLY · Fine batches</b><br/>13 groups · 43 populations<br/>cfg/cfg_*.json + results/result_*.json<br/>Up to 400 pairs per group")]:::archive
    sample[("<b>? OPEN · Fine batch sample</b><br/>Group coverage and distribution undecided<br/>cfg/cfg_*.json + results/result_*.json")]:::openData
    reader{{"<b>TODO · Build indexed grids from fine jobs</b><br/>Join jobs by ID and preserve skipped points"}}:::pending
    grid(["<b>GIT · SAVED · IT5A · 1/43 populations</b><br/>saved_results/background_tuning/<br/>fine_scan/<b>it5a_grid.csv</b><br/>366/400 grid positions"]):::saved
    csv["<b>READ CSV · Build the IT5A grid</b><br/>Place rate, CV and voltage at each<br/>grid position (drxe_pos, rxi_pos)<br/>select_it5a_rates_from_fine_scan.py · <b>main()</b>"]:::csvReader
    indexed(["<b>RAM · IT5A measurements by grid position</b><br/>Firing rate · CV · mean voltage"]):::memory
    map["<b>RUN · Assign physical coordinates</b><br/>Map grid indices to excitatory offset and inhibitory rate<br/>select_rates.py · <b>map_from_grid()</b>"]:::run
    rateMap(["<b>RAM · IT5A fine map · 20 × 20</b><br/>drxe and rxi in Hz · 34 missing cells"]):::memory
    select["<b>RUN · 4. Select IT5A background rates</b><br/>Interpolate to 200 × 200 · Gaussian smoothing<br/>Take the middle vertex of the 5 Hz contour<br/>Convert the offset to an excitatory input rate<br/>select_rates.py · <b>select_rates()</b>"]:::run
    point(["<b>RAM · Selected IT5A point · vertex 130</b><br/>Offset −2.572 kHz · inhibitory rate 2.081 kHz<br/>Excitatory rate 8.705 kHz · CV 0.590"]):::memory
    contours(["<b>RAM · IT5A firing-rate map and contour</b><br/>Smoothed rate in Hz · 5 Hz contour segments"]):::memory
    plot{{"<b>TODO · Plot the IT5A fine scan</b><br/>Overlay the contour and mark the selected vertex<br/>Source · select_rx_points.ipynb · <b>plot_maps()</b>"}}:::pending
    panel@{ shape: doc, label: "<b>FIGURE · PLANNED · Fig. 2C · IT5A</b><br/>Firing-rate heatmap · 5 Hz contour · selected point<br/>Excitatory offset and inhibitory rate in kHz" }
    original{{"<b>ORIGINAL · Select rates</b><br/>select_rx_points.ipynb<br/>36 cortical + 7 thalamic populations"}}:::original
    archive[("<b>HPC ONLY · Selection results</b><br/>rxsel_ctx_sm_21/ · rxsel_thal_sm_41/<br/><b>rx_sel_info.json</b> · <b>rx_sel.csv</b>")]:::archive
    expected(["<b>GIT · SAVED · IT5A references</b><br/>saved_results/background_tuning/select_rates/<br/><b>it5a_rate_selection_details.json</b> · 1 point<br/><b>background_input_rates_by_population.csv</b> · 1 of 43 rows used"]):::saved
    check["<b>RUN · Check IT5A and print the rates</b><br/>Selected point and model input row<br/>select_it5a_rates_from_fine_scan.py"]:::run
    write["<b>RUN · Save the IT5A selection</b><br/>select_rates.py · <b>write_selection()</b>"]:::run
    out[/"<b>LOCAL · IT5A · 1/43 populations</b><br/>exp_results/background_tuning/select_rates/it5a/<br/><b>rx_sel.csv</b> · <b>rx_sel_info.json</b><br/>8705 Hz excitatory · 2081 Hz inhibitory"/]:::output
    fresh planned_fresh_sim@-.->|Option B · use newly fitted regions| sim
    cfg planned_cfg_sim@-.->|full scan configuration listed below| sim
    regions planned_saved_sim@-.->|Option A · use saved regions| sim
    sim -.->|original runs| jobs
    jobs planned_jobs_sample@-.-> sample
    sample planned_sample_reader@-.-> reader
    jobs -.->|extract IT5A| grid
    jobs -.-> original
    original -.-> archive
    archive -.->|IT5A details and combined population table| expected
    reader planned_reader_indexed@-.-> indexed
    grid --> csv --> indexed
    indexed --> map
    cfg -->|grid size · 20 × 20| map
    regions -->|regions_it5.json · regions.IT5A| map
    map --> rateMap
    rateMap --> select
    regions -->|regions.IT5A · convert offset to rxe| select
    targets planned_targets_sim@-.->|surrogate source rates| sim
    targets -->|IT5A target · 5 Hz| select
    select --> point
    select --> contours
    contours planned_map_plot@-.->|heatmap and contour| plot
    point planned_point_plot@-.->|marker at x_sel, y_sel| plot
    plot planned_plot_panel@-.-> panel
    point --> write
    cfg -->|fixed weights · CSV only| write
    write --> out
    point --> check
    out -->|rx_sel.csv| check
    expected --> check

    class panel figure
    classDef figure fill:#fbe0fc,stroke:#ee81ec,stroke-width:5px,stroke-dasharray:18 9
    classDef config fill:#f1f5f9,stroke:#b6c9df,stroke-width:4px
    classDef saved fill:#e3ffc2,stroke:#9deb45,stroke-width:5px
    classDef archive fill:#ffd1aa,stroke:#ff833d,stroke-width:5px
    classDef output fill:#c7ebff,stroke:#36baff,stroke-width:5px
    classDef openData fill:#f5e6fa,stroke:#eea8ff,stroke-width:5px,stroke-dasharray:6 7
    classDef memory fill:#e0e7ff,stroke:#919aff,stroke-width:4px
    classDef run fill:#bcf8d6,stroke:#28cd87,stroke-width:5px
    classDef csvReader fill:#e7d6ff,stroke:#b68aff,stroke-width:5px
    classDef pending fill:#ffd2db,stroke:#ff5474,stroke-width:5px,stroke-dasharray:18 9
    classDef original fill:#e1e5ed,stroke:#bac5db,stroke-width:4px
```

**Fig. 2C · Planned panel.** `select_rates()` returns the smoothed map, contour segments and selected point. The example currently keeps only the point. The planned plot uses all three outputs, with `drxe` and `rxi` converted to kHz.

The 5 Hz contour corresponds to the rates used by the model. The [manuscript panel analysis](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#fig-2c--it5a-rate-map) estimates the plotted contour at about 2 Hz. The original export settings remain unverified.

## 5 · Model inputs → validation

Validation uses the [combined input table](../saved_results/background_tuning/select_rates/background_input_rates_by_population.csv) for 36 cortical and 7 thalamic populations. Each trial measures how closely the simulated firing rates match the targets.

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
    combined(["<b>GIT · SAVED · Background inputs · 43/43</b><br/>saved_results/background_tuning/select_rates/<br/><b>background_input_rates_by_population.csv</b>"]):::saved
    targets(["<b>GIT · SAVED · Target firing rates · 43/43</b><br/>saved_results/background_tuning/<br/><b>target_state_1.csv</b>"]):::saved
    sim{{"<b>TODO · 5. All-surrogate validation</b><br/>validation/exp_cfg.py + batch_params.py<br/>Cortex and thalamus · 15 seeds each"}}:::pending
    trials[("<b>HPC · Original validation runs</b><br/>ctx_unconn · thal_unconn<br/>results/result_*_seed_*.json · 7–10 s")]:::archive
    snapshots[("<b>A1_OUinp · Local copies · 30/30 summaries</b><br/>dev_scratch/paper_figure_data_oct19/data/<br/>snapshots/ctx_surr/ · snapshots/thal_surr/")]:::external
    summaries(["<b>GIT · PLANNED · 30/30 trial summaries</b><br/>saved_results/background_tuning/validation/<br/>cortex/results/ · thalamus/results/ · 15 JSONs each"]):::futureGit
    compare{{"<b>TODO · Calculate firing-rate errors</b><br/>analysis/background_tuning/validate_rates.py<br/>Measured rate − target rate for each seed"}}:::pending
    errors(["<b>PLANNED · Signed errors in Hz</b><br/>15 values per population · 36 cortical + 7 thalamic"]):::futureOutput
    plot{{"<b>TODO · Draw one boxplot per population</b><br/>Port plot_rates() from the two notebooks below"}}:::pending
    figures@{ shape: doc, label: "<b>FIGURE · PLANNED · Blue all-surrogate boxes</b><br/>Fig. 3C · 32/36 cortical populations<br/>Fig. 5D · 7/7 thalamic populations" }
    stats{{"<b>TODO · Summarize errors by population</b><br/>Calculate mean and sample SD across 15 seeds"}}:::pending
    tables@{ shape: doc, label: "<b>TABLE · PLANNED · All-surr. columns</b><br/>Table S5 · 36/36 cortical populations<br/>Table S6 · 7/7 thalamic populations" }

    combined planned_inputs_sim@-.->|rates, weights and sections| sim
    targets planned_targets_sim@-.->|surrogate source rates| sim
    sim -.->|original runs| trials
    trials -.->|saved summaries| snapshots
    snapshots planned_copy@-.-> summaries
    summaries planned_rates@-.->|rates per seed| compare
    targets planned_reference@-.->|target_rate per population| compare
    compare planned_errors@-.-> errors
    errors planned_box@-.-> plot
    plot planned_panels@-.-> figures
    errors planned_stats@-.-> stats
    stats planned_columns@-.-> tables

    class figures,tables figure
    classDef figure fill:#fbe0fc,stroke:#ee81ec,stroke-width:5px,stroke-dasharray:18 9
    classDef saved fill:#e3ffc2,stroke:#9deb45,stroke-width:5px
    classDef archive fill:#ffd1aa,stroke:#ff833d,stroke-width:5px
    classDef external fill:#e1e5ed,stroke:#bac5db,stroke-width:4px
    classDef futureGit fill:#fff0ac,stroke:#ffcc28,stroke-width:5px,stroke-dasharray:18 9
    classDef futureOutput fill:#c7ebff,stroke:#36baff,stroke-width:5px,stroke-dasharray:18 9
    classDef pending fill:#ffd2db,stroke:#ff5474,stroke-width:5px,stroke-dasharray:18 9
```

### Validation sources

The original notebooks under `A1_OUinp/exp_configs/batch_rxbkg_state1_mech1/` plot the `surr` condition with `center=True`. The local snapshots contain all 30 result JSONs. Importing them, porting the plots and generating the table columns are pending in A1_tuning.

| Source notebook | Boxplots | Table derived from the same errors |
| --- | --- | --- |
| `net_newsec_ee_fade_var_seed/compare_rates.ipynb` | Fig. 3C · PYR + NGF, PV + SOM, VIP2 + VIP3 | S5 · all 36 cortical populations |
| `net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb` | Fig. 5D · TC, HTC, TI, IRE, TCM, TIM, IREM | S6 · all 7 thalamic populations |

[Original validation workflow](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn_diagram.md) · [Cortical boxplots and Table S5](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#rate-errors-and-boxplots)

### Scan configuration

Both scans share [target_state_1.csv](../saved_results/background_tuning/target_state_1.csv) for surrogate source rates. Each scan also has its own configuration files in [coarse_scan/](../exp_configs/background_tuning/coarse_scan/) or [fine_scan/](../exp_configs/background_tuning/fine_scan/).

| File | Role in the scan |
| --- | --- |
| `batch_params.py` | Defines the 20 × 20 grid and sets the background input rates for each job. |
| `target_sec_1.json` | Specifies postsynaptic sections by pathway. |
| `mech_changes_1.json` | Specifies multipliers for cell mechanism parameters. |
| `ibkg_mech1_verest_-70_thal_spkthr.json` | Supplies tonic somatic currents for the listed populations. |
| `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Supplies excitatory and inhibitory background synaptic weights. |

For both scans, the original `exp_cfg.py` configures the model and simulation, applies changes to the network, and processes each job’s output in `post_run()`. It saves the population measurements as JSON. Both files are pending [extraction](../dev_scratch/tuning_proc_cleanup/unconnected_extraction_plan.md#3-isolate-the-a1-simulation-setup).

### File origins

| A1_tuning destination | Source under `A1_OUinp/exp_configs/` |
| --- | --- |
| `exp_configs/background_tuning/coarse_scan/` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/` |
| `exp_configs/background_tuning/fine_scan/` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/` |
| `saved_results/background_tuning/fit_regions/` | `batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/regions/` |
| `saved_results/background_tuning/target_state_1.csv` | Identical copies in both scan directories and `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/` |
| `saved_results/background_tuning/select_rates/background_input_rates_by_population.csv` | `batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/rx_bkg_mid_sm_ctx21_thal41.csv` |

`fine_scan/it5a_grid.csv` and `select_rates/it5a_rate_selection_details.json` under `saved_results/background_tuning/` came via `A1_OUinp/dev_scratch/tuning_proc_cleanup/fig2c_replay/data/`. The original script that combined the cortical and thalamic CSVs remains unidentified.

[Coarse archive directories](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#coarse-scan-run-directories) · [Fine archive directories](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#fine-scan-run-directories) · [Selection directories](../dev_scratch/tuning_proc_cleanup/tuning_data_flow_unconn.md#tables-and-model-handoff)
