# API and gateway contract

The generated OpenAPI schema is at `/docs`. All API writes use JSON and are same-origin. Account mode can be required by environment. Session and account cookies are HttpOnly and SameSite Strict. Browser responses under `/api/` are marked no-store.

| Method and path | Behavior |
| --- | --- |
| GET /healthz | Lightweight process health |
| GET /api/status | Provider mode, permission code and NSE universe |
| GET /api/account | Account session status |
| POST /api/account/register | Create username/password account and start a session |
| POST /api/account/login | Start a revocable account session |
| POST /api/logout | Revoke current account session |
| POST /api/research | Symbol, optional claim, language and primary source; creates a forecast issue when eligible |
| POST /api/shock | Research input plus reported or hypothetical mode and decimal market move; examines an event without issuing a duplicate forecast |
| GET /api/forecasts | Owner-scoped forecasts and outcomes |
| POST /api/forecasts/evaluate | Resolve eligible pending estimates and score Brier |
| GET /api/portfolio | Saved allocation plan |
| POST /api/risk | Validate and save a manual allocation and return sector stress |
| POST /api/paper/rebalance | Initial capital, position weights and stress settings; save an accepted marked book |
| POST /api/paper/mark | Obtain dated closing marks and update the book's observed peak |

## Licensed gateway

Clarivest sends a server-side bearer token to `MARKET_GATEWAY_URL`. The gateway operator is responsible for connecting an authorized vendor. Enable `MARKET_DATA_PERMISSION=licensed` only once your agreement covers intended retention, sharing and publication.

| Gateway path | Query and response |
| --- | --- |
| GET /quote | `symbol`. Return `price` (positive INR), `as_of` (ISO-8601 timestamp with offset), `source_url` (HTTPS), `provider`, `kind` describing latency. |
| GET /history | `symbol`, `period=5y`. Return `provider`, `source_url`, `bars` of ISO exchange dates and positive adjusted daily `close` values. Supported benchmark key is `NIFTY50`. |
| GET /evidence | `symbol`. Return `items` with `url`, `title`, `passage`, `published_at`, `type` (`filing`, `official`, `news`, `sentiment`), `publisher` and `locator`. Primary PDFs require a one-based locator such as `Page 12`. |

Missing quote, history and evidence coverage have separate status fields. No generated observations replace an unavailable market feed. Market series snapshots show adjusted closes; quote cards show the latest available provider quote with timestamp. Exact passage checks skip unsupported hosts and unsuccessful retrievals. Configure `OFFICIAL_FILING_HOSTS` only for vetted issuer domains serving public PDFs.

