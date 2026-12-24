
import pandas as pd
from pathlib import Path

print("=" * 70)
print("STATISTICAL DISTRIBUTION ANALYSIS")
print("=" * 70)

# STEP 1: Load explored financial dataset

file_path = Path(
    r"D:\DEV HOUSE\Python\FINANCIAL_DATA_EXPLORATORY_ANALYSIS"
    r"\TASK_01_FINANCIAL_DATA_EXPLORATION"
    r"\EXPLORED_FINANCIAL_DATA.csv"
)

data = pd.read_csv(file_path)

print("\nSTEP 1: FINANCIAL DATA LOADED")
print("Dataset Shape:", data.shape)

# STEP 2: Calculate statistical metrics

print("\nSTEP 2: STATISTICAL DISTRIBUTION METRICS")

metrics = data.groupby("Symbol")["Price"].agg(
    Mean="mean",
    Median="median",
    Minimum="min",
    Maximum="max",
    Variance="var",
    Standard_Deviation="std",
    Skewness="skew"
)

# STEP 3: Calculate additional metrics

metrics["Range"] = (
    metrics["Maximum"] - metrics["Minimum"]
)

metrics["Kurtosis"] = data.groupby(
    "Symbol"
)["Price"].apply(pd.Series.kurt)

metrics["Q1"] = data.groupby(
    "Symbol"
)["Price"].quantile(0.25)

metrics["Q2"] = data.groupby(
    "Symbol"
)["Price"].quantile(0.50)

metrics["Q3"] = data.groupby(
    "Symbol"
)["Price"].quantile(0.75)

metrics["IQR"] = metrics["Q3"] - metrics["Q1"]

print(metrics.round(4))

# STEP 4: Calculate mode

print("\nSTEP 4: MODE ANALYSIS")

for symbol, group in data.groupby("Symbol"):

    mode_values = group["Price"].mode()

    print(f"\n{symbol} Mode:")
    print(mode_values.tolist())

# STEP 5: Interpret distribution

print("\nSTEP 5: DISTRIBUTION INTERPRETATION")

for symbol, row in metrics.iterrows():

    print(f"\nAsset: {symbol}")

    if row["Skewness"] > 0:
        print("Distribution: Positively Skewed")

    elif row["Skewness"] < 0:
        print("Distribution: Negatively Skewed")

    else:
        print("Distribution: Symmetrical")

    if row["Kurtosis"] > 0:
        print("Kurtosis: Heavy-tailed")

    elif row["Kurtosis"] < 0:
        print("Kurtosis: Light-tailed")

    else:
        print("Kurtosis: Similar to Normal Distribution")

# STEP 6: Export statistical results

output_path = Path("STATISTICAL_DISTRIBUTION_RESULTS.csv")

metrics.to_csv(output_path)

print("\nSTEP 6: RESULTS EXPORTED")
print("Output File:", output_path.resolve())

print("\n" + "=" * 70)
print("TASK 02 COMPLETED SUCCESSFULLY")
print("=" * 70)
