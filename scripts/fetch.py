"""
Shared curl wrapper for every network-touching script.

All fetching in this repo shells out to the `curl` binary rather than a Python
HTTP library — a deliberate choice: several sources (Google Sheets export,
ChinaShipBuild, marinetraffic.org) block or degrade non-browser clients, and
curl with a browser User-Agent has been the reliable path since the May 2026
pilot. The cost is a system dependency that pip can't declare, so this module
checks for curl up front and fails with an actionable message instead of a
raw FileNotFoundError.

Library usage:
    from fetch import download, fetch_text, fetch_page, CHROME_UA, FetchError

CLI (any page, through the whole ladder — use this before concluding a URL
is unreachable):
    python scripts/fetch.py <url> [--text | --head 2000]

    download(url, out_path, timeout=60)          # save body to a file
    status, body = fetch_text(url, timeout=30)   # ("200", "<html>...")
    page = fetch_page(url)                       # Page(status, text, content_type,
                                                 #      final_url, is_pdf, ...)

`fetch_page` is the rich form the §3.8 verifier uses (ported 2026-09-16 from
the terminals/pipelines verifiers' fetch layers):
  - `--compressed`: some CDNs gzip the body regardless of request headers;
    without it the body decodes to garbage and a live page fails its content
    check.
  - PDF bodies (content-type, `.pdf` path, or `%PDF-` magic) are run through
    `pdftotext -layout` (pypdf fallback, tesseract OCR for scanned PDFs) so a
    DART/Bursa filing or a class-society PDF is verified on its TEXT, not on
    binary soup. A `.pdf` URL that returns HTML is an interstitial and is
    handed downstream as HTML. A PDF that extracts to nothing on a 200 is
    fetched once more (large PDFs on slow hosts truncate; note `pdf_retry`).
    ZIP bundles (some regulator portals serve a filing as one zip of PDFs)
    are unpacked and every PDF/text member concatenated (note `zip`,
    `is_pdf=True` downstream since there is no HTML title to check).
    OCR languages: module constant `OCR_LANG`; a repo's verifier overrides it
    at import if its sources need other packs (this module is shared verbatim
    by the carriers, terminals and pipelines repos — keep it identical).
  - Charset: honour the Content-Type charset, then the page's own <meta
    charset>, widening gb2312/gbk -> gb18030 and euc-kr -> cp949 (Chinese/
    Korean yard and press pages routinely declare the narrow one). Only then
    fall back to utf-8-with-replacement.
  - Retries: an SSL handshake failure retries once with `-k` (labelled
    `insecure_tls` — the bytes are real, the host identity was not verified);
    a 000/empty-body response retries once WITHOUT the browser UA (a few hosts
    abort on a Chrome UA and serve curl's default fine).
  - Bot walls (2026-09-16): a Cloudflare firewall page retries through
    `curl_cffi` (Chrome TLS fingerprint); a JS challenge (Cloudflare managed
    challenge, Imperva/Incapsula) earns the wall's cookies via a real Chrome
    (`cf_clearance.py`) and retries with them. Notes
    `cf_impersonate` / `cf_clearance` record the route. See the block above
    `_curl`.
  - Any 401/403/429 escalates (2026-10-02), not only pages carrying Cloudflare
    markers: Akamai "Access Denied" (conedison.gcs-web.com, spglobal.com) and
    bare nginx 403s (GlobalData's power-technology / nsenergybusiness /
    offshore-technology) key on the TLS fingerprint too and pass under
    `curl_cffi`, trying Chrome then Firefox fingerprints (some hosts reject one).
  - sec.gov (2026-10-02) is NOT a bot wall: SEC's fair-access policy serves
    automated clients that declare who they are in the User-Agent ("Name
    email") and caps them at 10 requests/second. A browser UA or fingerprint
    gets "Your Request Originates from an Undeclared Automated Tool" (403).
    sec.gov requests therefore send `SEC_USER_AGENT` (read from env
    `GEM_SEC_UA`, which each user sets to their own name and email), skip
    impersonation, and are throttled per process. Note `sec_declared_ua`;
    `sec_ua_unset` means the variable was missing and nothing was fetched.
  - Rate limits (2026-10-05): a bare HTTP 429 with no bot-wall markers is a
    queue, not a wall. Firing disguised requests at it only adds load, so it
    is waited out instead: up to `RATE_LIMIT_ATTEMPTS` plain retries with
    growing pauses (note `rate_limit_wait`), then one impersonation try as a
    last resort. Retries hold a per-host file lock so parallel processes
    (research subagents verifying at once) take turns instead of piling on.
  - Paced hosts (2026-10-05): the German environmental impact assessment
    portals (uvp-verbund.de and the state front ends, one shared server that
    answers 429 to most requests whatever the pace) are always fetched through
    the lock with a minimum gap, and every 200 body is kept on disk
    (`work/fetch_cache/`, 30 days) so a permit page or PDF is fetched once
    and later reads cost the server nothing (note `disk_cache`).
  - Real-Chrome render (2026-10-06), the last rung before the verifier's
    archive fallback: when a 401/403/406/429 or a wall page survives
    impersonation and the clearance cookie, the page is loaded in a real
    Chrome (`cf_clearance.render`; it stays behind other windows by default,
    see LNGCT_BROWSER_MODE there) and the HTTP status Chrome actually
    received is reported. This passes walls that need a browser to solve a
    puzzle (energate-messenger.de proof-of-work, DataDome on waz.de). The
    cookies Chrome earns are stored, so later pages on that host go through
    plain curl again. A PDF behind such a wall is re-downloaded with those
    cookies (Chrome's PDF viewer is not the file). Note `browser_render`;
    `--render` forces this rung. 406 joined the block statuses the same day
    (chemieindustrie.de answers 406 to curl and 200 to an impersonated client).
  - Learned routes (2026-10-06): every host that needed more than plain curl
    is written to `work/fetch_routes.json` (env `GEM_FETCH_ROUTES`) with the
    route that worked. The next fetch to that host starts on that route
    (impersonation first, or straight to Chrome) instead of climbing the
    ladder again. The file doubles as a per-host access record; see
    `docs/reference/site_access.md`.
  - The disk cache also keeps any 200 that cost a Chrome render or a rate-limit
    wait, not only paced hosts.
  - Sign-in walls: a free registration (energate's full article text) is not a
    bot wall. `python scripts/cf_clearance.py --login <url>` opens a visible
    Chrome for a person to sign in; the session cookies are stored and reused
    by every later fetch to that site. Nothing here fills in credentials.
  - Geographic or IP firewalls (waerme.hamburg answers "The URL you requested
    has been blocked" even to real Chrome) cannot be passed from here. curl
    honors `https_proxy`, so an in-country connection works; otherwise the
    verifier's archive fallback is the route.
"""
import codecs
import contextlib
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

# One canonical browser UA for the whole repo. pull_backend/csb_fetch used a
# bare "Mozilla/5.0" and url_verifier/imo_tracker a full Chrome string; the
# full string works everywhere the bare one did.
CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# SEC EDGAR fair-access policy: automated clients must declare a name and contact
# email in the User-Agent, at most 10 requests/second. See the module docstring.
# The identity is per user and is never committed: set GEM_SEC_UA in your shell to
# "Your Name you@globalenergymonitor.org". When it is unset, sec.gov fetches return
# status "000" with note `sec_ua_unset` instead of going out under someone else's name.
SEC_USER_AGENT = os.environ.get("GEM_SEC_UA", "").strip()
_SEC_HOSTS = ("sec.gov",)
_SEC_MIN_INTERVAL = 0.15      # seconds between sec.gov requests in one process
_sec_last = 0.0

# Rate limits and paced hosts. See the module docstring.
RATE_LIMIT_ATTEMPTS = int(os.environ.get("GEM_FETCH_429_ATTEMPTS", "12"))
_RATE_LIMIT_PAUSE_START = 5.0     # seconds before the first retry
_RATE_LIMIT_PAUSE_STEP = 5.0      # added per retry
_RATE_LIMIT_PAUSE_MAX = 15.0
CACHE_DIR = Path(os.environ.get(
    "GEM_FETCH_CACHE_DIR",
    Path(__file__).resolve().parent.parent / "work" / "fetch_cache"))
_CACHE_MAX_AGE = 30 * 86400       # seconds
# (pattern, lock key, minimum seconds between requests). All InGrid impact
# assessment portals resolve to one server, so they share one lock key.
_PACED_HOSTS = (
    (re.compile(r"(^|\.)uvp-verbund\.de$|^(www\.)?uvp\.[a-z-]+\.de$"), "ingrid-uvp", 3.0),
)

