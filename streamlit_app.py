import yaml
import pandas as pd
import mplfinance as mpf
import streamlit as st
from dotenv import load_dotenv
from data import download
from features import enrich
from backtest import build_entries

load_dotenv()
st.set_page_config(page_title="WTI Bot", layout="wide")

@st.cache_data(show_spinner=False)
def get_data(symbol: str, period: str, interval: str):
    return download(symbol, period, interval)

st.title("WTI Trading Bot – Candles & Signals")

with open("config.yaml","r",encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

col1, col2, col3 = st.columns(3)
period = col1.selectbox("Period", ["7d","1mo","3mo","6mo","1y"], index=2)
interval = col2.selectbox("Interval", ["15m","30m","1h","4h"], index=0)
symbol = cfg["market"]["symbol"]

raw = get_data(symbol, period, interval)
feat = enrich(raw, cfg)
sig = build_entries(feat, cfg)

st.caption("גרף נרות קריא עם EMA/BB/RSI/ATR + הדגשת טריידים.")

def plot(sig: pd.DataFrame):
    df = sig.copy()
    df = df[["open","high","low","close","volume","ema_fast","ema_slow","bb_hi","bb_lo","rsi"]].iloc[-500:]
    apds = [
        mpf.make_addplot(df["ema_fast"], panel=0),
        mpf.make_addplot(df["ema_slow"], panel=0),
        mpf.make_addplot(df["bb_hi"], panel=0),
        mpf.make_addplot(df["bb_lo"], panel=0),
        mpf.make_addplot(df["rsi"], panel=1)
    ]
    mpf.plot(df, type='candle', volume=True, addplot=apds, style='yahoo')

st.pyplot(plot(sig))

st.subheader("Signals Table (last 50 bars)")
st.dataframe(sig[["entry_long","entry_short","rsi","ema_fast","ema_slow","volume_spike"]].tail(50))
