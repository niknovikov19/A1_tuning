N_SEEDS = 15


def get_batch_params():
    """Return the experiment seeds for batch selection. """
    params = {
        'seed_main': list(range(1000, 1000 + N_SEEDS)),
    }
    return params


def post_update(cfg):
    """Derive seeds after applying the selected batch parameter. """

    # Derive the simulation and subnet seeds
    cfg.seeds['stim'] = cfg.seed_main
    cfg.seeds['conn'] = cfg.seed_main * 2
    cfg.subnet_params['global_seed'] = cfg.seed_main * 3

    # Preserve active population order for background inputs
    for n, pop in enumerate(cfg.bkg_spike_inputs):
        cfg.bkg_spike_inputs[pop]['exc']['seed'] = (
            cfg.seeds['stim'] + 10000 + n
        )
        cfg.bkg_spike_inputs[pop]['inh']['seed'] = (
            cfg.seeds['stim'] + 20000 + n
        )

