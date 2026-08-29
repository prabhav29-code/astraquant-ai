import numpy as np

def component_scores(row, ml_prob, news_score):
    technical = 50.0
    technical += 14 if row["ema20"] > row["ema50"] else -14
    technical += 12 if row["macd"] > 0 else -12
    if 45 <= row["rsi"] <= 68:
        technical += 10
    elif row["rsi"] >= 75:
        technical -= 14

    momentum = 50 + np.clip(row["ret5"] * 450, -35, 35)
    volume = 50 + np.clip((row["vol_ratio"] - 1) * 25, -25, 25)
    ai = ml_prob * 100
    news = 50 + news_score * 40
    risk = np.clip(row["atr_pct"] * 1200, 5, 95)

    vals = {
        "Technical": float(np.clip(technical, 0, 100)),
        "Momentum": float(np.clip(momentum, 0, 100)),
        "Volume": float(np.clip(volume, 0, 100)),
        "ML": float(np.clip(ai, 0, 100)),
        "News": float(np.clip(news, 0, 100)),
        "Risk": float(risk),
    }
    overall = (
        vals["Technical"] * .28 +
        vals["Momentum"] * .18 +
        vals["Volume"] * .10 +
        vals["ML"] * .28 +
        vals["News"] * .16 -
        vals["Risk"] * .10
    )
    return vals, float(np.clip(overall, 0, 100))

def verdict(score):
    if score >= 72:
        return "BUY"
    if score >= 58:
        return "WATCH"
    return "AVOID"
