"""Settings and deferred simulation hooks for thalamus experiments."""

import json
import os
from pathlib import Path

from ..apply_settings import DIRPATH_INPUTS, DIRPATH_REPO, apply_settings
from ..batch_params import N_SEEDS
from .presets import CTRL_PARAMS, FADE_POPS, PRESETS

FPATH_CORRECTIONS = DIRPATH_REPO / 'data' / 'current_corrections' / 'ibkg_ctrl_1.json'

# Historical switches used by deferred hooks
REC_TRACES = 0
PLOT_RATE_DYNAMICS = 0
DIAG = 0

dirpath_inputs = DIRPATH_INPUTS


def gen_exp_name_sub(cfg, run_key):
    """Build the historical FADE or CTRL output directory name. """
    preset = PRESETS[run_key]
    exp_label = preset['exp_label']
    t0, t1 = cfg.t0_calc / 1000, cfg.duration / 1000
    exp_name = f'exp_{exp_label}_nseed_{N_SEEDS}_t_{t0}_{t1}'
    if preset['ctrl_on']:
        par = cfg.ou_ctrl_params
        exp_name += (
            f'_kmu_{par["mu_gain"]}_ksigma_{float(par["sigma_gain"])}'
            f'_taur_{par["tau_rate_ctrl"]}_taum_{par["taum_ctrl"]}_tauu_{par["tauu_ctrl"]}'
            f'_tc0_{par["t0"]}_tlock_{par["tlock"]}'
            f'_ks_{par["ks_ctrl"]}_ku_{par["ku_ctrl"]}_epsm_{par["epsm_ctrl"]}'
        )
    if preset['use_ibkg_ctrl']:
        exp_name += '_ictrl'
    return exp_name + f'_wmult_{cfg.wmult}_ee_{cfg.EEGain}'


def apply_exp_cfg(cfg, run_key):
    """Apply a thalamus condition to a fresh configuration. """
    preset = PRESETS[run_key]
    pops = preset['pops']
    apply_settings(cfg, pops, preset['conns_frozen'], preset['duration'], preset['t0_calc'])

    # The long CTRL runs explicitly set the duration of the resting clamps
    if preset['family'] == 'CTRL':
        for clamp in cfg.IClamp.values():
            clamp['dur'] = cfg.duration
        cfg.plot_ctrl_traces = 0

    # Set up feedback with zero baseline OU mean and standard deviation
    if preset['ctrl_on']:
        cfg.cache_efficient = 0
        cfg.add_ou_current = 1
        cfg.ou_common = 0
        cfg.ou_noise_duration = cfg.duration
        cfg.ou_tau = 10
        cfg.ou_pop_inputs = {pop: {'ou_mean': 0, 'ou_std': 0} for pop in pops}
        cfg.ou_ctrl_params = {**CTRL_PARAMS, 'target_rates': cfg.target_rates}

    # Apply the exported median as a separate constant current per population
    if preset['use_ibkg_ctrl']:
        with FPATH_CORRECTIONS.open(encoding='utf-8') as stream:
            I_median = json.load(stream)['I_median']
        for pop in pops:
            correction = {'amp': I_median[pop], 'dur': cfg.duration}
            cfg.IClamp[pop] = [cfg.IClamp[pop], correction]


# Simulation hooks retained for Stage 2 review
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

    fader_pts = [(0, 0), (3000, 0), (5000, 1), (sim.cfg.duration, 1)]
    fader.add_conn_group(
        group_name='ee',
        conns_pos=conns_pos,
        conns_neg=conns_neg,
        pts=fader_pts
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
                    'traces', 'wmod_figs', 'rvec_figs',
                    'ctrl', 'ctrl_figs']
    for dirname in dirnames_sub:
        os.makedirs(dirpath_res_sub / dirname, exist_ok=True)

    # Move results to a subfolder
    data_info = [
        ('raster', 'png', 'rasters'),
        ('data', 'pkl', 'pkl'),
        ('cfg', 'json', 'cfg'),
        ('netParams', 'json', 'netpar'),
        ('ctrl', 'pkl', 'ctrl')
    ]
    for di in data_info:
        data_name, ext, dirname_sub = di
        fpath_old = dirpath_res / f'{exp_name}_{data_name}.{ext}'
        fpath_new = dirpath_res_sub / dirname_sub / f'{data_name}_{postfix}.{ext}'
        if fpath_old.exists():
            fpath_old.rename(fpath_new)
        else:
            print('RESULT NOT FOUND: ', fpath_old)

    # Move NetPyNE-generated traces to a subfolder
    trace_files = list(dirpath_res.glob(f'{exp_name}_traces*.png'))
    for fpath_old in trace_files:
        fpath_new = dirpath_res_sub / 'traces' / f'{fpath_old.stem}_{postfix}{fpath_old.suffix}'
        fpath_old.rename(fpath_new)

    # Move controller-related traces to a separate subfolder
    ctrl_trace_files = list(dirpath_res.glob(f'{exp_name}_ctrl_traces*.png'))
    for fpath_old in ctrl_trace_files:
        pop_name = fpath_old.stem.replace(f'{exp_name}_ctrl_traces_', '')
        fpath_new = dirpath_res_sub / 'ctrl_figs' / f'ctrl_{pop_name}_{postfix}{fpath_old.suffix}'
        fpath_old.rename(fpath_new)

    # Save rates, CVs, voltage stats, and timings to a json file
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
        pop_groups = {'THAL_E': FADE_POPS[:3], 'THAL_I': FADE_POPS[3:]}
        colors = plt.rcParams['axes.prop_cycle'].by_key()['color']
        for pop_group_name, pops in pop_groups.items():
            pops = [p for p in pops if p in cfg.subnet_params['pops_active']]
            if len(pops) == 0:
                continue

            # Compute rate dynamics
            r_data = proc.calc_rate_dynamics(
                sim, t_limits=(2, None), tau_smooth=0.2, pops_used=pops)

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
