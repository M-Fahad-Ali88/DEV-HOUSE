
import pandas as pd
import numpy as np
import time
from pathlib import Path

DATASET_PATH = Path("DATASET/financial_data.csv")
RESULTS_PATH = Path("RESULTS")

print("Loading financial dataset...")

df = pd.read_csv(DATASET_PATH)

print("\nOriginal Data Types:")
print(df.dtypes)

baseline_memory = df.memory_usage(deep=True).sum()

print(f"\nOriginal Memory: {baseline_memory / (1024 ** 2):.2f} MB")

print("\nOptimizing Timestamp...")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])

print("Timestamp converted successfully.")

print("\nOptimizing Integer Columns...")

df["Volume"] = pd.to_numeric(
    df["Volume"],
    downcast="integer"
)

print("Volume converted to:", df["Volume"].dtype)

print("\nTesting Floating-Point Precision...")

price_columns = ["Open", "High", "Low", "Close"]

precision_results = []

for column in price_columns:

    original = df[column].to_numpy()

    reduced = original.astype(np.float32)

    max_error = np.max(np.abs(original - reduced))

    precision_results.append({
        "Column": column,
        "Original Type": df[column].dtype,
        "Test Type": "float32",
        "Maximum Absolute Error": max_error
    })

    print(f"{column}: Maximum float32 error = {max_error:.10f}")

print("\nKeeping financial prices as float64 for precision.")

optimized_memory = df.memory_usage(deep=True).sum()

memory_saved = baseline_memory - optimized_memory

percentage_saved = (
    memory_saved / baseline_memory
) * 100

print("\nOptimized Data Types:")
print(df.dtypes)

print("\nMemory Optimization Results")
print("---------------------------")

print(f"Original Memory: {baseline_memory / (1024 ** 2):.2f} MB")
print(f"Optimized Memory: {optimized_memory / (1024 ** 2):.2f} MB")
print(f"Memory Saved: {memory_saved / (1024 ** 2):.2f} MB")
print(f"Memory Reduction: {percentage_saved:.2f}%")

print("\nSaving optimized dataset...")

df.to_pickle(
    DATASET_PATH.parent / "financial_data_optimized.pkl"
)

memory_report = pd.DataFrame({
    "Metric": [
        "Original Memory (MB)",
        "Optimized Memory (MB)",
        "Memory Saved (MB)",
        "Memory Reduction (%)"
    ],
    "Value": [
        baseline_memory / (1024 ** 2),
        optimized_memory / (1024 ** 2),
        memory_saved / (1024 ** 2),
        percentage_saved
    ]
})

memory_report.to_csv(
    RESULTS_PATH / "dtype_optimization_report.csv",
    index=False
)

pd.DataFrame(precision_results).to_csv(
    RESULTS_PATH / "precision_analysis.csv",
    index=False
)

print("\nTASK 02 COMPLETED SUCCESSFULLY!")
