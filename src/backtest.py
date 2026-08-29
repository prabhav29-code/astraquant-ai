import pandas as pd

def run_backtest(model_frame: pd.DataFrame, fee_pct: float = 0.10):
    x = model_frame.copy()
    x["signal"] = (x["ml_prob_up"] >= 0.56).astype(int)
    x["market_ret"] = x["Close"].pct_change().fillna(0)
    x["position"] = x["signal"].shift(1).fillna(0)
    trades = x["position"].diff().abs().fillna(0)
    x["strategy_ret"] = x["position"] * x["market_ret"] - trades * (fee_pct / 100)
    x["strategy_curve"] = (1 + x["strategy_ret"]).cumprod()
    x["buy_hold_curve"] = (1 + x["market_ret"]).cumprod()
    peak = x["strategy_curve"].cummax()
    dd = x["strategy_curve"] / peak - 1
    metrics = {
        "Strategy return": x["strategy_curve"].iloc[-1] - 1,
        "Buy & hold": x["buy_hold_curve"].iloc[-1] - 1,
        "Max drawdown": dd.min(),
        "Exposure": x["position"].mean(),
    }
    return x, metrics
