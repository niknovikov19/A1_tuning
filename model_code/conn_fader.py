"""Label split synapses and wire their complementary fading signals."""

import numpy as np

from .subnet_builder.netpar_utils import get_conn_pops_postsyn, get_conn_pops_presyn


def _as_list(value):
    """Read a population condition as a list. """
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _rule_kind_and_base_pops(conn):
    """Identify the branch and the original population names in a rule. """
    pops_pre = _as_list(conn['preConds'].get('pop'))
    pops_post = _as_list(conn['postConds'].get('pop'))
    if not pops_pre or not pops_post:
        return None, [], []

    # A connection rule belongs to a single branch
    if any(not isinstance(pop, str) for pop in pops_pre):
        raise ValueError(f'Non-string pre pop in rule: {conn}')
    pre_is_frz = [pop.endswith('frz') for pop in pops_pre]
    if all(pre_is_frz):
        return 'frz', [pop[:-3] for pop in pops_pre], pops_post
    if any(pre_is_frz):
        raise ValueError(
            f'Mixed recurrent/frozen pre pops in one conn rule are not supported: {pops_pre}'
        )
    return 'rec', pops_pre, pops_post


def _duplicate_synmech(params, label, branch):
    """Create or reuse the mechanism definition for a branch. """
    new_label = f'{label}_{branch}'
    if new_label not in params.synMechParams:
        params.synMechParams[new_label] = dict(params.synMechParams[label])
    return new_label


def _relabel_conn_synmech(params, conn, branch):
    """Assign the branch-specific labels while preserving mechanism order. """
    labels = conn['synMech']
    if isinstance(labels, str):
        conn['synMech'] = _duplicate_synmech(params, labels, branch)
    elif isinstance(labels, list):
        conn['synMech'] = [_duplicate_synmech(params, label, branch) for label in labels]
    else:
        raise TypeError(f'Unsupported synMech type: {type(labels)}')


def relabel_split_synapses(params, conns_split):
    """Give selected recurrent and surrogate rules distinct synapse labels. """
    if not conns_split:
        return

    # Match the original population pair even on the surrogate branch
    split_pairs = {tuple(pair.split(', ')) for pair in conns_split}
    for conn in params.connParams.values():
        branch, pops_pre, pops_post = _rule_kind_and_base_pops(conn)
        if branch is None:
            continue
        if any((pre, post) in split_pairs for pre in pops_pre for post in pops_post):
            _relabel_conn_synmech(params, conn, branch)



def _get_2pop_conns(params, pop_pre, pop_post):
    """Find all rule labels connecting one source population to one target. """
    return [
        label for label in params['connParams']
        if pop_pre in get_conn_pops_presyn(params, label)
        and pop_post in get_conn_pops_postsyn(params, label)
    ]


class ConnFader:
    """Drive recurrent and surrogate synapses with complementary signals. """

    def __init__(self, sim=None, T=10, dt=0.1):
        """Store the simulation and its modulation time grid. """
        self.sim = sim
        self.T = T
        self.dt = dt
        self.conn_groups = {}
        self.modulators = {}
        self.conn_mod_map = {}

    def add_conn_group(self, group_name, conns_pos, conns_neg, pts):
        """Register two sets of rule labels and their shared schedule. """
        self.conn_groups[group_name] = {
            'conns_pos': conns_pos,
            'conns_neg': conns_neg,
            'pts': pts,
        }

    def _generate_mod_signal(self, group_name, inv=False):
        """Interpolate the schedule or its clamped complement in NumPy. """
        tvec = np.arange(0, self.T, self.dt)
        pts = np.asarray(self.conn_groups[group_name]['pts'])
        zvec = np.interp(tvec, pts[:, 0], pts[:, 1])
        if inv:
            zvec = np.maximum(1 - zvec, 0)
        return tvec, zvec

    def _create_modulator(self, group_name, inv):
        """Play the branch signal and associate it with its rule labels. """
        from neuron import h

        # Host the modulator on the first local cell's soma
        cell = self.sim.net.cells[0]
        soma = cell.secs['soma']['hObj']
        hmod = h.SharedVar(soma(0.5))

        # Keep the mechanism and playback vectors alive for the simulation
        tvec, zvec = self._generate_mod_signal(group_name, inv)
        h_tvec = h.Vector(tvec)
        h_zvec = h.Vector(zvec)
        h_zvec.play(hmod._ref_z, h_tvec)
        mod_name = group_name + ('_neg' if inv else '_pos')
        self.modulators[mod_name] = {
            'hobj': hmod,
            'h_tvec': h_tvec,
            'h_zvec': h_zvec,
            'zvec': zvec,
        }

        # Associate each rule with a single modulator
        conn_group = self.conn_groups[group_name]
        conns = conn_group['conns_neg'] if inv else conn_group['conns_pos']
        for label in conns:
            if label in self.conn_mod_map:
                raise ValueError(f'Connection rule {label} already has a modulator')
            self.conn_mod_map[label] = mod_name

    def create_modulators(self):
        """Create both branch modulators for each group on this rank. """
        if not self.sim.net.cells:
            return

        for group_name in self.conn_groups:
            self._create_modulator(group_name, inv=False)
            self._create_modulator(group_name, inv=True)

    def connect_modulators(self):
        """Bind each matching local synapse to its branch modulator. """
        from neuron import h

        for cell in self.sim.net.cells:
            for conn in cell.conns:
                mod_name = self.conn_mod_map.get(conn.get('label'))
                if mod_name is None:
                    continue

                mod = self.modulators[mod_name]
                syn = conn['hObj'].syn()
                h.setpointer(mod['hobj']._ref_z_shared, 'pmod', syn)
                syn.use_pmod = 1
                syn.pmod0 = mod['zvec'][0]


def wire_fader(sim, conns_split, fader_pts):
    """Attach the fader after the split connections have been instantiated. """
    if not conns_split:
        return

    # Collect all cortical rule labels for each recurrent and surrogate pair
    params = sim.net.params
    par_dict = params if isinstance(params, dict) else vars(params)
    conns_pos, conns_neg = [], []
    for pair in conns_split:
        pop_pre, pop_post = pair.split(', ')
        conns_pos.extend(_get_2pop_conns(par_dict, pop_pre, pop_post))
        conns_neg.extend(_get_2pop_conns(par_dict, pop_pre + 'frz', pop_post))

    # A rule covering multiple population pairs only needs one binding
    fader = ConnFader(sim, T=sim.cfg.duration, dt=sim.cfg.dt)
    fader.add_conn_group(
        'ee', list(dict.fromkeys(conns_pos)), list(dict.fromkeys(conns_neg)), fader_pts,
    )
    fader.create_modulators()
    fader.connect_modulators()
    sim.ee_fader = fader
