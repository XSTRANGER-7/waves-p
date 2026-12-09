"""Independently check attributed filing excerpts against configured primary archives."""
import hashlib
import io
import os
import re
import unicodedata
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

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


class PressReleaseText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs = []
        self.current = None
        self.suppressed = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in ('script', 'style', 'template') or 'hidden' in attributes or attributes.get('aria-hidden') == 'true':
            self.suppressed = tag
        if tag == 'p' and self.suppressed is None:
            self.current = []

    def handle_endtag(self, tag):
        if self.suppressed == tag:
            self.suppressed = None
        if tag == 'p' and self.current is not None:
            self.paragraphs.append(' '.join(''.join(self.current).split()))
            self.current = None

    def handle_data(self, data):
        if self.suppressed is None and self.current is not None:
            self.current.append(data)


def official_kind(url):
    parts = urlsplit(url)
    trusted = EXCHANGES | {host.strip().lower() for host in
                           os.getenv("OFFICIAL_FILING_HOSTS", "").split(",") if host.strip()}
    if (parts.scheme != 'https' or parts.username or parts.password or parts.port not in (None, 443)
            or not parts.hostname or any(ch.isspace() or ch in chr(92) for ch in url)):
        return None
    if parts.hostname in trusted and parts.path.lower().endswith('.pdf'):
        return 'pdf'
    if (parts.hostname in ('rbi.org.in', 'www.rbi.org.in')
            and parts.path.lower().startswith('/scripts/')
            and parts.path.lower().endswith('/bs_pressreleasedisplay.aspx')
            and re.fullmatch(r'[0-9]{4,8}', parse_qs(parts.query).get('prid', [''])[0])):
        return 'html'
    return None


def sentence_digest(text):
    canonical = " ".join(normalized(text).casefold().split()).strip(" .!?।")
    return hashlib.sha256(canonical.encode()).hexdigest()


def filing_matches(item):
    """Return independent source metadata only if the exact excerpt appears at its locator."""
    url = item["url"]
    kind = official_kind(url)
    loc = PAGE.fullmatch(item["locator"].strip())
    if kind is None or (kind == 'pdf' and not loc):
        return None
    try:
        with httpx.Client(timeout=6, follow_redirects=False, trust_env=False) as client:
            with client.stream("GET", url) as response:
                response.raise_for_status()
                expected = 'application/pdf' if kind == 'pdf' else 'text/html'
                if expected not in response.headers.get("content-type", "").lower():
                    return None
                data = bytearray()
                for chunk in response.iter_bytes():
                    data.extend(chunk)
                    if len(data) > MAX_DOCUMENT_BYTES:
                        return None
        passage = " ".join(item["passage"].split())
        if len(passage) < 25:
            return None
        if kind == 'pdf':
            if not data.startswith(b"%PDF-"):
                return None
            doc = PdfReader(io.BytesIO(data))
            number = int(loc[1])
            if number > len(doc.pages):
                return None
            sources = [" ".join(doc.pages[number - 1].extract_text().split())]
        else:
            parser = PressReleaseText()
            parser.feed(data.decode("utf-8", errors="replace"))
            sources = parser.paragraphs
        matching = [text for text in sources if passage in text and not has_instruction(text)]
        if not matching:
            return None
        sentence_hashes = {sentence_digest(sentence) for text in matching
                           for sentence in re.split(r'(?<=[.!?।])\s+', text)
                           if sentence.endswith(('.', '!', '?', '।'))}
        if item.get('require_full_sentence') and sentence_digest(passage) not in sentence_hashes:
            return None
    except Exception:
        # Retrieval and parsing are an external trust boundary. Fail closed.
        return None
    return {"document_sha256": hashlib.sha256(data).hexdigest(), "source_checked": True,
            "source_format": kind, "sentence_hashes": sorted(sentence_hashes)}
