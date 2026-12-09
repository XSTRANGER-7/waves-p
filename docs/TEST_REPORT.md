# Test report — v0.1 local alpha

| Check | Result |
|---|---|
| `python -m pytest -q` | 22 passed (0.67 s in authoring runtime) |
| `node --check app/static/app.js` | Passed |
| `python -m compileall -q app tests` | Passed |
| External Yahoo and NSE requests | Blocked: DNS resolution unavailable |
| Browser smoke (Chromium) | Blocked: ERR_BLOCKED_BY_ADMINISTRATOR; no visual or interaction pass claimed |
| LLM endpoint | Not configured/tested |
| Licensed gateway | Contract and mocked quote validation tested; actual provider not configured |
| Docker/CI/public deployment | Not run |

Synthetic input is isolated to tests. No actual market observations were retrieved in this environment. Run the browser and authorized live integration checks locally before submission. The tests validate code behavior, not investment performance or robust security against all adversarial inputs.
