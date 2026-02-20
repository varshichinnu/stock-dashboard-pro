import pandas as pd
import os

CLEAN_FOLDER = "data/clean/"
TRANSFORM_FOLDER = "data/transformed/"

# Create transformed folder if not exists
os.makedirs(TRANSFORM_FOLDER, exist_ok=True)

# List all cleaned CSV files
files = [f for f in os.listdir(CLEAN_FOLDER) if f.endswith(".csv")]

for file in files:
    print(f"Transforming file: {file}")

    # Load cleaned data
    df = pd.read_csv(CLEAN_FOLDER + file)

    # --- Technical Indicators ---

    # 1. Daily Returns
    df["Daily_Return"] = df["Close"].pct_change()

    # 2. Moving Averages
    df["SMA_5"] = df["Close"].rolling(window=5).mean()
    df["SMA_10"] = df["Close"].rolling(window=10).mean()

    # 3. EMA (Exponential Moving Average)
    df["EMA_10"] = df["Close"].ewm(span=10, adjust=False).mean()

    # 4. Volatility (Standard Deviation)
    df["Volatility"] = df["Close"].rolling(window=5).std()

    # Drop rows with NaN created by rolling windows
    df = df.dropna()

    # Save transformed file
    transformed_file_path = TRANSFORM_FOLDER + "transformed_" + file
    df.to_csv(transformed_file_path, index=False)

    print(f"Saved transformed file: {transformed_file_path}")

print("\nTransformation Completed Successfully! 🚀")