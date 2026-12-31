"""Reproduce the Full A1 rate comparison, raster and firing-rate trace in Figure 6."""

from matplotlib import pyplot as plt

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.sim_data_analyzer.spike_data import SpikeData
from src.analysis.spike_traces import population_rates
from src.plotting.boxplots import plot_rate_table
from src.plotting.spike_rasters import plot_spike_raster
from src.plotting.style import BLUE, FULL_A1_POP_COLORS, NGF_POPS, PV_POPS, SOM_POPS, THAL_POPS, VIP_POPS

from ._boxplots import PAPER_SEEDS
from ._cli import DATA, run_panels, save_figure
from ._full_a1_spikes import SPIKES_PATH, WINDOWS


RASTER_GROUPS = (
    ('L1', ('NGF1',)),
    ('L2', ('IT2', 'PV2', 'SOM2', 'VIP2', 'NGF2')),
    ('L3', ('IT3', 'PV3', 'SOM3', 'VIP3', 'NGF3')),
    ('L4', ('ITP4', 'ITS4', 'PV4', 'SOM4', 'VIP4', 'NGF4')),
    ('L5A', ('IT5A', 'CT5A', 'PV5A', 'SOM5A', 'VIP5A', 'NGF5A')),
    ('L5B', ('IT5B', 'CT5B', 'PT5B', 'PV5B', 'SOM5B', 'VIP5B', 'NGF5B')),
    ('L6', ('IT6', 'CT6', 'PV6', 'SOM6', 'VIP6', 'NGF6')),
    ('Thal', ('IRE', 'TC', 'HTC', 'TI', 'IREM', 'TCM', 'TIM')),
)


def label_window(ax, window):
    """Label the endpoints inside the horizontal span of each panel. """
    ax.set_xticks(window, [f'{end:g}' for end in window])
    left_label, right_label = ax.get_xticklabels()
    left_label.set_ha('left')
    right_label.set_ha('right')
    ax.set_xlim(*window)
    ax.set_xlabel('Time (s)')


def fig6a(filename=None):
    """Reproduce the six horizontal groups from the corrected full A1 run. """
    run = 'exp_ee_fading_corrected_20s_15seeds'
    pyramids = ('IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'CT5A', 'IT5B', 'CT5B', 'PT5B', 'IT6', 'CT6')
    vip = VIP_POPS[:2]
    groups = (pyramids, PV_POPS, vip, SOM_POPS, NGF_POPS, THAL_POPS)
    scales = (
        ((-0.95, 0.76), (-0.8, 0)),
        ((-6, 15), (0, 10)),
        ((-1.4, 11.2), (0, 8)),
        ((-4.8, 5.8), (0, 5)),
        ((-0.53, 0.88), (0, 0.8)),
        ((-13.2, 33), (0, 25)),
    )
    # Arrange the independent rate scales in the two columns of the manuscript
    fig = plt.figure(figsize=(5.5, 8), constrained_layout=True)
    grid = fig.add_gridspec(1, 2, wspace=0.12)
    left = grid[0, 0].subgridspec(3, 1, height_ratios=(11, 6, 2), hspace=0.18)
    right = grid[0, 1].subgridspec(3, 1, height_ratios=(6, 7, 7), hspace=0.18)
    axes = tuple(fig.add_subplot(cell) for cell in (*left, *right))
    for ax, populations, (limits, ticks) in zip(axes, groups, scales):
        plot_rate_table(
            DATA / 'full_a1' / 'firing_rates.csv', runs=[run], populations=populations, ax=ax,
            horizontal=True, pop_colors=FULL_A1_POP_COLORS, legend=False, zero_line=True,
            box_width=0.7, fill_alpha=0.85, reference_alpha=0.7,
            expected_windows={run: (15, 20)}, expected_seeds=PAPER_SEEDS,
        )
        ax.set_xticks(ticks)
        ax.set_xlim(limits)
        ax.set_xlabel('')
        ax.grid(axis='x', alpha=0.25)
    fig.suptitle('Deviation from target rate, Hz', fontweight='bold')
    if filename is not None:
        save_figure(fig, filename)
    return fig, axes


def fig6b(spikes=None):
    """Draw the two spike raster windows from the same cell ordering. """
    if spikes is None:
        spikes = SpikeData.load(SPIKES_PATH)
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8, 5.9))
    fig.subplots_adjust(left=0.06, right=0.92, bottom=0.11, top=0.92, wspace=0.05)
    for ax, window, title in zip(axes, WINDOWS, ('E-E surrogate', 'E-E recurrent')):
        labels = [label for label, _ in RASTER_GROUPS if label != 'L1'] if ax is axes[1] else ()
        row_count = plot_spike_raster(ax, spikes, RASTER_GROUPS, window,
                                      colors=FULL_A1_POP_COLORS, group_labels=labels)
        label_window(ax, window)
        ax.set_yticks([])
        ax.set_title(title, fontweight='bold')
    axes[0].set_ylim(row_count - 0.5, -0.5)
    fig.text(0.49, 0.936, '...fade...', ha='center', fontsize=10)
    return fig, axes


def fig6c(spikes=None):
    """Draw IT3 firing rates in the same windows as the raster. """
    if spikes is None:
        spikes = SpikeData.load(SPIKES_PATH)
    target = read_targets(TARGET_CSV)['IT3']
    pooled = spikes if spikes.combine_mode else spikes.combine()
    times, rates = population_rates(pooled, ('IT3',))['IT3']
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8, 2))
    fig.subplots_adjust(left=0.06, right=0.92, bottom=0.25, top=0.92, wspace=0.05)
    for ax, window in zip(axes, WINDOWS):
        # Both axes display the same filtered series with different limits
        ax.plot(times, rates, color=BLUE, linewidth=1.2)
        ax.axhline(target, color='black', linestyle='--', linewidth=0.8)
        ax.text(0.96, 0.91, 'IT3', transform=ax.transAxes, ha='right', va='top', fontweight='bold')
        label_window(ax, window)
        ax.set_ylim(0, 4)
    axes[0].set_ylabel('Rate')
    axes[0].tick_params(axis='y', left=False, labelleft=False)
    axes[1].set_yticks([0, target], ['0 Hz', f'{target:g} Hz'])
    axes[1].tick_params(axis='y', left=False, labelleft=False, labelright=True, length=0)
    return fig, axes


PANELS = {'fig6a': fig6a, 'fig6b': fig6b, 'fig6c': fig6c}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
