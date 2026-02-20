import sqlite3
import pandas as pd

def generate_metrics(symbol):
    conn = sqlite3.connect("stock_data.db")
    df = pd.read_sql(f"SELECT * FROM prices WHERE symbol='{symbol}' ORDER BY date", conn)
    df['ma20'] = df['close'].rolling(20).mean()
    df['ma50'] = df['close'].rolling(50).mean()
    df['daily_return'] = df['close'].pct_change()

    for _, row in df.iterrows():
        conn.execute("""
        INSERT OR IGNORE INTO metrics (symbol, date, ma20, ma50, daily_return)
        VALUES (?, ?, ?, ?, ?)
        """, (symbol, row['date'], row['ma20'], row['ma50'], row['daily_return']))

    conn.commit()
    conn.close()
    print(f"Metrics generated for {symbol}")

# Generate metrics for multiple stocks
for s in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS"]:
    generate_metrics(s)