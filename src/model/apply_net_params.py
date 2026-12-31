"""Apply shared FADE and CTRL changes before subnet construction."""

import json
from pathlib import Path

FPATH_TARGET_SECTIONS = Path(__file__).resolve().parents[2] / 'data' / 'sim_params' / 'target_sec_1.json'


def apply_net_params(cfg, params):
    """Apply membrane changes and connection target sections in place. """
    # Apply the membrane parameter updates to each selected section
    for change in cfg.mech_changes.values():
        cell_secs = params.cellParams[change['pop']]['secs']
        if change['sec'] == 'all':
            sections = cell_secs.values()
        else:
            sections = [cell_secs[change['sec']]]
        for sec in sections:
            mech = sec['mechs'][change['mech']]
            par = change['par']
            mech[par] *= change['mult']
            mech[par] += change['add']

    # Use the first matching target section rule for each connection
    with FPATH_TARGET_SECTIONS.open(encoding='utf-8') as stream:
        target_sections = json.load(stream)
    for name, conn in params.connParams.items():
        pop_pre = conn['preConds'].get('pop')
        pop_post = conn['postConds'].get('pop')
        if pop_pre is None or pop_post is None:
            raise ValueError(f'Pre or post pop is not specified for conn {name}')
        conn['sec'] = None
        for rule in target_sections.values():
            if pop_pre in rule['pops_pre'] and pop_post in rule['pops_post']:
                conn['sec'] = rule['sec']
                break
        if conn['sec'] is None:
            raise ValueError(f'No target sec info found for conn {name}')
