"""fetch.py reads Wyoming commission docket files through a fresh public-users session."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fetch  # noqa: E402

NAME = "rphett_18175_070120261152.32AM_Attachment%20AMT-1%20-%202026%20Cheyenne%20Light%20Integrated%20Resource%20Plan.pdf"
SESSION = f"https://dms.wyo.gov/(S(svzkkxbnrs4ytprbqllbaxbg))/OpenAttachment.aspx?file={NAME}"
CLEAN = f"https://dms.wyo.gov/OpenAttachment.aspx?file={NAME}"


def test_pattern_and_citable_address():
    assert fetch._WYDMS_FILE.match(SESSION)
    assert fetch._WYDMS_FILE.match(CLEAN)
    assert not fetch._WYDMS_FILE.match("https://dms.wyo.gov/external/publicusers.aspx")
    assert fetch.wydms_address(SESSION) == CLEAN
    assert fetch.wydms_address(CLEAN) == CLEAN


def test_route_used_and_curl_skipped(monkeypatch):
    calls = []
    monkeypatch.setattr(fetch, "_wydms_file", lambda u, t: ("200", "application/pdf", CLEAN, b"%PDF-1.6 fake"))
    monkeypatch.setattr(fetch, "_curl_attempts", lambda *a, **k: calls.append(a) or ("200", "text/html", "x", b"<html>expired</html>"))
    monkeypatch.setattr(fetch, "_cache_get", lambda u: None)
    monkeypatch.setattr(fetch, "_extract", lambda url, tmp, ct, raw, notes: ("36 MW RICE", True))
    p = fetch.fetch_page(CLEAN)
    assert "wydms_session" in p.notes
    assert not calls
    assert "RICE" in p.text
