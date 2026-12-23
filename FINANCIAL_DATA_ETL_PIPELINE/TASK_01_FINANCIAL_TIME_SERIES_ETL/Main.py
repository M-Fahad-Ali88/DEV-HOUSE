
import pandas as pd
import numpy as np

# STEP 1: Generate Financial Market Data

print("Loading Financial Market Data...")

timestamps = pd.date_range(
    start="2026-12-01 09:00:00",
    periods=10,
    freq="min"
)

market_data = pd.DataFrame({
    "Timestamp": list(timestamps) * 3,

    "Symbol": (
        ["AAPL"] * 10 +
        ["GOOGL"] * 10 +
        ["MSFT"] * 10
    ),

    "Price": [
        190, np.nan, 192, 193, np.nan,
        195, 196, np.nan, 198, 199,

        280, 281, np.nan, 283, 284,
        np.nan, 286, 287, 288, 289,

        420, np.nan, 422, 423, 424,
        425, np.nan, 427, 428, 429
    ],

    "Volume": [
        1000, 1200, 1100, 1300, 1250,
        1400, 1500, 1350, 1600, 1700
    ] * 3
})

print("\nOriginal Financial Dataset:")
print(market_data)


# STEP 2: Check Missing Values

print("\nChecking Missing Values...")

print(market_data.isnull().sum())


# STEP 3: Sort Financial Records

market_data = market_data.sort_values(
    ["Symbol", "Timestamp"]
).copy()

print("\nFinancial Data Sorted Successfully.")


# STEP 4: Apply Linear Interpolation

print("\nApplying Linear Interpolation...")

market_data["Price"] = (
    market_data.groupby("Symbol")["Price"]
    .transform(
        lambda x: x.interpolate(method="linear")
    )
)

print("\nAfter Interpolation:")
print(market_data)


# STEP 5: Apply Forward Fill

print("\nApplying Forward Fill...")

market_data["Price"] = (
    market_data.groupby("Symbol")["Price"]
    .ffill()
)


# STEP 6: Apply Backward Fill

print("\nApplying Backward Fill...")

market_data["Price"] = (
    market_data.groupby("Symbol")["Price"]
    .bfill()
)


# STEP 7: Verify Cleaned Dataset

print("\nFinal Cleaned Financial Dataset:")
print(market_data)

print("\nRemaining Missing Values:")
print(market_data.isnull().sum())


# STEP 8: Export Cleaned Dataset

market_data.to_csv(
    "CLEANED_MARKET_DATA.csv",
    index=False
)

print("\nCleaned Dataset Exported Successfully.")

print("\nFinancial ETL Task Completed!")
