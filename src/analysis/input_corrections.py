"""Read the thalamic feedback correction export."""

from pathlib import Path
from statistics import median

from src.analysis.batch_json import field, number, read_object


def read_corrections(path, populations, *, expected_count=None):
    """Read the validated per-trial controller outputs and compute their medians in Hz. """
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

    return samples, [median(values) for values in samples]
