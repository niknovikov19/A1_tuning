"""Draw grouped firing-rate traces on shared target-relative scales."""

from matplotlib import pyplot as plt


def plot_rate_groups(
    rates_by_pop, targets, groups, height_ratios, *, height, highlight, time_ticks, time_limits, colors,
):
    """Draw two groups of rate traces using the supplied offsets and time limits. """
    fig, axes = plt.subplots(
        2, 1, sharex=True, figsize=(9, height),
        gridspec_kw=dict(height_ratios=height_ratios),
    )
    fig.subplots_adjust(left=0.085, right=0.905, bottom=0.07, top=0.985, hspace=0.06)
    for ax, (pops, offsets, limits, scale) in zip(axes, groups):
        # Draw rates relative to target at each display offset
        ax.axvspan(*highlight, color='#eae5da', zorder=0)
        y_transform = ax.get_yaxis_transform()
        for i, (pop, offset) in enumerate(zip(pops, offsets)):
            times, rates = rates_by_pop[pop]
            target = targets[pop]
            color = colors[i % len(colors)]
            ax.axhline(offset, color=color, linestyle='--', linewidth=0.65, alpha=0.75)
            ax.plot(times, rates - target + offset, color=color, linewidth=0.85)
            ax.text(-0.016, offset, pop, transform=y_transform, ha='right', va='center')
            ax.plot((1, 1.024), (offset, offset), transform=y_transform,
                    color=color, linewidth=0.9, clip_on=False)
            ax.text(1.029, offset, f'{target:g} Hz', color=color, transform=y_transform, va='center')

        # Use one physical rate scale for all traces on the axis
        bottom = limits[0] + 0.1 * scale
        ax.plot((1.029, 1.029), (bottom, bottom + scale), color='black',
                transform=y_transform, linewidth=1.6, solid_capstyle='butt', clip_on=False)
        ax.text(1.043, bottom + scale / 2, f'{scale:g} Hz', transform=y_transform, va='center')
        ax.set_ylim(*limits)
        ax.set_yticks([])
        for side in ('top', 'left', 'right'):
            ax.spines[side].set_visible(False)

    axes[0].spines['bottom'].set_visible(False)
    axes[0].tick_params(axis='x', bottom=False)
    axes[-1].set_xticks(time_ticks)
    axes[-1].set_xlim(*time_limits)
    axes[-1].set_xlabel('Time (s)')
    return fig, axes
