import sqlite3
import pandas as pd
import os

# folders
TRANSFORM_FOLDER = "data/transformed/"
DB_NAME = "stock_data.db"

# connect to sqlite database
conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS stocks (
    Date TEXT,
    Open REAL,
    High REAL,
    Low REAL,
    Close REAL,
    Volume REAL,
    Daily_Return REAL,
    SMA_5 REAL,
    SMA_10 REAL,
    EMA_10 REAL,
    Volatility REAL,
    Stock_Name TEXT
)
""")

# list transformed files
files = [f for f in os.listdir(TRANSFORM_FOLDER) if f.endswith(".csv")]

for file in files:
    print(f"Loading file into database: {file}")

    # Load the CSV
    df = pd.read_csv(TRANSFORM_FOLDER + file)

    # Extract stock name
    stock_name = file.replace("transformed_cleaned_", "").replace(".csv", "")

    # Add as a new column
    df["Stock_Name"] = stock_name

    # Append to database
    df.to_sql("stocks", conn, if_exists="append", index=False)

    print(f"Inserted: {file}")

conn.commit()
conn.close()

print("\nDatabase Loading Completed Successfully! 🟢")