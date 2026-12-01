"""fetch.py reads Wyoming Open Air filestore files through the disclaimer session, never plain curl."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fetch  # noqa: E402

URL = "https://openair.wyo.gov/filestore/Facilities/F024912/Permits/39684/777191.pdf"


def test_pattern():
    assert fetch._OPENAIR_FILE.match(URL)
    assert not fetch._OPENAIR_FILE.match("https://openair.wyo.gov/disclaimer.jsf")


def test_route_used_and_curl_skipped(monkeypatch):
    calls = []
    monkeypatch.setattr(fetch, "_openair_file", lambda u, t: ("200", "application/pdf", u, b"%PDF-1.4 fake"))
    monkeypatch.setattr(fetch, "_curl_attempts", lambda *a, **k: calls.append(a) or ("200", "text/html", "x", b"<html>disclaimer</html>"))
    monkeypatch.setattr(fetch, "_cache_get", lambda u: None)
    monkeypatch.setattr(fetch, "_extract", lambda url, tmp, ct, raw, notes: ("Wartsila 34SG", True))
    p = fetch.fetch_page(URL)
    assert "openair_session" in p.notes
    assert not calls
    assert "Wartsila" in p.text


def test_stale_cached_disclaimer_ignored(monkeypatch):
    """A disclaimer page cached before the session route existed is fetched again."""
    monkeypatch.setattr(fetch, "_cache_get", lambda u: ("text/html", u, b"<html>disclaimer</html>"))
    monkeypatch.setattr(fetch, "_openair_file", lambda u, t: ("200", "application/pdf", u, b"%PDF-1.4 fake"))
    monkeypatch.setattr(fetch, "_curl_attempts", lambda *a, **k: ("200", "text/html", "x", b"<html>disclaimer</html>"))
    monkeypatch.setattr(fetch, "_extract", lambda url, tmp, ct, raw, notes: ("Caterpillar C175-16", True))
    p = fetch.fetch_page(URL)
    assert "openair_session" in p.notes
    assert "C175-16" in p.text
