import re
import feedparser
from urllib.parse import quote_plus

POSITIVE = {
    "beat", "beats", "growth", "surge", "record", "profit", "upgrade", "wins",
    "strong", "expands", "approval", "raises", "dividend", "order", "bullish"
}
NEGATIVE = {
    "miss", "falls", "drop", "loss", "downgrade", "fraud", "probe", "weak",
    "cuts", "lawsuit", "penalty", "decline", "bearish", "warning"
}

def fetch_google_news(company: str, limit: int = 8):
    q = quote_plus(f"{company} India stock")
    url = f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"
    feed = feedparser.parse(url)
    out = []
    for e in feed.entries[:limit]:
        title = getattr(e, "title", "")
        out.append({
            "title": title,
            "link": getattr(e, "link", ""),
            "published": getattr(e, "published", ""),
        })
    return out

def _lexical_score(text: str):
    words = set(re.findall(r"[a-z]+", text.lower()))
    p = len(words & POSITIVE)
    n = len(words & NEGATIVE)
    if p + n == 0:
        return 0.0
    return (p - n) / (p + n)

def score_news(items):
    if not items:
        return 0.0
    vals = [_lexical_score(x["title"]) for x in items]
    return sum(vals) / len(vals)

# Optional heavier NLP hook. V2 keeps startup fast and free by default.
# A future provider can replace score_news() with FinBERT without touching ranking/UI.
