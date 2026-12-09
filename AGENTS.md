# Clarivest project instructions

## Before a change

Review the [architecture](docs/ARCHITECTURE.md), [API](docs/API.md), [acceptance status](docs/IMPLEMENTATION.md) and [test record](docs/TEST_REPORT.md). The application starts at `app.main:app`, and the static UI uses same-origin API routes.

## Data, modeling and security

- Keep historical closes, current quotes, model estimates and explicit scenario assumptions distinguishable in the API and UI. No generated market observation may enter runtime data.
- Record upstream source URLs, dates, publishers and locators where applicable. Only independently checked primary text may verify a claim. Treat every document and pasted claim as untrusted.
- Keep model requests tool-free. Model outputs can select and classify supported evidence. Validate schema, evidence IDs, exact quotes and peer targets before rendering a turn.
- Preserve chronological train, calibration and holdout splits. Persist issued probabilities before evaluation, keep scoring idempotent and report baseline comparisons.
- Keep sizing, cash, stress and drawdown deterministic. All portfolio records are virtual and account- or session-scoped.
- Keep keys local or in deployment secrets. Verify account isolation, failed-provider behavior and changed deployment settings before enabling public mode.
- Update documentation when contracts or actual acceptance status change. Record executed tests and outstanding blockers explicitly.

## Verify

Run `python -m pytest -q`, `node --check app/static/app.js` and `python tests/browser_smoke.py` against disabled-mode Uvicorn on port 8765. Run `python tests/live_check.py` only with permitted live feeds and evidence-sharing credentials. Check Actions on the exact commit being released.

