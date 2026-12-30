"""Read controller trace CSVs and plot recorded population time courses."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ('time_ms', 'e', 'm', 'u', 'z')
LABELS = (
    'Error\n$e$ (Hz)',
    'Slow error\n$m$ (Hz)',
    'Fast feedback\n$u$ (Hz)',
    'Controller output\n$z$ (Hz)',
)


def read_controller_trace(path):
    """Read a population CSV into times and four signal columns. """
    with Path(path).open(encoding='utf-8', newline='') as stream:
        reader = csv.reader(stream)
        if tuple(next(reader, ())) != COLUMNS:
            raise ValueError(f'{path}: expected header {",".join(COLUMNS)}')
        rows = [tuple(map(float, row)) for row in reader]
    if not rows or any(len(row) != len(COLUMNS) for row in rows):
        raise ValueError(f'{path}: expected nonempty rows with {len(COLUMNS)} values')
    time_ms, error, slow, fast, output = zip(*rows)
    return time_ms, (error, slow, fast, output)


def plot_controller_traces(data_dir, populations, *, onset_s, lock_s, end_s, colors=None):
    """Plot four recorded fields for the selected populations. """
    data_dir = Path(data_dir)
    fig, axes = plt.subplots(4, 1, sharex=True, figsize=(12, 9))

    # Draw the recorded samples and end the two inactive traces at lock
    for pop in populations:
        time_ms, signals = read_controller_trace(data_dir / f'{pop}.csv')
        time_s = [time / 1000 for time in time_ms]
        n_active = sum(time <= lock_s for time in time_s)
        color = colors[pop] if colors is not None else None
        for index, (ax, values) in enumerate(zip(axes, signals)):
            stop = n_active if index in (1, 2) else len(time_s)
            ax.plot(time_s[:stop], values[:stop], label=pop, color=color, linewidth=1)

    # Mark onset and lock on each panel and shade the locked interval
    for index, (ax, label) in enumerate(zip(axes, LABELS)):
        ax.axhline(0, xmax=lock_s / end_s if index in (1, 2) else 1,
                   color='0.65', linewidth=0.7, zorder=0)
        ax.axvspan(lock_s, end_s, color='0.93', linewidth=0, zorder=-1)
        ax.axvline(onset_s, color='0.35', linestyle='--', linewidth=0.8)
        ax.axvline(lock_s, color='0.35', linestyle=':', linewidth=0.8)
        ax.set_ylabel(label)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.text(-0.12, 0.92, 'ABCD'[index], transform=ax.transAxes,
                ha='left', va='top', fontsize=18, fontweight='bold')
        if index in (1, 2):
            ax.text((lock_s + end_s) / 2, 0.5, 'Inactive after lock',
                    transform=ax.get_xaxis_transform(), ha='center', va='center', color='0.4')

    axes[-1].set(xlim=(0, end_s), xlabel='Time (s)')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower right', ncol=len(labels),
               frameon=False, bbox_to_anchor=(0.99, 0.015))
    fig.subplots_adjust(left=0.115, right=0.975, bottom=0.105, top=0.92, hspace=0.17)
    return fig, axes
