"""Draw population rasters with contiguous rows for cells."""

from src.analysis.spike_traces import raster_points


def plot_spike_raster(ax, spikes, groups, window, *, colors, group_labels=()):
    """Draw a spike window and return the number of cell rows. """
    # Stack populations in the supplied order and center the requested group labels
    first_row = 0
    for label, pops in groups:
        group_start = first_row
        for pop in pops:
            times, rows = raster_points(spikes, pop, window)
            ax.scatter(
                times, rows + first_row, s=0.9, color=colors[pop],
                marker='.', linewidths=0,
            )
            first_row += spikes.get_pop_size(pop)
        if label in group_labels:
            center = (group_start + first_row - 1) / 2
            ax.annotate(
                label, (1, center), xycoords=ax.get_yaxis_transform(),
                xytext=(5, 0), textcoords='offset points', va='center', fontweight='bold',
            )
    return first_row
