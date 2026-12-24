
import pandas as pd
from pathlib import Path

print("=" * 65)
print("FINANCIAL DATA EXPLORATION")
print("=" * 65)

# Step 1: Load transformed financial dataset

file_path = Path(
    r"D:\DEV HOUSE\Python\FINANCIAL_DATA_ETL_PIPELINE"
    r"\TASK_05_COMPLETE_FINANCIAL_ETL_PIPELINE"
    r"\FINAL_FINANCIAL_DATA.csv"
)

data = pd.read_csv(file_path)

data["Timestamp"] = pd.to_datetime(data["Timestamp"])

print("\nSTEP 1: DATASET LOADED")
print("Dataset Shape:", data.shape)

# Step 2: Display first records

print("\nSTEP 2: FIRST FIVE RECORDS")
print(data.head())

# Step 3: Dataset information

print("\nSTEP 3: DATASET INFORMATION")
data.info()

# Step 4: Statistical overview

print("\nSTEP 4: STATISTICAL OVERVIEW")
print(data.describe())

# Step 5: Missing values

print("\nSTEP 5: MISSING VALUES")
print(data.isnull().sum())

# Step 6: Asset distribution

print("\nSTEP 6: ASSET DISTRIBUTION")
print(data["Symbol"].value_counts())

# Step 7: Company information

print("\nSTEP 7: UNIQUE COMPANIES")
print(data["Company"].unique())

# Step 8: Price overview by asset

print("\nSTEP 8: PRICE SUMMARY BY ASSET")

price_summary = data.groupby("Symbol")["Price"].agg(
    ["mean", "min", "max", "std"]
)

print(price_summary)

# Step 9: Sort financial records

data = data.sort_values(
    by=["Symbol", "Timestamp"]
).reset_index(drop=True)

print("\nSTEP 9: SORTED FINANCIAL DATA")
print(data.head(10))

# Step 10: Export explored dataset

output_path = Path("EXPLORED_FINANCIAL_DATA.csv")

data.to_csv(output_path, index=False)

print("\nExplored dataset exported successfully.")

print("\n" + "=" * 65)
print("TASK 01 COMPLETED SUCCESSFULLY")
print("=" * 65)
