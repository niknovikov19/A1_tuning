"""Reproduce the cortical rate comparison in Figure 3."""

from src.plotting.style import BLUE, ORANGE

from ._boxplots import plot_cortical_panel
from ._cli import run_panels


def fig3c(filename=None):
    """Reproduce the fully decoupled and recurrent cortical rate comparison. """
    runs = {
        'exp_unconnected': ('Surr.', BLUE),
        'exp_connected': ('Full', ORANGE),
    }
    scales = (
        ((-1, 3.45), range(-1, 4)),
        ((-4.1, 4.8), range(-4, 5, 2)),
        ((-3.2, 14.4), (-2.5, 0, 2.5, 5, 7.5, 10, 12.5)),
    )
    return plot_cortical_panel(runs, scales, filename)


PANELS = {'fig3c': fig3c}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
