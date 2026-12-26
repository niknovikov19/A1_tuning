"""Read job grids and population metrics from saved A1 batch runs."""

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr


def _files_by_job(directory, pattern, job_position):
    files = {}
    for path in Path(directory).glob(pattern):
        job = int(path.stem.split('_')[job_position])
        if job in files:
            raise ValueError(f'Duplicate job {job} in {directory}')
        files[job] = path
    if not files:
        raise FileNotFoundError(f'No {pattern} files in {directory}')
    return files


def extract_batch_params_to_xr(
    directory, cfg_param_fields, fname_cfg_templ='cfg_*.json', job_pos_in_fname=1,
):
    """Map sorted scan coordinates to job IDs, leaving absent jobs as NaN."""
    configs = _files_by_job(directory, fname_cfg_templ, job_pos_in_fname)
    dimensions = list(cfg_param_fields)
    rows = []
    for job, path in configs.items():
        cfg = json.loads(path.read_bytes())['simConfig']
        values = []
        for field in cfg_param_fields.values():
            value = cfg
            for key in field.split('.'):
                value = value[key]
            values.append(value)
        rows.append([*values, job])
    frame = pd.DataFrame(rows, columns=[*dimensions, 'job_id'])
    return frame.set_index(dimensions, verify_integrity=True).sort_index().to_xarray()['job_id']


def load_scan_maps(run, cfg_param_fields, metrics, populations):
    """Join a run's cfg and result JSONs by job ID and collect population maps."""
    run = Path(run)
    if os.name == 'nt':
        # Archived run filenames can exceed the normal Windows path limit.
        absolute = os.path.abspath(run)
        if not absolute.startswith('\\\\?\\'):
            absolute = ('\\\\?\\UNC\\' + absolute[2:] if absolute.startswith('\\\\')
                        else '\\\\?\\' + absolute)
        run = Path(absolute)
    jobs = extract_batch_params_to_xr(run / 'cfg', cfg_param_fields)
    results = _files_by_job(run / 'results', 'result_*.json', 1)
    populations = list(populations)
    values = {
        name: np.full((*jobs.shape, len(populations)), np.nan)
        for name in metrics
    }
    for index in zip(*np.nonzero(jobs.notnull().values)):
        job = int(jobs.values[index])
        if job not in results:
            raise FileNotFoundError(f'Job {job:05d} has a config but no result in {run}')
        result = json.loads(results[job].read_bytes())
        for name, field in metrics.items():
            values[name][index] = [result[field].get(pop, np.nan) for pop in populations]

    dimensions = (*jobs.dims, 'pop')
    return xr.Dataset(
        {name: (dimensions, data) for name, data in values.items()},
        coords={**jobs.coords, 'pop': populations},
    )
