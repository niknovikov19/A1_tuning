"""Connect population rate controllers to the existing controlled currents."""

from .rate_ctrl import make_rate_controller


def add_noise_iclamp_ctrl(sim):
    """Bind the controlled currents to their population feedback signal. """
    from neuron import h

    # Create controllers in the same population order on every rank
    ctrl_dict = {}
    for pop_name in sim.net.pops:
        if pop_name in sim.net.params.NoiseOUParams:
            ctrl_dict[pop_name] = make_rate_controller(sim, pop_name)

    # Bind each local actuator to the live output of its population controller
    for cell in sim.net.cells:
        pop_name = cell.tags['pop']
        if pop_name not in ctrl_dict:
            continue
        ctrl = ctrl_dict[pop_name]['ctrl_mech']
        target_label = f'NoiseOU_target_{pop_name}'
        for stim in cell.stims:
            if stim['label'] == target_label:
                h.setpointer(ctrl._ref_z, 'pctrl', stim['hObj'])

    return ctrl_dict