_CURL_INSTALL_HINT = (
    "curl not found on PATH. Install it and re-run:\n"
    "  macOS:         xcode-select --install  (or `brew install curl`)\n"
    "  Debian/Ubuntu: sudo apt install curl\n"
    "  Windows:       ships with Windows 10+; otherwise winget install curl"
)

# A PDF whose text layer yields fewer characters than this is treated as a scan
# and sent to OCR (image-only PDFs often still carry a few stray characters
# from stamps or form fields). OCR is slow (~1-2 s/page) so it is capped.
_PDF_TEXT_MIN = 200
_OCR_MAX_PAGES = 25
# tesseract language packs for scanned PDFs; missing packs are dropped at run
# time. Override per repo (`fetch.OCR_LANG = ...`) rather than editing here.
OCR_LANG = "eng+kor+chi_sim"

# curl exit codes that mean the TLS handshake failed (not that the page is gone).
_CURL_SSL_EXITS = {35, 51, 58, 59, 60, 77, 83, 90, 91}

_META_CHARSET_RE = re.compile(
    rb"""<meta[^>]+charset\s*=\s*["']?\s*([A-Za-z0-9_\-]+)""", re.I)
# gb2312/gbk are proper subsets of gb18030 and euc-kr of cp949; pages declare
# the narrow one and serve characters outside it. Widening is always safe.
_CHARSET_WIDEN = {"gb2312": "gb18030", "gbk": "gb18030", "gb_2312-80": "gb18030",
                  "euc-cn": "gb18030", "big5": "big5hkscs", "big5-hkscs": "big5hkscs",
                  "euc-kr": "cp949", "ks_c_5601-1987": "cp949", "ksc5601": "cp949"}


class FetchError(RuntimeError):
    pass


@dataclass
class Page:
    """One fetched URL. `text` is always the best available TEXT rendering of
    the body (HTML source for HTML; extracted text for PDFs)."""
    status: str                 # HTTP status as a string; "000" = transport failure
    text: str
    content_type: str = ""
    final_url: str = ""         # after redirects (curl -L); "" if unknown
    is_pdf: bool = False
    raw_len: int = 0
    notes: list[str] = field(default_factory=list)   # "insecure_tls", "no_ua_retry", "pdf_ocr", ...
    raw: bytes = field(default=b"", repr=False)       # the body as it came back (for save_url)

    # Backwards-compatible tuple view: `status, text = page` still works.
    def __iter__(self):
        yield self.status
        yield self.text


def require_curl() -> None:
    """Raise FetchError with install instructions if curl is missing."""
    if shutil.which("curl") is None:
        raise FetchError(_CURL_INSTALL_HINT)


def download(url: str, out_path: str | Path, *, timeout: int = 60,
             ua: str = CHROME_UA, min_bytes: int | None = None) -> Path:
    """
    curl `url` to `out_path`. Raises FetchError if curl fails or (when
    min_bytes is set) the body is suspiciously small — e.g. a Google Sheet
    that's no longer public, or a CSB error page.
    """
    require_curl()
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["curl", "-sL", "--compressed", "-A", ua, "--max-time", str(timeout),
         url, "-o", str(out_path)],
        capture_output=True, text=True, timeout=timeout + 10,
    )
    if result.returncode != 0:
        raise FetchError(f"curl failed for {url}: {result.stderr.strip()}")
    if min_bytes is not None:
        size = out_path.stat().st_size
        if size < min_bytes:
            raise FetchError(
                f"{url} returned a suspiciously small body ({size} bytes; "
                f"expected >= {min_bytes}) — check the URL is still valid "
                f"and publicly accessible."
            )
    return out_path


# ---------------------------------------------------------------------------
# PDF / text extraction helpers
# ---------------------------------------------------------------------------

def _pdftotext(path: str) -> str:
    """poppler `pdftotext -layout`; '' on any failure."""
    try:
        r = subprocess.run(["pdftotext", "-layout", path, "-"],
                           capture_output=True, timeout=120)
        if r.returncode == 0:
            return r.stdout.decode("utf-8", errors="replace")
    except (FileNotFoundError, subprocess.SubprocessError):
        pass
    return ""


def _pypdf_text(path: str, max_pages: int = 400) -> str:
    """In-process fallback when pdftotext is missing/empty; '' on failure."""
    try:
        from pypdf import PdfReader
        rd = PdfReader(path)
        parts = []
        for pg in rd.pages[:max_pages]:
            try:
                parts.append(pg.extract_text() or "")
            except Exception:  # noqa: BLE001 — one bad page shouldn't sink the doc
                continue
        return "\n".join(parts)
    except Exception:  # noqa: BLE001
        return ""


def _pdf_ocr(path: str, lang: str | None = None) -> str:
    """OCR a scanned PDF via pdftoppm + tesseract, capped at _OCR_MAX_PAGES.
    '' when either binary is missing or nothing comes out. Only called when
    the text layer is (nearly) empty, since OCR is slow. OCR output mangles
    digits and accents, so prefer long alphabetic tokens when verifying
    against an OCR'd document."""
    if not (shutil.which("pdftoppm") and shutil.which("tesseract")):
        return ""
    lang = lang or OCR_LANG
    # Fall back to plain English if the extra language packs aren't installed.
    try:
        langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True,
                               text=True, timeout=30).stdout.split()
        lang = "+".join(x for x in lang.split("+") if x in langs) or "eng"
    except (FileNotFoundError, subprocess.SubprocessError):
        lang = "eng"
    try:
        with tempfile.TemporaryDirectory(prefix="lngct_ocr_") as tmpdir:
            stem = os.path.join(tmpdir, "pg")
            r = subprocess.run(["pdftoppm", "-r", "200", "-gray", "-png",
                                "-l", str(_OCR_MAX_PAGES), path, stem],
                               capture_output=True, timeout=180)
            if r.returncode != 0:
                return ""
            chunks = []
            for name in sorted(os.listdir(tmpdir)):
                if not name.endswith(".png"):
                    continue
                t = subprocess.run(["tesseract", os.path.join(tmpdir, name), "stdout",
                                    "-l", lang, "--psm", "6"],
                                   capture_output=True, text=True, timeout=120)
                if t.returncode == 0 and t.stdout.strip():
                    chunks.append(t.stdout)
            return "\n".join(chunks)
    except (FileNotFoundError, subprocess.SubprocessError, OSError):
        return ""


def _pdf_attachments_text(path: str) -> str:
    """A PDF portfolio (TCEQ permit application packages) shows only a cover
    page to pdftotext; the documents are embedded files. Text of every embedded
    PDF and Office file, '' when there is none. Files are saved by number, never by the name
    stored in the document."""
    if not shutil.which("pdfdetach"):
        return ""
    try:
        r = subprocess.run(["pdfdetach", "-list", path], capture_output=True, timeout=60)
        head = r.stdout.decode("utf-8", errors="replace").split()
        count = int(head[0]) if r.returncode == 0 and head and head[0].isdigit() else 0
        chunks = []
        with tempfile.TemporaryDirectory(prefix="pdf_att_") as tmpdir:
            for k in range(1, min(count, 40) + 1):
                out = os.path.join(tmpdir, f"att{k}")
                subprocess.run(["pdfdetach", "-save", str(k), "-o", out, path],
                               capture_output=True, timeout=120)
                if not os.path.exists(out):
                    continue
                with open(out, "rb") as fh:
                    magic = fh.read(4)
                if magic == b"%PDF":
                    chunks.append(_pdftotext(out))
                elif magic == b"PK\x03\x04":
                    chunks.append(office_text(out))
                os.remove(out)
        return "\n".join(c for c in chunks if c.strip())
    except (subprocess.SubprocessError, OSError):
        return ""


def pdf_text(path: str) -> tuple[str, list[str]]:
    """Best-effort text of a PDF on disk: pdftotext -> pypdf -> OCR.
    Returns (text, notes)."""
    notes = []
    text = _pdftotext(path)
    if len(text.strip()) < _PDF_TEXT_MIN:
        alt = _pypdf_text(path)
        if len(alt.strip()) > len(text.strip()):
            text, _ = alt, notes.append("pdf_pypdf")
    if len(text.strip()) < _PDF_TEXT_MIN:
        ocr = _pdf_ocr(path)
        if ocr.strip():
            text, _ = ocr, notes.append("pdf_ocr")
    attached = _pdf_attachments_text(path)
    if attached:
        text = f"{text}\n{attached}"
        notes.append("pdf_portfolio")
    return text, notes


