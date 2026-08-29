from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from src.features import FEATURES

def train_direction_model(df):
    clean = df.dropna(subset=FEATURES + ["target"]).copy()
    if len(clean) < 150:
        return None, None, None
    split = int(len(clean) * 0.8)
    train, test = clean.iloc[:split], clean.iloc[split:]
    model = RandomForestClassifier(
        n_estimators=300, max_depth=6, min_samples_leaf=5,
        random_state=42, class_weight="balanced_subsample"
    )
    model.fit(train[FEATURES], train["target"])
    acc = accuracy_score(test["target"], model.predict(test[FEATURES])) if len(test) else None
    probs = model.predict_proba(clean[FEATURES])[:, 1]
    clean["ml_prob_up"] = probs
    return model, acc, clean

def latest_signal(featured, model):
    row = featured.dropna(subset=FEATURES).iloc[-1]
    p = float(model.predict_proba(row[FEATURES].to_frame().T)[0, 1])
    technical = 0
    technical += 1 if row["ema20"] > row["ema50"] else -1
    technical += 1 if row["macd"] > 0 else -1
    technical += 1 if 45 <= row["rsi"] <= 68 else (-1 if row["rsi"] > 75 else 0)
    score = (p - 0.5) * 2 + technical / 3
    if score >= 0.45:
        label = "BUY"
    elif score <= -0.35:
        label = "SELL"
    else:
        label = "HOLD"
    confidence = min(99, round(50 + abs(score) * 35))
    return label, confidence, p, row
