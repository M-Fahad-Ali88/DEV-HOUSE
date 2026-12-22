
import pandas as pd
import time
from pathlib import Path

DATASET_PATH = Path("DATASET/financial_data_optimized.pkl")
RESULTS_PATH = Path("RESULTS")

print("Loading optimized dataset...")

df = pd.read_pickle(DATASET_PATH)

original_memory = df.memory_usage(deep=True).sum()

print(f"\nOriginal Symbol Type: {df['Symbol'].dtype}")
print(f"Original Memory: {original_memory / (1024 ** 2):.2f} MB")

print("\nChecking unique stock symbols...")

print(df["Symbol"].value_counts())

print("\nConverting Symbol into category...")

df["Symbol"] = df["Symbol"].astype("category")

optimized_memory = df.memory_usage(deep=True).sum()

print("\nCategorical Information")
print("-----------------------")

print("Data Type:", df["Symbol"].dtype)
print("Categories:", df["Symbol"].cat.categories.tolist())
print("Category Codes:")
print(df["Symbol"].cat.codes.head())

memory_saved = original_memory - optimized_memory

percentage_saved = (
    memory_saved / original_memory
) * 100

print("\nMemory Optimization Results")
print("---------------------------")

print(f"Original Memory: {original_memory / (1024 ** 2):.2f} MB")
print(f"Optimized Memory: {optimized_memory / (1024 ** 2):.2f} MB")
print(f"Memory Saved: {memory_saved / (1024 ** 2):.2f} MB")
print(f"Memory Reduction: {percentage_saved:.2f}%")

print("\nBenchmarking Filtering Operations...")

start_time = time.perf_counter()

string_result = df["Symbol"].astype("str").eq("AAPL")

string_time = time.perf_counter() - start_time

start_time = time.perf_counter()

category_result = df["Symbol"].eq("AAPL")

category_time = time.perf_counter() - start_time

print(f"String Filtering Time: {string_time:.6f} seconds")
print(f"Category Filtering Time: {category_time:.6f} seconds")

print("\nSaving categorical dataset...")

df.to_pickle(
    DATASET_PATH.parent / "financial_data_categorical.pkl"
)

report = pd.DataFrame({
    "Metric": [
        "Original Memory (MB)",
        "Categorical Memory (MB)",
        "Memory Saved (MB)",
        "Memory Reduction (%)",
        "String Filtering Time",
        "Category Filtering Time"
    ],
    "Value": [
        original_memory / (1024 ** 2),
        optimized_memory / (1024 ** 2),
        memory_saved / (1024 ** 2),
        percentage_saved,
        string_time,
        category_time
    ]
})

report.to_csv(
    RESULTS_PATH / "categorical_optimization_report.csv",
    index=False
)

print("\nTASK 03 COMPLETED SUCCESSFULLY!")
