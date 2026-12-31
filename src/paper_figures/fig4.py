"""Reproduce the cortical rate comparison in Figure 4."""

from src.plotting.style import GREEN, RED

from ._boxplots import plot_cortical_panel
from ._cli import run_panels


def fig4c(filename=None):
    """Reproduce the frozen and restored cortical E-E rate comparison. """
    runs = {
        'exp_ee_surrogate': ('ee_surr', GREEN),
        'exp_ee_fading': ('ee_fade', RED),
    }
    scales = (
        ((-0.69, 0.76), (-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6)),
        ((-3.7, 4.7), (-2, 0, 2, 4)),
        ((-1.15, 4.25), range(-1, 5)),
    )
    return plot_cortical_panel(runs, scales, filename)


PANELS = {'fig4c': fig4c}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
