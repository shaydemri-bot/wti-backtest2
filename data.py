from __future__ import annotations
import yfinance as yf
import ssl
ssl._create_default_https_context = ssl._create_unverified_context
import pandas as pd
from functools import lru_cache
from utils import to_local, get_logger

log = get_logger("data")

@lru_cache(maxsize=32)
def download(symbol: str, period: str, interval: str) -> pd.DataFrame:
    log.info(f"Downloading {symbol} period={period} interval={interval}")
    df = yf.download(symbol, period=period, interval=interval, auto_adjust=False)
    if df.empty:
        raise RuntimeError("Empty dataframe from yfinance")
    df = df.rename(columns={
        'Open':'open', 'High':'high', 'Low':'low', 'Close':'close', 'Adj Close':'adj_close', 'Volume':'volume'
    })
    df = to_local(df)
    return df

def latest(symbol: str, lookback: str = "7d", interval: str = "15m") -> pd.DataFrame:
    return download(symbol, lookback, interval)
