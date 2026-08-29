import json
from pathlib import Path

PATH = Path("data/paper_portfolio.json")

def load_portfolio():
    if not PATH.exists():
        return {"cash": 100000.0, "positions": {}}
    return json.loads(PATH.read_text())

def save_portfolio(p):
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps(p, indent=2))

def trade(p, symbol, qty, price, side):
    qty = int(qty)
    value = qty * price
    pos = p["positions"].get(symbol, {"qty": 0, "avg": 0.0})
    if side == "BUY":
        if value > p["cash"]:
            raise ValueError("Not enough paper cash.")
        new_qty = pos["qty"] + qty
        pos["avg"] = ((pos["qty"] * pos["avg"]) + value) / new_qty
        pos["qty"] = new_qty
        p["cash"] -= value
    else:
        if qty > pos["qty"]:
            raise ValueError("Not enough paper shares.")
        pos["qty"] -= qty
        p["cash"] += value
        if pos["qty"] == 0:
            pos["avg"] = 0.0
    p["positions"][symbol] = pos
    save_portfolio(p)
    return p
