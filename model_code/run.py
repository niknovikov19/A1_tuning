"""Build and inspect one experiment's settings without creating a network."""

import argparse
import csv
import json
from types import SimpleNamespace

from .exp_configs.network_experiments.batch_params import get_batch_params, post_update
from .exp_configs.network_experiments.cortex import exp_cfg as cortex
from .exp_configs.network_experiments.thalamus import exp_cfg as thalamus

CIRCUITS = {'cortex': cortex, 'thalamus': thalamus}


def build_settings(circuit, run_key, seed, cfg=None):
    """Apply a condition and seed to a fresh configuration. """
    experiment = CIRCUITS[circuit]
    if seed not in get_batch_params()['seed_main']:
        raise ValueError(f'Seed {seed} is outside the experiment batch')
    if cfg is None:
        # Temporary containers for the standalone command until the base factory is integrated
        cfg = SimpleNamespace(seeds={}, analysis={})

    # Apply the experiment before deriving seeds from its ordered inputs
    experiment.apply_exp_cfg(cfg, run_key)
    cfg.seed_main = seed
    post_update(cfg)
    return cfg


def build_subnet(cfg, params):
    """Build surrogate connections from the supplied configuration and NetParams. """
    if not getattr(cfg, 'subnet_build_flag', False):
        return params

    from .subnet_builder import SubnetDesc, SubnetParamBuilder2

    # Keep the experiment's split keys available for later synapse relabeling
    settings = cfg.subnet_params
    desc = SubnetDesc(
        pops_active=settings['pops_active'],
        conns_frozen=settings['conns_frozen'],
        conns_split=settings.get('conns_split', {}),
    )

    # Build the surrogate inputs for the populations listed in the target CSV
    overrides = settings.get('frozen_rates_custom', {})
    base_seed = settings['global_seed'] if 'global_seed' in settings else cfg.seeds['stim']
    with open(settings['fpath_frozen_rates'], encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            pop = row['pop_name']
            pop_offset = sum(ord(char) for char in pop)
            rate = overrides[pop] if pop in overrides else float(row['target_rate'])
            desc.inp_surrogates[pop] = {
                'type': 'irregular',
                'rate': rate,
                'noise': float(row.get('target_cv', 1)),
                'seed': base_seed + pop_offset,
            }

    # Preserve the NetParams wrapper when the caller supplies one
    par_dict = params if isinstance(params, dict) else vars(params)
    par_sub = SubnetParamBuilder2().build(par_dict, desc)
    return par_sub if isinstance(params, dict) else type(params)(par_sub)


def create_base_cfg():
    """Return a fresh A1 configuration with receptor and simulation defaults. """
    raise NotImplementedError('A1 base configuration factory (create_base_cfg)')


def create_cell_and_pop_params(cfg):
    """Return fresh NetParams with model dimensions, cell rules and populations. """
    raise NotImplementedError('A1 NetParams dimensions, cell rules and population creation')


def add_model_connections(cfg, params):
    """Populate connection rules in params under the A1 wiring flags. """
    raise NotImplementedError('A1 connection rule construction')


def add_background_spikes(cfg, params):
    """Add excitatory and inhibitory NetStim sources and targets from bkg_spike_inputs. """
    raise NotImplementedError('A1 background NetStim source and target construction')


def prepare_cell_metadata(sim, cfg, params):
    """Set allCells, allPops and GID metadata, and position cochlear cells if enabled. """
    raise NotImplementedError('A1 cell and population metadata and optional cochlear positioning')


def collect_cell_gids(sim):
    """Set sim._pop_gid_range across ranks after stimuli have been created. """
    raise NotImplementedError('A1 per-population GID range collection')


def run_experiment(circuit, run_key, seed):
    """Show the experiment sequence from a fresh A1 config to optional feedback traces. """
    cfg = create_base_cfg()
    cfg = build_settings(circuit, run_key, seed, cfg)

    from .apply_net_params import apply_net_params
    from .create_net_params import (
        add_controlled_ou_stimuli,
        add_iclamp_stimuli,
        add_modulated_synapses,
    )

    # Prepare the original connection and stimulus rules before replacing inputs
    params = create_cell_and_pop_params(cfg)
    add_modulated_synapses(cfg, params)
    add_model_connections(cfg, params)
    add_iclamp_stimuli(cfg, params)
    add_controlled_ou_stimuli(cfg, params)
    if cfg.add_bkg_spike_input:
        add_background_spikes(cfg, params)

    # Apply experiment edits and relabel the two branches of each split connection
    apply_net_params(cfg, params)
    params = build_subnet(cfg, params)
    conns_split = getattr(cfg, 'subnet_params', {}).get('conns_split', {})
    if conns_split:
        from .conn_fader import relabel_split_synapses, wire_fader
        from .exp_configs.network_experiments.cortex.presets import FADER_PTS

        relabel_split_synapses(params, conns_split)

    if not getattr(cfg, 'need_run', True):
        return

    from netpyne import sim

    # Instantiate the cells, connections and stimuli before wiring runtime hooks
    sim.initialize(simConfig=cfg, netParams=params)
    sim.net.createPops()
    sim.net.createCells()
    prepare_cell_metadata(sim, cfg, params)
    sim.net.connectCells()
    sim.net.addStims()
    collect_cell_gids(sim)
    sim.setupRecording()

    # Bind the controller and fader where their presets enable them
    ctrl_dict = None
    if getattr(sim.cfg, 'add_ou_current', False) and hasattr(sim.cfg, 'ou_ctrl_params'):
        from .background_stim_new import add_noise_iclamp_ctrl

        ctrl_dict = add_noise_iclamp_ctrl(sim)
    if conns_split:
        wire_fader(sim, conns_split, FADER_PTS)

    # Collect feedback traces on every rank when the controller is present
    sim.runSim()
    sim.gatherData()
    if ctrl_dict is not None:
        from .rate_ctrl import gather_ctrl_data

        return gather_ctrl_data(sim, ctrl_dict)


def main():
    """Print one experiment's settings as JSON. """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('circuit', choices=CIRCUITS)
    parser.add_argument('run_key', help='Condition key from the experiment configuration README')
    parser.add_argument('--seed', type=int, required=True, choices=get_batch_params()['seed_main'])
    args = parser.parse_args()

    keys = CIRCUITS[args.circuit].PRESETS
    if args.run_key not in keys:
        parser.error(f"Unknown condition {args.run_key!r} for {args.circuit}. Choose from {', '.join(keys)}.")
    cfg = build_settings(args.circuit, args.run_key, args.seed)
    print(json.dumps(vars(cfg), indent=2))


if __name__ == '__main__':
    main()
