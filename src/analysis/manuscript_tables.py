"""Calculate statistics and search-region parameters for manuscript tables."""

import csv
import math
from statistics import mean, median, pstdev, stdev

from src.analysis.batch_json import field, number, read_object, write_csv


RATE_FIELDS = ('t_start', 't_end', 'rate', 'target_rate', 'rate_error')
REGION_FIELDS = ('rxe0', 'rxi0', 'drxe', 'drxi')


def save_table(path, header, rows):
    """Write one validated table and return its path. """
    write_csv(path, header, rows)
    return path


def _read_rows(path, columns):
    """Yield CSV rows with their source locations. """
    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        missing = set(columns) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f'{path}: missing columns {sorted(missing)}')
        for row in reader:
            yield row, f'{path}:{reader.line_num}'


def _csv_number(row, key, context):
    """Read a finite number from a CSV field. """
    try:
        value = float(row[key])
    except (TypeError, ValueError) as error:
        raise ValueError(f'{context}: invalid {key}') from error
    return number(value, key, context)


def current_statistics(path, populations):
    """Summarize the 15 signed currents per population in nA. """
    data = read_object(path)
    currents = field(data, 'I_per_job', dict, path)
    exported = field(data, 'I_median', dict, path)
    rows = []
    for pop in populations:
        values = field(currents, pop, list, f'{path}: I_per_job')
        if len(values) != 15:
            raise ValueError(f'{path}: I_per_job.{pop} needs 15 currents, found {len(values)}')
        values = [number(value, f'I_per_job.{pop}[{i}]', path) for i, value in enumerate(values)]
        center = median(values)
        expected = number(exported.get(pop), f'I_median.{pop}', path)
        if not math.isclose(center, expected, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f'{path}: {pop} median {center} nA differs from I_median {expected} nA')
        rows.append((pop, f'{center:.4f}', f'{mean(values):.4f}', f'{pstdev(values):.4f}'))
    return rows


def _read_rate_errors(path, windows, populations, targets):
    """Validate selected rate observations and collect signed errors by seed. """
    groups = {(run, pop): {} for run in windows for pop in populations}
    for row, location in _read_rows(path, ('run', 'pop_name', 'seed') + RATE_FIELDS):
        run, pop = row['run'], row['pop_name']
        if (run, pop) not in groups:
            continue
        context = f'{location} ({run}, {pop}, seed {row["seed"]})'
        try:
            seed = int(row['seed'])
        except (TypeError, ValueError) as error:
            raise ValueError(f'{context}: invalid seed') from error
        group = groups[run, pop]
        if seed in group:
            raise ValueError(f'{context}: duplicate observation')

        # Check the window, target and signed error before recording the sample
        start, end, rate, target, error = [_csv_number(row, key, context) for key in RATE_FIELDS]
        if (start, end) != windows[run]:
            raise ValueError(f'{context}: expected window {windows[run]} s, found {(start, end)} s')
        if target != targets.setdefault(pop, target):
            raise ValueError(f'{context}: expected target_rate {targets[pop]} Hz, found {target} Hz')
        if not math.isclose(error, rate - target, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f'{context}: expected rate_error {rate - target} Hz, found {error} Hz')
        group[seed] = error

    # Require the full seed series for each run and population
    expected = set(range(1000, 1015))
    for (run, pop), group in groups.items():
        missing = sorted(expected - group.keys())
        extra = sorted(group.keys() - expected)
        if missing or extra:
            raise ValueError(f'{path}: {run}/{pop} has missing seeds {missing} and extra seeds {extra}')
    return groups


def rate_error_statistics(conditions, populations):
    """Return targets, signed means and sample SDs in condition order. """
    windows_by_path = {}
    for path, run, window in conditions:
        windows_by_path.setdefault(path, {})[run] = window

    targets = {}
    errors = {}
    for path, windows in windows_by_path.items():
        errors[path] = _read_rate_errors(path, windows, populations, targets)

    rows = []
    for pop in populations:
        row = [pop, targets[pop]]
        for path, run, window in conditions:
            samples = list(errors[path][run, pop].values())
            row.extend((f'{mean(samples):.2f}', f'{stdev(samples):.2f}'))
        rows.append(row)
    return rows


