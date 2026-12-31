"""Share the Full A1 spike source and the layout of its rate supplements."""

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.sim_data_analyzer.spike_data import SpikeData
from src.analysis.spike_traces import population_rates
from src.plotting.firing_rate_traces import plot_rate_groups
from src.plotting.style import COLORS

from ._cli import DATA


SPIKES_PATH = DATA / 'full_a1' / 'exp_ee_fading_corrected_20s_3seeds' / 'spikes_seed_1000.npz'
WINDOWS = ((6, 7.5), (13, 14.5))
FADE_S = (8, 10)


def draw_rate_groups(spikes, groups, height_ratios, *, height):
    """Load and calculate the population rates for a supplementary panel. """
    if spikes is None:
        spikes = SpikeData.load(SPIKES_PATH)
    targets = read_targets(TARGET_CSV)
    pooled = spikes if spikes.combine_mode else spikes.combine()
    pop_names = [pop for pops, _, _, _ in groups for pop in pops]
    rates_by_pop = population_rates(pooled, pop_names)
    return plot_rate_groups(
        rates_by_pop, targets, groups, height_ratios, height=height, highlight=FADE_S,
        time_ticks=range(6, 15), time_limits=(WINDOWS[0][0], WINDOWS[1][1]), colors=COLORS,
    )
