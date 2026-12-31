
import numpy as np
import pandas as pd
import time


def generate_financial_dataset():

    print("=" * 60)
    print("FINANCIAL NUMERICAL FEATURE EXTRACTION")
    print("=" * 60)

    rng = np.random.default_rng(42)

    companies = 50
    trading_days = 500

    symbols = [f"FIN{i:03d}" for i in range(1, companies + 1)]

    dates = pd.bdate_range(
        start="2024-01-01",
        periods=trading_days
    )

    base_prices = rng.uniform(50, 500, companies)

    price_changes = rng.normal(
        loc=0.0004,
        scale=0.015,
        size=(companies, trading_days)
    )

    price_changes[:, 0] = 0

    prices = base_prices[:, np.newaxis] * np.cumprod(
        1 + price_changes,
        axis=1
    )

    volumes = rng.integers(
        100000,
        5000000,
        size=(companies, trading_days)
    )

    print("\n[PASS] Financial market data generated")

    print("\nStarting vectorized daily return calculation...")

    vector_start = time.perf_counter()

    daily_returns = np.zeros_like(prices)

    daily_returns[:, 1:] = (
        (prices[:, 1:] - prices[:, :-1])
        / prices[:, :-1]
    )

    vector_time = time.perf_counter() - vector_start

    print("[PASS] NumPy vectorized calculation completed")

    print("\nComparing with Python loop calculation...")

    loop_start = time.perf_counter()

    loop_returns = np.zeros_like(prices)

    for company in range(companies):

        for day in range(1, trading_days):

            loop_returns[company, day] = (
                (prices[company, day] - prices[company, day - 1])
                / prices[company, day - 1]
            )

    loop_time = time.perf_counter() - loop_start

    print("[PASS] Python loop calculation completed")

    print("\nCalculating additional financial features...")

    volume_change = np.full_like(volumes, np.nan, dtype=float)

    volume_change[:, 1:] = (
        (volumes[:, 1:] - volumes[:, :-1])
        / volumes[:, :-1]
    )

    price_windows = np.lib.stride_tricks.sliding_window_view(
        prices,
        window_shape=5,
        axis=1
    )

    moving_average = np.concatenate(
        [
            np.full((companies, 4), np.nan),
            price_windows.mean(axis=2)
        ],
        axis=1
    )

    price_vs_ma5 = (prices - moving_average) / moving_average

    return_windows = np.lib.stride_tricks.sliding_window_view(
        daily_returns,
        window_shape=5,
        axis=1
    )

    volatility_5d = np.concatenate(
        [
            np.full((companies, 4), np.nan),
            return_windows.std(axis=2)
        ],
        axis=1
    )

    print("[PASS] Daily returns calculated")
    print("[PASS] Volume changes calculated")
    print("[PASS] Five-day moving averages calculated")
    print("[PASS] Five-day volatility calculated")

    dataframe = pd.DataFrame({

        "Symbol": np.repeat(symbols, trading_days),

        "Date": np.tile(dates, companies),

        "Price": prices.flatten(),

        "Volume": volumes.flatten(),

        "Daily_Return": daily_returns.flatten(),

        "Volume_Change": volume_change.flatten(),

        "Price_vs_MA5": price_vs_ma5.flatten(),

        "Volatility_5D": volatility_5d.flatten()

    })

    dataframe.to_csv(
        "financial_market_data.csv",
        index=False
    )

    print("\n[PASS] Dataset saved successfully")

    print("\nDataset Information:")

    print("Total companies:", companies)

    print("Trading days:", trading_days)

    print("Total records:", len(dataframe))

    print("Total columns:", len(dataframe.columns))

    print("\nVectorized vs Python Loop Performance:")

    print(f"NumPy time: {vector_time:.6f} seconds")

    print(f"Python loop time: {loop_time:.6f} seconds")

    if vector_time > 0:

        print(
            "Speed comparison:",
            f"{loop_time / vector_time:.2f}x"
        )

    print(
        "\nCalculations match:",
        np.allclose(daily_returns, loop_returns)
    )

    print("\nFirst five records:")

    print(dataframe.head())

    print("\nDataset summary:")

    print(dataframe.describe())

    print("\n[PASS] TASK 02 COMPLETED")


if __name__ == "__main__":

    generate_financial_dataset()
