"""Label recurrent and surrogate synapses for connection fading."""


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
