"""Build and inspect one experiment's settings without creating a network."""

import argparse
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
