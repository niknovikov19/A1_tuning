"""Connect the Fig. 5D population rate controller and collect its output."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ControllerSpec:
    mech_name: str
    param_map: tuple


RATE_CONTROLLER2 = ControllerSpec(
    mech_name='RateController2',
    param_map=(
        ('tau', 'tau_rate_ctrl'),
        ('taum', 'taum_ctrl'),
        ('tauu', 'tauu_ctrl'),
        ('r0', 'target_rates'),
        ('ks', 'ks_ctrl'),
        ('ku', 'ku_ctrl'),
        ('epsm', 'epsm_ctrl'),
        ('z0', 'z0'),
        ('t0', 't0'),
        ('tlock', 'tlock'),
    ),
)


def get_controller_spec(ctrl_par):
    """Validate the configured controller mechanism. """
    mech_name = ctrl_par.get('controller_mod')
    if mech_name != RATE_CONTROLLER2.mech_name:
        raise ValueError(f'Expected controller_mod=RateController2, got {mech_name!r}')
    return RATE_CONTROLLER2


def empty_ctrl_dict():
    """Return the controller record for a rank without local cells. """
    return {'ctrl_mech': None, 'ctrl_name': None, 'netcon_list': [], 'r0': None, 'zvec': None}


def ctrl_cfg_value(ctrl_par, cfg_name, pop_name):
    """Read a controller parameter or the target rate for this population. """
    val = ctrl_par[cfg_name]
    return val[pop_name] if cfg_name == 'target_rates' else val


def apply_ctrl_params(ctrl, spec, ctrl_par, pop_name):
    """Apply the configured parameters to the controller. """
    for mech_par, cfg_name in spec.param_map:
        setattr(ctrl, mech_par, ctrl_cfg_value(ctrl_par, cfg_name, pop_name))


def _get_local_cells(sim, pop_name):
    """Return this rank's cells in the population. """
    return [cell for cell in sim.net.cells if cell.tags['pop'] == pop_name]


def _get_all_gids(sim, pop_name):
    """Collect the population GIDs from all ranks. """
    local_gids = list(sim.net.pops[pop_name].cellGids)
    rank_gids = sim.pc.py_allgather(local_gids)
    return [gid for gids in rank_gids for gid in gids]


def record_ctrl_traces(ctrl):
    """Record the correction signal used for the current export. """
    from neuron import h

    zvec = h.Vector()
    zvec.record(ctrl._ref_z)
    return zvec


def make_rate_controller(sim, pop_name):
    """Create one controller on each rank with cells in the population. """
    # Every rank participates in the population GID exchange
    local_cells = _get_local_cells(sim, pop_name)
    gids = _get_all_gids(sim, pop_name)
    ctrl_par = sim.cfg.ou_ctrl_params
    spec = get_controller_spec(ctrl_par)
    if not local_cells:
        return empty_ctrl_dict()

    from neuron import h

    # Host the controller at the first local soma
    ctrl_ctor = getattr(h, spec.mech_name, None)
    if ctrl_ctor is None:
        raise AttributeError(f'NEURON mechanism {spec.mech_name} is unavailable. Compile the MOD files first.')
    soma = local_cells[0].secs['soma']['hObj']
    ctrl = ctrl_ctor(soma(0.5))
    apply_ctrl_params(ctrl, spec, ctrl_par, pop_name)

    # Give every spike source equal weight in the population rate estimate
    netcon_list = []
    weight = 1 / len(gids)
    for gid in gids:
        nc_in = sim.pc.gid_connect(gid, ctrl)
        nc_in.weight[0] = weight
        nc_in.delay = 1
        netcon_list.append(nc_in)

    return {
        'ctrl_mech': ctrl,
        'ctrl_name': spec.mech_name,
        'netcon_list': netcon_list,
        'r0': ctrl.r0,
        'zvec': record_ctrl_traces(ctrl),
    }


def _decimate(vec, stride):
    """Convert a sampled NEURON vector to a plain Python list. """
    if vec is None:
        return None
    return [vec.x[i] for i in range(0, int(vec.size()), stride)] or None


def _get_ctrl_for_gather(ctrl_dict):
    """Pack this rank's controller metadata and sampled traces. """
    return {
        pop: {'ctrl_name': record['ctrl_name'], 'r0': record['r0'], 'zvec': _decimate(record['zvec'], 500)}
        for pop, record in ctrl_dict.items()
    }


def gather_ctrl_data(sim, ctrl_dict):
    """Gather the first nonempty correction trace per population. """
    if ctrl_dict is None:
        return None

    # Controllers on different ranks receive the same global spike input
    rank_ctrl_dicts = sim.pc.py_allgather(_get_ctrl_for_gather(ctrl_dict))
    ctrl_dict_all = {}
    for rank_ctrl_dict in rank_ctrl_dicts:
        for pop, record in rank_ctrl_dict.items():
            previous = ctrl_dict_all.get(pop)
            if previous is None or (not previous['zvec'] and (record['zvec'] or previous['ctrl_name'] is None)):
                ctrl_dict_all[pop] = record
    return ctrl_dict_all
