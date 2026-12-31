"""Draw boxplots using a distributed circuit table or a user-supplied CSV."""

from pathlib import Path

from src.plotting.boxplots import plot_rate_table
from src.plotting.save_png import save_png


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / 'demo_outputs' / 'exploration' / 'boxplots'
TABLE_PATHS = {
    f'{circuit}.csv': ROOT / 'data' / circuit / 'firing_rates.csv'
    for circuit in ('cortex', 'thalamus', 'full_a1')
}


def plot_rates(table, runs, populations, value='rate_error', *, filename=None, **options):
    """Draw requested rates or errors from a reference table name or CSV path. """
    path = TABLE_PATHS.get(table, Path(table))
    fig, ax = plot_rate_table(path, runs, populations, value, **options)
    if filename is not None:
        save_png(fig, filename, OUTPUT_DIR)
    return fig, ax
