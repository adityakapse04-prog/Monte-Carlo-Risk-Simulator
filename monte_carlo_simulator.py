from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yfinance as yf


# Project settings
TICKER = "MSFT"
START_DATE = "2018-01-01"
INITIAL_INVESTMENT = 10_000
NUMBER_OF_SIMULATIONS = 10_000
TRADING_DAYS_IN_ONE_YEAR = 252
RANDOM_SEED = 42


def download_adjusted_prices(ticker: str, start_date: str) -> pd.Series:
    """Download daily, dividend-adjusted closing prices."""
    data = yf.download(
        ticker,
        start=start_date,
        auto_adjust=True,
        progress=False,
        multi_level_index=False,
        timeout=30,
    )

    if data.empty:
        raise ValueError(
            f"No price data was downloaded for {ticker}. "
            "Check the ticker and your internet connection."
        )

    closing_prices = data["Close"]

    # Handle either a Series or a one-column DataFrame.
    if isinstance(closing_prices, pd.DataFrame):
        closing_prices = closing_prices.iloc[:, 0]

    closing_prices = closing_prices.dropna().astype(float)

    if len(closing_prices) < 2:
        raise ValueError("Not enough price data to calculate returns.")

    return closing_prices


def main() -> None:
    prices = download_adjusted_prices(TICKER, START_DATE)
    current_price = float(prices.iloc[-1])

    # Log returns are convenient for simulating compounded price changes.
    daily_log_returns = np.log(prices / prices.shift(1)).dropna()
    average_daily_log_return = float(daily_log_returns.mean())
    daily_volatility = float(daily_log_returns.std(ddof=1))

    # Use a fixed seed so the same settings produce repeatable simulations.
    random_generator = np.random.default_rng(RANDOM_SEED)

    simulated_daily_returns = random_generator.normal(
        loc=average_daily_log_return,
        scale=daily_volatility,
        size=(NUMBER_OF_SIMULATIONS, TRADING_DAYS_IN_ONE_YEAR),
    )

    simulated_price_paths = current_price * np.exp(
        np.cumsum(simulated_daily_returns, axis=1)
    )
    final_stock_prices = simulated_price_paths[:, -1]

    # Treat the investment as fractional shares of the stock.
    shares_owned = INITIAL_INVESTMENT / current_price
    final_portfolio_values = final_stock_prices * shares_owned
    portfolio_returns = final_portfolio_values / INITIAL_INVESTMENT - 1

    fifth_percentile_value = float(np.percentile(final_portfolio_values, 5))
    value_at_risk_95 = max(INITIAL_INVESTMENT - fifth_percentile_value, 0)
    worst_five_percent = final_portfolio_values[
        final_portfolio_values <= fifth_percentile_value
    ]
    expected_shortfall_95 = max(
        INITIAL_INVESTMENT - float(worst_five_percent.mean()), 0
    )

    probability_of_loss = float(np.mean(final_portfolio_values < INITIAL_INVESTMENT))
    median_final_value = float(np.median(final_portfolio_values))

    print(f"Ticker: {TICKER}")
    print(f"Latest adjusted price: ${current_price:,.2f}")
    print(f"Starting investment: ${INITIAL_INVESTMENT:,.2f}")
    print(f"Simulations: {NUMBER_OF_SIMULATIONS:,}")
    print(f"Median value after one year: ${median_final_value:,.2f}")
    print(
        "95% Value at Risk: "
        f"${value_at_risk_95:,.2f} (5th-percentile loss threshold)"
    )
    print(
        "95% Expected Shortfall: "
        f"${expected_shortfall_95:,.2f} (average loss in the worst 5%)"
    )
    print(f"Chance of ending below the starting investment: {probability_of_loss:.1%}")

    results_folder = Path(__file__).resolve().parent / "results"
    results_folder.mkdir(exist_ok=True)

    scenarios = pd.DataFrame(
        {
            "final_stock_price": final_stock_prices,
            "final_portfolio_value": final_portfolio_values,
            "portfolio_return_percent": portfolio_returns * 100,
        }
    )
    csv_path = results_folder / "simulated_scenarios.csv"
    scenarios.to_csv(csv_path, index=False)

    figure, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Display 50 sample paths so the chart stays readable.
    sample_paths = simulated_price_paths[:50]
    axes[0].plot(
        np.arange(1, TRADING_DAYS_IN_ONE_YEAR + 1),
        sample_paths.T,
        linewidth=0.8,
        alpha=0.25,
    )
    axes[0].axhline(current_price, color="black", linestyle="--", label="Starting price")
    axes[0].set_title(f"{TICKER}: 50 Sample Price Paths")
    axes[0].set_xlabel("Trading days into the simulation")
    axes[0].set_ylabel("Simulated stock price ($)")
    axes[0].legend()

    axes[1].hist(final_portfolio_values, bins=60, color="#4472C4", alpha=0.85)
    axes[1].axvline(
        INITIAL_INVESTMENT,
        color="black",
        linestyle="--",
        label="Starting investment",
    )
    axes[1].axvline(
        fifth_percentile_value,
        color="red",
        linestyle=":",
        linewidth=2,
        label="5th-percentile outcome",
    )
    axes[1].set_title("Distribution of One-Year Portfolio Values")
    axes[1].set_xlabel("Final portfolio value ($)")
    axes[1].set_ylabel("Number of simulations")
    axes[1].legend()

    figure.suptitle(
        f"{NUMBER_OF_SIMULATIONS:,} Monte Carlo Simulations for {TICKER}"
    )
    figure.tight_layout()

    chart_path = results_folder / "monte_carlo_results.png"
    figure.savefig(chart_path, dpi=180, bbox_inches="tight")
    plt.show()

    print(f"\nSaved scenario data to: {csv_path}")
    print(f"Saved chart to: {chart_path}")


if __name__ == "__main__":
    main()
