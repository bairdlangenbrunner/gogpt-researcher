"""
Client for the Public Utilities Commission of Ohio's Docketing Information System (DIS), which also holds
every Ohio Power Siting Board case. Probed 2026-12-10.

What the system does (dis.puc.state.oh.us; the newer dis.puc.ohio.gov name times out from here):

  1. Every address answers a plain request with an F5 bot-defense page ("Request Rejected" or a short script that
     needs a browser). A real Chrome passes it without a person. Chrome then hands over cookies (the TS... family)
     that a plain HTTP client with a Chrome TLS fingerprint (curl_cffi) can replay for the rest of the run. So the
     lists and case pages are read at plain-request speed after one Chrome page load, and the cookies are earned
     again whenever a reply is the rejection page.
  2. A document (ViewImage.aspx?CMID=...) sits behind reCAPTCHA Enterprise that runs when the page loads in a
     browser and posts a token back. A plain client cannot answer it. Chrome can, and its profile is set to
     download the PDF, so documents come through oh_browser.Browser (about 20 seconds each).

Library use:
    from oh_dis import DIS
    dis = DIS()
    text = dis.get("CaseRecord.aspx?CaseNo=23-0045")        # HTML of a page ("" when it never loaded)
    pdf = dis.download(cmid, dest_path)                      # saved path or None
    dis.close()

Nothing here signs in. No page is cited from here; DIS addresses in the output are public links.
"""
from __future__ import annotations

import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))

from harvest_lib import report_failure  # noqa: E402

BASE = "https://dis.puc.state.oh.us/"
SEED = BASE + "CaseRecord.aspx?CaseNo=23-0045"


def log(msg):
    print(f"[oh-dis] {msg}", file=sys.stderr, flush=True)


def is_wall(text: str, status: int = 200) -> bool:
    """True when a reply is the bot defense, not a DIS page."""
    t = text or ""
    if status != 200 or not t.strip():
        return True
    return "Request Rejected" in t[:600] or ("TSPD" in t[:6000] and "ContentPlaceHolderMaster" not in t and len(t) < 20000)


class DIS:
    def __init__(self):
        self.cookie = ""
        self.ua = ""
        self.calls = 0
        self.earned = 0
        self.failed = []
        self._browser = None

    # ---------------------------------------------------------------- cookies
    def earn(self) -> bool:
        """Load one DIS page in Chrome and keep the cookies and the browser's user agent."""
        try:
            from cf_clearance import ClearanceError, browser_allowed, render
        except ImportError:
            return False
        if not browser_allowed():
            log("browser launch disabled (LNGCT_NO_BROWSER)")
            return False
        try:
            r = render(SEED, wait=90)
        except ClearanceError as e:
            log(f"Chrome could not clear the bot defense: {e}")
            return False
        except Exception as e:  # noqa: BLE001
            log(f"Chrome failed: {type(e).__name__}: {str(e)[:80]}")
            return False
        if r.get("challenge") or "ContentPlaceHolderMaster" not in (r.get("html") or ""):
            return False
        self.cookie, self.ua = r["cookie"], r["ua"]
        self.earned += 1
        return True

    def _plain(self, url: str) -> tuple[int, str]:
        from curl_cffi import requests as cr
        try:
            x = cr.get(url, headers={"Cookie": self.cookie, "User-Agent": self.ua}, impersonate="chrome", timeout=120)
            return x.status_code, x.text
        except Exception as e:  # noqa: BLE001
            return 0, str(e)[:80]

    def get(self, path: str) -> str:
        """HTML of a DIS page, or "" after the cookies were earned again and the page still did not load."""
        url = path if path.startswith("http") else BASE + path
        self.calls += 1
        for attempt in range(3):
            if not self.cookie and not self.earn():
                break
            status, text = self._plain(url)
            if not is_wall(text, status):
                return text
            self.cookie = ""            # rejected: earn a fresh set and try again
            time.sleep(2 * (attempt + 1))
        # last route: the page loaded in Chrome itself
        b = self.browser()
        if b is not None:
            status, mime, text = b.get(url)
            if text and not is_wall(text):
                return text
        self.failed.append(url)
        report_failure(url, "000", "DIS page did not load past the bot defense (cookie replay and Chrome both tried)")
        return ""

    # ------------------------------------------------------------- documents
    def browser(self):
        if self._browser is None:
            try:
                from oh_browser import Browser
                self._browser = Browser(max_requests=25)
            except Exception as e:  # noqa: BLE001
                log(f"no Chrome driver: {str(e)[:80]}")
                return None
        return self._browser

    def download(self, cmid: str, dest: Path):
        """Save the PDF behind ViewImage.aspx?CMID=<cmid> to dest, or return None."""
        b = self.browser()
        if b is None:
            return None
        url = BASE + f"ViewImage.aspx?CMID={cmid}"
        got = b.download(url, Path(dest), timeout=75)
        if got is None:
            self.failed.append(url)
            report_failure(url, "000", "DIS document did not download in Chrome (reCAPTCHA or an oversized file)")
        return got

    def close(self):
        if self._browser is not None:
            try:
                self._browser.close()
            except Exception:  # noqa: BLE001
                pass
            self._browser = None


def case_serial(case: str) -> str:
    """'23-0045-EL-BGN' -> '23-0045' (what the case lookup needs)."""
    m = re.match(r"(\d{2})-0*(\d+)", case or "")
    return f"{m.group(1)}-{int(m.group(2)):04d}" if m else case
