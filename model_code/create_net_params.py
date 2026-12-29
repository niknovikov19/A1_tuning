"""Define the stimuli and modulated synaptic mechanisms used in the experiments."""


def add_modulated_synapses(cfg, netParams):
    """Populate NetParams with the source model's receptor definitions. """
    syn_mech = 'MyExp2SynBBModulated'
    syn_mech_nmda = 'MyExp2SynNMDABBModulated'

    # Keep the source model's receptor kinetics and reversal potentials
    syn = netParams.synMechParams
    syn['NMDA'] = {'mod': syn_mech_nmda, 'tau1NMDA': 15, 'tau2NMDA': 150, 'e': 0}
    syn['AMPA'] = {'mod': syn_mech, 'tau1': 0.05, 'tau2': 5.3 * cfg.AMPATau2Factor, 'e': 0}
    syn['GABABThal'] = {**cfg.GABABThal, 'mod': syn_mech}
    syn['GABABCtx'] = {**cfg.GABABCtx, 'mod': syn_mech}
    syn['GABAA'] = {'mod': syn_mech, 'tau1': 0.07, 'tau2': 18.2, 'e': -80}
    syn['GABAA_VIP'] = {'mod': syn_mech, 'tau1': 0.3, 'tau2': 6.4, 'e': -80}
    syn['GABAASlow'] = {'mod': syn_mech, 'tau1': 2, 'tau2': 100, 'e': -80}
    syn['GABAASlowSlow'] = {'mod': syn_mech, 'tau1': 200, 'tau2': 400, 'e': -80}


def add_iclamp_stimuli(cfg, netParams):
    """Add the configured constant-current clamps in preset order. """
    if not getattr(cfg, 'addIClamp', False):
        return

    # Create a separate source and target for each clamp
    idx = 0
    for pop, entries in cfg.IClamp.items():
        if not isinstance(entries, list):
            entries = [entries]
        for entry in entries:
            src = f'IClamp{idx}'
            netParams.stimSourceParams[src] = {
                'type': 'IClamp',
                'delay': entry.get('delay', 0),
                'dur': entry.get('dur', 1000000),
                'amp': entry['amp'],
            }
            netParams.stimTargetParams[f'{src}_{pop}'] = {
                'source': src,
                'conds': {'pop': pop},
                'sec': entry.get('sec', 'soma'),
                'loc': entry.get('loc', 0.5),
            }
            idx += 1


def add_controlled_ou_stimuli(cfg, netParams):
    """Add the zero-baseline current actuators used in Fig. 5D. """
    if not getattr(cfg, 'add_ou_current', False):
        return
    ctrl_par = getattr(cfg, 'ou_ctrl_params', None)
    if ctrl_par is None:
        return

    # Validate all baselines before changing NetParams
    if ctrl_par['sigma_gain'] != 0:
        raise ValueError('Controlled OU stimuli require sigma_gain=0')
    for pop, inputs in cfg.ou_pop_inputs.items():
        if inputs['ou_mean'] != 0 or inputs['ou_std'] != 0:
            raise ValueError(f'Controlled OU stimulus for {pop} requires ou_mean=0 and ou_std=0')

    # Configure the per-population current actuators for feedback
    netParams.NoiseOUParams = {}
    for pop in cfg.ou_pop_inputs:
        netParams.NoiseOUParams[pop] = {'mean': 0, 'sigma': 0}
        src = f'NoiseOU_source_{pop}'
        netParams.stimSourceParams[src] = {
            'type': 'NoiseIClampControlled2',
            'mu0': 0,
            'sigma0': 0,
            'mu_gain': ctrl_par['mu_gain'],
            'sigma_gain': ctrl_par['sigma_gain'],
            'noise': 0,
        }
        netParams.stimTargetParams[f'NoiseOU_target_{pop}'] = {
            'source': src,
            'conds': {'pop': pop},
            'sec': getattr(cfg, 'ou_sec', 'soma'),
            'loc': 0.5,
        }
