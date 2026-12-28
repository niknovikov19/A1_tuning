"""Build the circuit firing-rate reference tables from saved simulation jobs."""

import csv
import math
import os
import re
from pathlib import Path

from analysis.batch_json import field, iter_jobs, number, output_parser, write_csv


CIRCUITS = ('cortex', 'thalamus', 'full_a1')
HEADER = ('run', 'seed', 'pop_name', 't_start', 't_end', 'rate', 'target_rate', 'rate_error')
TARGET_CSV = Path(__file__).resolve().parents[1] / 'inputs' / 'target_state_1.csv'
SEED_SUFFIX = re.compile(r'[0-9]+_seed_([0-9]+)')


def read_targets(path):
    """Read finite and uniquely named target rates."""
    targets = {}
    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        if not {'pop_name', 'target_rate'}.issubset(reader.fieldnames or []):
            raise ValueError(f'{path}: expected pop_name and target_rate columns')
        for row in reader:
            location = f'{path}:{reader.line_num}'
            pop_name = row['pop_name']
            if not pop_name or pop_name in targets:
                raise ValueError(f'{location}: empty or duplicate pop_name {pop_name!r}')
            try:
                rate = float(row['target_rate'])
            except (TypeError, ValueError) as error:
                raise ValueError(f'{location}: invalid target_rate for {pop_name}') from error
            targets[pop_name] = number(rate, 'target_rate', location)
    if not targets:
        raise ValueError(f'{path}: no target rates found')
    return targets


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
            rates = field(job.result, 'rates', dict, job.result_path)

            # Keep only the measured populations in the shared target list
            for pop_name in targets.keys() & rates.keys():
                key = (run, pop_name, seed)
                if key in seen:
                    raise ValueError(f'{job.result_path}: duplicate rate row {key}')
                seen.add(key)
                rate = number(rates[pop_name], f'rates.{pop_name}', job.result_path)
                target = targets[pop_name]
                rows.append((run, seed, pop_name, start, end, rate, target, rate - target))
    return sorted(rows, key=lambda row: (row[0], row[2], row[1]))


def main():
    """Build the three reference circuit CSVs."""
    parser = output_parser(__doc__)
    args = parser.parse_args()
    try:
        targets = read_targets(TARGET_CSV)
        tables = {circuit: build_rows(args.sim_outputs / circuit, targets) for circuit in CIRCUITS}
        for circuit, rows in tables.items():
            path = args.output_root / 'rate_tables' / f'{circuit}.csv'
            write_csv(path, HEADER, rows)
            print(f'{path}: {len(rows):,} rows')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
