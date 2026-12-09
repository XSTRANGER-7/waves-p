# API and authorized data contract

Application endpoints (same origin, JSON, anonymous opaque cookie session):

| Method | Path | Purpose |
|---|---|---|
| GET | /api/status | Provider configuration and supported symbols |
| POST | /api/research | {symbol, claim} -> verification, evidence, quote, forecast, agent findings |
| GET | /api/forecasts | Latest 100 session forecasts |
| POST | /api/forecasts/evaluate | Resolve up to 30 matured forecasts using provider history |
| POST | /api/risk | {capital, peak, positions:[{symbol,amount}],shock_sector,shock_pct} -> checks; save accepted only |
| GET | /api/portfolio | Last accepted allocation |

## Licensed gateway (external service, not bundled)

All endpoints HTTPS, Authorization Bearer token, bounded request timeout; configured only by server operator. Implement against a licensed vendor, not an arbitrary scraping service. Use exact passage text with permission to display/store/share with models. Example payloads below are synthetic schemas, not market observations.

`GET /history?symbol=TCS&period=5y` -> `{"provider":"Authorized vendor","source_url":"https://vendor.example/history","bars":[{"date":"2026-01-01","close":100.0}]}`. Supply >=100 aligned exchange trading-day adjusted closes (ideally 5 years), use consistent corporate-action-adjusted benchmark `NIFTY50`, dates in Asia/Kolkata. The adapter requires 90 bars; model requires additional samples. Do not mix adjusted and unadjusted series.

`GET /quote?symbol=TCS` -> `{"provider":"Authorized vendor","source_url":"https://vendor.example/quote","price":100.0,"as_of":"2026-01-01T15:30:00+05:30","kind":"licensed delayed snapshot"}`. Use the actual exchange timestamp and latency classification; quote is pulled on demand, not streamed.

`GET /evidence?symbol=TCS` -> `{"items":[{"type":"filing","publisher":"Exchange/issuer","title":"Official announcement","url":"https://vendor.example/document","published_at":"2026-01-01T10:00:00+05:30","locator":"page 2, paragraph 3","passage":"Exact authorized original text."}]}`. Supported types: filing, official, news, sentiment. Gateway must ensure company relevance, source authenticity and permissions; the app cannot independently prove provider classifications. Cap passages, paginate and preserve document checksums at production stage. Return errors when unavailable, never synthetic data.

Optional LLM uses configured OpenAI-compatible `/chat/completions`, JSON response with evidence ID and exact quote. No tool access. Model is permitted only when evidence sharing is authorized.
