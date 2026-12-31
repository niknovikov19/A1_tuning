"""Read controller trace CSVs."""

import csv
from pathlib import Path


COLUMNS = ('time_ms', 'e', 'm', 'u', 'z')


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
