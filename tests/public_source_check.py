"""Network check against a public RBI release, with no market or model credentials."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.evidence import filing_matches

source = {
    "url": "https://www.rbi.org.in/scripts/bs_pressreleasedisplay.aspx/BS_PressReleaseDisplay.aspx?prid=64116",
    "locator": "MPC resolution, paragraph 10",
    "passage": "Accordingly, the MPC voted to increase the policy repo rate by 50 basis points to 6.00 per cent.",
}
verified = filing_matches(source)
if not verified:
    print("BLOCKED: the public RBI release was not independently matched from the application runtime.")
    raise SystemExit(2)
print("PASS: exact cited sentence verified against the public RBI release")
print("Document SHA-256:", verified["document_sha256"])

