"""Shared settings from the FADE and CTRL experiment sources."""

import csv
import json
from pathlib import Path

DIRPATH_REPO = Path(__file__).resolve().parents[4]
DIRPATH_INPUTS = DIRPATH_REPO / 'data' / 'sim_params'
FPATH_TARGET = DIRPATH_INPUTS / 'target_state_1.csv'
FPATH_BACKGROUND = (
    DIRPATH_REPO / 'data' / 'background_tuning' / 'selected_input_rates'
    / 'background_input_rates_by_population.csv'
)


def apply_settings(cfg, pops_active, conns_frozen, duration, t0_calc):
    """Apply the shared historical experiment assignments. """
    cfg.duration = duration
    cfg.t0_calc = t0_calc
    cfg.need_run = 1

    # Select active populations and surrogate inputs
    cfg.subnet_build_flag = 1
    cfg.subnet_params = {
        'pops_active': list(pops_active),
        'conns_frozen': 'all' if conns_frozen == 'all' else list(conns_frozen),
        'fpath_frozen_rates': str(FPATH_TARGET),
    }
    cfg.wmult = 0.25
    cfg.EEGain = 0.5
    cfg.addSubConn = 0
    cfg.connRandomSecFromList = 1
    cfg.connWeightSecByLength = 0

    # Load background NetStim parameters and preserve population order
    with FPATH_BACKGROUND.open(encoding='utf-8-sig', newline='') as stream:
        background = {row['pop']: row for row in csv.DictReader(stream)}
    cfg.add_bkg_spike_input = 1
    cfg.replace_bkg_spikes_by_ou = 0
    cfg.bkg_spike_inputs = {}
    for pop in pops_active:
        row = background[pop]
        cfg.bkg_spike_inputs[pop] = {
            'exc': {'r': max(float(row['rxe']), 1e-3), 'w': float(row['wxe']),
                    'sec': row['xe_sec'], 'noise': 1},
            'inh': {'r': max(float(row['rxi']), 1e-3), 'w': float(row['wxi']),
                    'sec': row['xi_sec'], 'noise': 1},
        }

    # Read resting currents, target rates and membrane mechanism changes
    with (DIRPATH_INPUTS / 'ibkg_mech1_verest_-70_thal_spkthr.json').open(encoding='utf-8') as stream:
        ibkg = json.load(stream)
    cfg.addIClamp = 1
    cfg.IClamp = {pop: {'amp': ibkg[pop]} for pop in pops_active if pop in ibkg}

    with FPATH_TARGET.open(encoding='utf-8-sig', newline='') as stream:
        cfg.target_rates = {
            row['pop_name']: float(row['target_rate']) for row in csv.DictReader(stream)
        }
    with (DIRPATH_INPUTS / 'mech_changes_1.json').open(encoding='utf-8') as stream:
        cfg.mech_changes = json.load(stream)

    # Apply plot overrides only to analysis containers supplied by the caller
    for name in ('plotRaster', 'plotSpikeStats', 'plotTraces'):
        options = cfg.analysis.get(name)
        if isinstance(options, dict):
            options['include'] = list(pops_active)
    cfg.analysis['plotSpikeStats'] = False