def _check_coverage(expected, actual, context):
    """Check that population names match the requested coverage. """
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    if missing or extra:
        raise ValueError(f'{context}: missing populations {missing}, extra populations {extra}')


def _coarse_maxima(path, populations):
    """Read the independent kHz maxima of each complete coarse grid. """
    groups = {}
    points = {}
    jobs = set()
    columns = ('group', 'job_id', 'pop_name', 'rxe', 'rxi', 'rate')
    for row, location in _read_rows(path, columns):
        group, pop, job = row['group'], row['pop_name'], row['job_id']
        context = f'{location} ({group}/{pop}, job {job})'
        if not all((group, pop, job)) or group != groups.setdefault(pop, group):
            raise ValueError(f'{context}: expected one named group per population and a job ID')
        x, y, _ = [_csv_number(row, key, context) for key in ('rxe', 'rxi', 'rate')]
        coords = points.setdefault(pop, set())
        if (x, y) in coords or (pop, job) in jobs:
            raise ValueError(f'{context}: duplicate coarse observation at {(x, y)}')
        coords.add((x, y))
        jobs.add((pop, job))

    _check_coverage(populations, points, path)
    maxima = {}
    for pop, coords in points.items():
        x, y = map(set, zip(*coords))
        if min(len(x), len(y)) < 2 or len(coords) != len(x) * len(y):
            raise ValueError(f'{path}: {groups[pop]}/{pop} needs a complete rectangular coarse grid')
        maxima[pop] = max(x), max(y)
    return groups, maxima


def _fit_parameters(path, populations):
    """Read the saved region geometry and fit parameters for one group. """
    data = read_object(path)
    regions = field(data, 'regions', dict, path)
    params = field(data, 'params', dict, path)
    _check_coverage(populations, regions, path)

    levels = field(params, 'r_levels', list, path)
    margins = field(params, 'r_margins', list, path)
    if len(levels) != 2 or len(margins) != 2:
        raise ValueError(f'{path}: expected two r_levels and two r_margins')
    number(levels[0], 'params.r_levels[0]', path)
    alpha, beta = [number(value, f'params.r_margins[{i}]', path) for i, value in enumerate(margins)]
    high = levels[1]

    # Pair per-population levels with the saved order before reordering the output
    if 'pops' in params:
        order = field(params, 'pops', list, path)
        if any(not isinstance(pop, str) for pop in order) or len(order) != len(set(order)):
            raise ValueError(f'{path}: params.pops must contain unique names')
        _check_coverage(populations, order, f'{path}: params.pops')
    elif len(populations) == 1 and not isinstance(high, list):
        order = populations
    else:
        raise ValueError(f'{path}: missing params.pops')
    if not isinstance(high, list):
        high = [high] * len(order)
    if len(high) != len(order):
        raise ValueError(f'{path}: params.r_levels[1] must match params.pops')

    rows = {}
    for pop, level in zip(order, high):
        region = field(regions, pop, dict, f'{path}: regions')
        geometry = [number(region.get(key), f'regions.{pop}.{key}', path) / 1000 for key in REGION_FIELDS]
        slope = number(region.get('rxi_rxe_slope'), f'regions.{pop}.rxi_rxe_slope', path)
        high_hz = number(level, f'params.r_levels[1] for {pop}', path)
        rows[pop] = (*geometry, f'{slope:.3f}', high_hz, alpha, beta)
    return rows


def search_region_parameters(coarse_path, fit_dir, populations):
    """Join each population's coarse maxima to its saved fit. """
    groups, maxima = _coarse_maxima(coarse_path, populations)
    group_pops = {}
    for pop in populations:
        group_pops.setdefault(groups[pop], []).append(pop)
    paths = {fit_dir / f'regions_{group}.json' for group in group_pops}
    found = set(fit_dir.glob('regions_*.json'))
    if paths != found:
        raise ValueError(f'{fit_dir}: missing fit files {sorted(paths - found)}, extra {sorted(found - paths)}')

    fits = {}
    for group, group_populations in group_pops.items():
        path = fit_dir / f'regions_{group}.json'
        fits.update(_fit_parameters(path, group_populations))
    return [(pop, *maxima[pop], *fits[pop]) for pop in populations]
