"""Build combined coarse and fine firing-rate grids from saved simulation jobs."""

from src.analysis.batch_json import TARGET_CSV, read_targets, write_csv
from src.analysis.background_tuning.extract_rate_grids import HEADERS, build_rows
from src.data_preparation._cli import output_parser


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
