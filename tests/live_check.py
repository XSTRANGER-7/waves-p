"""Opt-in operator check. It never substitutes synthetic prices or model outputs."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.engine import research
from app.market import Provider

load_dotenv()
required = ("MARKET_GATEWAY_URL", "MARKET_GATEWAY_TOKEN", "LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL")
if (os.getenv("MARKET_PROVIDER") != "gateway" or os.getenv("MARKET_DATA_PERMISSION") != "licensed"
        or os.getenv("ALLOW_LLM_EVIDENCE") != "true" or any(not os.getenv(name) for name in required)):
    print("BLOCKED: configure a licensed market gateway and approved evidence-sharing LLM credentials.")
    raise SystemExit(2)
symbol = os.getenv("LIVE_TEST_SYMBOL", "TCS").upper()
result = research(symbol, os.getenv("LIVE_TEST_CLAIM", ""), Provider())
checks = {
    "observed quote": bool(result["quote"]),
    "eligible aligned history and forecast": bool(result["market"] and result["forecast"]),
    "independently checked official passage": any(row.get("source_checked") for row in result["evidence"]),
    "news coverage": any(row["type"] == "news" for row in result["evidence"]),
    "sentiment coverage": any(row["type"] == "sentiment" for row in result["evidence"]),
    "complete debate": result["llm_status"] == "two rounds and adjudication",
}
if os.getenv("LIVE_TEST_CLAIM"):
    checks["claim primary-source match"] = result["verification"]["status"] == "source_match"
for check, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " " + check)
raise SystemExit(0 if all(checks.values()) else 1)

