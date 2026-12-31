"""Reproduce Figure 5—figure supplement 3, inhibitory thalamic traces."""

from ._cli import run_panels
from ._controller_traces import plot_thalamic_traces


INH_POPS = ('TI', 'IRE', 'TIM', 'IREM')


def fig5_s3():
    """Draw the inhibitory thalamic traces. """
    return plot_thalamic_traces(INH_POPS, 'inh.', (-11, 10))


PANELS = {'fig5_s3': fig5_s3}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