def _unzip_text(path: str) -> str:
    """Some regulator portals (e.g. Italy's va.mite.gov.it AIA/VIA dossiers)
    serve a whole filing as a single ZIP bundle of PDFs at what looks like a
    single-document URL. Extract every member, pdftotext any PDFs (and decode
    any plain-text members), and concatenate — so a value buried in one PDF
    inside the bundle is still verifiable against the bundle's own URL.
    '' on any failure (not a real zip, unzip missing, nothing extractable)."""
    try:
        with tempfile.TemporaryDirectory(prefix="lngct_zip_") as tmpdir:
            r = subprocess.run(["unzip", "-o", "-qq", path, "-d", tmpdir],
                               capture_output=True, text=True, timeout=60)
            if r.returncode not in (0, 1):  # 1 = some warnings, often still fine
                return ""
            chunks = []
            for root, _dirs, files in os.walk(tmpdir):
                for name in files:
                    fpath = os.path.join(root, name)
                    try:
                        with open(fpath, "rb") as f:
                            head = f.read(5)
                    except OSError:
                        continue
                    if head == b"%PDF-":
                        text = _pdftotext(fpath)
                    elif name.lower().endswith(OFFICE_EXTS) or head[:4] == OLE_MAGIC:
                        # an Office file inside the bundle (EIA-860's annual zip of workbooks)
                        text = office_text(fpath)
                    elif name.lower().endswith((".txt", ".csv", ".xml", ".html", ".htm", ".dbf")):
                        # .dbf (EIA-860 through 2003) keeps its rows as plain fixed-width text
                        try:
                            text = Path(fpath).read_bytes().decode("utf-8", errors="replace")
                        except OSError:
                            text = ""
                    else:
                        continue
                    if text.strip():
                        chunks.append(text)
            return "\n".join(chunks)
    except (FileNotFoundError, subprocess.SubprocessError, OSError):
        return ""


