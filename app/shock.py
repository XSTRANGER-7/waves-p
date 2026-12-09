"""Scenario effects are explicit assumptions. Unverified events never change forecasts."""
import statistics

from .market import DataUnavailable


def scenario(result, provider, market_move, mode):
    status = result["verification"]["status"]
    thesis = {
        "source_match": "A checked filing contains the claim. Revisit the thesis using that disclosure.",
        "unverified": "The claim has no checked primary-source match. It is excluded from the thesis.",
        "blocked": "The submitted text was quarantined. It is excluded from the thesis.",
        "none": "No event claim was supplied.",
    }[status]
    output = {"mode": mode, "thesis": thesis, "verification": result["verification"],
              "forecast": result["forecast"], "market_sensitivity": None,
              "probability_adjustment": None}
    if mode != "hypothetical":
        return output
    try:
        stock = provider.history(result["symbol"])
        index = provider.history("NIFTY50")
    except DataUnavailable:
        return output
    s = {row["date"]: row["close"] for row in stock["bars"]}
    b = {row["date"]: row["close"] for row in index["bars"]}
    dates = sorted(s.keys() & b.keys())[-121:]
    if len(dates) < 61:
        return output
    a = [s[y] / s[x] - 1 for x, y in zip(dates, dates[1:])]
    m = [b[y] / b[x] - 1 for x, y in zip(dates, dates[1:])]
    variance = statistics.variance(m)
    if variance <= 1e-12:
        return output
    beta = statistics.covariance(a, m) / variance
    output["market_sensitivity"] = {
        "assumed_nifty_move": market_move, "beta": round(beta, 3),
        "estimated_stock_move": round(beta * market_move, 4), "sessions": len(m),
        "as_of": dates[-1], "sources": [stock["source_url"], index["source_url"]],
    }
    return output

