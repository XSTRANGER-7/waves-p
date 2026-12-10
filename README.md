# Clarivest

## Live demo and screenshots

[Open Clarivest](https://clarivest.onrender.com/#desk) · [Submission guide](submission/START_HERE.md) · [Technical architecture](submission/TECHNICAL_ARCHITECTURE.md)

The Research Desk verifies an exact passage from the public RBI release. Stock charts can use clearly labelled, user-supplied CSV history. Live quotes, current forecast issuance and mark-to-market require a licensed market feed. The public preview has that feed disabled.

| Research Desk and official evidence | Paper portfolio and virtual risk |
| --- | --- |
| ![Research Desk matched a real RBI release and showed the exact passage](submission/screenshots/research.jpg) | ![Paper portfolio showing an accepted virtual allocation and scenario loss](submission/screenshots/paper-portfolio.jpg) |

[Desktop homepage](submission/screenshots/homepage.jpg) · [Mobile homepage](submission/screenshots/mobile.jpg) · [Brand logo](submission/logo/clarivest-logo.svg) · [Live browser test](https://github.com/XSTRANGER-7/waves-p/actions/runs/48582018410)


The Research Desk can verify an exact sentence from a supported official filing or RBI release. Use **Try an official RBI example** and **Run research** to try this without a connected market feed.

To chart closing prices you are permitted to use, paste a CSV with the header `date,stock_close,nifty_close` under **Add an official source or price history**. Use matching sessions and adjusted stock closes in INR. The chart requires at least two dates. A calibrated estimate requires several years of aligned prices and enough matching observations. Imports are labelled as user-supplied and processed for the current request. The connected market feed supplies live quotes and the forecast ledger.

An evidence-first research desk for Indian equities. Check a market claim against its source, follow independent analyst rounds, compare a 20-session forecast to Nifty 50, and stress-test a paper portfolio. English and Hindi explanations are available in the research and Shock Lab results.

**Release status:** The application ships with market access disabled. A permitted market and disclosure provider, a permitted model endpoint, and a deployment target are required for the live acceptance run. See the [acceptance matrix](docs/IMPLEMENTATION.md) and [test record](docs/TEST_REPORT.md).

## Start locally

```sh
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
# Copy .env.example to .env and set credentials only in .env.
python -m uvicorn app.main:app --port 8000
```

Open [the workspace](http://127.0.0.1:8000), [the API schema](http://127.0.0.1:8000/docs) or [the health endpoint](http://127.0.0.1:8000/healthz).

## Workflows

- **Research desk** shows source URLs, quotes, timestamps, attribution and filing locators. A claim receives a source match only after its text matches independently checked primary evidence.
- **Analyst desk** uses separate bull, bear and quant calls, a peer rebuttal round and a judge call. The interface accepts only schema-valid decisions and literal quotes from supplied evidence. Partial rounds are visible when a model response fails validation.
- **Shock Lab** accepts a judge-supplied claim and optional official PDF or RBI press release. A checked policy event can update the cited research thesis. A hypothetical Nifty move uses observed historical beta and has a separate result.
- **Paper portfolio** has a manual planning mode and a price-marked book. Marked rebalances use the existing paper NAV. Limits are 10% per position, 25% per sector, 15% cash and a 12% drawdown stop. Browser sessions can stay anonymous in local mode. Sign in to persist an account-owned book.
- **Forecast ledger** stores issue-time model version, price anchors, sources, probability and creation time. Matured forecasts receive an observed direction and Brier score.

## Data providers and AI disclosure

| Source | Role |
| --- | --- |
| [Permitted market-data gateway](docs/API.md) | Operator-provided HTTPS adapter for real NSE equity and Nifty 50 prices, filings, news and sentiment. Configure agreement, provenance and data-use permissions before enabling it. |
| [NSE data policy](https://www.nse.in/static/market-data/nse-data-policy) and BSE / issuer archives | Independently retrieve allowlisted primary PDFs and validate an exact passage at the cited page. Add issuer hostnames only after confirming access and use rights. |
| [Reserve Bank of India](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx) | Verify a submitted official press release passage for a reported shock. |
| [Yahoo Finance via yfinance](https://github.com/ranaroussi/yfinance) | Optional local private research for adjusted closes, latest available minute bar and news summaries. Provider terms apply. |
| [Upstox API usage policy](https://upstox.com/developer/api-documentation/api-usage-policy/) | Reviewed as an alternative. This release ships without an Upstox connector. |
| OpenAI-compatible chat completions | Optional runtime model through operator settings. Set `ALLOW_LLM_EVIDENCE=true` only if sharing passages with the model provider is permitted. |
| OpenAI Codex / ChatGPT | Used to build, test and document Clarivest. Automated tests use clearly synthetic input and mocked model calls. |

Design references are [Whenevr](https://whenevr.framer.website/) and [MotionXD](https://motionxd.framer.website/). Clarivest uses its own interface and graphics. The [PromptWaves handbook](https://drive.google.com/file/d/1caV3fVVlWljsTO3dkNNhlE1gXPLL4HRj/view) defines the judging requirements.

## Verification and deployment

```sh
python -m pytest -q
node --check app/static/app.js
python -m playwright install chromium
# Start Uvicorn on 8765 with MARKET_PROVIDER=disabled in a separate terminal.
python tests/browser_smoke.py
python tests/live_check.py
```

The live check requires a licensed gateway and model credentials in `.env`. See [deployment](docs/DEPLOYMENT.md), [architecture](docs/ARCHITECTURE.md), [API contracts](docs/API.md) and [project instructions](AGENTS.md).

Clarivest is for educational research and simulation. It sends no real orders and makes no return promises. Forecasts describe uncertainty and can be wrong.

