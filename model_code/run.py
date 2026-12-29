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
