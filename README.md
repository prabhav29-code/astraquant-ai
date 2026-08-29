# AstraQuant AI V2

Indian-market research dashboard for Windows.

## What's new
- Modern dark research-terminal UI
- Opportunity score and BUY / WATCH / AVOID research view
- News RSS ingestion and headline pulse
- Component scoring: technical, momentum, volume, ML, news and risk
- Manual or timed dashboard refresh
- Existing candlestick chart, backtest, paper portfolio and risk sizing retained
- Modular news/ranking layer ready for FinBERT and higher-quality feeds

## Run on Windows
Open PowerShell in this folder:

    .\.venv\Scripts\Activate.ps1

If this is the first run:

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

Then:

    streamlit run app.py

You can also use `run_windows.bat`.

## Important
V2 is still a prototype. yfinance/RSS are convenient free research sources, not exchange-grade guaranteed real-time feeds. The architecture keeps providers separate so official broker/exchange-authorized data, FinBERT, corporate filings, fundamentals and event-driven workers can be added without redesigning the UI.
