"""Build combined coarse and fine firing-rate grids from saved simulation jobs."""

from src.analysis.batch_json import (
    TARGET_CSV, field, iter_jobs, number, output_parser, read_targets, target_rates, write_csv,
)


COARSE = 'coarse_scan'
FINE = 'fine_scan'
HEADERS = {
    COARSE: ('group', 'job_id', 'pop_name', 'rxe', 'rxi', 'rate'),
    FINE: ('group', 'job_id', 'pop_name', 'drxe_pos', 'rxi_pos', 'rate'),
}


def coordinates(job, stage):
    """Read coarse coordinates in kHz or fine grid positions."""
    if stage == COARSE:
        rxe = number(job.config.get('rxe'), 'rxe', job.cfg_path) / 1000
        rxi = number(job.config.get('rxi'), 'rxi', job.cfg_path) / 1000
        return rxe, rxi
    drxe_pos = field(job.config, 'drxe_num', int, job.cfg_path)
    rxi_pos = field(job.config, 'rxi_num', int, job.cfg_path)
    return drxe_pos, rxi_pos


def build_rows(stage_root, stage, targets):
    """Build and sort one scan grid by group, numeric job ID and population."""
    groups = sorted(path for path in stage_root.iterdir() if path.is_dir())
    if not groups:
        raise ValueError(f'{stage_root}: no scan groups found')
    rows = []
    for folder in groups:
        job_ids = set()
        for job in iter_jobs(folder):
            # A full file suffix can differ while the numeric job ID is the same
            job_text, _, _ = job.suffix.partition('_')
            if not job_text.isascii() or not job_text.isdecimal():
                raise ValueError(f'{job.cfg_path}: expected a numeric job ID in the filename')
            job_id = int(job_text)
            if job_id in job_ids:
                raise ValueError(f'{job.cfg_path}: duplicate job ID {job_id} in {folder.name}')
            job_ids.add(job_id)

            # Keep measured target populations at this scan point
            x, y = coordinates(job, stage)
            for pop_name, rate in target_rates(job, targets):
                rows.append((folder.name, job_id, pop_name, x, y, rate))
    return sorted(rows, key=lambda row: (row[0], row[1], row[2]))


def main():
    """Build the two combined reference grid CSVs."""
    parser = output_parser(__doc__)
    args = parser.parse_args()
    input_root = args.sim_outputs / 'background_tuning'
    output_root = args.output_root / 'background_tuning' / 'firing_rate_grids'
    try:
        targets = read_targets(TARGET_CSV)
        grids = {stage: build_rows(input_root / stage, stage, targets) for stage in HEADERS}
        for stage, rows in grids.items():
            path = output_root / f'{stage}.csv'
            write_csv(path, HEADERS[stage], rows)
            print(f'{path}: {len(rows):,} rows')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
