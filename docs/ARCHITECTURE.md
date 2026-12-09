# Architecture

## Request paths

| Workflow | Processing |
| --- | --- |
| Research | Same-origin request → validation and quota → evidence and market provider → filing verification and quarantine → independent debate and historical forecast → forecast ledger |
| Shock | User-supplied event → same evidence gate → reported thesis or assumed market move → cited evidence and baseline forecast |
| Paper | Session → current book and observed closes → deterministic risk limits → optimistic concurrency check → book and rebalance event |
| Scoring | Pending forecast → common stock and benchmark dates → twentieth eligible session → one-time outcome and Brier evaluation |

The web client uses HTML, CSS and browser ES modules. FastAPI serves the workspace and same-origin API. The stateless provider interface accepts NSE equity or Nifty symbols, and SQLite WAL holds account and paper state on one persistent disk. The deployment is sized for one instance. Distributed ingest, queueing, Postgres tenancy and scheduler work remain future scale tasks.

## Evidence and agent boundaries

Provider-declared official documents undergo an independent read on an allowlisted origin. The strict verifier hashes the returned bytes and requires the attributed page or RBI release paragraph to contain the excerpt. Unsupported URLs, redirect responses, unavailable documents and page mismatches do not verify a claim. Gateway headlines and sentiment can be reviewed as attributed reporting. Exact repeated promotional language across distinct hosts is flagged as a possible coordination signal.

The model receives bounded, checked passages and, after the opening round, validated peer selections. It receives no tools or user-entered instructions. The server accepts only an eligible ID, exact passage, allowable stance and valid peer target. The judge produces a restricted evidence-grounded thesis. A quoted source is still evidence and can be incomplete or later superseded. The implementation does not claim general semantic entailment or detect every form of coordinated activity.

## Forecast and persistence

The 20-session target is outperformance of Nifty 50 on aligned daily closes. Each non-overlapping 20-session window supplies a momentum regime and an observed outcome. The earliest half of windows estimates regime priors. The next quarter updates those estimates with shrinkage, and the final quarter measures Brier score and reliability. The API exposes the unconditional baseline, bin sizes and model version. Insufficient live samples produce abstention.

Accounts store salted scrypt hashes. Sessions store only opaque token hashes and expiry times. Paper and ledger reads resolve the authenticated owner first. Local mode can use an anonymous session. Registering creates a separate account workspace. SQLite persists one issue per owner, symbol, session date and model version for new forecasts, and one immutable rebalance event per accepted marked allocation.

Paper positions use entry-session adjusted closes and source links. Paper marks measure value relative to those closes. The drawdown stop uses the highest observed account mark or accepted rebalance NAV. Execution, slippage and exchange settlement are outside the simulator.

