import sqlite3
import pandas as pd

# connect to database
conn = sqlite3.connect("stock_data.db")

# read some data
df = pd.read_sql_query("SELECT * FROM stocks LIMIT 10", conn)

print(df)

conn.close()