"""Paper portfolio accounting using observed, dated adjusted closing prices."""
import math

from .engine import risk
from .market import DataUnavailable, UNIVERSE


def mark(book, provider, histories):
    positions = []
    cash = book["cash"]
    for holding in book["holdings"]:
        symbol = holding["symbol"]
        if symbol not in histories:
            histories[symbol] = provider.history(symbol)
        bars = histories[symbol]["bars"]
        prices = {row["date"]: row["close"] for row in bars}
        anchor = prices.get(holding["entry_date"])
        if not anchor or bars[-1]["date"] < holding["entry_date"]:
            raise DataUnavailable("The entry-session price is unavailable; cannot mark this portfolio.")
        amount = round(holding["entry_value"] * bars[-1]["close"] / anchor, 2)
        positions.append({"symbol": symbol, "amount": amount, "as_of": bars[-1]["date"],
                          "source_url": histories[symbol]["source_url"]})
    nav = round(cash + sum(row["amount"] for row in positions), 2)
    return {"nav": nav, "peak": max(nav, book["peak"]), "cash": cash, "positions": positions,
            "version": book["version"]}


def rebalance(book, provider, initial_capital, targets, shock_sector, shock_pct):
    if any(row["symbol"] not in UNIVERSE for row in targets) or any(
            not math.isfinite(row["weight"]) for row in targets):
        raise ValueError("Invalid position")
    histories = {}
    prior = mark(book, provider, histories) if book else {"nav": initial_capital, "peak": initial_capital}
    nav, peak = prior["nav"], prior["peak"]
    plan = [{"symbol": row["symbol"], "amount": nav * row["weight"]} for row in targets]
    assessment = risk(nav, plan, peak, shock_sector, shock_pct)
    if not assessment["accepted"]:
        return assessment, None
    holdings = []
    for row in plan:
        if row["amount"] <= 0:
            continue
        symbol = row["symbol"]
        if symbol not in histories:
            histories[symbol] = provider.history(symbol)
        latest = histories[symbol]["bars"][-1]
        holdings.append({"symbol": symbol, "entry_date": latest["date"],
                         "entry_value": round(row["amount"], 2), "reference_close": latest["close"],
                         "source_url": histories[symbol]["source_url"]})
    version = book["version"] + 1 if book else 1
    cash = round(nav - sum(row["entry_value"] for row in holdings), 2)
    return assessment, {"cash": cash, "peak": peak, "holdings": holdings, "version": version}

