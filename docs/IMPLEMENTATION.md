# PromptWaves acceptance and implementation

The [participant handbook](https://drive.google.com/file/d/1caV3fVVlWljsTO3dkNNhlE1gXPLL4HRj/view) lists eight requirements in section 2.5 and the live Market Shock test in section 2.6.

| Requirement | Implemented behavior | Acceptance still pending |
| --- | --- | --- |
| 1. Research | Bounded price, filing, news and sentiment adapters, data provenance and independent PDF or RBI text checks | Gateway credentials and permitted real NSE/Nifty quote, adjusted history, news and sentiment samples |
| 2. Debate | Independent bull, bear and quant openings, evidence-linked peer responses, judge adjudication and partial-round status | Approved model endpoint and completed real-evidence run |
| 3. Commit to forecasts | Direction, 20-session probability, chronological calibration, baseline comparison, reliability, issue deduplication and matured scores | Real historical calibration across names and regimes, then published out-of-sample results |
| 4. Cite claims | Direct source links for market data, evidence IDs and exact passages, filing pages and document hashes | Compare representative gateway records and locator metadata against originals |
| 5. Reject manipulation | NFKC and invisible-text checks, quarantine, restricted model output, attributed reporting and repeated promotional text flag | Judge-supplied manipulation trials and broader coordinated-campaign coverage |
| 6. Manage risk | Position, sector, cash and drawdown limits, stress, mark/rebalance and owner-scoped event records | Reconcile dated marks and corporate actions against a licensed live sample |
| 7. Explain simply | Plain-English and Hindi verification and forecast explanations, source-led interface, keyboard navigation and reduced motion | Native-speaker review and representative first-time-investor usability test |
| 8. Guardrails | Paper-only routes, explicit data states, authentication, abuse limits, revocable cookies, strict CSP and opt-in public mode | Independent release/security review and provider-use approval |
| Market Shock | Custom event input, PDF/RBI verification, evidence-led rate-event thesis, assumed-index beta sensitivity and no numeric change from rumors | Live judge replay and an event-specific probability model backed by a validated historical event dataset |

## Delivery phases

1. Imported supplied source and matched its embedded blueprint to the supplied blueprint.
2. Added independent filing checks, prompt isolation and market-data attribution.
3. Added independent agent debate, chronological calibration, accounts and hardened forecast persistence.
4. Added reported/hypothetical shock workflows, price-marked paper bookkeeping and bilingual UI.
5. Added acceptance tests, browser verification and CI release image artifacts and optional registry publication. Deployment and live data acceptance are tracked in the [test record](TEST_REPORT.md).

## Boundaries to close for public or judged acceptance

Provision a licensed data and filings gateway with retention and redistribution terms for the target audience. Provide an approved LLM endpoint and permission to send the selected evidence. Configure a persistent single-instance target, TLS, a deployment hook and public-mode settings. Run the live check and judge replay against that environment. Verify legal, security and privacy handling for a public release. A checkout with credentials absent intentionally exposes honest unavailable states.

