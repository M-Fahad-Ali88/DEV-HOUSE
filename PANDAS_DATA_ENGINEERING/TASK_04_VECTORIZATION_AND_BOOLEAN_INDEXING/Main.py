
import pandas as pd
import numpy as np
import time
from pathlib import Path

DATASET_PATH = Path("DATASET/financial_data_categorical.pkl")
RESULTS_PATH = Path("RESULTS")

print("Loading categorical financial dataset...")

df = pd.read_pickle(DATASET_PATH)

print("\nDataset Shape:", df.shape)

print("\nPerforming Vectorized Calculations...")

start_time = time.perf_counter()

df["Price_Change"] = df["Close"] - df["Open"]

df["Percentage_Return"] = (
    (df["Close"] - df["Open"]) / df["Open"]
) * 100

df["Price_Range"] = df["High"] - df["Low"]

df["Trade_Value"] = df["Close"] * df["Volume"]

vectorized_time = time.perf_counter() - start_time

print("\nVectorized Calculations Completed.")

print("\nApplying Boolean Masks...")

start_time = time.perf_counter()

profitable_trades = df[
    (df["Percentage_Return"] > 0) &
    (df["Volume"] > 50000)
]

filtering_time = time.perf_counter() - start_time

print("\nBoolean Filtering Results")
print("-------------------------")

print("Total Records:", len(df))
print("Filtered Records:", len(profitable_trades))

print("\nVectorization Benchmark")
print("-----------------------")

print(f"Vectorized Calculation Time: {vectorized_time:.6f} seconds")
print(f"Boolean Filtering Time: {filtering_time:.6f} seconds")

print("\nChecking Results...")

print("Price Change Correct:",
      np.allclose(
          df["Price_Change"],
          df["Close"] - df["Open"]
      ))

print("Trade Value Correct:",
      np.allclose(
          df["Trade_Value"],
          df["Close"] * df["Volume"]
      ))

print("Boolean Conditions Correct:",
      (
          (profitable_trades["Percentage_Return"] > 0) &
          (profitable_trades["Volume"] > 50000)
      ).all()
)

print("\nSaving Results...")

df.head(1000).to_csv(
    RESULTS_PATH / "vectorized_preview.csv",
    index=False
)

profitable_trades.to_pickle(
    RESULTS_PATH / "profitable_trades.pkl"
)

print("\nTASK 04 COMPLETED SUCCESSFULLY!")
