import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

print("=" * 70)
print("FINANCIAL DATA VISUALIZATION")
print("=" * 70)

# STEP 1: LOAD DATASETS

base_path = Path(
    r"D:\DEV HOUSE\Python\FINANCIAL_DATA_EXPLORATORY_ANALYSIS"
)

data_path = (
    base_path
    / "TASK_01_FINANCIAL_DATA_EXPLORATION"
    / "EXPLORED_FINANCIAL_DATA.csv"
)

moving_average_path = (
    base_path
    / "TASK_04_MOVING_AVERAGE_ANALYSIS"
    / "MOVING_AVERAGE_RESULTS.csv"
)

data = pd.read_csv(data_path)
moving_data = pd.read_csv(moving_average_path)

data["Timestamp"] = pd.to_datetime(data["Timestamp"])
moving_data["Timestamp"] = pd.to_datetime(
    moving_data["Timestamp"]
)

data = data.sort_values(["Symbol", "Timestamp"])
moving_data = moving_data.sort_values(
    ["Symbol", "Timestamp"]
)

print("\nSTEP 1: DATASETS LOADED")
print("Financial Dataset Shape:", data.shape)
print("Moving Average Dataset Shape:", moving_data.shape)

# STEP 2: CREATE OUTPUT DIRECTORY

output_path = Path("VISUALIZATION_OUTPUTS")
output_path.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")

print("\nSTEP 2: VISUALIZATION DIRECTORY CREATED")
print("Output Directory:", output_path.resolve())

# STEP 3: CORRELATION HEATMAP

print("\nSTEP 3: GENERATING CORRELATION HEATMAP")

price_matrix = data.pivot(
    index="Timestamp",
    columns="Symbol",
    values="Price"
)

correlation_matrix = price_matrix.corr()

plt.figure(figsize=(9, 6))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    linewidths=0.5,
    fmt=".2f"
)

plt.title("Cross-Asset Price Correlation")
plt.tight_layout()

plt.savefig(
    output_path / "CORRELATION_HEATMAP.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Correlation Heatmap Exported.")

# STEP 4: PRICE DISTRIBUTION PLOT

print("\nSTEP 4: GENERATING PRICE DISTRIBUTION PLOT")

plt.figure(figsize=(10, 6))

for symbol in sorted(data["Symbol"].unique()):

    asset_data = data[data["Symbol"] == symbol]

    sns.histplot(
        data=asset_data,
        x="Price",
        kde=True,
        label=symbol,
        alpha=0.35
    )

plt.title("Financial Asset Price Distributions")
plt.xlabel("Price")
plt.ylabel("Frequency")
plt.legend(title="Assets")
plt.tight_layout()

plt.savefig(
    output_path / "PRICE_DISTRIBUTIONS.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Price Distribution Chart Exported.")

# STEP 5: PRICE BOXPLOTS

print("\nSTEP 5: GENERATING PRICE BOXPLOTS")

plt.figure(figsize=(9, 6))

sns.boxplot(
    data=data,
    x="Symbol",
    y="Price"
)

plt.title("Price Distribution Comparison")
plt.xlabel("Financial Assets")
plt.ylabel("Price")
plt.tight_layout()

plt.savefig(
    output_path / "PRICE_BOXPLOTS.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Price Boxplot Exported.")

# STEP 6: MOVING AVERAGE COMPARISON

print("\nSTEP 6: GENERATING MOVING AVERAGE CHARTS")

for symbol in sorted(moving_data["Symbol"].unique()):

    asset_data = moving_data[
        moving_data["Symbol"] == symbol
    ].copy()

    plt.figure(figsize=(12, 6))

    plt.plot(
        asset_data["Timestamp"],
        asset_data["Price"],
        marker="o",
        label="Actual Price"
    )

    plt.plot(
        asset_data["Timestamp"],
        asset_data["SMA_3"],
        linestyle="--",
        label="SMA 3"
    )

    plt.plot(
        asset_data["Timestamp"],
        asset_data["SMA_5"],
        linestyle="--",
        label="SMA 5"
    )

    plt.plot(
        asset_data["Timestamp"],
        asset_data["SMA_7"],
        linestyle="--",
        label="SMA 7"
    )

    plt.title(f"{symbol} Price and Moving Averages")
    plt.xlabel("Timestamp")
    plt.ylabel("Price")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(
        output_path / f"{symbol}_MOVING_AVERAGES.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"{symbol} Moving Average Chart Exported.")

# STEP 7: MULTI-AXIS TIME-SERIES CHARTS

print("\nSTEP 7: GENERATING PRICE AND VOLUME CHARTS")

for symbol in sorted(data["Symbol"].unique()):

    asset_data = data[
        data["Symbol"] == symbol
    ].copy()

    fig, price_axis = plt.subplots(figsize=(12, 6))

    price_axis.plot(
        asset_data["Timestamp"],
        asset_data["Price"],
        marker="o",
        label="Price"
    )

    price_axis.set_xlabel("Timestamp")
    price_axis.set_ylabel("Price")

    volume_axis = price_axis.twinx()

    volume_axis.bar(
        asset_data["Timestamp"],
        asset_data["Volume"],
        alpha=0.25,
        label="Volume"
    )

    volume_axis.set_ylabel("Trading Volume")

    plt.title(f"{symbol} Price and Trading Volume")

    price_axis.tick_params(axis="x", rotation=45)

    price_lines, price_labels = price_axis.get_legend_handles_labels()

    volume_lines, volume_labels = volume_axis.get_legend_handles_labels()

    price_axis.legend(
        price_lines + volume_lines,
        price_labels + volume_labels,
        loc="upper left"
    )

    fig.tight_layout()

    fig.savefig(
        output_path / f"{symbol}_PRICE_VOLUME.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"{symbol} Price and Volume Chart Exported.")

# STEP 8: DISPLAY GENERATED FILES

print("\nSTEP 8: VISUALIZATION SUMMARY")

generated_files = sorted(output_path.glob("*.png"))

for file in generated_files:
    print(file.name)

print("\nTotal Charts Generated:", len(generated_files))

print("\nOutput Directory:", output_path.resolve())

print("\n" + "=" * 70)
print("TASK 06 COMPLETED SUCCESSFULLY")
print("=" * 70)