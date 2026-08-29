import pandas as pd
import ta

FEATURES = ["ret1", "ret5", "rsi", "macd", "ema_gap", "atr_pct", "vol_ratio"]

def add_features(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    close = x["Close"]
    x["ret1"] = close.pct_change()
    x["ret5"] = close.pct_change(5)
    x["rsi"] = ta.momentum.RSIIndicator(close, window=14).rsi()
    x["ema20"] = ta.trend.EMAIndicator(close, window=20).ema_indicator()
    x["ema50"] = ta.trend.EMAIndicator(close, window=50).ema_indicator()
    x["ema_gap"] = x["ema20"] / x["ema50"] - 1
    x["macd"] = ta.trend.MACD(close).macd_diff()
    x["atr"] = ta.volatility.AverageTrueRange(x["High"], x["Low"], close, window=14).average_true_range()
    x["atr_pct"] = x["atr"] / close
    x["vol20"] = x["Volume"].rolling(20).mean()
    x["vol_ratio"] = x["Volume"] / x["vol20"]
    x["target"] = (close.shift(-1) > close).astype(int)
    return x
