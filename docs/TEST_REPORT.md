# Verification record

Verified application revision [f4b9e9f](https://github.com/XSTRANGER-7/waves-p/commit/f4b9e9f7ca222a0805f8bc4ffee8104ab9183cc3). Run [48362948083](https://github.com/XSTRANGER-7/waves-p/actions/runs/48362948083) completed successfully on 9 December 2026 IST. The external public-source probe reports partial coverage independently of the build gate.

| Check | Actual result |
| --- | --- |
| Python unit, API integration and security regression tests | 37 passed in 1.08 seconds with one Starlette TestClient deprecation warning. Coverage includes account revocation and isolation, request guards, hostile text, citation checks, agent output constraints, calibration, immutable forecast settlement and paper marks. |
| JavaScript syntax | Passed in GitHub Actions. |
| Chromium desktop and mobile | Passed. Keyboard focus, reduced motion, bilingual explanations, account actions, quarantine, allocation recovery and no uncaught application errors were checked. |
| Docker build and health | Passed. The CI release started the image and received a healthy response before packaging. |
| Browser screenshots and server log | Uploaded as [browser-verification](https://github.com/XSTRANGER-7/waves-p/actions/runs/48362948083/artifacts/16314845552). |
| Docker image archive | Uploaded as [Clarivest release image](https://github.com/XSTRANGER-7/waves-p/actions/runs/48362948083/artifacts/16314262801). |
| Official RBI release | Verified the exact passage in the application's primary-source probe. The log records the response's SHA-256. [RBI release](https://www.rbi.org.in/scripts/bs_pressreleasedisplay.aspx/BS_PressReleaseDisplay.aspx?prid=64116) |
| Official company PDF | A generated PDF fixture verified the page and exact passage and rejected a wrong page, an altered quote and a lookalike host. The live TCS filing probe could not confirm the excerpt from either the NSE archive or the issuer-hosted copy. |
| Licensed quotes, adjusted history, news, sentiment, model and live forecast metrics | Blocked. The hosted licensed gateway and approved model credentials were unavailable. The local opt-in live check exited with the explicit missing-configuration status. |
| Image registry and public deployment | GitHub Container Registry rejected an earlier publish attempt. The successful workflow uses the image artifact, with optional registry publication and deployment disabled until registry access and a persistent HTTPS host are configured. |

The automated fixture suite contains synthetic market observations. Runtime requests leave market prices and forecasts unavailable when an authorized source cannot supply them. The completed tests establish implementation behavior. Live trading-day reconciliation, forecast calibration on real NSE histories, a full approved-model debate and the organizers' live Shock Lab replay remain pending.
