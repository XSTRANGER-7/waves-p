"""Verify short attributed passages against publicly available primary documents."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.evidence import filing_matches

sources = (
    ("RBI policy release", {
        "url": "https://www.rbi.org.in/scripts/bs_pressreleasedisplay.aspx/BS_PressReleaseDisplay.aspx?prid=64116",
        "locator": "MPC resolution, paragraph 10",
        "passage": "Accordingly, the MPC voted to increase the policy repo rate by 50 basis points to 6.00 per cent.",
    }),
    ("TCS filing in NSE corporate archive", {
        "url": "https://nsearchives.nseindia.com/corporate/TCS_CORPCS_09042026155026_SE_Outcome_signed.pdf",
        "locator": "Page 1",
        "passage": "the Directors have recommended a Final Dividend of INR 31 per Equity Share of INR 1 each of the Company",
    }),
)
os.environ["OFFICIAL_FILING_HOSTS"] = "www.tcs.com"
all_checked = True
for name, source in sources:
    verified = filing_matches(source)
    if verified is None and name.startswith("TCS"):
        alternative = {**source, "url": ("https://www.tcs.com/content/dam/tcs/pdf/discover-tcs/"
                       "investor-relations/corporate-actions/2025-26/financial-results-qr-mar-31-2026.pdf")}
        print("NSE archive did not match. Checking the issuer's copy of the filing.")
        verified = filing_matches(alternative)
        if verified:
            name = "TCS issuer-hosted filing"
    if verified:
        print(f"PASS: {name} exact passage. SHA-256 {verified['document_sha256']}")
    else:
        all_checked = False
        print(f"BLOCKED: {name} could not be matched from this application runtime.")
raise SystemExit(0 if all_checked else 2)

