import sqlite3
import yfinance as yf
import pandas as pd

def insert_prices(symbol):
    conn = sqlite3.connect("stock_data.db")
    cur = conn.cursor()

    data = yf.download(symbol, period="1y", interval="1d")
    data = data.reset_index()

    # Fix for multi-index columns
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = ['_'.join([str(c) for c in col if c]) for col in data.columns]
    data.columns = [str(col).lower() for col in data.columns]

    date_col = [col for col in data.columns if "date" in col][0]
    data[date_col] = pd.to_datetime(data[date_col])

    open_col = [c for c in data.columns if "open" in c][0]
    high_col = [c for c in data.columns if "high" in c][0]
    low_col  = [c for c in data.columns if "low" in c][0]
    close_col = [c for c in data.columns if "close" in c and "adj" not in c][0]
    volume_col = [c for c in data.columns if "volume" in c][0]

    for _, row in data.iterrows():
        cur.execute("""
        INSERT OR IGNORE INTO prices (symbol, date, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            symbol,
            row[date_col].strftime('%Y-%m-%d'),
            float(row[open_col]),
            float(row[high_col]),
            float(row[low_col]),
            float(row[close_col]),
            int(row[volume_col]) if not pd.isna(row[volume_col]) else 0
        ))

    conn.commit()
    conn.close()
    print(f"Inserted data for {symbol}")

# Insert multiple stocks
for s in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS"]:
    insert_prices(s)