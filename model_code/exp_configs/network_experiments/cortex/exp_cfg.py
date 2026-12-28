"""Settings and deferred simulation hooks for cortex experiments."""

import json
import os
from pathlib import Path

from ..apply_settings import DIRPATH_INPUTS, apply_settings
from ..batch_params import N_SEEDS
from .presets import (
    CONNS_EE, CORTEX_POPS, DURATION, FADER_PTS, NGF_POPS, PRESETS, PV_POPS,
    PYR_POPS, SOM_POPS, T0_CALC, VIP_POPS,
)

# Historical switches used by deferred hooks
REC_TRACES = 0
PLOT_RATE_DYNAMICS = 0
DIAG = 0

dirpath_inputs = DIRPATH_INPUTS


def gen_exp_name_sub(cfg, run_key):
    """Build the historical FADE output directory name. """
    exp_label = PRESETS[run_key]['exp_label']
    t0, t1 = cfg.t0_calc / 1000, cfg.duration / 1000
    return f'exp_{exp_label}_nseed_{N_SEEDS}_t_{t0}_{t1}_wmult_{cfg.wmult}_ee_{cfg.EEGain}'


def apply_exp_cfg(cfg, run_key):
    """Apply a cortex condition to a fresh configuration. """
    preset = PRESETS[run_key]
    apply_settings(cfg, CORTEX_POPS, preset['conns_frozen'], DURATION, T0_CALC)

    # Enable connection labels and pointer broadcasting for E-E fading
    if preset['fader_on']:
        cfg.includeParamsLabel = True
        cfg.cache_efficient = 0
        cfg.subnet_params['conns_split'] = {f'{pre}, {post}': 0.5 for pre, post in CONNS_EE}


# Simulation hooks retained for Stage 2 review
def get_batch_completion_files(child_key, parameters):
    """Declare existing result and raster filenames for HPC completion checks. """
    job_id = child_key.rsplit('_', 1)[1]
    postfix = f"{job_id}_seed_{parameters['seed_main']}"
    return [f'results/result_{postfix}.json', f'rasters/raster_{postfix}.png']


def modify_net_params(cfg, params):
    """Applied after netParams creation. """

    # Modify membrane mechanisms
    for v in cfg.mech_changes.values():
        secs_all = params.cellParams[v['pop']]['secs']
        if v['sec'] == 'all':
            secs = list(secs_all.values())
        else:
            secs = [secs_all[v['sec']]]
        for sec in secs:
            sec['mechs'][v['mech']][v['par']] *= v['mult']
            sec['mechs'][v['mech']][v['par']] += v['add']

    # Set target sections from json file
    with open(dirpath_inputs / 'target_sec_1.json', 'r') as fid:
        target_sec = json.load(fid)
    for cname, conn in params.connParams.items():
        pop_pre = conn['preConds'].get('pop', None)
        pop_post = conn['postConds'].get('pop', None)
        if (pop_pre is None) or (pop_post is None):
            raise ValueError(f'Pre or post pop is not specified for conn {cname}')
        conn['sec'] = None
        for ts_name, ts in target_sec.items():
            if (pop_pre in ts['pops_pre']) and (pop_post in ts['pops_post']):
                #print(f'Sec info: {cname} {ts_name}')
                conn['sec'] = ts['sec']
                break
        if conn['sec'] is None:
            raise ValueError(f'No target sec info found for conn {cname}')


def modify_net_params_2(cfg, params):
    """Applied after subnet netParams creation. """
    split = cfg.subnet_params.get('conns_split')
    if not split:
        return

    from syn_mech_relabel import _rule_kind_and_base_pops, _relabel_conn_synmech

    # Set distinct synMech labels for surrogate and recurrent inputs
    split_pairs = {tuple(pair.split(', ')) for pair in split}
    for cname, conn in params.connParams.items():
        kind, pops_pre_base, pops_post = _rule_kind_and_base_pops(conn)
        if kind is None:
            continue
        needs_split = any(
            (p_pre, p_post) in split_pairs
            for p_pre in pops_pre_base
            for p_post in pops_post
        )
        if needs_split:
            _relabel_conn_synmech(params, conn, kind)


def modify_network(sim):
    """Wire fading after network creation. """
    split = sim.cfg.subnet_params.get('conns_split')
    if not split:
        return

    from analysis.model_utils.net_utils import get_2pop_conns
    from conn_fader import ConnFader

    # Fader object
    fader = ConnFader(
        sim, T=sim.cfg.duration, dt=sim.cfg.dt
    )

    # Find recurrent/surrogate conns for positive/inverse modulation
    conns_pos, conns_neg = [], []
    for pair in split:
        pop_pre, pop_post = pair.split(', ')
        conns_pos_ = get_2pop_conns(sim, pop_pre, pop_post)   # recurrent conns
        conns_neg_ = get_2pop_conns(sim, pop_pre + 'frz', pop_post)   # surrogate inputs
        conns_pos += conns_pos_
        conns_neg += conns_neg_

    fader.add_conn_group(
        group_name='ee',
        conns_pos=conns_pos,
        conns_neg=conns_neg,
        pts=FADER_PTS
    )

    fader.create_modulators()
    fader.connect_modulators()
    fader.setup_recording(rec_dt=1)

    sim.ee_fader = fader


