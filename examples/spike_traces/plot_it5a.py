"""Plot Fig. 2D from a documented IT5A realization."""

from pathlib import Path

from matplotlib import pyplot as plt

from src.analysis.batch_json import TARGET_CSV, read_targets
from src.analysis.plot_style import BLUE
from src.analysis.sim_data_analyzer.spike_data import SpikeData
from src.analysis.spike_traces import population_rates


ROOT = Path(__file__).resolve().parents[2]
SPIKES_PATH = ROOT / 'data' / 'cortex' / 'exp_unconnected_6s_10s' / 'spikes_it5a_seed_1000.npz'
OUTPUT_DIR = ROOT / 'demo_outputs' / 'spike_traces'
WINDOW_S = (1, 10)


def fig2d(spikes=None):
    """Draw the IT5A rate trace from 1 to 10 s with its target. """
    if spikes is None:
        spikes = SpikeData.load(SPIKES_PATH)
    target = read_targets(TARGET_CSV)['IT5A']

    # Calculate rates over the full recording before selecting the display window
    times, rates = population_rates(spikes, ('IT5A',))['IT5A']
    start, end = WINDOW_S
    in_view = (times >= start) & (times <= end)

    # Show the trace and target on the same physical rate scale
    fig, ax = plt.subplots(figsize=(6, 3.2), layout='constrained')
    ax.plot(times[in_view], rates[in_view], color=BLUE, linewidth=1)
    ax.axhline(target, color='black', linestyle='--', linewidth=0.9, label=f'{target:g} Hz target')
    ax.set(xlim=WINDOW_S, xlabel='Time (s)', ylabel='Firing rate (Hz)', title='IT5A')
    ax.legend(frameon=False, loc='upper right')
    return fig, ax


def main():
    """Save the IT5A panel under demo_outputs. """
    fig, _ = fig2d()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / 'fig2d.png'
    fig.savefig(path, dpi=180)
    plt.close(fig)
    print(path)


if __name__ == '__main__':
    main()
