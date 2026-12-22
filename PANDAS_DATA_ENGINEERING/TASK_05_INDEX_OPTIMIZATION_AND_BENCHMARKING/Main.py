
import pandas as pd
import time
import statistics
from pathlib import Path

DATASET_PATH = Path("DATASET/financial_data_categorical.pkl")
RESULTS_PATH = Path("RESULTS")

print("Loading financial dataset...")

df = pd.read_pickle(DATASET_PATH)

print("Dataset Shape:", df.shape)

print("\nOriginal Index:")
print(df.index)

original_memory = df.memory_usage(deep=True).sum()

print(f"\nOriginal Memory: {original_memory / (1024 ** 2):.2f} MB")

print("\nPreparing Date Range...")

target_date = df["Timestamp"].iloc[1000000]

start_date = target_date - pd.Timedelta(seconds=500)
end_date = target_date + pd.Timedelta(seconds=500)

# Method 1: Boolean Filtering

def boolean_filter():
    return df[
        (df["Timestamp"] >= start_date) &
        (df["Timestamp"] <= end_date)
    ]

boolean_times = []

for _ in range(5):
    start = time.perf_counter()
    boolean_result = boolean_filter()
    boolean_times.append(time.perf_counter() - start)

boolean_time = statistics.median(boolean_times)

print("\nBoolean Filtering Completed.")

# Method 2: DatetimeIndex Retrieval

print("\nCreating DatetimeIndex...")

indexed_df = df.set_index("Timestamp").sort_index()

print("Index Type:", type(indexed_df.index).__name__)

def indexed_filter():
    return indexed_df.loc[start_date:end_date]

indexed_times = []

for _ in range(5):
    start = time.perf_counter()
    indexed_result = indexed_filter()
    indexed_times.append(time.perf_counter() - start)

indexed_time = statistics.median(indexed_times)

print("\nIndex Benchmark Results")
print("-----------------------")

print(f"Boolean Filtering: {boolean_time:.6f} seconds")
print(f"DatetimeIndex Retrieval: {indexed_time:.6f} seconds")

if indexed_time > 0:
    speedup = boolean_time / indexed_time
    print(f"Index Retrieval Speedup: {speedup:.2f}x")

# Validate Results

print("\nChecking Results...")

print("Same Number of Records:",
      len(boolean_result) == len(indexed_result))

print("Same Records:",
      boolean_result.reset_index(drop=True).equals(
          indexed_result.reset_index()
      ))

# Memory Comparison

indexed_memory = indexed_df.memory_usage(deep=True).sum()

print("\nMemory Comparison")
print("-----------------")

print(f"Original Memory: {original_memory / (1024 ** 2):.2f} MB")
print(f"Indexed Memory: {indexed_memory / (1024 ** 2):.2f} MB")

# Save Indexed Dataset

print("\nSaving Indexed Dataset...")

indexed_df.to_pickle(
    DATASET_PATH.parent / "financial_data_indexed.pkl"
)

# Save Benchmark Report

report = pd.DataFrame({
    "Metric": [
        "Boolean Filtering Time",
        "DatetimeIndex Retrieval Time",
        "Original Memory (MB)",
        "Indexed Memory (MB)",
        "Records Retrieved"
    ],
    "Value": [
        boolean_time,
        indexed_time,
        original_memory / (1024 ** 2),
        indexed_memory / (1024 ** 2),
        len(indexed_result)
    ]
})

report.to_csv(
    RESULTS_PATH / "index_optimization_report.csv",
    index=False
)

print("\nTASK 05 COMPLETED SUCCESSFULLY!")
