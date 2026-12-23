
import pandas as pd
import numpy as np


# STEP 1: EXTRACT FINANCIAL DATA

print("=" * 60)
print("COMPLETE FINANCIAL ETL PIPELINE")
print("=" * 60)

print("\nSTEP 1: Extracting Financial Market Data...")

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

print("\nRaw Financial Dataset:")
print(market_data)


# STEP 2: DATA CLEANING

print("\nSTEP 2: Cleaning Financial Data...")

market_data["Timestamp"] = pd.to_datetime(
    market_data["Timestamp"]
)

market_data = market_data.sort_values(
    ["Symbol", "Timestamp"]
).copy()

print("\nMissing Values Before Cleaning:")
print(market_data.isnull().sum())

market_data["Price"] = (
    market_data.groupby("Symbol")["Price"]
    .transform(
        lambda x: x.interpolate(method="linear")
    )
)

market_data["Price"] = (
    market_data.groupby("Symbol")["Price"].ffill()
)

market_data["Price"] = (
    market_data.groupby("Symbol")["Price"].bfill()
)

print("\nMissing Values After Cleaning:")
print(market_data.isnull().sum())


# STEP 3: GROUPBY AGGREGATION

print("\nSTEP 3: Performing Financial Aggregation...")

stock_summary = market_data.groupby("Symbol").agg({
    "Price": ["mean", "max", "min"],
    "Volume": ["sum", "mean"]
})

print("\nStock Summary:")
print(stock_summary)


# STEP 4: MERGE FINANCIAL INFORMATION

print("\nSTEP 4: Merging Company Information...")

company_info = pd.DataFrame({
    "Symbol": ["AAPL", "GOOGL", "MSFT"],
    "Company": ["Apple", "Alphabet", "Microsoft"]
})

company_data = pd.merge(
    market_data,
    company_info,
    on="Symbol",
    how="left"
)

print("\nMerged Financial Dataset:")
print(company_data)


# STEP 5: TIME SERIES TRANSFORMATION

print("\nSTEP 5: Calculating Moving Averages...")

company_data["Moving_Average"] = (
    company_data.groupby("Symbol")["Price"]
    .transform(
        lambda x: x.rolling(window=5).mean()
    )
)

print("\nFinancial Moving Average Results:")
print(company_data[[
    "Timestamp",
    "Symbol",
    "Price",
    "Moving_Average"
]])


# STEP 6: TIME-BASED RESAMPLING

print("\nSTEP 6: Performing 5-Minute Resampling...")

resampled_data = (
    company_data
    .set_index("Timestamp")
    .groupby("Symbol")
    .resample("5min")["Price"]
    .mean()
)

print("\nResampled Financial Data:")
print(resampled_data)


# STEP 7: CREATE MULTIINDEX DATASET

print("\nSTEP 7: Creating MultiIndex Dataset...")

multi_index_data = company_data.set_index(
    ["Symbol", "Timestamp"]
)

print("\nMultiIndex Financial Dataset:")
print(multi_index_data.head(10))


# STEP 8: LOAD FINAL DATASETS

print("\nSTEP 8: Exporting Final Financial Datasets...")

company_data.to_csv(
    "FINAL_FINANCIAL_DATA.csv",
    index=False
)

stock_summary.to_csv(
    "FINAL_STOCK_SUMMARY.csv"
)

resampled_data.to_csv(
    "FINAL_RESAMPLED_DATA.csv"
)

multi_index_data.to_csv(
    "FINAL_MULTIINDEX_DATA.csv"
)

print("\nAll Final Datasets Exported Successfully!")


# STEP 9: PIPELINE VERIFICATION


# STEP 9: PIPELINE VERIFICATION

print("\nSTEP 9: Verifying Final Pipeline...")

print("\nTotal Records:", len(company_data))

print("Total Stocks:", company_data["Symbol"].nunique())

print("\nMissing Values in Original Data Columns:")

print(
    company_data[
        ["Timestamp", "Symbol", "Price", "Volume", "Company"]
    ].isnull().sum()
)

print(
    "\nRemaining Missing Values in Original Data:",
    company_data[
        ["Timestamp", "Symbol", "Price", "Volume", "Company"]
    ].isnull().sum().sum()
)

print(
    "\nMissing Moving Average Values:",
    company_data["Moving_Average"].isnull().sum()
)

print("\n" + "=" * 60)
print("FINANCIAL ETL PIPELINE COMPLETED SUCCESSFULLY!")
print("=" * 60)

