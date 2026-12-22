# Monte Carlo Stock Risk Simulator

A Python project that simulates 10,000 possible one-year outcomes for a hypothetical $10,000 investment in Microsoft (MSFT). It uses historical stock prices to estimate daily returns and volatility, then models a range of possible future prices.

## Features

- Downloads adjusted MSFT prices with yfinance
- Simulates 10,000 one-year stock-price paths
- Estimates 95% Value at Risk and Expected Shortfall
- Reports the chance that the investment ends below its starting value
- Saves the simulated scenarios as a CSV file and the charts as a PNG

## Example results

One run produced these results for a $10,000 starting investment:

- Median value after one year: $12,199.66
- 95% Value at Risk: $2,445.86
- 95% Expected Shortfall: $3,213.82
- Chance of ending below the starting investment: 24.5%

Results can change when the downloaded market data changes.

## Simulation chart

![Monte Carlo simulation chart](results/monte_carlo_results.png)

## How the simulation works

1. Download adjusted daily MSFT prices starting from January 2018.
2. Calculate historical daily log returns and their standard deviation.
3. Randomly generate 10,000 paths, each covering 252 trading days.
4. Convert the simulated ending stock prices into values for a $10,000 investment.
5. Measure the 5th-percentile outcome, the average result in the worst 5% of scenarios, and the share of scenarios ending below $10,000.

## Run the project

These commands are for macOS. Run them from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python monte_carlo_simulator.py
```

## Output files

- `results/monte_carlo_results.png` — sample paths and final-value distribution
- `results/simulated_scenarios.csv` — final simulated prices, investment values, and returns

## Assumptions and limitations

The simulation treats daily log returns as independent draws from a normal distribution with a fixed mean and volatility estimated from historical data. It assumes 252 trading days per year and fractional shares. It does not model changing volatility, sudden market jumps, taxes, or trading costs. Historical behavior and simulated outcomes do not predict future performance.