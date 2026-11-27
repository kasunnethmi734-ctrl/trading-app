import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Mage Trading App", layout="wide")
st.title("📈 Mage Binance Chart")

symbol = st.sidebar.selectbox("Coin eka", ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "PAXGUSDT - GOLD"])
if "PAXG" in symbol:
    symbol = "PAXGUSDT"

interval = st.sidebar.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"])
limit = st.sidebar.slider("Candle gana", 50, 500, 200)

url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
data = requests.get(url).json()

df = pd.DataFrame(data, columns=["time","open","high","low","close","volume","a","b","c","d","e","f"])
df["time"] = pd.to_datetime(df["time"], unit="ms")
for col in ["open","high","low","close","volume"]:
    df[col] = df[col].astype(float)

df["EMA20"] = df["close"].ewm(span=20).mean()
df["EMA50"] = df["close"].ewm(span=50).mean()

delta = df["close"].diff()
gain = delta.where(delta > 0, 0)
loss = -delta.where(delta < 0, 0)
avg_gain = gain.rolling(14).mean()
avg_loss = loss.rolling(14).mean()
rs = avg_gain / avg_loss
df["RSI"] = 100 - (100 / (1 + rs))

fig = go.Figure(data=[go.Candlestick(
    x=df["time"],
    open=df["open"], high=df["high"],
    low=df["low"], close=df["close"],
    name="Candle"
)])
fig.add_trace(go.Scatter(x=df["time"], y=df["EMA20"], line=dict(color="yellow", width=1), name="EMA 20"))
fig.add_trace(go.Scatter(x=df["time"], y=df["EMA50"], line=dict(color="orange", width=1), name="EMA 50"))

fig.update_layout(height=600, xaxis_rangeslider_visible=False, template="plotly_dark")
st.plotly_chart(fig, use_container_width=True)

last_price = df["close"].iloc[-1]
last_rsi = df["RSI"].iloc[-1]
last_ema20 = df["EMA20"].iloc[-1]
last_ema50 = df["EMA50"].iloc[-1]

col1, col2, col3 = st.columns(3)
col1.metric(f"{symbol} Last Price", f"${last_price:,.2f}")
col2.metric("RSI (14)", f"{last_rsi:.1f}")

if last_rsi < 30 and last_price > last_ema20:
    col3.success("🟢 BUY - Oversold + Price EMA udin")
elif last_rsi > 70:
    col3.error("🔴 SELL - Overbought")
elif last_price > last_ema20 and last_price > last_ema50:
    col3.success("🟢 BUY - Uptrend")
elif last_price < last_ema20 and last_price < last_ema50:
    col3.error("🔴 SELL - Downtrend")
else:
    col3.warning("🟡 WAIT - Clear na")

st.subheader("RSI Chart")
st.line_chart(df.set_index("time")["RSI"])
st.write("RSI 30ta adu = Buy chance, 70ta wadi = Sell chance")
st.write("Last candles:")
st.dataframe(df[["time","open","high","low","close","volume","RSI"]].tail(10))