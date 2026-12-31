"""Build the circuit firing-rate reference tables from saved simulation jobs."""

import csv
import math
import os
import re
from pathlib import Path

from src.analysis.batch_json import field, iter_jobs, number, target_rates


CIRCUITS = ('cortex', 'thalamus', 'full_a1')
HEADER = ('run', 'seed', 'pop_name', 't_start', 't_end', 'rate', 'target_rate', 'rate_error')
NUMERIC_FIELDS = HEADER[3:]
SEED_SUFFIX = re.compile(r'[0-9]+_seed_([0-9]+)')


def raise_walk_error(error):
    """Report filesystem errors while discovering circuit runs."""
    raise error


def find_runs(circuit_root):
    """Find nested run directories without descending into their job files."""
    runs = []
    for folder, dirs, _ in os.walk(circuit_root, onerror=raise_walk_error):
        if 'cfg' in dirs or 'results' in dirs:
            runs.append(Path(folder))
            dirs[:] = [name for name in dirs if name not in ('cfg', 'results')]
    if not runs:
        raise ValueError(f'{circuit_root}: no run directories found')
    return sorted(runs)


def job_seed(job):
    """Read the seed from the filename and check the saved configuration."""
    match = SEED_SUFFIX.fullmatch(job.suffix)
    if not match:
        raise ValueError(f'{job.cfg_path}: expected a job suffix ending in _seed_<seed>')
    seed = int(match[1])
    if seed != field(job.config, 'seed_main', int, job.cfg_path):
        raise ValueError(f'{job.cfg_path}: filename seed {seed} does not match simConfig.seed_main')
    return seed


def rate_window(job):
    """Read the result window in seconds and check it against the config."""
    limits = field(job.result, 't_limits_r', list, job.result_path)
    if len(limits) != 2:
        raise ValueError(f'{job.result_path}: expected two values in t_limits_r')
    start, end = (number(value, 't_limits_r', job.result_path) for value in limits)
    expected_start = number(job.config.get('t0_calc'), 't0_calc', job.cfg_path) / 1000
    expected_end = number(job.config.get('duration'), 'duration', job.cfg_path) / 1000
    if not (math.isclose(start, expected_start, rel_tol=0, abs_tol=1e-9)
            and math.isclose(end, expected_end, rel_tol=0, abs_tol=1e-9)):
        raise ValueError(
            f'{job.result_path}: t_limits_r {limits} does not match '
            f'{job.cfg_path}: expected [{expected_start}, {expected_end}] seconds'
        )
    return start, end


def build_rows(circuit_root, targets):
    """Build and sort one circuit table by run, population and seed."""
    rows = []
    seen = set()
    for folder in find_runs(circuit_root):
        run = folder.relative_to(circuit_root).as_posix()
        for job in iter_jobs(folder):
            seed = job_seed(job)
            start, end = rate_window(job)
            for pop_name, rate in target_rates(job, targets):
                key = (run, pop_name, seed)
                if key in seen:
                    raise ValueError(f'{job.result_path}: duplicate rate row {key}')
                seen.add(key)
                target = targets[pop_name]
                rows.append((run, seed, pop_name, start, end, rate, target, rate - target))
    return sorted(rows, key=lambda row: (row[0], row[2], row[1]))


def read_rates(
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
        missing = set(HEADER).difference(reader.fieldnames or ())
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
