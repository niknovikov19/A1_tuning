"""Define the modulated synaptic mechanisms used in the experiments."""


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
