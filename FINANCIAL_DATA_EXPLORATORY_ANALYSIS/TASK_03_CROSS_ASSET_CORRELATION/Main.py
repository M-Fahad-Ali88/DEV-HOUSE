
import pandas as pd
from pathlib import Path

print("=" * 70)
print("CROSS-ASSET CORRELATION ANALYSIS")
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

# STEP 2: Convert data into asset-based format

pivot_data = data.pivot(
    index="Timestamp",
    columns="Symbol",
    values="Price"
)

print("\nSTEP 2: ASSET PRICE MATRIX")
print(pivot_data)

# STEP 3: Calculate Pearson correlation

pearson_corr = pivot_data.corr(method="pearson")

print("\nSTEP 3: PEARSON CORRELATION MATRIX")
print(pearson_corr.round(4))

# STEP 4: Calculate Spearman correlation

spearman_corr = pivot_data.corr(method="spearman")

print("\nSTEP 4: SPEARMAN CORRELATION MATRIX")
print(spearman_corr.round(4))

# STEP 5: Calculate covariance matrix

covariance_matrix = pivot_data.cov()

print("\nSTEP 5: COVARIANCE MATRIX")
print(covariance_matrix.round(4))

# STEP 6: Identify asset relationships

print("\nSTEP 6: ASSET RELATIONSHIP ANALYSIS")

assets = list(pivot_data.columns)

for i in range(len(assets)):

    for j in range(i + 1, len(assets)):

        asset_1 = assets[i]
        asset_2 = assets[j]

        correlation = pearson_corr.loc[
            asset_1, asset_2
        ]

        print(f"\n{asset_1} vs {asset_2}")
        print("Correlation:", round(correlation, 4))

        if correlation > 0.7:
            print("Relationship: Strong Positive")

        elif correlation > 0.3:
            print("Relationship: Moderate Positive")

        elif correlation < -0.7:
            print("Relationship: Strong Negative")

        elif correlation < -0.3:
            print("Relationship: Moderate Negative")

        else:
            print("Relationship: Weak Linear")

# STEP 7: Export correlation results

output_folder = Path("CORRELATION_RESULTS")
output_folder.mkdir(exist_ok=True)

pearson_corr.to_csv(
    output_folder / "PEARSON_CORRELATION.csv"
)

spearman_corr.to_csv(
    output_folder / "SPEARMAN_CORRELATION.csv"
)

covariance_matrix.to_csv(
    output_folder / "COVARIANCE_MATRIX.csv"
)

pivot_data.to_csv(
    output_folder / "ASSET_PRICE_MATRIX.csv"
)

print("\nSTEP 7: RESULTS EXPORTED")

print("Output Folder:", output_folder.resolve())

print("\n" + "=" * 70)
print("TASK 03 COMPLETED SUCCESSFULLY")
print("=" * 70)
