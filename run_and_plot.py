# run_and_plot.py
# Runs centralized and auction modes, records delivered-over-time, and produces a PNG comparison plot.
import json, os
from main import run_sim
import matplotlib.pyplot as plt

OUT_DIR = os.path.dirname(__file__)

def run_and_plot(seed=42, robots=5, packages=50):
    print('Running centralized...')
    summary_c, ts_c = run_sim(mode='centralized', num_robots=robots, num_packages=packages, seed=seed, verbose=False, record_ts=True)
    print('Running auction...')
    summary_a, ts_a = run_sim(mode='auction', num_robots=robots, num_packages=packages, seed=seed, verbose=False, record_ts=True)
    x_c = [s for s, d in ts_c]
    y_c = [d for s, d in ts_c]
    x_a = [s for s, d in ts_a]
    y_a = [d for s, d in ts_a]
    plt.figure()
    plt.plot(x_c, y_c, label='centralized')
    plt.plot(x_a, y_a, label='auction')
    plt.xlabel('simulation step')
    plt.ylabel('packages delivered')
    plt.title('Centralized vs Auction: delivered over time')
    plt.legend()
    out_png = os.path.join(OUT_DIR, 'delivery_comparison.png')
    plt.savefig(out_png)
    plt.close()
    with open(os.path.join(OUT_DIR, 'summary_centralized.json'), 'w') as f:
        json.dump(summary_c, f, indent=2)
    with open(os.path.join(OUT_DIR, 'summary_auction.json'), 'w') as f:
        json.dump(summary_a, f, indent=2)
    return out_png, summary_c, summary_a

if __name__ == '__main__':
    out_png, sc, sa = run_and_plot()
    print('Plot saved to', out_png)
    print('Centralized summary:', sc)
    print('Auction summary:', sa)
