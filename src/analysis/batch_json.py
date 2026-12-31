"""Read paired simulation job JSONs and write reference CSVs."""

import argparse
import csv
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile


TARGET_CSV = Path(__file__).resolve().parents[2] / 'data' / 'sim_params' / 'target_state_1.csv'


@dataclass
class Job:
    """One saved job and its source paths."""

    suffix: str
    cfg_path: Path
    result_path: Path
    config: dict
    result: dict


def index_jobs(folder, prefix):
    """Index regular JSON files by the suffix after their prefix."""
    paths = {}
    for path in sorted(folder.iterdir()):
        if path.suffix != '.json' or not path.name.startswith(prefix):
            continue
        if path.is_symlink() or not path.is_file() or not path.stat().st_size:
            raise ValueError(f'{path}: expected a nonempty regular JSON file')
        paths[path.stem[len(prefix):]] = path
    return paths


def read_object(path):
    """Read one UTF-8 JSON object."""
    try:
        with path.open(encoding='utf-8') as source:
            payload = json.load(source)
    except ValueError as error:
        raise ValueError(f'{path}: {error}') from error
    if not isinstance(payload, dict):
        raise ValueError(f'{path}: expected a JSON object')
    return payload


def field(record, name, expected_type, path):
    """Read a required field and check its type."""
    value = record.get(name)
    if type(value) is not expected_type:
        raise ValueError(f'{path}: expected {expected_type.__name__} for {name}')
    return value


def number(value, name, path):
    """Check that a value is a finite JSON number."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f'{path}: expected a finite number for {name}')
    return value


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


def target_rates(job, targets):
    """Yield measured rates for target populations present in this job."""
    rates = field(job.result, 'rates', dict, job.result_path)
    for pop_name in targets.keys() & rates.keys():
        rate = number(rates[pop_name], f'rates.{pop_name}', job.result_path)
        yield pop_name, rate


def iter_jobs(folder):
    """Validate the file pairs and yield one decoded job at a time."""
    configs = index_jobs(folder / 'cfg', 'cfg_')
    results = index_jobs(folder / 'results', 'result_')

    # Check both directories before reading job payloads
    for suffix in sorted(configs.keys() - results.keys()):
        missing = folder / 'results' / f'result_{suffix}.json'
        raise ValueError(f'{missing}: missing counterpart for {configs[suffix]}')
    for suffix in sorted(results.keys() - configs.keys()):
        missing = folder / 'cfg' / f'cfg_{suffix}.json'
        raise ValueError(f'{missing}: missing counterpart for {results[suffix]}')
    if not configs:
        raise ValueError(f'{folder}: no cfg/result JSON pairs found')

    for suffix, cfg_path in configs.items():
        result_path = results[suffix]
        config = field(read_object(cfg_path), 'simConfig', dict, cfg_path)
        yield Job(suffix, cfg_path, result_path, config, read_object(result_path))


def output_parser(description):
    """Create the common command-line interface for the CSV builders."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--sim-outputs', type=Path, default=Path('data/sim_outputs_raw'),
                        help='root of the extracted JSON tree (default: %(default)s)')
    parser.add_argument('--output-root', type=Path, default=Path('demo_outputs/data'),
                        help='root for generated CSVs (default: %(default)s). Use data to replace reference CSVs.')
    return parser


def write_csv(path, header, rows):
    """Write a UTF-8 CSV and replace the destination after writing succeeds."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', newline='', delete=False,
                                dir=path.parent, prefix=f'.{path.name}.') as output:
            temporary_path = Path(output.name)
            writer = csv.writer(output, lineterminator='\n')
            writer.writerow(header)
            writer.writerows(rows)
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
