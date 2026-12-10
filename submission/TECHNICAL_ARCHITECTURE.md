# Technical architecture

## Request and data flow

```mermaid
flowchart TD
  User["Browser UI"] --> API["FastAPI and request validation"]
  API --> Session["Session ownership and quotas"]
  Session --> Evidence["Official-source verification"]
  Session --> Price["Price provider or request-scoped CSV"]
  Session --> Risk["Paper allocation and risk rules"]
  Evidence --> Debate["Optional analyst rounds and judge"]
  Price --> Forecast["20-session calibration and scoring"]
  Forecast --> DB["SQLite WAL"]
  Risk --> DB
```

| Surface | Implementation | Output |
| --- | --- | --- |
| Research | `POST /api/research` validates the symbol, source locator and optional price history. | Verification status, citations, source-dated chart and eligible estimate. |
| Evidence | `evidence.py` checks supported official origins, complete sentences and document bytes. Instruction-like content is quarantined. | Evidence ID, URL, passage, checked status and document digest. |
| Debate | `agents.py` runs independent analyst openings, a critique round and a judge. Eligible passages and the output contract constrain the inputs and result. | Validated, cited analyst statements when a model is configured. |
| Shock | `POST /api/shock` handles reported events and hypothetical scenarios. Historical sensitivity needs aligned prices. | Evidence verdict, scenario context and beta-based sensitivity when data is available. |
| Forecast | `quant.py` fits chronological windows with shrinkage. Calibration and holdout use later windows. | 20-session probability, Brier score, baseline and sample sizes. |
| Paper | `/api/risk` handles manual sizing. `/api/paper/rebalance` and `/api/paper/mark` use dated closes. | Virtual risk checks, account-scoped plans and eligible marks. |

## Reproducibility and reliability

- Accounts use salted scrypt hashes and opaque session tokens. The API scopes account and portfolio reads to the resolved owner.
- The ledger keys issued forecasts by owner, symbol, close date and algorithm version. Scoring checks eligible sessions and writes an outcome once.
- User CSV history is processed in the current request. The licensed provider supplies the market observations used to issue and score current forecasts.
- Docker packages the Python service. Render pulls the GitHub repository. GitHub Actions validates the API and browser workflows. The active free Render instance has ephemeral storage.
- Production operations need a licensed price gateway, model credentials for debate, and persistent storage for account data. External data remains visibly unavailable when its provider is missing or cannot substantiate a result.

[Repository architecture](https://github.com/XSTRANGER-7/waves-p/blob/main/docs/ARCHITECTURE.md) · [API contract](https://github.com/XSTRANGER-7/waves-p/blob/main/docs/API.md)
