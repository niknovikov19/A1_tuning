"""Reproduce the full A1 spike raster and firing-rate traces."""

import argparse
from pathlib import Path

from matplotlib import pyplot as plt

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.sim_data_analyzer.spike_data import SpikeData
from src.analysis.spike_traces import population_rates
from src.plotting.firing_rate_traces import plot_rate_groups
from src.plotting.spike_rasters import plot_spike_raster
from src.plotting.style import BLUE, COLORS, FULL_A1_POP_COLORS, NGF_POPS, PV_POPS, SOM_POPS


ROOT = Path(__file__).resolve().parents[2]
SPIKES_PATH = ROOT / 'data' / 'full_a1' / 'exp_ee_fading_corrected_20s_3seeds' / 'spikes_seed_1000.npz'
OUTPUT_DIR = ROOT / 'demo_outputs' / 'spike_traces'
WINDOWS = ((6, 7.5), (13, 14.5))
FADE_S = (8, 10)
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
EXC_POPS = ('IT2', 'IT3', 'ITP4', 'ITS4', 'IT5A', 'CT5A', 'IT5B', 'CT5B', 'PT5B', 'IT6', 'CT6')
THAL_TRACE_POPS = ('TC', 'HTC', 'TCM', 'TI', 'IRE', 'TIM', 'IREM')


def label_window(ax, window):
    """Label the endpoints inside the horizontal span of each panel. """
    ax.set_xticks(window, [f'{end:g}' for end in window])
    left_label, right_label = ax.get_xticklabels()
    left_label.set_ha('left')
    right_label.set_ha('right')
    ax.set_xlim(*window)
    ax.set_xlabel('Time (s)')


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


def _draw_rate_groups(spikes, groups, height_ratios, *, height):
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


def fig_s3(spikes=None):
    """Draw the cortical excitatory and thalamic rate traces. """
    cortical_offsets = [i * -2.65 for i in range(len(EXC_POPS))]
    thalamic_offsets = (0, -7.5, -24.5, -36.5, -49, -58, -66)
    groups = (
        (EXC_POPS, cortical_offsets, (-28.5, 1.7), 1),
        (THAL_TRACE_POPS, thalamic_offsets, (-74, 8.3), 5),
    )
    return _draw_rate_groups(spikes, groups, (1.8, 1), height=9.8)


def fig_s4(spikes=None):
    """Draw the cortical inhibitory rate traces. """
    pv_vip = PV_POPS + ('VIP2', 'VIP3')
    ngf_som = NGF_POPS + SOM_POPS
    groups = (
        (pv_vip, range(0, -20 * len(pv_vip), -20), (-155, 44), 10),
        (ngf_som, range(0, -10 * len(ngf_som), -10), (-128, 11), 5),
    )
    return _draw_rate_groups(spikes, groups, (0.62, 1), height=11)


def main():
    """Render the requested panel or all four PNGs under demo_outputs. """
    panels = {'fig6b': fig6b, 'fig6c': fig6c, 'fig_s3': fig_s3, 'fig_s4': fig_s4}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panel', nargs='?', choices=tuple(panels))
    args = parser.parse_args()
    selected = (args.panel,) if args.panel else panels

    spikes = SpikeData.load(SPIKES_PATH)
    pooled = spikes.combine() if any(name != 'fig6b' for name in selected) else None
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in selected:
        fig, _ = panels[name](spikes if name == 'fig6b' else pooled)
        path = OUTPUT_DIR / f'{name}.png'
        fig.savefig(path, dpi=180)
        print(path)
        plt.close(fig)


if __name__ == '__main__':
    main()
