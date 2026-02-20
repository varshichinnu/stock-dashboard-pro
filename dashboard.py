import streamlit as st
import sqlite3
import pandas as pd
import plotly.graph_objects as go
import plotly.subplots as sp
import yfinance as yf
from streamlit_autorefresh import st_autorefresh

# -------------------- Page Config --------------------
st.set_page_config(page_title="PRO Stock Dashboard", layout="wide", initial_sidebar_state="expanded")

# -------------------- Auto-refresh --------------------
st_autorefresh(interval=300000, key="data_refresh")  # Refresh every 5 minutes

# -------------------- Page Title --------------------
st.title("📊 PRO Stock Market Dashboard")

# -------------------- Sidebar: Stock Selection --------------------
conn = sqlite3.connect("stock_data.db")
available_stocks = pd.read_sql("SELECT DISTINCT symbol FROM prices", conn)['symbol'].tolist()
conn.close()

selected_stock = st.sidebar.selectbox("Select Stock", available_stocks)

# -------------------- Update Stock Data Function --------------------
def update_stock(symbol):
    conn = sqlite3.connect("stock_data.db")
    cur = conn.cursor()

    # Fetch last 7 days from Yahoo Finance
    data = yf.download(symbol, period="7d", interval="1d")
    data = data.reset_index()

    # --------- Safe flatten columns (tuple / MultiIndex / normal) ----------
    new_cols = []
    for col in data.columns:
        if isinstance(col, tuple):
            col_name = "_".join([str(c) for c in col if c])
        else:
            col_name = str(col)
        new_cols.append(col_name.lower())
    data.columns = new_cols

    # --------- Map any variant column names to standard names ----------
    col_map = {}
    for col in data.columns:
        if 'open' in col:
            col_map[col] = 'open'
        elif 'high' in col:
            col_map[col] = 'high'
        elif 'low' in col:
            col_map[col] = 'low'
        elif 'close' in col:
            col_map[col] = 'close'
        elif 'volume' in col:
            col_map[col] = 'volume'
        elif 'date' in col:
            col_map[col] = 'date'
    data = data.rename(columns=col_map)

    # --------- Keep only required 6 columns ----------
    data = data[['date','open','high','low','close','volume']]

    # Insert into SQLite DB
    for _, row in data.iterrows():
        cur.execute("""
        INSERT OR IGNORE INTO prices (symbol, date, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (symbol, row['date'].strftime('%Y-%m-%d'),
              float(row['open']), float(row['high']), float(row['low']),
              float(row['close']), int(row['volume'])))

    conn.commit()
    conn.close()

# -------------------- Update DB with latest data --------------------
update_stock(selected_stock)

# -------------------- Load Data from DB --------------------
conn = sqlite3.connect("stock_data.db")
price_df = pd.read_sql(f"SELECT * FROM prices WHERE symbol='{selected_stock}' ORDER BY date", conn)
metrics_df = pd.read_sql(f"SELECT * FROM metrics WHERE symbol='{selected_stock}' ORDER BY date", conn)
conn.close()

price_df['date'] = pd.to_datetime(price_df['date'])
metrics_df['date'] = pd.to_datetime(metrics_df['date'])

# -------------------- Check for empty Data --------------------
if price_df.empty or metrics_df.empty:
    st.warning(f"No data available for {selected_stock}")
    st.stop()

# -------------------- Metrics Cards --------------------
latest_close = price_df['close'].iloc[-1]
prev_close = price_df['close'].iloc[-2]
change_pct = ((latest_close - prev_close) / prev_close) * 100
high_52week = price_df['close'].max()
low_52week = price_df['close'].min()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Current Price", f"₹{latest_close:.2f}", f"{change_pct:.2f}%")
col2.metric("52-Week High", f"₹{high_52week:.2f}")
col3.metric("52-Week Low", f"₹{low_52week:.2f}")
col4.metric("Selected Stock", selected_stock)

# -------------------- Calculate RSI --------------------
delta = price_df['close'].diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)
avg_gain = gain.rolling(14).mean()
avg_loss = loss.rolling(14).mean()
rs = avg_gain / avg_loss
price_df['rsi'] = 100 - (100 / (1 + rs))

# -------------------- Calculate MACD --------------------
ema12 = price_df['close'].ewm(span=12, adjust=False).mean()
ema26 = price_df['close'].ewm(span=26, adjust=False).mean()
price_df['macd'] = ema12 - ema26
price_df['macd_signal'] = price_df['macd'].ewm(span=9, adjust=False).mean()
price_df['macd_hist'] = price_df['macd'] - price_df['macd_signal']

# -------------------- Candlestick + RSI + MACD --------------------
st.subheader("📈 Candlestick + MA + RSI + MACD")
fig = sp.make_subplots(rows=3, cols=1, shared_xaxes=True,
                       row_heights=[0.6, 0.2, 0.2],
                       vertical_spacing=0.05,
                       specs=[[{"secondary_y": True}], [{}], [{}]])

# Row 1: Candlestick + MA + Volume
fig.add_trace(go.Candlestick(x=price_df['date'],
                             open=price_df['open'],
                             high=price_df['high'],
                             low=price_df['low'],
                             close=price_df['close'],
                             name="OHLC"), row=1, col=1)
fig.add_trace(go.Scatter(x=metrics_df['date'], y=metrics_df['ma20'], mode='lines', name='MA20'), row=1, col=1)
fig.add_trace(go.Scatter(x=metrics_df['date'], y=metrics_df['ma50'], mode='lines', name='MA50'), row=1, col=1)
fig.add_trace(go.Bar(x=price_df['date'], y=price_df['volume'], name='Volume', yaxis='y2', marker_color='lightblue'), row=1, col=1)

# Row 2: RSI
fig.add_trace(go.Scatter(x=price_df['date'], y=price_df['rsi'], line=dict(color='orange'), name='RSI'), row=2, col=1)

# Row 3: MACD + Signal + Histogram
fig.add_trace(go.Scatter(x=price_df['date'], y=price_df['macd'], line=dict(color='blue'), name='MACD'), row=3, col=1)
fig.add_trace(go.Scatter(x=price_df['date'], y=price_df['macd_signal'], line=dict(color='red'), name='Signal'), row=3, col=1)
fig.add_trace(go.Bar(x=price_df['date'], y=price_df['macd_hist'], name='Histogram', marker_color='green'), row=3, col=1)

# Layout
fig.update_layout(height=900, template='plotly_dark', xaxis_rangeslider_visible=False)
st.plotly_chart(fig, use_container_width=True)