"""Reproduce Figure 5—figure supplement 2, excitatory thalamic traces."""

from ._cli import run_panels
from ._controller_traces import plot_thalamic_traces


EXC_POPS = ('TC', 'HTC', 'TCM')


def fig5_s2():
    """Draw the excitatory thalamic traces. """
    return plot_thalamic_traces(EXC_POPS, 'exc.', (-28, 8.5))


PANELS = {'fig5_s2': fig5_s2}


if __name__ == '__main__':
    run_panels(PANELS, __doc__)
