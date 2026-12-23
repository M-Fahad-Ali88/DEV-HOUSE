
import pandas as pd

# STEP 1: Load Cleaned Financial Data

print("Loading Cleaned Financial Data...")

market_data = pd.read_csv(
    "../TASK_01_FINANCIAL_TIME_SERIES_ETL/CLEANED_MARKET_DATA.csv"
)

print("\nFinancial Dataset:")
print(market_data)


# STEP 2: Convert Timestamp to Datetime

print("\nConverting Timestamp...")

market_data["Timestamp"] = pd.to_datetime(
    market_data["Timestamp"]
)


# STEP 3: Group Data by Stock Symbol

print("\nGrouping Financial Data by Symbol...")

grouped_data = market_data.groupby("Symbol")


# STEP 4: Calculate Aggregations

print("\nPerforming Financial Aggregations...")

aggregation_results = grouped_data.agg({
    "Price": ["mean", "max", "min"],
    "Volume": ["sum", "mean"]
})

print("\nStock-wise Aggregation Results:")
print(aggregation_results)


# STEP 5: Create MultiIndex DataFrame

print("\nCreating MultiIndex...")

multi_index_data = market_data.set_index(
    ["Symbol", "Timestamp"]
)

print("\nMultiIndex Financial Dataset:")
print(multi_index_data)


# STEP 6: Calculate Average Price Using MultiIndex

print("\nAverage Price by Stock:")

average_prices = multi_index_data.groupby(
    level="Symbol"
)["Price"].mean()

print(average_prices)


# STEP 7: Export Aggregated Results

aggregation_results.to_csv(
    "STOCK_AGGREGATION_RESULTS.csv"
)

print("\nAggregation Results Exported Successfully.")


# STEP 8: Export MultiIndex Dataset

multi_index_data.to_csv(
    "MULTIINDEX_FINANCIAL_DATA.csv"
)

print("\nMultiIndex Dataset Exported Successfully.")

print("\nTask 02 Completed Successfully!")
