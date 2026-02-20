import pandas as pd
import matplotlib.pyplot as plt
import glob
import os

cleaned_path = "data/clean/"
files = glob.glob(os.path.join(cleaned_path, "*.csv"))

def show_stock_charts(df, stock_name):
    print(f"\nShowing charts for: {stock_name}")

    df['Date'] = pd.to_datetime(df['Date'])

    plt.figure(figsize=(10, 5))
    plt.plot(df['Date'], df['Close'])
    plt.title(f"{stock_name} - Closing Price Trend")
    plt.grid()
    plt.show()

    plt.figure(figsize=(10, 5))
    plt.plot(df['Date'], df['Volume'])
    plt.title(f"{stock_name} - Volume Trend")
    plt.grid()
    plt.show()

    df['Daily_Return'] = df['Close'].pct_change()
    plt.figure(figsize=(10, 5))
    plt.bar(df['Date'], df['Daily_Return'])
    plt.title(f"{stock_name} - Daily Returns")
    plt.grid()
    plt.show()

    df['MA20'] = df['Close'].rolling(20).mean()
    df['MA50'] = df['Close'].rolling(50).mean()

    plt.figure(figsize=(10, 5))
    plt.plot(df['Date'], df['Close'], label="Close")
    plt.plot(df['Date'], df['MA20'], label="MA20")
    plt.plot(df['Date'], df['MA50'], label="MA50")
    plt.title(f"{stock_name} - Moving Averages")
    plt.legend()
    plt.grid()
    plt.show()


# -------------------------------
# FIXED STOCK NAME EXTRACTION
# -------------------------------
for file in files:
    df = pd.read_csv(file)

    # This fixes your exact problem
    stock = os.path.basename(file).replace("_clean.csv", "")

    show_stock_charts(df, stock)