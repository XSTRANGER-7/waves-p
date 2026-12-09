# Clarivest — clarity before conviction

An evidence-first educational research desk for Indian equities. Working name (not trademark- or domain-cleared). Original responsive design inspired by the editorial typography, modular layouts and motion language of Whenevr and MotionXD; no Framer template code or assets copied.

**Status: runnable local alpha, not a production-ready investment platform.** No made-up market prices, no real trades, no guarantees. Default `disabled` intentionally returns data unavailable. The private Yahoo adapter retrieves actual data when available, but is not licensed for public redistribution. A licensed gateway adapter is implemented; a gateway/vendor account is not supplied. Read `docs/IMPLEMENTATION.md` and `docs/API.md` before public deployment.

## Start locally (Python 3.11+)

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Windows: copy .env.example .env
# macOS/Linux: cp .env.example .env
python -m uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000. OpenAPI: http://127.0.0.1:8000/docs.

## Actual market data

For **private research only**, where provider terms permit, edit `.env`:

```dotenv
MARKET_PROVIDER=yahoo
MARKET_DATA_PERMISSION=private
```

This enables fresh provider requests for adjusted 5-year daily history, latest available 1-minute bars and news headlines/summaries. Market closure, delays and outages are labelled. It does not provide a guaranteed real-time exchange feed or official filings. For licensed deployment set `MARKET_PROVIDER=gateway`, `MARKET_DATA_PERMISSION=licensed`, `MARKET_GATEWAY_URL`, `MARKET_GATEWAY_TOKEN`; implement the documented provider contract against your authorized vendor. Do not expose private Yahoo data on a public deployment. Optional OpenAI-compatible model: set `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, `ALLOW_LLM_EVIDENCE=true` only with data sharing permission. No key is shipped. Model outputs are validated verbatim excerpts, not trusted fact synthesis.

## What's working

- Responsive editorial landing page and research workspace; 12 NSE symbols.
- Quote/history/news provider interfaces, actual Yahoo private adapter, licensed gateway adapter, explicit outage states.
- Exact official sentence matching, injection-pattern quarantine, evidence passport, conservative unverified status. News is not official corroboration.
- Independent bull/bear/quant roles and judge summary backed by statistical calculations; optional LLM excerpt selection. Not yet a true adversarial multi-round AI debate.
- 20-session relative-performance forecast using historical conditional frequency and chronological holdout Brier score; no invented model certainty.
- Session-scoped append-only prediction records and manual matured forecast evaluation; paper allocation checks with fixed limits and persistence.
- Shock lab reuses the real research API; simulated prompts are labeled. Unverified inputs do not alter probabilities. Genuine-event numeric impact model is outstanding.

## Testing

```bash
pip install -r requirements-dev.txt
python -m pytest -q
node --check app/static/app.js
# In terminal 1: start disabled-mode server on 8765
# In terminal 2: set TEST_BASE_URL=http://127.0.0.1:8765 and CHROMIUM_PATH to local Chromium binary
python tests/browser_smoke.py
```

Unit/API tests use explicit synthetic fixtures, never shown to users as market data. See `docs/TEST_REPORT.md` for actual execution results. Live provider and full browser tests are not validated in the authoring environment. Dockerfile and GitHub Actions provided; neither has been run remotely. To run Docker use `docker build -t clarivest .` and `docker run --env-file .env -p 8000:8000 -v clarivest-data:/data -e DATABASE_PATH=/data/clarivest.sqlite3 clarivest` (ensure volume ownership permits UID 10001). No public deployment or GitHub push was performed.

## Sources & disclosure

- Hackathon: [PromptWaves handbook](https://drive.google.com/file/d/1caV3fVVlWljsTO3dkNNhlE1gXPLL4HRj/view), pp. 3–6.
- [yfinance terms and README](https://github.com/ranaroussi/yfinance/blob/main/README.md), [NSE data policy](https://www.nse.in/static/market-data/nse-data-policy), [NSE real-time subscriptions](https://www.nse.in/static/market-data/real-time-data-subscription), [NSE MCP](https://www.nseindia.in/nse-mcp), [Upstox API policy](https://upstox.com/developer/api-documentation/api-usage-policy/).
- Design references: https://whenevr.framer.website/ and https://motionxd.framer.website/.
- AI coding assistant: ChatGPT (GPT-6.2) used to author this initial implementation and documentation. Declare any additional models/providers used during the event. No model keys included.

Educational use only. No investment advice, brokerage connection or actual execution. Real-user launch requires authorized data, legal/regulatory review, security review and tested reliability.