# Audio, video and image bodies have no text to read. Before 2026-12-04 they fell
# through to the HTML decoder and were saved as multi-hundred-MB ".txt" copies (Utah's
# public notice site posts meeting recordings: 774 files, 39 GB).
MEDIA_EXTS = (".mp3", ".m4a", ".mp4", ".m4v", ".mov", ".wav", ".wma", ".wmv", ".aac", ".ogg",
              ".oga", ".flac", ".avi", ".mkv", ".webm", ".3gp", ".mpg", ".mpeg", ".amr", ".opus",
              ".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".bmp", ".heic", ".webp")
OFFICE_EXTS = (".docx", ".docm", ".dotx", ".xlsx", ".xlsm", ".pptx", ".pptm", ".doc", ".xls", ".ppt", ".rtf", ".odt")
OLE_MAGIC = b"\xd0\xcf\x11\xe0"


def url_ext(url: str) -> str:
    """Lower-case extension of the address path ('' if none)."""
    path = url.split("?")[0].split("#")[0].rsplit("/", 1)[-1].lower()
    return "." + path.rsplit(".", 1)[-1] if "." in path else ""


def is_media(url: str = "", content_type: str = "", raw: bytes = b"") -> bool:
    """True for an audio, video or image body, judged by content type, address or the
    first bytes. A caller that sees True for the address alone can skip the download."""
    ct = (content_type or "").lower().split(";")[0].strip()
    if ct.startswith(("audio/", "video/", "image/")):
        return True
    if url and url_ext(url) in MEDIA_EXTS:
        return True
    h = raw[:16]
    return bool(h) and (h[4:8] == b"ftyp"                       # mp4, m4a, mov, 3gp, heic
                        or h[:3] == b"ID3" or h[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")  # mp3
                        or (h[:4] == b"RIFF" and h[8:12] in (b"WAVE", b"AVI ", b"WEBP"))
                        or h[:4] in (b"OggS", b"fLaC", b"\x1aE\xdf\xa3", b"\x00\x00\x01\xba", b"\x00\x00\x01\xb3")
                        or h[:3] == b"\xff\xd8\xff" or h[:8] == b"\x89PNG\r\n\x1a\n" or h[:4] == b"GIF8"
                        or h[:4] in (b"II*\x00", b"MM\x00*"))


def _xml_text(xml: bytes) -> str:
    """Words of an Office XML part, paragraph and cell breaks kept as new lines. Word and
    PowerPoint parts keep only their text runs (w:t, a:t), so drawing offsets and other
    layout numbers stay out."""
    s = xml.decode("utf-8", errors="replace")
    runs = re.compile(r"<(w|a):t(?:\s[^>]*)?>(.*?)</\1:t>|<w:tab/>|<w:br/>", re.S)
    paras = re.findall(r"<(?:w|a):p[ >].*?</(?:w|a):p>", s, re.S)
    if paras:
        import html as _html
        out = []
        for para in paras:
            out.append("".join(m.group(2) if m.group(2) is not None else " " for m in runs.finditer(para)))
        return _html.unescape("\n".join(out))
    s = re.sub(r"</(?:w:p|a:p|text:p|row)>|<w:br/>|<w:tab/>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    import html as _html
    return re.sub(r"[ \t]+", " ", _html.unescape(s))


def _textutil(path: str) -> str:
    """macOS textutil (Word .doc, RTF, ODT): '' when missing or failing."""
    if not shutil.which("textutil"):
        return ""
    try:
        r = subprocess.run(["textutil", "-convert", "txt", "-stdout", path],
                           capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", errors="replace") if r.returncode == 0 else ""
    except (subprocess.SubprocessError, OSError):
        return ""


def office_text(path: str) -> str:
    """Text of a Word, Excel, PowerPoint or RTF file on disk, chosen by its bytes, not its
    name: OOXML (a zip with word/, xl/ or ppt/ parts) is read part by part, a legacy OLE file
    as .xls through xlrd or as .doc through textutil, RTF and ODT through textutil. '' when
    nothing readable comes out."""
    import zipfile
    try:
        with open(path, "rb") as f:
            head = f.read(8)
    except OSError:
        return ""
    if head[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                if "word/document.xml" in names:
                    parts = ["word/document.xml"] + sorted(n for n in names if re.match(r"word/(header|footer|footnotes|endnotes)\d*\.xml$", n))
                elif "xl/workbook.xml" in names:
                    shared = []
                    if "xl/sharedStrings.xml" in names:
                        shared = [_xml_text(si.encode()).strip()
                                  for si in re.findall(r"<si>.*?</si>", z.read("xl/sharedStrings.xml").decode("utf-8", "replace"), re.S)]
                    rows = []
                    for n in sorted(n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)):
                        for row in re.findall(r"<row[^>]*>(.*?)</row>", z.read(n).decode("utf-8", "replace"), re.S):
                            cells = []
                            for attrs, body in re.findall(r"<c([^>]*)>(.*?)</c>", row, re.S):
                                v = re.search(r"<v>(.*?)</v>", body, re.S)
                                t = re.search(r"<t[^>]*>(.*?)</t>", body, re.S)
                                if 't="s"' in attrs and v and v.group(1).isdigit() and int(v.group(1)) < len(shared):
                                    cells.append(shared[int(v.group(1))])
                                elif t:
                                    cells.append(_xml_text(t.group(1).encode()).strip())
                                elif v:
                                    cells.append(v.group(1))
                            if any(cells):
                                rows.append("\t".join(cells))
                    return "\n".join(rows)
                elif any(n.startswith("ppt/slides/slide") for n in names):
                    parts = sorted((n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                                   key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)))
                elif "content.xml" in names:
                    parts = ["content.xml"]
                else:
                    return ""
                return "\n".join(_xml_text(z.read(p)) for p in parts)
        except (zipfile.BadZipFile, OSError, KeyError, ValueError):
            return ""
    if head[:4] == OLE_MAGIC:
        try:
            import xlrd
            book = xlrd.open_workbook(path, on_demand=True)
            rows = []
            for sh in book.sheets():
                for i in range(sh.nrows):
                    vals = [str(v) for v in sh.row_values(i) if str(v).strip()]
                    if vals:
                        rows.append("\t".join(vals))
            return "\n".join(rows)
        except Exception:  # noqa: BLE001 - not a workbook: try it as a Word file
            return _textutil(path)
    if head[:5] == b"{\\rtf":
        return _textutil(path)
    return ""


def _looks_like_office(url: str, content_type: str, raw: bytes) -> bool:
    ct = (content_type or "").lower()
    if raw[:4] == OLE_MAGIC or raw[:5] == b"{\\rtf":
        return True
    if raw[:4] == b"PK\x03\x04":
        head = raw[:4096]
        return (b"word/" in head or b"xl/" in head or b"ppt/" in head or b"[Content_Types].xml" in head
                or url_ext(url) in OFFICE_EXTS)
    return any(k in ct for k in ("msword", "officedocument", "ms-excel", "ms-powerpoint", "rtf"))


def _decode_html(raw: bytes, content_type: str) -> str:
    """Decode an HTML body honouring the declared charset (header, then meta),
    widening narrow CJK declarations; utf-8-with-replacement as the last resort."""
    enc = None
    m = re.search(r"charset\s*=\s*[\"']?\s*([A-Za-z0-9_\-]+)", content_type or "", re.I)
    if m:
        enc = m.group(1).lower()
    if not enc or enc in ("iso-8859-1", "ascii", "us-ascii", "latin-1", "latin1"):
        mm = _META_CHARSET_RE.search(raw[:4096])
        if mm:
            enc = mm.group(1).decode("ascii", "ignore").strip().lower()
    if enc:
        enc = _CHARSET_WIDEN.get(enc, enc)
        try:
            codecs.lookup(enc)
            return raw.decode(enc, errors="replace")
        except (LookupError, ValueError):
            pass
    return raw.decode("utf-8", errors="replace")


def _looks_like_pdf(url: str, content_type: str, raw: bytes) -> bool:
    return ("pdf" in (content_type or "").lower()
            or url.split("?")[0].lower().endswith(".pdf")
            or raw[:5] == b"%PDF-")


def _looks_like_zip(url: str, content_type: str, raw: bytes) -> bool:
    return ("zip" in (content_type or "").lower()
            or url.split("?")[0].lower().endswith(".zip")
            or raw[:4] == b"PK\x03\x04")


def _extract(url: str, tmp: str, content_type: str, raw: bytes,
             notes: list[str]) -> tuple[str, bool]:
    """(text, is_pdf) for a fetched body: zip -> members' text; PDF -> text
    layer / OCR; a .pdf URL that returned HTML is an interstitial (bot
    challenge, login wall) and is handed downstream as HTML; Word, Excel,
    PowerPoint and RTF -> their words; audio, video and images -> '' with the
    note "media" (nothing to read); else decode."""
    if is_media(url, content_type, raw) and raw[:5] != b"%PDF-" and raw.lstrip()[:1] != b"<":
        notes.append("media")
        return "", True
    if _looks_like_office(url, content_type, raw):
        Path(tmp).write_bytes(raw)
        notes.append("office")
        text = office_text(tmp)
        if text.strip() or raw[:4] != b"PK\x03\x04":
            return text, True
    if _looks_like_zip(url, content_type, raw):
        Path(tmp).write_bytes(raw)
        notes.append("zip")
        return _unzip_text(tmp), True
    is_pdf = _looks_like_pdf(url, content_type, raw)
    if is_pdf and raw[:5] != b"%PDF-" and raw.lstrip()[:1] == b"<":
        is_pdf = False
    if is_pdf:
        Path(tmp).write_bytes(raw)
        text, pdf_notes = pdf_text(tmp)
        notes.extend(pdf_notes)
        return text, True
    return _decode_html(raw, content_type), False


# ---------------------------------------------------------------------------
# The fetch
# ---------------------------------------------------------------------------

def _curl(url: str, tmp: str, timeout: int, ua: str | None, insecure: bool,
          headers: dict | None = None, cookie: str | None = None):
    cmd = ["curl", "-sL", "--compressed", "-o", tmp,
           "-w", "%{http_code}\t%{content_type}\t%{url_effective}",
           "--max-time", str(timeout)]
    if ua:
        cmd += ["-A", ua]
    if insecure:
        cmd += ["-k"]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    if cookie:
        cmd += ["-b", cookie]
    return subprocess.run(cmd + [url], capture_output=True, text=True,
                          timeout=timeout + 10)


# ---------------------------------------------------------------------------
# Bot walls (2026-09-16)
# ---------------------------------------------------------------------------
#
# Three kinds, two answers:
#   - the "Attention Required! | Cloudflare" firewall page (shipvault.com,
#     marinetraffic.com) keys on the TLS fingerprint. `curl_cffi` impersonating
#     Chrome's handshake gets HTTP 200 — no cookie, no browser.
#   - the JS managed challenge ("Just a moment...", cf-mitigated: challenge;
#     marinetraffic.org, marinevesseltraffic.com) needs a real browser once:
#     cf_clearance.refresh() drives Google Chrome over DevTools, and the
#     cf_clearance cookie it earns then works from plain curl for a year, as
#     long as the User-Agent matches that Chrome.
#   - other JS challenges that hide behind a "successful" status: AWS WAF
#     (investors.seatrium.com — empty HTTP 202 to curl, a 202 challenge.js
#     page to curl_cffi) and Imperva/Incapsula (script-only 200/202 shell).
#     Same answer as the managed challenge: the cookies a real Chrome earns
#     (aws-waf-token, incap_ses_/visid_incap_/nlbi_) replay through curl — and
#     for seatrium the page behind the wall is a genuine 404, which grades dead.
# fetch_page tries them in that order (impersonation first — no window pops),
# once per host per process, and labels the Page notes so the verifier's OK
# reason shows which route was used ("cf_impersonate" / "cf_clearance").

_CF_WALL_STATUSES = {"403", "503", "429"}
# Refusals that earn a TLS-impersonation retry even without wall markers
# (Akamai "Access Denied", bare nginx 403). One retry per fingerprint is cheap.
_BLOCK_STATUSES = {"401", "402", "403", "406", "429"}   # 402: Gannett's "Access Restricted" wall (2026-11-17)
_IMPERSONATE_AS = ("chrome", "firefox")
_CF_WALL_MARKERS = (b"just a moment", b"attention required", b"cf-mitigated",
                    b"challenge-platform", b"cf_chl_", b"cf-chl", b"cloudflare",
                    b"enable javascript and cookies to continue")
# Walls that hide behind a "successful" status: AWS WAF's challenge.js page
# (202), Imperva's script-only shell (200/202), PerimeterX's captcha page.
_WALL_MARKERS_ANY_STATUS = (b"awswaf", b"aws-waf-token",
                            b"_incapsula_resource", b"incapsula incident",
                            b"px-captcha", b"perimeterx")
# hosts where impersonation already cleared a wall this process: skip curl.
_IMPERSONATE_HOSTS: set[str] = set()
# hosts we already tried to earn a cookie for this process (one launch each).
_CLEARANCE_TRIED: set[str] = set()
_CFFI_HINTED = False


def _is_cf_wall(status: str, raw: bytes) -> bool:
    head = raw[:20000].lower()
    if any(m in head for m in _WALL_MARKERS_ANY_STATUS):
        return True
    if status == "202" and not head.strip():        # Imperva's empty 202 to curl
        return True
    if status not in _CF_WALL_STATUSES:
        return False
    return any(m in head for m in _CF_WALL_MARKERS)


def _host(url: str) -> str:
    from urllib.parse import urlsplit
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def _is_sec(host: str) -> bool:
    return any(host == h or host.endswith("." + h) for h in _SEC_HOSTS)


def _sec_throttle() -> None:
    global _sec_last
    wait = _SEC_MIN_INTERVAL - (time.monotonic() - _sec_last)
    if wait > 0:
        time.sleep(wait)
    _sec_last = time.monotonic()


def _paced(host: str) -> tuple[str | None, float]:
    """(lock key, minimum gap in seconds) for a paced host, else (None, 0)."""
    for pattern, key, gap in _PACED_HOSTS:
        if pattern.search(host):
            return key, gap
    return None, 0.0


@contextlib.contextmanager
def _host_turn(key: str, min_gap: float = 0.0):
    """Hold the cross-process lock for `key`; inside it, wait until `min_gap`
    seconds have passed since the last holder finished. Without fcntl (Windows)
    this degrades to no locking."""
    try:
        import fcntl
    except ImportError:
        yield
        return
    lock_dir = CACHE_DIR / "locks"
    lock_dir.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", key) or "host"
    with open(lock_dir / f"{safe}.lock", "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            fh.seek(0)
            try:
                last = float(fh.read().strip() or 0)
            except ValueError:
                last = 0.0
            wait = min_gap - (time.time() - last)
            if 0 < wait <= min_gap:
                time.sleep(wait)
            yield
        finally:
            fh.seek(0)
            fh.truncate()
            fh.write(str(time.time()))
            fh.flush()
            fcntl.flock(fh, fcntl.LOCK_UN)


_UVP_PAGE_RE = re.compile(r"^https?://(?:www\.)?uvp(?:-verbund|\.[a-z-]+)\.de"
                          r"(/(?:trefferanzeige|documents-ige-ng/).*)$", re.I)


def _cache_key(url: str) -> str:
    """The address a page is stored under. Permit register pages are one
    server behind several host names, and links into it carry search-position
    parameters (rstart, currentSelectorPage, plugid) that do not change the
    page, so they share one key: the procedure id on www.uvp-verbund.de."""
    m = _UVP_PAGE_RE.match(url)
    if not m:
        return url
    path = m.group(1)
    if path.lower().startswith("/trefferanzeige"):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        uuid = next((v for k, v in q.items() if k.lower() == "docuuid"), "")
        if uuid:
            path = "/trefferanzeige?docuuid=" + uuid
    return "https://www.uvp-verbund.de" + path


def _cache_paths(url: str) -> tuple[Path, Path]:
    h = hashlib.sha1(_cache_key(url).encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{h}.bin", CACHE_DIR / f"{h}.json"


def _cache_get(url: str):
    """(content_type, final_url, raw) for a fresh cached 200 body, else None."""
    if os.environ.get("GEM_FETCH_NO_CACHE"):
        return None
    body, meta = _cache_paths(url)
    try:
        m = json.loads(meta.read_text())
        if time.time() - float(m["fetched"]) > _CACHE_MAX_AGE:
            return None
        return m.get("content_type", ""), m.get("final_url", ""), body.read_bytes()
    except (OSError, ValueError, KeyError):
        return None


def _cache_put(url: str, content_type: str, final_url: str, raw: bytes) -> None:
    body, meta = _cache_paths(url)
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = body.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(raw)
        os.replace(tmp, body)
        meta.write_text(json.dumps({"url": url, "content_type": content_type,
                                    "final_url": final_url, "fetched": time.time(),
                                    "bytes": len(raw)}))
    except OSError as e:
        print(f"  [fetch] cache write failed for {url}: {e}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Learned routes and the browser render (2026-10-06)
# ---------------------------------------------------------------------------
#
# Every host that needed more than plain curl is remembered in
# work/fetch_routes.json with the route that finally worked, so the next fetch
# (another subagent, tomorrow's batch) starts there instead of re-climbing the
# ladder. `access_audit.py` prints the file as a table for the playbook.

ROUTES_PATH = Path(os.environ.get(
    "GEM_FETCH_ROUTES", Path(__file__).resolve().parent.parent / "work" / "fetch_routes.json"))
_ROUTE_NOTES = ("browser_render", "cf_clearance", "cf_impersonate", "rate_limit_wait")
_EXPENSIVE_NOTES = ("browser_render", "rate_limit_wait")   # worth keeping on disk
# A 200 that says "nothing here" is never kept: the record may only be hidden
# for a while (a loaded register, a notice between display periods), and a
# cached copy would hide it for the cache's whole life. Lower-case phrases, matched in the first 60 kB.
_EMPTY_ANSWER_MARKERS = (
    "keine detailinformationen verf",      # uvp-verbund.de detail page with no record
)
_RENDER_TRIED: set[str] = set()
# Every read the whole ladder could not finish, from any caller (the verifier,
# research agents running fetch.py by hand, the permit harvester), so
# access_audit.py can list what a batch failed to read, not only what it cited.
FAIL_LOG = Path(os.environ.get(
    "GEM_FETCH_FAIL_LOG", Path(__file__).resolve().parent.parent / "work" / "fetch_failures.jsonl"))


def _log_failure(url: str, status: str, notes: list[str]) -> None:
    try:
        FAIL_LOG.parent.mkdir(parents=True, exist_ok=True)
        with FAIL_LOG.open("a", encoding="utf-8") as f:
            rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "url": url, "status": status, "notes": notes}
            if os.environ.get("GEM_BATCH"):     # batch scope, e.g. us-ks; lets access_audit.py keep batches apart
                rec["batch"] = os.environ["GEM_BATCH"]
            f.write(json.dumps(rec) + "\n")
    except OSError:
        pass


def _load_routes() -> dict:
    try:
        return json.loads(ROUTES_PATH.read_text())
    except (OSError, ValueError):
        return {}


def _route_for(host: str) -> str:
    return (_load_routes().get(host) or {}).get("route", "")


def _remember_route(host: str, route: str, url: str) -> None:
    """Record the route that got a page from `host` (last success wins)."""
    if not host:
        return
    try:
        with _host_turn("fetch-routes"):
            routes = _load_routes()
            e = routes.get(host) or {"first_seen": time.strftime("%Y-%m-%d")}
            e.update(route=route, last_ok=time.strftime("%Y-%m-%d"), example=url,
                     successes=int(e.get("successes", 0)) + 1)
            routes[host] = e
            ROUTES_PATH.parent.mkdir(parents=True, exist_ok=True)
            ROUTES_PATH.write_text(json.dumps(routes, indent=1, sort_keys=True))
    except OSError as e:
        print(f"  [fetch] could not record the route for {host}: {e}", file=sys.stderr)


def _render(url: str, timeout: int, tmp: str, notes: list[str]):
    """Last rung: load the page in a real Chrome (cf_clearance.render) and
    return (status, content_type, final_url, raw), or None if no browser.
    A file Chrome would not hand over (its PDF viewer keeps the bytes) is
    re-requested with every cookie the browser earned for the host."""
    host = _host(url)
    if host in _RENDER_TRIED:
        return None
    _RENDER_TRIED.add(host)
    try:
        from cf_clearance import ClearanceError, browser_allowed, render
    except ImportError:
        return None
    if not browser_allowed():
        print(f"  [fetch] {host}: needs a real browser; disabled by LNGCT_NO_BROWSER",
              file=sys.stderr)
        return None
    print(f"  [fetch] {host}: opening the page in Chrome", file=sys.stderr)
    try:
        r = render(url, wait=max(timeout, 45))
    except ClearanceError as e:
        print(f"  [fetch] {host}: browser render failed: {e}", file=sys.stderr)
        return None
    except Exception as e:      # a Chrome connection timeout must not stop the caller
        print(f"  [fetch] {host}: browser render failed: {type(e).__name__}: {e}", file=sys.stderr)
        return None
    if r["challenge"]:
        print(f"  [fetch] {host}: the bot check did not clear in Chrome either", file=sys.stderr)
        return None
    notes.append("browser_render")
    if r["mime"].startswith("text/html") or r["status"] != "200":
        return r["status"], "text/html; charset=utf-8", r["final_url"], r["html"].encode("utf-8")
    if r["body"]:
        return r["status"], r["mime"], r["final_url"], r["body"]
    got = _curl_attempts(r["final_url"], tmp, timeout, r["ua"] or None, None,
                         r["cookie"] or None, notes)
    if got[0] == "200":
        return got
    return r["status"], "text/html; charset=utf-8", r["final_url"], r["html"].encode("utf-8")


def _rate_limited(status: str, raw: bytes) -> bool:
    """A 429 that is a plain rate limit, not a bot wall wearing a 429."""
    return status == "429" and not _is_cf_wall(status, raw)


def _wait_out_rate_limit(url: str, tmp: str, timeout: int, ua: str | None,
                         headers: dict | None, cookie: str | None, notes: list[str],
                         attempts: int) -> tuple[str, str, str, bytes]:
    """Plain retries with growing pauses until the 429 clears or `attempts`
    run out. The caller holds the host lock, so only one process retries a
    given server at a time. Returns the last (status, content_type, final_url, raw)."""
    status, content_type, final_url, raw = "429", "", "", b""
    pause = _RATE_LIMIT_PAUSE_START
    for n in range(1, attempts + 1):
        time.sleep(pause + random.uniform(0, 2))
        status, content_type, final_url, raw = _curl_attempts(
            url, tmp, timeout, ua, headers, cookie, notes)
        if not _rate_limited(status, raw):
            notes.append("rate_limit_wait")
            print(f"  [fetch] {_host(url)}: rate limit cleared after {n} "
                  f"retr{'y' if n == 1 else 'ies'}", file=sys.stderr)
            return status, content_type, final_url, raw
        pause = min(pause + _RATE_LIMIT_PAUSE_STEP, _RATE_LIMIT_PAUSE_MAX)
    print(f"  [fetch] {_host(url)}: still rate-limited after {attempts} retries",
          file=sys.stderr)
    return status, content_type, final_url, raw


def _impersonate(url: str, timeout: int, ua: str | None, headers: dict | None,
                 cookie: str | None):
    """First curl_cffi fingerprint that gets past the wall, or None."""
    for imp in _IMPERSONATE_AS:
        got = _cffi_get(url, timeout, ua, headers, cookie, impersonate=imp)
        if got and got[0] not in _BLOCK_STATUSES and not _is_cf_wall(got[0], got[3]):
            return got
    return None


def _cffi_get(url: str, timeout: int, ua: str | None, headers: dict | None,
              cookie: str | None, impersonate: str = "chrome"):
    """(status, content_type, final_url, raw) via curl_cffi, or None if unavailable."""
    global _CFFI_HINTED
    try:
        from curl_cffi import requests as cffi_requests
    except ImportError:
        if not _CFFI_HINTED:
            _CFFI_HINTED = True
            print("  [fetch] curl_cffi not installed — Cloudflare firewall pages cannot be "
                  "passed (pip install curl_cffi)", file=sys.stderr)
        return None
    hdrs = {"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9", **(headers or {})}
    if ua and impersonate == "chrome":
        hdrs["User-Agent"] = ua       # other fingerprints keep their own matching UA
    cookies = {}
    for part in (cookie or "").split(";"):
        if "=" in part:
            k, v = part.strip().split("=", 1)
            cookies[k] = v
    try:
        r = cffi_requests.get(url, impersonate=impersonate, headers=hdrs, cookies=cookies,
                              timeout=timeout, allow_redirects=True)
    except Exception as e:  # transport / TLS / timeout
        print(f"  [fetch] curl_cffi error for {url}: {e}", file=sys.stderr)
        return None
    return (str(r.status_code), (r.headers.get("content-type") or "").lower(),
            str(r.url or ""), r.content or b"")


_FERC_API = "https://elibrary.ferc.gov/eLibraryWebAPI/api/File"


def _ferc_elibrary(url: str, timeout: int):
    """
    FERC eLibrary (2026-10-30): a `filelist?accession_number=` or `docinfo`
    page is an Angular shell with no document text, even in real Chrome. The
    page's own JSON API lists the filing's files and serves each one, so the
    first public PDF of the filing comes back as the body. None when the URL
    names no accession number or the API gives nothing.
    """
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    acc = next((v[0] for k, v in q.items()
                if k.lower() in ("accession_number", "accession_num")), "")
    if not re.fullmatch(r"\d{8}-\d{4}", acc):
        return None
    try:
        from curl_cffi import requests as cffi_requests
        listing = cffi_requests.get(f"{_FERC_API}/GetFileListFromP8/{acc}", impersonate="chrome",
                                    timeout=timeout, headers={"Referer": url}).json()
        files = [f for f in listing.get("DataList") or []
                 if (f.get("MimeType") or "").endswith("pdf") and f.get("Availability_Mode") == "P"]
        if not files:
            return None
        body = {"serverLocation": "", "securityLevel": "", "fileSize": 0, "accession": acc,
                "fileidLst": [files[0]["ID"]], "Islegacy": False}
        r = cffi_requests.post(f"{_FERC_API}/DownloadP8File", impersonate="chrome", timeout=timeout,
                               data=json.dumps(body),
                               headers={"Content-Type": "application/json", "Referer": url,
                                        "Origin": "https://elibrary.ferc.gov"})
    except Exception as e:
        print(f"  [fetch] FERC eLibrary API error for {url}: {e}", file=sys.stderr)
        return None
    if r.status_code != 200 or not r.content.startswith(b"%PDF"):
        return None
    return "200", "application/pdf", url, r.content


_IEPA_RECORD = re.compile(r"^https?://webapps\.illinois\.gov/EPA/DocumentExplorer/Documents/Index/\d+", re.I)


def _iepa_record(url: str, timeout: int):
    """
    Illinois EPA Document Explorer (2026-10-30): a record page
    (`.../DocumentExplorer/Documents/Index/<interest id>`) lists a site's permit
    files by category, and every file sits in a DocuWare cabinet that only a
    browser session can open. `iepa_docuware.record_text` opens that session,
    pulls the document named by `?dwdocid=` (or the newest final permits and
    applications when none is named) and OCRs scanned pages, so the body is the
    record page's words plus the permit text. None when the address is not a
    record page or the cabinet gave nothing.
    """
    if not _IEPA_RECORD.match(url):
        return None
    try:
        from iepa_docuware import record_text
        text = record_text(url)
    except Exception as e:
        print(f"  [fetch] Illinois EPA Document Explorer error for {url}: {e}", file=sys.stderr)
        return None
    if not text or not text.strip():
        return None
    return "200", "text/plain; charset=utf-8", url, text.encode("utf-8")


_OPENAIR_FILE = re.compile(r"^https?://openair\.wyo\.gov/filestore/", re.I)


def _openair_file(url: str, timeout: int):
    """
    Wyoming Open Air filestore (2026-12-01): permit and application files under
    `openair.wyo.gov/filestore/` answer only inside a session that has accepted
    the site's disclaimer; a plain request is sent to the disclaimer page. The
    Wyoming harvester's `OpenAir` class opens that session (GET the disclaimer,
    POST its agree button) and streams the file with the session cookie. None
    when the session or the file gave nothing.
    """
    if not _OPENAIR_FILE.match(url):
        return None
    try:
        from paths import load_scope_module
        oa = load_scope_module("us-wy", "harvest_permits").OpenAir()
        fd, tmp = tempfile.mkstemp(prefix="openair_", suffix=".pdf")
        os.close(fd)
        os.unlink(tmp)
        try:
            oa.download(url, tmp)
            raw = Path(tmp).read_bytes() if Path(tmp).exists() else b""
        finally:
            for f in (tmp, str(Path(tmp).with_suffix(".part"))):
                try:
                    os.unlink(f)
                except OSError:
                    pass
    except Exception as e:
        print(f"  [fetch] Open Air session error for {url}: {e}", file=sys.stderr)
        return None
    if not raw.startswith(b"%PDF"):
        return None
    return "200", "application/pdf", url, raw


_WYDMS_FILE = re.compile(r"^https?://dms\.wyo\.gov/(?:\(S\([^)]*\)\)/)?OpenAttachment\.aspx\?file=([^&#]+)", re.I)


def wydms_address(url: str) -> str:
    """The citable form of a Wyoming commission attachment address: the per-visit session
    part `(S(...))/` dropped, the file name kept."""
    m = _WYDMS_FILE.match(url or "")
    return f"https://dms.wyo.gov/OpenAttachment.aspx?file={m.group(1)}" if m else url


def _wydms_file(url: str, timeout: int):
    """
    Wyoming Public Service Commission Docket Management System (2026-12-02): a
    docket attachment is `dms.wyo.gov/(S(<session>))/OpenAttachment.aspx?file=<name>`.
    The session part changes on every visit, but the file name is stable, and a
    fresh session opens any file by name once its "public users" button has been
    pressed. So the address to cite is the one without the session part
    (`wydms_address`), and this rule opens a session, presses the button and
    asks for the file with the search page as Referer. None when nothing came.
    """
    m = _WYDMS_FILE.match(url)
    if not m:
        return None
    try:
        import requests
        s = requests.Session()
        s.headers["User-Agent"] = CHROME_UA
        r = s.get("https://dms.wyo.gov/external/publicusers.aspx", timeout=timeout)
        base = re.match(r"(https://dms\.wyo\.gov/\(S\([^)]+\)\))", r.url)
        if not base:
            return None
        fields = dict(re.findall(r'<input[^>]+name="([^"]+)"[^>]*value="([^"]*)"', r.text))
        fields["btnSubmit"] = "Submit"
        r2 = s.post(r.url, data=fields, timeout=timeout)
        got = s.get(f"{base.group(1)}/OpenAttachment.aspx?file={m.group(1)}",
                    headers={"Referer": r2.url}, timeout=max(timeout, 120))
    except Exception as e:
        print(f"  [fetch] Wyoming commission session error for {url}: {e}", file=sys.stderr)
        return None
    raw = got.content
    if got.status_code != 200 or raw.lstrip()[:15].lower().startswith((b"<!do", b"<html")):
        return None
    ct = "application/pdf" if raw.startswith(b"%PDF") else (got.headers.get("content-type") or "application/octet-stream")
    return "200", ct, wydms_address(url), raw


_OCC_DOCVIEW = re.compile(r"^https?://public\.occ\.ok\.gov/WebLink/DocView\.aspx\?(?:.*&)?id=(\d+)", re.I)
OCC_WEBLINK = "https://public.occ.ok.gov/WebLink/"
OCC_MAX_PAGES = 60


def _occ_weblink(url: str, timeout: int):
    """
    Oklahoma Corporation Commission WebLink (2026-11-04): an imaged order or
    filing at `DocView.aspx?id=<entry id>` is a viewer shell (about 3 KB of
    HTML) with no words in it. The viewer's own JSON service gives the page
    count (`DocumentService.aspx/GetBasicDocumentInfo`) and the text of each
    page (`GetTextHtmlForPage`), so the body is the pages' text joined in
    order, up to OCC_MAX_PAGES. Electronic files (`ElectronicFile.aspx`) are
    real PDFs and take the normal ladder. None when nothing came back.
    """
    m = _OCC_DOCVIEW.match(url)
    if not m:
        return None
    entry = int(m.group(1))
    try:
        import requests
        s = requests.Session()
        s.headers["User-Agent"] = CHROME_UA
        hdr = {"Content-Type": "application/json", "X-Lf-Suppress-Login-Redirect": "1"}
        s.get(OCC_WEBLINK + "Welcome.aspx?dbid=0&repo=OCC", timeout=timeout)
        info = s.post(OCC_WEBLINK + "DocumentService.aspx/GetBasicDocumentInfo", headers=hdr,
                      json={"repoName": "OCC", "entryId": entry}, timeout=timeout).json()
        pages = int(((info or {}).get("data") or {}).get("pageCount") or 0)
        texts = []
        for p in range(1, min(pages, OCC_MAX_PAGES) + 1):
            r = s.post(OCC_WEBLINK + "DocumentService.aspx/GetTextHtmlForPage", headers=hdr,
                       json={"repoName": "OCC", "documentId": entry, "pageNum": p,
                             "showAnn": False, "searchUuid": ""}, timeout=timeout).json()
            t = ((r or {}).get("data") or {}).get("text") or ""
            if t.strip():
                texts.append(t.replace("\r\n", "\n"))
    except Exception as e:
        print(f"  [fetch] OCC WebLink error for {url}: {e}", file=sys.stderr)
        return None
    text = "\n\n".join(texts)
    if not text.strip():
        return None
    return "200", "text/plain; charset=utf-8", url, text.encode("utf-8")


def _clearance_cookie(url: str) -> tuple[str | None, str | None]:
    """(Cookie header value, UA it was earned with) from the cf_clearance store."""
    try:
        from cf_clearance import cookie_for
    except ImportError:
        return None, None
    hit = cookie_for(url)
    if not hit:
        return None, None
    header, ua = hit
    return header, (ua or None)


def _earn_clearance(url: str) -> tuple[str | None, str | None]:
    """Launch Chrome once for this host to earn the wall's cookies."""
    host = _host(url)
    if host in _CLEARANCE_TRIED:
        return None, None
    _CLEARANCE_TRIED.add(host)
    try:
        from cf_clearance import ClearanceError, browser_allowed, forget, refresh
    except ImportError:
        return None, None
    if not browser_allowed():
        print(f"  [fetch] {host}: bot challenge; browser refresh disabled "
              f"(LNGCT_NO_BROWSER)", file=sys.stderr)
        return None, None
    forget(url)
    print(f"  [fetch] {host}: bot challenge — opening Chrome to clear it",
          file=sys.stderr)
    try:
        refresh([url])
    except ClearanceError as e:
        print(f"  [fetch] {host}: clearance failed: {e}", file=sys.stderr)
        return None, None
    return _clearance_cookie(url)


def fetch_page(url: str, *, timeout: int = 30, ua: str = CHROME_UA,
               headers: dict | None = None,
               rate_limit_attempts: int | None = None,
               force_render: bool = False) -> Page:
    """
    Fetch `url` and return a Page. HTTP errors are reported in `status`
    ("404", "000" when curl couldn't connect), never raised — callers like the
    §3.8 gate turn them into (False, reason). Only a missing curl binary raises.

    `headers` are extra request headers (a host's JSON API may need them).
    Cloudflare walls are escalated automatically — see the block above _curl.
    A plain 429 is waited out with up to `rate_limit_attempts` paced retries
    (default `RATE_LIMIT_ATTEMPTS`); paced hosts also go through the shared
    host lock and the disk cache. See the module docstring.

    The body lands in a private temp file that is always cleaned up. A fixed
    filename would let concurrent verifier runs (parallel subagents in one
    batch) overwrite each other's download — never reuse a shared path here.
    """
    require_curl()
    fd, tmp = tempfile.mkstemp(prefix="lngct_fetch_", suffix=".bin")
    os.close(fd)
    notes: list[str] = []
    status, content_type, final_url, raw = "000", "", "", b""
    host = _host(url)
    sec = _is_sec(host)
    if rate_limit_attempts is None:
        rate_limit_attempts = RATE_LIMIT_ATTEMPTS
    pace_key, pace_gap = _paced(host)
    ferc = host == "elibrary.ferc.gov"      # a JS shell even when rendered; read through its API
    iepa = bool(_IEPA_RECORD.match(url))    # permit files in a DocuWare cabinet; read through its session
    occ = bool(_OCC_DOCVIEW.match(url))     # an imaged OCC order; read through the viewer's text service
    openair = bool(_OPENAIR_FILE.match(url))  # a Wyoming permit file behind the site's disclaimer session
    wydms = bool(_WYDMS_FILE.match(url))      # a Wyoming commission docket file behind its public-users session
    cached = _cache_get(url) if not headers and not (ferc or iepa or occ or wydms) else None
    if openair and cached and not cached[2][:5].startswith(b"%PDF"):
        cached = None                      # a disclaimer page saved before the session route existed
    learned = "" if sec else _route_for(host)
    if learned == "cf_impersonate":
        _IMPERSONATE_HOSTS.add(host)
    cookie, cookie_ua = (None, None) if sec else _clearance_cookie(url)
    if cookie:
        ua = cookie_ua or ua          # the cookie is only honoured with its own UA
    if sec:
        if not SEC_USER_AGENT:
            notes.append("sec_ua_unset")
            print("  [fetch] sec.gov needs GEM_SEC_UA set to your own name and email "
                  "(SEC fair-access policy); not fetched", file=sys.stderr)
            try:
                os.unlink(tmp)
            except OSError:
                pass
            return Page(status="000", text="", content_type="", final_url="",
                        is_pdf=False, raw_len=0, notes=notes)
        ua = SEC_USER_AGENT           # declared identity, never a browser disguise
        notes.append("sec_declared_ua")
        _sec_throttle()
    try:
        if cached:
            content_type, final_url, raw = cached
            status = "200"
            notes.append("disk_cache")
        elif ferc and (got := _ferc_elibrary(url, timeout)):
            status, content_type, final_url, raw = got
            notes.append("ferc_api")
        elif iepa and (got := _iepa_record(url, timeout)):
            status, content_type, final_url, raw = got
            notes.append("iepa_docuware")
        elif occ and (got := _occ_weblink(url, timeout)):
            status, content_type, final_url, raw = got
            notes.append("occ_weblink")
        elif openair and (got := _openair_file(url, timeout)):
            status, content_type, final_url, raw = got
            notes.append("openair_session")
        elif wydms and (got := _wydms_file(url, timeout)):
            status, content_type, final_url, raw = got
            notes.append("wydms_session")
        elif host in _IMPERSONATE_HOSTS:
            got = _impersonate(url, timeout, ua, headers, cookie)
            if got:
                status, content_type, final_url, raw = got
                notes.append("cf_impersonate")
            else:
                _IMPERSONATE_HOSTS.discard(host)     # the wall changed; run the full ladder
        if not cached and not any(n in notes for n in ("cf_impersonate", "ferc_api", "iepa_docuware", "occ_weblink", "openair_session", "wydms_session")):
            if pace_key:
                with _host_turn(pace_key, pace_gap):
                    status, content_type, final_url, raw = _curl_attempts(
                        url, tmp, timeout, ua, headers, cookie, notes)
            else:
                status, content_type, final_url, raw = _curl_attempts(
                    url, tmp, timeout, ua, headers, cookie, notes)
            if not sec and _rate_limited(status, raw) and rate_limit_attempts > 0:
                # A queue, not a wall: wait it out, one process per server at a time.
                with _host_turn(pace_key or host, pace_gap):
                    status, content_type, final_url, raw = _wait_out_rate_limit(
                        url, tmp, timeout, ua, headers, cookie, notes, rate_limit_attempts)
            walled = not sec and (_is_cf_wall(status, raw) or status in _BLOCK_STATUSES)
            if walled and learned == "browser_render":
                pass        # this host only ever opened in a real browser: go straight there
            elif walled:
                # 1. TLS-fingerprint impersonation (no window, no cookie).
                got = _impersonate(url, timeout, ua, headers, cookie)
                if got:
                    status, content_type, final_url, raw = got
                    notes.append("cf_impersonate")
                    _IMPERSONATE_HOSTS.add(host)
                elif _is_cf_wall(status, raw):
                    # 2. JS challenge (Cloudflare or Imperva): earn its cookies with real Chrome.
                    cookie, cookie_ua = _earn_clearance(url)
                    if cookie:
                        status, content_type, final_url, raw = _curl_attempts(
                            url, tmp, timeout, cookie_ua or ua, headers, cookie, notes)
            if cookie and status != "000" and not _is_cf_wall(status, raw):
                notes.append("cf_clearance")     # the page behind the wall, whatever its status
            if not sec and (force_render or (
                    status in _BLOCK_STATUSES or _is_cf_wall(status, raw))):
                # 3. A real Chrome loads the page the way a person's browser does.
                got = _render(url, timeout, tmp, notes)
                if got and (force_render or got[0] not in _BLOCK_STATUSES):
                    status, content_type, final_url, raw = got

        text, is_pdf = _extract(url, tmp, content_type, raw, notes)
        if is_pdf and not text.strip() and status == "200" and not (openair or wydms):
            # Large PDFs on slow hosts truncate often enough that one empty
            # extraction is not evidence of a missing text layer.
            notes.append("pdf_retry")
            status, content_type, final_url, raw = _curl_attempts(
                url, tmp, timeout, ua, headers, cookie, notes)
            text, is_pdf = _extract(url, tmp, content_type, raw, notes)
        ok = status == "200" and raw and (text.strip() or not is_pdf)
        if ok and not is_pdf and any(m in raw[:60000].decode("utf-8", "replace").lower()
                                     for m in _EMPTY_ANSWER_MARKERS):
            notes.append("empty_answer")
            if cached:
                _cache_paths(url)[1].unlink(missing_ok=True)   # drop an older empty copy
        if ok and "empty_answer" not in notes and not cached and not headers and (
                pace_key or any(n in notes for n in _EXPENSIVE_NOTES)):
            _cache_put(url, content_type, final_url, raw)
        route = next((n for n in _ROUTE_NOTES if n in notes), "")
        if ok and route and not cached and route != learned:
            _remember_route(host, route, url)
        if (not ok or "empty_answer" in notes) and "archive.org" not in host:
            _log_failure(url, status, notes)
        return Page(status=status, text=text, content_type=content_type,
                    final_url=final_url, is_pdf=is_pdf, raw_len=len(raw), notes=notes, raw=raw)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def _curl_attempts(url: str, tmp: str, timeout: int, ua: str | None,
                   headers: dict | None, cookie: str | None,
                   notes: list[str]) -> tuple[str, str, str, bytes]:
    """The curl retry ladder: browser UA; -k after an SSL failure; no UA after
    a transport failure / empty body. Returns (status, content_type, final_url, raw)."""
    status, content_type, final_url, raw = "000", "", "", b""
    attempts = [(ua, False)]
    while attempts:
        cur_ua, insecure = attempts.pop(0)
        try:
            result = _curl(url, tmp, timeout, cur_ua, insecure, headers, cookie)
        except subprocess.TimeoutExpired:
            return "000", "", "", b""
        parts = (result.stdout or "").split("\t")
        status = (parts[0].strip() if parts and parts[0].strip() else "000")
        content_type = parts[1].strip().lower() if len(parts) > 1 else ""
        final_url = parts[2].strip() if len(parts) > 2 else ""
        try:
            raw = Path(tmp).read_bytes()
        except OSError:
            raw = b""
        if result.returncode == 0 and (raw or status not in ("000", "")):
            if insecure:
                notes.append("insecure_tls")
            if cur_ua is None:
                notes.append("no_ua_retry")
            break
        err = (result.stderr or "").strip()
        if result.returncode in _CURL_SSL_EXITS and not insecure:
            attempts.append((cur_ua, True))
            continue
        if status in ("000", "") and cur_ua is not None:
            attempts.append((None, insecure))
            continue
        if err:
            # Surface the failure instead of silently treating it as an
            # empty page (the old behavior masked DNS/TLS errors).
            print(f"  [fetch] curl error for {url}: {err}", file=sys.stderr)
    return status, content_type, final_url, raw


def fetch_text(url: str, *, timeout: int = 30, ua: str = CHROME_UA,
               headers: dict | None = None) -> tuple[str, str]:
    """(http_status, body_text) — the simple form. See fetch_page for the rest."""
    p = fetch_page(url, timeout=timeout, ua=ua, headers=headers)
    return p.status, p.text


def page_title(body: str) -> str:
    """Extract the <title> text of an HTML body ("" if none)."""
    m = re.search(r"<title[^>]*>([^<]+)</title>", body, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def save_url(url: str, path: str | Path, route: str = "", *, timeout: int = 60, page: Page | None = None) -> Page:
    """Fetch `url` through the whole ladder, save the body at `path`, and record it in the
    scope's download ledger (scripts/download_log.py). A PDF, Word, Excel or other document
    also gets its text copy beside it (same name, .txt), so a cache cleanup can drop the
    original later and keep the words. Raises FetchError when nothing usable came back.
    Use this (or `fetch.py URL --save PATH`) for every download into a cache folder, never a
    bare curl or requests write, so every saved file can be traced to its address."""
    page = page or fetch_page(url, timeout=timeout)
    if not page.raw or page.status not in ("200", "203"):
        raise FetchError(f"{url}: status {page.status}, nothing saved")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(page.raw)
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import download_log
    download_log.log_download(path, page.final_url or url, route or "fetch.save_url")
    is_html = "html" in (page.content_type or "").lower()
    if not is_html and page.text.strip():
        txt = path.with_suffix(".txt") if path.suffix else path.parent / (path.name + ".txt")
        if txt != path:
            txt.write_text(page.text, encoding="utf-8")
            download_log.log_download(txt, page.final_url or url, (route or "fetch.save_url") + " (text copy)")
    return page


def main():
    """CLI: fetch one URL through the whole ladder and print status, notes, body."""
    import argparse
    p = argparse.ArgumentParser(
        description="Fetch a URL through the full escalation ladder (curl -> curl_cffi -> "
                    "Chrome clearance cookie) and print what came back.")
    p.add_argument("url")
    p.add_argument("--text", action="store_true", help="print the body (HTML or PDF text)")
    p.add_argument("--head", type=int, default=0, help="print only the first N body characters")
    p.add_argument("--timeout", type=int, default=30)
    p.add_argument("--rate-limit-attempts", type=int, default=None,
                   help=f"paced retries on a plain HTTP 429 (default {RATE_LIMIT_ATTEMPTS})")
    p.add_argument("--render", action="store_true",
                   help="load the page in a real Chrome even if curl got an answer "
                        "(pages whose text is built by scripts)")
    p.add_argument("--save", metavar="PATH",
                   help="save the body at PATH (plus a .txt text copy for documents) and record it in the "
                        "scope's download ledger; use this for every download into a cache folder")
    p.add_argument("--route", default="", help="with --save: what saved it (task name, script), for the ledger")
    args = p.parse_args()
    page = fetch_page(args.url, timeout=args.timeout,
                      rate_limit_attempts=args.rate_limit_attempts, force_render=args.render)
    if args.save:
        try:
            save_url(args.url, args.save, args.route or "fetch.py --save", page=page)
            print(f"saved: {args.save} (recorded in the download ledger)")
        except FetchError as e:
            print(f"not saved: {e}")
    print(f"status: {page.status}  content-type: {page.content_type or '-'}  "
          f"bytes: {page.raw_len}  pdf: {page.is_pdf}")
    if page.final_url and page.final_url != args.url:
        print(f"final url: {page.final_url}")
    print(f"title: {page_title(page.text) or '-'}")
    print(f"notes: {', '.join(page.notes) or '-'}")
    if args.text or args.head:
        body = page.text[:args.head] if args.head else page.text
        print(body)


if __name__ == "__main__":
    main()
