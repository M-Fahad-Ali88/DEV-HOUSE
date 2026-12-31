
import numpy as np
import pandas as pd
import json
from pathlib import Path


def prepare_financial_vectors():

    print("=" * 60)
    print("FINANCIAL VECTOR PREPARATION")
    print("=" * 60)

    project_root = Path(__file__).resolve().parent.parent

    input_file = (
        project_root
        / "TASK_02_NUMERICAL_FEATURE_EXTRACTION"
        / "financial_market_data.csv"
    )

    output_file = Path(__file__).resolve().parent / "financial_vectors_prepared.csv"

    if not input_file.exists():

        print("[FAIL] Input dataset not found")
        return

    dataframe = pd.read_csv(input_file)

    print("\n[PASS] Financial dataset loaded")
    print("[INFO] Original records:", len(dataframe))

    feature_columns = [
        "Daily_Return",
        "Volume_Change",
        "Price_vs_MA5",
        "Volatility_5D"
    ]

    print("\nChecking missing values...")

    print(dataframe[feature_columns].isnull().sum())

    dataframe = dataframe.dropna(
        subset=feature_columns
    ).copy()

    print("\n[PASS] Missing feature records removed")
    print("[INFO] Valid records:", len(dataframe))

    feature_matrix = dataframe[
        feature_columns
    ].to_numpy(dtype=np.float64)

    print("\nStandardizing financial features...")

    feature_mean = feature_matrix.mean(axis=0)

    feature_std = feature_matrix.std(axis=0)

    if np.any(feature_std == 0):

        raise ValueError("A feature has zero standard deviation")

    standardized_matrix = (
        feature_matrix - feature_mean
    ) / feature_std

    print("[PASS] Feature standardization completed")

    normalized_columns = [
        "Normalized_Daily_Return",
        "Normalized_Volume_Change",
        "Normalized_Price_vs_MA5",
        "Normalized_Volatility_5D"
    ]

    for index, column in enumerate(normalized_columns):

        dataframe[column] = standardized_matrix[:, index]

    print("\nCreating four-dimensional vectors...")

    dataframe["Embedding"] = [
        json.dumps(vector.tolist())
        for vector in standardized_matrix
    ]

    print("[PASS] Four-dimensional vectors generated")

    dataframe.to_csv(
        output_file,
        index=False
    )

    print("\n[PASS] Prepared vector dataset saved")

    print("\nVector Information:")

    print("Vector dimensions:", standardized_matrix.shape[1])

    print("Total vectors:", standardized_matrix.shape[0])

    print("\nStandardized feature means:")

    print(standardized_matrix.mean(axis=0))

    print("\nStandardized feature standard deviations:")

    print(standardized_matrix.std(axis=0))

    print("\nExample financial vector:")

    print(dataframe["Embedding"].iloc[0])

    print("\nFirst five prepared records:")

    print(
        dataframe[
            ["Symbol", "Date", "Embedding"]
        ].head()
    )

    print("\n[PASS] TASK 03 COMPLETED")


if __name__ == "__main__":

    prepare_financial_vectors()
