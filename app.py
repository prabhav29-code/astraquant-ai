import time
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.data import DEFAULT_SYMBOLS, normalize_symbol, load_history
from src.features import add_features
from src.model import train_direction_model, latest_signal
from src.backtest import run_backtest
from src.portfolio import load_portfolio, trade
from src.news import fetch_google_news, score_news
from src.ranker import component_scores, verdict

st.set_page_config(page_title="AstraQuant AI", page_icon="◈", layout="wide")

st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 20% 0%, #101b2f 0, #070b13 38%, #05070b 100%); color:#eef4ff;}
.block-container {padding-top:1.6rem; max-width:1500px;}
[data-testid="stSidebar"] {background:#080d16; border-right:1px solid rgba(255,255,255,.07);}
.hero {padding:26px 30px;border:1px solid rgba(255,255,255,.09);border-radius:24px;
background:linear-gradient(135deg,rgba(30,41,59,.78),rgba(8,13,22,.88));box-shadow:0 24px 80px rgba(0,0,0,.28);margin-bottom:18px}
.eyebrow {font-size:.78rem;letter-spacing:.18em;text-transform:uppercase;opacity:.65}
.hero h1 {font-size:2.5rem;margin:.25rem 0 .35rem 0}
.hero p {opacity:.72;margin:0;max-width:850px}
.card {padding:18px 20px;border:1px solid rgba(255,255,255,.08);border-radius:18px;background:rgba(13,20,32,.72)}
.signal {font-size:2.2rem;font-weight:800;line-height:1}
.score {font-size:3.3rem;font-weight:850;letter-spacing:-.05em}
.muted {opacity:.62}
div[data-testid="stMetric"] {background:rgba(13,20,32,.72);border:1px solid rgba(255,255,255,.07);padding:14px 16px;border-radius:16px}
.stTabs [data-baseweb="tab-list"] {gap:8px}
.stTabs [data-baseweb="tab"] {border-radius:12px;padding:10px 18px;background:rgba(255,255,255,.035)}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<div class="eyebrow">INDIAN MARKET INTELLIGENCE • V2</div>
<h1>AstraQuant AI</h1>
<p>Market scanner, machine-learning signals, live research context, backtesting and paper trading in one research terminal.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ◈ AstraQuant")
    preset = st.selectbox("Company / index", list(DEFAULT_SYMBOLS.keys()))
    custom = st.text_input("NSE symbol", placeholder="TATAMOTORS")
    symbol = normalize_symbol(custom) if custom else DEFAULT_SYMBOLS[preset]
    company = custom.upper() if custom else preset
    period = st.selectbox("History", ["6mo", "1y", "2y", "5y"], index=2)
    auto = st.toggle("Auto refresh", False)
    refresh_s = st.selectbox("Refresh interval", [30, 60, 120, 300], index=1, disabled=not auto)
    if st.button("Refresh intelligence", use_container_width=True):
        st.rerun()
    st.caption("V2 uses public/free prototype feeds. Exchange-grade real-time feeds can be swapped in later.")

df = load_history(symbol, period)
if df.empty:
    st.error("No market data found. Check the NSE symbol or internet connection.")
    st.stop()

featured = add_features(df)
model, accuracy, model_frame = train_direction_model(featured)
last_price = float(df["Close"].iloc[-1])
daily = (df["Close"].iloc[-1] / df["Close"].iloc[-2] - 1) * 100 if len(df) > 1 else 0

news = fetch_google_news(company, 8)
news_sentiment = score_news(news)

if model is not None:
    label0, confidence0, prob, row = latest_signal(featured, model)
    parts, overall = component_scores(row, prob, news_sentiment)
    decision = verdict(overall)
else:
    prob, row, parts, overall, decision = 0.5, featured.dropna().iloc[-1], {}, 50.0, "WATCH"

top1, top2 = st.columns([1.4, 1])
with top1:
    st.markdown(f"""
    <div class="card">
    <div class="eyebrow">CURRENT RESEARCH VIEW • {symbol}</div>
    <div style="display:flex;justify-content:space-between;align-items:end;margin-top:12px">
      <div><div class="signal">{decision}</div><div class="muted">Model-derived research signal</div></div>
      <div style="text-align:right"><div class="score">{overall:.0f}</div><div class="muted">Opportunity score / 100</div></div>
    </div>
    </div>
    """, unsafe_allow_html=True)
with top2:
    st.markdown(f"""
    <div class="card">
    <div class="eyebrow">MARKET SNAPSHOT</div>
    <div style="font-size:2rem;font-weight:750;margin-top:9px">₹{last_price:,.2f}</div>
    <div class="muted">Daily move {daily:+.2f}% • ML up probability {prob:.1%}</div>
    </div>
    """, unsafe_allow_html=True)

tabs = st.tabs(["Intelligence", "Chart", "News Pulse", "Backtest", "Paper Desk", "Risk Lab"])

with tabs[0]:
    st.subheader("Signal intelligence")
    if parts:
        cols = st.columns(6)
        for c, (name, val) in zip(cols, parts.items()):
            c.metric(name, f"{val:.0f}/100")
    st.markdown("#### Why the score moved")
    reasons = []
    if row["ema20"] > row["ema50"]: reasons.append("Medium-term trend is constructive: EMA 20 is above EMA 50.")
    else: reasons.append("Trend structure is weak: EMA 20 is below EMA 50.")
    reasons.append(f"RSI is {row['rsi']:.1f}, giving context on current momentum/extension.")
    reasons.append(f"The ML model estimates {prob:.1%} probability of the next daily close being higher.")
    reasons.append(f"Headline pulse is {'positive' if news_sentiment > .08 else 'negative' if news_sentiment < -.08 else 'mixed/neutral'}.")
    for r in reasons:
        st.markdown(f"- {r}")
    st.info("This is an experimental research ranking, not a guarantee of profit or personalized investment advice.")

with tabs[1]:
    fig = go.Figure(data=[go.Candlestick(x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"], name=symbol)])
    fig.add_trace(go.Scatter(x=featured.index, y=featured["ema20"], name="EMA 20"))
    fig.add_trace(go.Scatter(x=featured.index, y=featured["ema50"], name="EMA 50"))
    fig.update_layout(height=650, xaxis_rangeslider_visible=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)

with tabs[2]:
    st.subheader("News pulse")
    st.caption("RSS headlines are fetched on refresh. V2's scoring layer is intentionally replaceable so FinBERT or a licensed news feed can be plugged in next.")
    if news:
        for item in news:
            st.markdown(f"**{item['title']}**  \n{item['published']}")
    else:
        st.write("No headlines returned right now.")

with tabs[3]:
    st.subheader("Walk-through historical simulation")
    fee = st.number_input("Estimated cost per position change (%)", 0.0, 2.0, 0.10, 0.01)
    if model_frame is not None:
        bt, metrics = run_backtest(model_frame, fee)
        c = st.columns(4)
        c[0].metric("Strategy return", f"{metrics['Strategy return']:.1%}")
        c[1].metric("Buy & hold", f"{metrics['Buy & hold']:.1%}")
        c[2].metric("Max drawdown", f"{metrics['Max drawdown']:.1%}")
        c[3].metric("Exposure", f"{metrics['Exposure']:.1%}")
        st.line_chart(bt[["strategy_curve","buy_hold_curve"]].rename(columns={"strategy_curve":"Strategy","buy_hold_curve":"Buy & Hold"}))
    else:
        st.warning("Need more clean history.")

with tabs[4]:
    st.subheader("Paper trading desk")
    p = load_portfolio()
    st.metric("Paper cash", f"₹{p['cash']:,.2f}")
    qty = st.number_input("Shares", min_value=1, value=1, step=1, key="paperqty")
    a,b = st.columns(2)
    if a.button("Paper BUY", use_container_width=True):
        try:
            trade(p, symbol, qty, last_price, "BUY"); st.rerun()
        except ValueError as e: st.error(str(e))
    if b.button("Paper SELL", use_container_width=True):
        try:
            trade(p, symbol, qty, last_price, "SELL"); st.rerun()
        except ValueError as e: st.error(str(e))
    p = load_portfolio()
    rows=[{"Symbol":s,"Qty":v["qty"],"Average":v["avg"]} for s,v in p["positions"].items() if v["qty"]]
    if rows: st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader("Risk lab")
    capital = st.number_input("Account capital (₹)", min_value=1000.0, value=100000.0, step=5000.0)
    risk_pct = st.number_input("Risk per trade (%)", .1, 10.0, 1.0, .1)
    stop_pct = st.number_input("Stop distance (%)", .1, 30.0, 3.0, .1)
    risk_money = capital*risk_pct/100
    rps = last_price*stop_pct/100
    shares = min(int(risk_money//rps) if rps else 0, int(capital//last_price))
    st.metric("Maximum shares", shares)
    st.write(f"Capital at risk: **₹{risk_money:,.2f}** • Approx. position: **₹{shares*last_price:,.2f}**")

st.caption("AstraQuant V2 • Research + paper trading • Free-data prototype")

if auto:
    time.sleep(int(refresh_s))
    st.rerun()
