"""Build the circuit firing-rate reference tables from saved simulation jobs."""

from src.analysis.batch_json import TARGET_CSV, read_targets, write_csv
from src.analysis.firing_rates import CIRCUITS, HEADER, build_rows
from src.data_preparation._cli import output_parser


def main():
    """Build the three reference circuit CSVs."""
    parser = output_parser(__doc__)
    args = parser.parse_args()
    try:
        targets = read_targets(TARGET_CSV)
        tables = {circuit: build_rows(args.sim_outputs / circuit, targets) for circuit in CIRCUITS}
        for circuit, rows in tables.items():
            path = args.output_root / circuit / 'firing_rates.csv'
            write_csv(path, HEADER, rows)
            print(f'{path}: {len(rows):,} rows')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