def post_run(sim, run_key):
    """Organize simulation results after saving. """
    import matplotlib.pyplot as plt
    from analysis.ou_tuning import sim_res_proc_utils as proc

    cfg = sim.cfg
    exp_name = cfg.simLabel

    # Metric calculation time interval in seconds
    t_limits = (cfg.t0_calc / 1000, cfg.duration / 1000)

    # Experiment sub-name
    exp_name_sub = gen_exp_name_sub(cfg, run_key)

    # Generate filename postfix with batch param values
    exp_id = exp_name.split('_')[-1]
    postfix = (f'{exp_id}_seed_{cfg.seed_main}')

    # Create subfolders to put the results
    dirpath_res = Path(cfg.saveFolder)
    dirpath_res_sub = dirpath_res / exp_name_sub
    os.makedirs(dirpath_res_sub, exist_ok=True)
    dirnames_sub = ['rasters', 'results', 'cfg', 'pkl', 'netpar',
                    'traces', 'wmod_figs', 'rvec_figs']
    for dirname in dirnames_sub:
        os.makedirs(dirpath_res_sub / dirname, exist_ok=True)

    # Move results to a subfolder
    data_info = [
        ('raster', 'png', 'rasters'),
        ('data', 'pkl', 'pkl'),
        ('cfg', 'json', 'cfg'),
        ('netParams', 'json', 'netpar')
    ]
    for di in data_info:
        data_name, ext, dirname_sub = di
        fpath_old = dirpath_res / f'{exp_name}_{data_name}.{ext}'
        fpath_new = dirpath_res_sub / dirname_sub / f'{data_name}_{postfix}.{ext}'
        if fpath_old.exists():
            fpath_old.rename(fpath_new)
        else:
            print('RESULT NOT FOUND: ', fpath_old)

    # Move traces to a subfolder
    trace_files = list(dirpath_res.glob(f'{exp_name}*_traces*.png'))
    for n, fpath_old in enumerate(trace_files):
        fpath_new = dirpath_res_sub / 'traces' / f'trace_{postfix}_{n}.png'
        fpath_old.rename(fpath_new)

    # Save rates, CVs, and voltage stats to a json file
    if cfg.need_run:
        res = {}
        res['timing'] = sim.timingData
        res |= proc.calc_rates_and_cvs(sim, t_limits, nspikes_min=3)
        if REC_TRACES:
            res |= proc.calc_v_stats(sim, t_limits, med_win=0.05)
        fpath_res = dirpath_res_sub / 'results' / f'result_{postfix}.json'
        with open(fpath_res, 'w') as fid:
            json.dump(res, fid, indent=4)

    # Plot weight modulation signals
    if cfg.subnet_params.get('conns_split') and cfg.need_run:
        #gathered = sim.ee_fader.gather_recs()
        sim.ee_fader.plot_recs()
        fpath_wmod = (dirpath_res_sub / 'wmod_figs' / f'wmod_{postfix}.png')
        plt.savefig(fpath_wmod, dpi=300)

    # Plot and save rate dynamics
    if PLOT_RATE_DYNAMICS:
        os.makedirs(dirpath_res_sub / 'rvec_figs', exist_ok=True)
        pop_groups = {'PYR': PYR_POPS, 'PV': PV_POPS, 'SOM': SOM_POPS,
                      'VIP': VIP_POPS, 'NGF': NGF_POPS}
        #pop_groups = {'THAL': THAL_POPS}
        colors = plt.rcParams['axes.prop_cycle'].by_key()['color']
        for pop_group_name, pops in pop_groups.items():

            pops = [p for p in pops if p in cfg.subnet_params['pops_active']]

            # Compute rate dynamics
            r_data = proc.calc_rate_dynamics(
                sim, t_limits=(1, None), tau_smooth=0.05, pops_used=pops)

            plt.figure(111); plt.clf()

            for n, pop in enumerate(pops):
                tt, rr = r_data[pop]
                r0 = cfg.target_rates[pop]
                col = colors[n % len(colors)]
                plt.plot(tt, rr, label=pop, color=col)
                plt.plot([tt[0], tt[-1]], [r0, r0], '--', color=col)

            plt.xlabel('Time')
            plt.ylabel('Firing rate')
            plt.legend(bbox_to_anchor=(1, 1))
            #plt.yscale('log')
            #plt.ylim(0.05, None)

            fname_out = f'{pop_group_name}_{postfix}.png'
            plt.savefig(dirpath_res_sub / 'rvec_figs' / fname_out,
                        bbox_inches='tight', dpi=300)


def final(sim):
    """Run optional diagnostics on the completed simulation. """
    if not DIAG or not sim.cfg.need_run:
        return

    import diagnostics as diag

    diag.count_conns(sim)
    diag.count_synmechs(sim)
    diag.count_netcons_neuron(sim)
    #diag.count_pointprocesses(sim)
    diag.report_min_delay(sim)
    #diag.conn_distance_percentiles(sim)

    # Count post-synaptic sections
    pops_pre = ['ITP4frz']
    pops_post = ['ITP4']
    sec_groups = {
        'soma': ['soma'],
        #'Adend': ['Adend1', 'Adend2', 'Adend3'],
        'Bdend': ['Bdend'],
        'Adend1': ['Adend1'],
        'Adend2': ['Adend2'],
        'Adend3': ['Adend3']
    }
    sec_counts = diag.count_conn_target_secs(
        sim, sec_groups, pops_pre, pops_post)
    if sim.rank == 0:
        print('Conn targets by sec group:', sec_counts)
        #diag.print_cell_nseg(sim, 'IT2')
