# Surrogate inputs and subnet builder

The builder edits network rules before the simulator creates cells. It retains the populations selected for simulation. For each selected projection, it can redirect the input to come from a surrogate population of spike generators or create both branches for a gradual transition. The [basic example](test/basic/) shows grouped population conditions and subcellular connection rules. The [three-population demo](test/demo/) shows how to freeze individual projections.

## Run the examples

Run these commands from the repository root with Python 3.10 or later and NumPy. The notebooks also require Jupyter nbconvert and an IPython kernel for the same environment. The examples operate on parameter dictionaries and require no simulation packages.

```sh
python -m src.model.subnet_builder.test.basic.test_subnet_par_builder
python -m jupyter nbconvert --to notebook --execute --output-dir demo_outputs/exploration/subnet_builder/basic/notebook src/model/subnet_builder/test/basic/test_subnet_par_builder.ipynb
python -m jupyter nbconvert --to notebook --execute --output-dir demo_outputs/exploration/subnet_builder/demo src/model/subnet_builder/test/demo/test_subnet_par_builder.ipynb
```

The script prints connection rules to the console. Each notebook displays them in the cell output. All three produce before and after Mermaid diagrams and JSON parameter dictionaries.

| Example | Output directory | Before and after filenames |
| --- | --- | --- |
| Basic script | `demo_outputs/exploration/subnet_builder/basic/` | `par.{json,md}`, `par_sub_8.{json,md}` |
| Basic notebook | `demo_outputs/exploration/subnet_builder/basic/notebook/` | `par.{json,md}`, `par_sub.{json,md}` |
| Three-population notebook | `demo_outputs/exploration/subnet_builder/demo/` | `par.{json,md}`, `par_sub.{json,md}` |

## View the saved diagrams

- Three-population notebook — [original network](test/demo/par.md) and [subnet](test/demo/par_sub.md).
- Basic script — [original network](test/basic/par.md) and [subnet](test/basic/par_sub_8.md).

The basic notebook selects a different set of active populations. Run it to generate its own diagrams and JSON files.

## A1 integration

[`run.py:build_subnet(cfg, params)`](../run.py) applies experiment settings to a supplied NetParams object or parameter dictionary. It reads the target-rate CSV through `cfg.subnet_params['fpath_frozen_rates']`, which the presets point at [the target firing rates for each population](../../../data/sim_params/target_state_1.csv). CSV rates are in Hz. Each NetStim unit uses the CSV's `target_cv` as NetStim noise when that column is present. The default noise is 1. The [settings command](../README.md#inspect-an-experiment) prints the configuration before this transformation.

For split projections, this revision copies the original rule weight onto both branches. The split setting selects the two branches at this step. Their time-dependent modulation is handled later in the experiment. The revision used for the historical runs is unknown.

The local package and examples come from the subnet-builder checkout at revision `abdd3e4a6858e5f974fbca389d0273020dc29cdd`.
