
import pandas as pd
from pathlib import Path

print("=" * 70)
print("MOVING AVERAGE ANALYSIS")
print("=" * 70)

# STEP 1: Load financial dataset

file_path = Path(
    r"D:\DEV HOUSE\Python\FINANCIAL_DATA_EXPLORATORY_ANALYSIS"
    r"\TASK_01_FINANCIAL_DATA_EXPLORATION"
    r"\EXPLORED_FINANCIAL_DATA.csv"
)

data = pd.read_csv(file_path)

data["Timestamp"] = pd.to_datetime(data["Timestamp"])

print("\nSTEP 1: FINANCIAL DATA LOADED")
print("Dataset Shape:", data.shape)

# STEP 2: Sort financial records

data = data.sort_values(
    by=["Symbol", "Timestamp"]
).copy()

# STEP 3: Calculate moving averages

print("\nSTEP 2: CALCULATING MOVING AVERAGES")

data["SMA_3"] = data.groupby("Symbol")["Price"].transform(
    lambda prices: prices.rolling(window=3).mean()
)

data["SMA_5"] = data.groupby("Symbol")["Price"].transform(
    lambda prices: prices.rolling(window=5).mean()
)

data["SMA_7"] = data.groupby("Symbol")["Price"].transform(
    lambda prices: prices.rolling(window=7).mean()
)

print("\nMOVING AVERAGE RESULTS")
print(
    data[
        ["Timestamp", "Symbol", "Price", "SMA_3", "SMA_5", "SMA_7"]
    ].to_string(index=False)
)

# STEP 4: Calculate moving average differences

print("\nSTEP 3: MOVING AVERAGE COMPARISON")

data["SMA_DIFFERENCE"] = data["SMA_3"] - data["SMA_7"]

print(
    data[
        ["Symbol", "Timestamp", "SMA_3", "SMA_7", "SMA_DIFFERENCE"]
    ].tail(12).to_string(index=False)
)

# STEP 5: Identify moving average crossover signals

print("\nSTEP 4: MOVING AVERAGE CROSSOVER ANALYSIS")

data["PREVIOUS_DIFFERENCE"] = data.groupby(
    "Symbol"
)["SMA_DIFFERENCE"].shift(1)

data["SIGNAL"] = "HOLD"

data.loc[
    (data["PREVIOUS_DIFFERENCE"] <= 0)
    & (data["SMA_DIFFERENCE"] > 0),
    "SIGNAL"
] = "BULLISH CROSSOVER"

data.loc[
    (data["PREVIOUS_DIFFERENCE"] >= 0)
    & (data["SMA_DIFFERENCE"] < 0),
    "SIGNAL"
] = "BEARISH CROSSOVER"

print(
    data[
        ["Timestamp", "Symbol", "SMA_3", "SMA_7", "SIGNAL"]
    ].to_string(index=False)
)

# STEP 6: Generate asset-wise summary

print("\nSTEP 5: MOVING AVERAGE SUMMARY")

summary = data.groupby("Symbol").agg(
    Average_Price=("Price", "mean"),
    Average_SMA_3=("SMA_3", "mean"),
    Average_SMA_5=("SMA_5", "mean"),
    Average_SMA_7=("SMA_7", "mean")
)

print(summary.round(3))

# STEP 7: Export results

output_path = Path("MOVING_AVERAGE_RESULTS.csv")

data.to_csv(output_path, index=False)

summary.to_csv("MOVING_AVERAGE_SUMMARY.csv")

print("\nSTEP 6: RESULTS EXPORTED")
print("Detailed Results:", output_path.resolve())

print("\n" + "=" * 70)
print("TASK 04 COMPLETED SUCCESSFULLY")
print("=" * 70)
