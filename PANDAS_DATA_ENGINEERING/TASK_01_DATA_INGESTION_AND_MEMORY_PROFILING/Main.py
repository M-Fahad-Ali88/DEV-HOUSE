
import pandas as pd
import numpy as np
import time
from pathlib import Path

DATASET_PATH = Path("DATASET/financial_data.csv")
RESULTS_PATH = Path("RESULTS")

DATASET_PATH.parent.mkdir(exist_ok=True)
RESULTS_PATH.mkdir(exist_ok=True)

ROWS = 2_000_000

print("Generating financial dataset...")

start_time = time.perf_counter()

rng = np.random.default_rng(42)

df = pd.DataFrame({
    "Timestamp": pd.date_range(
        start="2025-01-01",
        periods=ROWS,
        freq="s"
    ),
    "Symbol": rng.choice(
        ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"],
        size=ROWS
    ),
    "Open": rng.uniform(100, 500, ROWS),
    "High": rng.uniform(500, 700, ROWS),
    "Low": rng.uniform(50, 100, ROWS),
    "Close": rng.uniform(100, 500, ROWS),
    "Volume": rng.integers(1000, 100000, ROWS)
})

generation_time = time.perf_counter() - start_time

print("\nSaving dataset...")

df.to_csv(DATASET_PATH, index=False)

print("\nLoading financial dataset...")

start_time = time.perf_counter()

df = pd.read_csv(DATASET_PATH)

loading_time = time.perf_counter() - start_time

print("\nDataset Information")
print("-------------------")

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Shape:", df.shape)

print("\nColumn Data Types:")
print(df.dtypes)

memory_bytes = df.memory_usage(deep=True).sum()
memory_mb = memory_bytes / (1024 ** 2)

print("\nBaseline Memory Usage")
print("---------------------")
print(f"Memory: {memory_mb:.2f} MB")

print("\nIndividual Column Memory:")
print(df.memory_usage(deep=True))

print("\nExecution Results")
print("-----------------")
print(f"Generation Time: {generation_time:.2f} seconds")
print(f"Loading Time: {loading_time:.2f} seconds")

df.head(10).to_csv(
    RESULTS_PATH / "dataset_preview.csv",
    index=False
)

df.memory_usage(deep=True).to_csv(
    RESULTS_PATH / "baseline_memory.csv"
)

print("\nTask 01 completed successfully!")
