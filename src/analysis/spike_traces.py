"""Prepare spike raster coordinates and population rates for plotting."""

import numpy as np

from src.analysis.sim_data_analyzer.data_proc_utils import calc_net_rate_dynamics


BIN_S = 0.005


def raster_points(spikes, pop_name, time_range_s):
    """Return spike times and zero-based cell rows for an inclusive window. """
    start, end = time_range_s
    trains = spikes.get_pop_spikes(pop_name)
    order = np.argsort(spikes.get_pop_cell_gids(pop_name))

    # Keep row positions for silent cells and retain only spikes in the window
    visible = [trains[i][(start <= trains[i]) & (trains[i] <= end)] for i in order]
    rows = np.repeat(np.arange(len(visible)), [len(train) for train in visible])
    return np.concatenate(visible), rows


def population_rates(pooled, pop_names, *, smooth=True):
    """Return full-recording times and per-cell rates for selected populations. """
    ncells = {pop: pooled.get_pop_size(pop) for pop in pop_names}
    return calc_net_rate_dynamics(
        pooled.get_net_spikes(pop_names),
        time_range=(0, pooled.metadata['tmax']),
        dt_bin=BIN_S,
        tau_smooth=BIN_S if smooth else None,
        ncells=ncells,
    )
