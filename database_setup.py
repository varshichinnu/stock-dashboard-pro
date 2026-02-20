import sqlite3

conn = sqlite3.connect("stock_data.db")
cur = conn.cursor()

# Stocks list table
cur.execute("""
CREATE TABLE IF NOT EXISTS stocks (
    symbol TEXT PRIMARY KEY,
    company_name TEXT,
    sector TEXT
)
""")

# Daily price table
cur.execute("""
CREATE TABLE IF NOT EXISTS prices (
    symbol TEXT,
    date TEXT,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume INTEGER,
    FOREIGN KEY(symbol) REFERENCES stocks(symbol)
)
""")

# Metrics table (MA, returns)
cur.execute("""
CREATE TABLE IF NOT EXISTS metrics (
    symbol TEXT,
    date TEXT,
    ma20 REAL,
    ma50 REAL,
    daily_return REAL,
    FOREIGN KEY(symbol) REFERENCES stocks(symbol)
)
""")

conn.commit()
conn.close()

print("Database Created Successfully!")