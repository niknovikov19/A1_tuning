"""Draw firing-rate and thalamic correction boxplots."""

import math
from pathlib import Path

from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from src.analysis.firing_rates import read_rates

from .style import AXIS_LABEL_SIZE, COLORS, GREEN, RED, TICK_LABEL_SIZE, box_style


VALUE_LABELS = {'rate': 'Rate, Hz', 'rate_error': 'Error, Hz'}


def plot_rate_table(
    path, runs, populations, value='rate_error', *, ax=None, figsize=None,
    horizontal=False, pop_colors=None, legend=True, zero_line=None, show_target=False,
    group_width=0.6, box_width=None, fill_alpha=0.45, reference_alpha=1,
    expected_windows=None, expected_seeds=None, missing_seeds=(),
):
    """Read a rate table and draw the requested runs and populations. """
    if value not in VALUE_LABELS:
        raise ValueError(f'value must be one of {tuple(VALUE_LABELS)}')
    run_ids = list(runs)
    populations = list(populations)
    for names, kind in ((run_ids, 'runs'), (populations, 'populations')):
        if not names or len(names) != len(set(names)):
            raise ValueError(f'{kind} must contain at least one name and no duplicates')

    # Read the selected samples and their targets from the supplied table
    show_target = show_target and value == 'rate'
    samples, targets = read_rates(
        Path(path), run_ids, populations, value, show_target, expected_windows, expected_seeds, missing_seeds,
    )
    return plot_rates(
        samples, runs if isinstance(runs, dict) else run_ids, populations, value,
        targets=targets, ax=ax, figsize=figsize, horizontal=horizontal, pop_colors=pop_colors,
        legend=legend, zero_line=zero_line, show_target=show_target, group_width=group_width,
        box_width=box_width, fill_alpha=fill_alpha, reference_alpha=reference_alpha,
    )


def plot_rates(
    samples, runs, populations, value='rate_error', *, targets=None, ax=None, figsize=None,
    horizontal=False, pop_colors=None, legend=True, zero_line=None, show_target=False,
    group_width=0.6, box_width=None, fill_alpha=0.45, reference_alpha=1,
):
    """Plot rates or signed rate errors in the requested run and population order. """
    if value not in VALUE_LABELS:
        raise ValueError(f'value must be one of {tuple(VALUE_LABELS)}')
    run_ids = list(runs)
    populations = list(populations)
    for names, kind in ((run_ids, 'runs'), (populations, 'populations')):
        if not names or len(names) != len(set(names)):
            raise ValueError(f'{kind} must contain at least one name and no duplicates')

    options = runs if isinstance(runs, dict) else {
        run: (run.replace('_', ' '), COLORS[i % len(COLORS)]) for i, run in enumerate(run_ids)
    }
    show_target = show_target and value == 'rate'

    # Lay out evenly spaced population groups and their reference marks
    count = len(populations)
    if ax is None:
        if figsize is None:
            figsize = (6, max(3, count * 0.3)) if horizontal else (max(5, count * 0.7), 3.6)
        _, ax = plt.subplots(figsize=figsize, constrained_layout=True)
    fig = ax.figure
    positions = range(count)
    step = group_width / len(run_ids)
    width = min(0.6, 0.8 * step) if box_width is None else box_width
    zero_line = (value == 'rate_error') if zero_line is None else zero_line
    if zero_line is True:
        draw_zero = ax.axvline if horizontal else ax.axhline
        draw_zero(0, color='black', linewidth=1, alpha=reference_alpha, zorder=0)
    if zero_line == 'grouped' or show_target:
        draw_marks = ax.vlines if horizontal else ax.hlines
        refs = [targets[pop] for pop in populations] if show_target else [0] * count
        half_width = min(0.45, group_width * 0.7)
        draw_marks(
            refs, [i - half_width for i in positions], [i + half_width for i in positions],
            color='black', linewidth=1.6, alpha=reference_alpha, zorder=0,
        )

    # Draw each box with the condition color or its population override
    handles = []
    for j, run in enumerate(run_ids):
        label, color = options[run]
        offset = (j - (len(run_ids) - 1) / 2) * step
        handles.append(Patch(**box_style(color, fill_alpha)['boxprops'], label=label))
        for i, pop in enumerate(populations):
            box_color = pop_colors.get(pop, color) if pop_colors is not None else color
            # Use measured rates for all box statistics
            observed = [value for value in samples[run, pop].values() if not math.isnan(value)]
            ax.boxplot(
                [observed],
                positions=[i + offset], widths=width, vert=not horizontal,
                manage_ticks=False, **box_style(box_color, fill_alpha),
            )

    # Apply shared label styling and preserve the requested population order
    if horizontal:
        ax.set_yticks(positions)
        ax.set_yticklabels(populations)
        ax.set_ylim(count - 0.5, -0.5)
        ax.set_xlabel(VALUE_LABELS[value], fontsize=AXIS_LABEL_SIZE)
    else:
        ax.set_xticks(positions)
        ax.set_xticklabels(populations, rotation=90)
        ax.set_xlim(-0.6, count - 0.4)
        ax.set_ylabel(VALUE_LABELS[value], fontsize=AXIS_LABEL_SIZE)
    ax.tick_params(labelsize=TICK_LABEL_SIZE)
    if isinstance(legend, dict):
        if legend.get('handlelength') == 0:
            handles = [Line2D([], [], linestyle='none', label=h.get_label()) for h in handles]
        ax.legend(handles=handles, **legend)
    elif legend and len(handles) > 1:
        ax.legend(handles=handles)
    return fig, ax


def plot_corrections(samples, medians, populations):
    """Plot per-trial controller output and population medians in Hz. """
    # Draw the individual corrections and overlay medians in the same units
    fig, ax = plt.subplots(figsize=(9, 3.4), constrained_layout=True)
    positions = range(len(populations))
    ax.axhline(0, color='0.65', linestyle='--', linewidth=1, zorder=0)
    style = box_style(GREEN, 0.45)
    ax.boxplot(samples, positions=positions, widths=0.25, manage_ticks=False,
               showfliers=False, **style)
    for pos, values, center in zip(positions, samples, medians):
        ax.scatter([pos] * len(values), values, color=GREEN, alpha=0.65, s=17, zorder=2)
        ax.hlines(center, pos - 0.25, pos + 0.25, color=RED, linewidth=2, zorder=4)

    ax.set_xticks(positions)
    ax.set_xticklabels(populations, rotation=90)
    ax.set_xlim(-0.5, len(populations) - 0.5)
    ax.set_ylabel('Controller output z (Hz)', fontsize=AXIS_LABEL_SIZE)
    ax.tick_params(labelsize=TICK_LABEL_SIZE)
    return fig, ax
