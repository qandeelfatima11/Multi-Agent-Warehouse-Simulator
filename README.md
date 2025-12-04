# Multi-Agent Warehouse Simulator

Run a simulated 100x100 grid warehouse with multiple robots and packages. Two coordination modes are included: `centralized` (greedy coordinator) and `auction` (decentralized contract-net style).

## Requirements
- Python 3.9+
- matplotlib (for plotting)

## Run
```bash
python main.py --mode centralized --verbose
# or
python main.py --mode auction --verbose
# run plotting
python run_and_plot.py
```

Outputs:
- `delivery_comparison.png` created by `run_and_plot.py`
- `summary_centralized.json`, `summary_auction.json`
