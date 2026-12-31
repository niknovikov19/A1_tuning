"""Draw firing-rate and thalamic correction boxplots."""

import argparse
import csv
import math
from pathlib import Path
from statistics import median

from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from src.analysis.batch_json import field, number, read_object
from src.analysis.plot_style import AXIS_LABEL_SIZE, COLORS, GREEN, RED, TICK_LABEL_SIZE, box_style


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / 'demo_outputs' / 'boxplots'
TABLE_PATHS = {
    f'{circuit}.csv': ROOT / 'data' / circuit / 'firing_rates.csv'
    for circuit in ('cortex', 'thalamus', 'full_a1')
}
NUMERIC_FIELDS = ('t_start', 't_end', 'rate', 'target_rate', 'rate_error')
RATE_FIELDS = ('run', 'seed', 'pop_name') + NUMERIC_FIELDS
VALUE_LABELS = {'rate': 'Rate, Hz', 'rate_error': 'Error, Hz'}


def _read_rates(
    path, runs, populations, value, show_target, expected_windows, expected_seeds, missing_seeds,
):
    """Read selected observations and validate their seed, window and target data. """
    samples = {(run, pop): {} for run in runs for pop in populations}
    targets = {}
    seen_runs = set()
    windows = dict(expected_windows or {})
    expected_seeds = None if expected_seeds is None else set(expected_seeds)
    missing_seeds = set(missing_seeds)
    if missing_seeds and (expected_seeds is None or not missing_seeds.issubset(expected_seeds)):
        raise ValueError('missing_seeds must be a subset of expected_seeds')

    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        missing = set(RATE_FIELDS).difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f'{path}: missing columns {", ".join(sorted(missing))}')

        # Index selected rows by run, population and seed
        for row in reader:
            run, pop = row['run'], row['pop_name']
            if run not in runs:
                continue
            seen_runs.add(run)
            if (run, pop) not in samples:
                continue
            context = f'{path}:{reader.line_num} ({run}, {pop})'
            try:
                seed = int(row['seed'])
                numbers = {field: float(row[field]) for field in NUMERIC_FIELDS}
            except (TypeError, ValueError) as exc:
                raise ValueError(f'{context}: invalid seed or numeric field ({exc})') from exc
            for field, number in numbers.items():
                if not math.isfinite(number):
                    raise ValueError(f'{context}: {field} must be finite')

            # Check the sample window and target before recording the value
            window = (numbers['t_start'], numbers['t_end'])
            if window[0] >= window[1]:
                raise ValueError(f'{context}: t_start must be earlier than t_end')
            expected = windows.setdefault(run, window)
            if window != expected:
                raise ValueError(f'{context}: unexpected window {window} s, expected {expected} s')
            group = samples[run, pop]
            if seed in group:
                raise ValueError(f'{context}: duplicate observation for seed {seed}')
            group[seed] = numbers[value]
            if show_target:
                target = numbers['target_rate']
                if target != targets.setdefault(pop, target):
                    raise ValueError(f'{context}: inconsistent target_rate for {pop}')

    # Report missing series and enforce manuscript seeds when specified
    unknown = set(runs).difference(seen_runs)
    if unknown:
        raise ValueError(f'{path}: unknown runs {", ".join(sorted(unknown))}')
    for (run, pop), group in samples.items():
        if not group:
            raise ValueError(f'{path}: no observations for population {pop} in run {run}')
        if expected_seeds is None:
            continue
        missing = expected_seeds.difference(group)
        extra = group.keys() - expected_seeds
        if missing != missing_seeds or extra:
            raise ValueError(
                f'{path}: unexpected seeds for {run}, {pop} '
                f'(missing {sorted(missing)}, expected missing {sorted(missing_seeds)}, '
                f'extra {sorted(extra)})'
            )
        group.update(dict.fromkeys(missing, math.nan))
    return samples, targets


def save_figure(fig, filename):
    """Save a figure under demo_outputs/boxplots and return its path. """
    name = Path(filename)
    if name.parent != Path('.') or name.suffix.lower() != '.png':
        raise ValueError('filename must be a PNG basename under demo_outputs/boxplots')
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    fig.savefig(path, dpi=180)
    return path


def plot_rates(
    table, runs, populations, value='rate_error', *, ax=None, figsize=None, filename=None,
    horizontal=False, pop_colors=None, legend=True, zero_line=None, show_target=False,
    group_width=0.6, box_width=None, fill_alpha=0.45, reference_alpha=1,
    expected_windows=None, expected_seeds=None, missing_seeds=(),
):
    """Plot rates or signed rate errors in the requested run and population order. """
    if value not in VALUE_LABELS:
        raise ValueError(f'value must be one of {tuple(VALUE_LABELS)}')
    run_ids = list(runs)
    populations = list(populations)
    for names, kind in ((run_ids, 'runs'), (populations, 'populations')):
        if not names or len(names) != len(set(names)):
            raise ValueError(f'{kind} must contain at least one name and no duplicates')

    # Validate input before creating or changing any axes
    path = TABLE_PATHS.get(table, Path(table))
    options = runs if isinstance(runs, dict) else {
        run: (run.replace('_', ' '), COLORS[i % len(COLORS)]) for i, run in enumerate(run_ids)
    }
    show_target = show_target and value == 'rate'
    samples, targets = _read_rates(
        path, options, populations, value, show_target, expected_windows, expected_seeds, missing_seeds,
    )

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
    if filename is not None:
        save_figure(fig, filename)
    return fig, ax


def plot_corrections(path, populations, *, expected_count=None):
    """Plot per-trial controller output and population medians in Hz. """
    path = Path(path)
    populations = list(populations)
    if not populations or len(populations) != len(set(populations)):
        raise ValueError('populations must contain at least one name and no duplicates')

    # Validate the saved values before drawing the plot
    payload = read_object(path)
    z_per_job = field(payload, 'z_per_job', dict, path)
    samples = []
    for pop in populations:
        values = field(z_per_job, pop, list, path)
        if not values or (expected_count is not None and len(values) != expected_count):
            raise ValueError(f'{path}: unexpected number of corrections for {pop}: {len(values)}')
        samples.append([number(value, f'z_per_job.{pop}', path) for value in values])

    # Draw the individual corrections and overlay medians in the same units
    fig, ax = plt.subplots(figsize=(9, 3.4), constrained_layout=True)
    positions = range(len(populations))
    ax.axhline(0, color='0.65', linestyle='--', linewidth=1, zorder=0)
    style = box_style(GREEN, 0.45)
    ax.boxplot(samples, positions=positions, widths=0.25, manage_ticks=False,
               showfliers=False, **style)
    for pos, values in zip(positions, samples):
        ax.scatter([pos] * len(values), values, color=GREEN, alpha=0.65, s=17, zorder=2)
        ax.hlines(median(values), pos - 0.25, pos + 0.25, color=RED, linewidth=2, zorder=4)

    ax.set_xticks(positions)
    ax.set_xticklabels(populations, rotation=90)
    ax.set_xlim(-0.5, len(populations) - 0.5)
    ax.set_ylabel('Controller output z (Hz)', fontsize=AXIS_LABEL_SIZE)
    ax.tick_params(labelsize=TICK_LABEL_SIZE)
    return fig, ax


def run_panels(panels, description):
    """Save one named panel or all panels selected on the command line. """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('panel', nargs='?', choices=tuple(panels))
    args = parser.parse_args()
    selected = (args.panel,) if args.panel else panels
    for name in selected:
        fig, _ = panels[name]()
        print(save_figure(fig, f'{name}.png'))
        plt.close(fig)
