
import pandas as pd

# STEP 1: Load Financial Dataset

print("Loading Financial Market Data...")

market_data = pd.read_csv(
    "../TASK_01_FINANCIAL_TIME_SERIES_ETL/CLEANED_MARKET_DATA.csv"
)

market_data["Timestamp"] = pd.to_datetime(
    market_data["Timestamp"]
)

print("\nOriginal Financial Dataset:")
print(market_data)


# STEP 2: Resampling Financial Data

print("\nPerforming 5-Minute Resampling...")

resampled_data = (
    market_data
    .set_index("Timestamp")
    .groupby("Symbol")
    .resample("5min")["Price"]
    .mean()
)

print("\n5-Minute Average Prices:")
print(resampled_data)


# STEP 3: Calculate Rolling Average

print("\nCalculating 3-Record Rolling Average...")

market_data["Rolling_Average"] = (
    market_data
    .groupby("Symbol")["Price"]
    .transform(
        lambda x: x.rolling(window=3).mean()
    )
)

print("\nRolling Average Results:")
print(market_data[[
    "Timestamp",
    "Symbol",
    "Price",
    "Rolling_Average"
]])


# STEP 4: Calculate Moving Average

print("\nCalculating 5-Record Moving Average...")

market_data["Moving_Average"] = (
    market_data
    .groupby("Symbol")["Price"]
    .transform(
        lambda x: x.rolling(window=5).mean()
    )
)

print("\nMoving Average Results:")
print(market_data[[
    "Timestamp",
    "Symbol",
    "Price",
    "Moving_Average"
]])


# STEP 5: Time-Based Aggregation

print("\nPerforming Time-Based Aggregation...")

time_aggregation = (
    market_data
    .set_index("Timestamp")
    .groupby("Symbol")
    .resample("5min")
    .agg({
        "Price": ["mean", "max", "min"],
        "Volume": "sum"
    })
)

print("\nTime-Based Aggregation Results:")
print(time_aggregation)


# STEP 6: Export Results

market_data.to_csv(
    "FINANCIAL_ROLLING_MOVING_AVERAGES.csv",
    index=False
)

resampled_data.to_csv(
    "FINANCIAL_RESAMPLED_DATA.csv"
)

time_aggregation.to_csv(
    "FINANCIAL_TIME_AGGREGATION.csv"
)

print("\nAll Time-Series Results Exported Successfully.")

print("\nTask 04 Completed Successfully!")
