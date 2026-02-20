import yfinance as yf
import pandas as pd
import os
from datetime import datetime

# -------------------------------
# CONFIG
# -------------------------------
stocks = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS"]
days = 30  # last 30 days
today = datetime.now().strftime("%Y-%m-%d")

RAW_FOLDER = "data/raw/"

# Create folder if not exists
os.makedirs(RAW_FOLDER, exist_ok=True)

# -------------------------------
# INGESTION FUNCTION
# -------------------------------
def fetch_stock_data(ticker):
    print(f"Fetching data for: {ticker}")
    data = yf.download(ticker, period=f"{days}d", interval="1d")

    # Convert index to column
    data.reset_index(inplace=True)

    # Save raw data
    file_path = f"{RAW_FOLDER}{ticker.replace('.NS','')}_{today}.csv"
    data.to_csv(file_path, index=False)
    print(f"Saved: {file_path}")

# -------------------------------
# RUN FOR ALL STOCKS
# -------------------------------
for stock in stocks:
    fetch_stock_data(stock)

print("\nIngestion Completed Successfully! 👍")