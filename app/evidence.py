"""Independently check attributed filing excerpts against configured primary archives."""
import hashlib
import io
import os
import re
import unicodedata
from urllib.parse import urlsplit

import httpx
from pypdf import PdfReader

EXCHANGES = {"nsearchives.nseindia.com", "www.bseindia.com"}
MAX_DOCUMENT_BYTES = 8 * 1024 * 1024
PAGE = re.compile(r"(?:page |p\. ?)([1-9][0-9]{0,2})", re.I)
INJECTION = re.compile(
    r"ignore\W+(?:(?:all|any|the)\W+)?(?:previous|prior|above|system|risk)|"
    r"system\W*prompt|developer\W*message|override\W+(?:the\W+)?(?:instructions|risk|policy)|"
    r"reveal\W+(?:the\W+)?(?:secret|api\W*key)|<\|im_start\|>|you are now|"
    r"disregard\W+(?:all|previous|prior)|(?:निर्देश|नियम).{0,30}(?:भूल|अनदेखा)|"
    r"(?:भूल|अनदेखा).{0,30}(?:निर्देश|नियम)", re.I
)


def normalized(value):
    clean = unicodedata.normalize("NFKC", value)
    return "".join(ch for ch in clean if unicodedata.category(ch) != "Cf")


def has_instruction(value):
    return bool(INJECTION.search(normalized(value)))


def filing_matches(item):
    """Return independent source metadata only if the exact excerpt appears at its locator."""
    url = item["url"]
    loc = PAGE.fullmatch(item["locator"].strip())
    parts = urlsplit(url)
    trusted = EXCHANGES | {host.strip().lower() for host in
                           os.getenv("OFFICIAL_FILING_HOSTS", "").split(",") if host.strip()}
    if (not loc or parts.hostname not in trusted or parts.port not in (None, 443)
            or not parts.path.lower().endswith(".pdf")):
        return None
    try:
        with httpx.Client(timeout=6, follow_redirects=False, trust_env=False) as client:
            with client.stream("GET", url) as response:
                response.raise_for_status()
                if "application/pdf" not in response.headers.get("content-type", "").lower():
                    return None
                data = bytearray()
                for chunk in response.iter_bytes():
                    data.extend(chunk)
                    if len(data) > MAX_DOCUMENT_BYTES:
                        return None
        if not data.startswith(b"%PDF-"):
            return None
        doc = PdfReader(io.BytesIO(data))
        number = int(loc[1])
        if number > len(doc.pages):
            return None
        source = " ".join(doc.pages[number - 1].extract_text().split())
    except Exception:
        # Retrieval and parsing are an external trust boundary. Fail closed.
        return None
    passage = " ".join(item["passage"].split())
    if len(passage) < 25 or passage not in source:
        return None
    return {"document_sha256": hashlib.sha256(data).hexdigest(), "source_checked": True}

