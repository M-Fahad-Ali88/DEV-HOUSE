
import pandas as pd
from pathlib import Path

print("=" * 70)
print("OUTLIER DETECTION AND ANALYSIS")
print("=" * 70)

# STEP 1: Load financial dataset

file_path = Path(
    r"D:\DEV HOUSE\Python\FINANCIAL_DATA_EXPLORATORY_ANALYSIS"
    r"\TASK_01_FINANCIAL_DATA_EXPLORATION"
    r"\EXPLORED_FINANCIAL_DATA.csv"
)

data = pd.read_csv(file_path)

print("\nSTEP 1: FINANCIAL DATA LOADED")
print("Dataset Shape:", data.shape)

# STEP 2: Define columns for outlier detection

columns = ["Price", "Volume"]

data["Timestamp"] = pd.to_datetime(data["Timestamp"])

# STEP 3: Initialize result columns

for column in columns:
    data[f"{column}_OUTLIER"] = False
    data[f"{column}_ZSCORE"] = 0.0

summary_results = []

# STEP 4: Detect outliers separately for each asset

print("\nSTEP 2: DETECTING OUTLIERS")

for symbol in data["Symbol"].unique():

    asset_data = data[data["Symbol"] == symbol]

    print(f"\nASSET: {symbol}")

    for column in columns:

        values = asset_data[column]

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = q3 - q1

        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)

        mean_value = values.mean()
        std_value = values.std()

        # IQR outlier detection

        outlier_condition = (
            (values < lower_limit) |
            (values > upper_limit)
        )

        data.loc[
            asset_data.index,
            f"{column}_OUTLIER"
        ] = outlier_condition

        # Z-score calculation

        if std_value != 0:
            z_scores = (values - mean_value) / std_value
        else:
            z_scores = pd.Series(
                0.0,
                index=values.index
            )

        data.loc[
            asset_data.index,
            f"{column}_ZSCORE"
        ] = z_scores

        zscore_outliers = z_scores.abs() > 3

        # Store summary

        summary_results.append({
            "Symbol": symbol,
            "Metric": column,
            "Q1": q1,
            "Q3": q3,
            "IQR": iqr,
            "Lower_Limit": lower_limit,
            "Upper_Limit": upper_limit,
            "Mean": mean_value,
            "Standard_Deviation": std_value,
            "IQR_Outlier_Count": outlier_condition.sum(),
            "ZScore_Outlier_Count": zscore_outliers.sum()
        })

        print(f"\nMetric: {column}")
        print("Q1:", round(q1, 3))
        print("Q3:", round(q3, 3))
        print("IQR:", round(iqr, 3))
        print("Lower Limit:", round(lower_limit, 3))
        print("Upper Limit:", round(upper_limit, 3))
        print("IQR Outliers:", outlier_condition.sum())
        print("Z-Score Outliers:", zscore_outliers.sum())

# STEP 5: Identify all records containing outliers

data["ANY_OUTLIER"] = (
    data["Price_OUTLIER"] |
    data["Volume_OUTLIER"]
)

outlier_records = data[data["ANY_OUTLIER"]].copy()

print("\nSTEP 3: OUTLIER RECORDS")

if outlier_records.empty:
    print("No outlier records detected.")
else:
    print(
        outlier_records[
            [
                "Timestamp",
                "Symbol",
                "Price",
                "Volume",
                "Price_OUTLIER",
                "Volume_OUTLIER"
            ]
        ].to_string(index=False)
    )

# STEP 6: Generate outlier summary

summary = pd.DataFrame(summary_results)

print("\nSTEP 4: OUTLIER SUMMARY")

print(
    summary[
        [
            "Symbol",
            "Metric",
            "IQR_Outlier_Count",
            "ZScore_Outlier_Count"
        ]
    ].to_string(index=False)
)

# STEP 7: Export results

data.to_csv(
    "OUTLIER_DETECTION_RESULTS.csv",
    index=False
)

outlier_records.to_csv(
    "DETECTED_OUTLIER_RECORDS.csv",
    index=False
)

summary.to_csv(
    "OUTLIER_SUMMARY.csv",
    index=False
)

print("\nSTEP 5: RESULTS EXPORTED")

print("Detailed Results: OUTLIER_DETECTION_RESULTS.csv")
print("Outlier Records: DETECTED_OUTLIER_RECORDS.csv")
print("Outlier Summary: OUTLIER_SUMMARY.csv")

print("\n" + "=" * 70)
print("TASK 05 COMPLETED SUCCESSFULLY")
print("=" * 70)
