# Clarivest hackathon submission

[Open Clarivest](https://clarivest.onrender.com/#desk) · [Source code](https://github.com/XSTRANGER-7/waves-p) · [Editable presentation](https://chatgpt.com/space/page_8aa3698c0a5481918cd61b23f6e810fe)

Clarivest helps retail investors and students trace market claims to a primary source, review the supporting data, and experiment with a paper portfolio.

## Present the demo

1. Open the deployed app ahead of the demo so the free Render instance has time to wake.
2. In Research Desk, select **Try an official RBI example**, then **Run research**. Open the matched source and explain the evidence status.
3. In Shock Lab, try **Guaranteed returns?** and **Poisoned text**. Show how each claim is handled.
4. Try the manual paper portfolio. Save a position worth ₹10,000 on ₹100,000 paper equity, then try ₹25,000 and show the risk check.
5. If you have permitted adjusted closes, use the format `date,stock_close,nifty_close` in Research Desk. Two distinct dates yield a chart. The forecast model requires substantially longer, aligned history.

## What the demo uses

| Feature | Source or state |
| --- | --- |
| Official example | Live public RBI source. The app matched the submitted sentence in the release. |
| Imported charts | User-supplied CSV. These values are labelled with their origin and processed in the request. |
| Paper risk | Virtual positions and user-selected stress assumptions. |
| Automatic market data | The deployed preview reports the NSE price provider as disabled. Live quotes, live forecast issuance and price-based portfolio marks require a licensed feed. |
| AI debate | The code supports independently validated evidence-linked analyst rounds. The preview requires model credentials to run them. |
| Persistence | Account isolation and save/reopen passed during the live test. Render's free instance can clear local account data on restart. |

## Included assets

- `Clarivest_Architecture.pdf` contains the product overview, demo, architecture, evidence checks, forecast method, risk rules and live deployment status.
- `screenshots/` contains four captures from the deployed site.
- `logo/` contains the Clarivest lockup in SVG and PNG.
- `TECHNICAL_ARCHITECTURE.md` documents the interfaces, boundaries and deployment stages.

The [live browser run](https://github.com/XSTRANGER-7/waves-p/actions/runs/48582018410) covers official and unsupported claims, Hindi, CSV validation, Shock Lab, account registration and isolation, allocation limits, the empty forecast ledger Hindi font loading, unavailable market marks, and mobile layout. Some price rows in the automated test are synthetic fixtures. The submitted official-source screenshot uses the live RBI release.
