"""
A small real-Chrome session for the two Minnesota state sites that no plain request passes.

Why this exists (probed 2026-12-09): the Minnesota Pollution Control Agency's data service
(services.pca.state.mn.us, behind a Radware bot check) and the Public Utilities Commission's
eFiling site (efiling.web.commerce.state.mn.us, behind a Cloudflare Turnstile check) answer curl and
curl_cffi with a "security check" page. A real Chrome driven over the DevTools protocol passes both
without a person (scripts/cf_clearance.py does the same for one page at a time). Two things the
shared ladder cannot do and this module does:

  1. Keep one Chrome for many pages (scripts/fetch.py opens a new Chrome per host once per run and
     Radware cookies do not replay through curl).
  2. Save a file. Chrome's own PDF viewer keeps the bytes of a PDF, so a profile of our own is set
     to download PDFs instead, and the file lands in a folder we choose.

It borrows the DevTools client and the one-Chrome-at-a-time lock from scripts/cf_clearance.py
(imported, never edited) and uses its own profile under scopes/us-mn/work/chrome_profile, so it
never touches the shared profile. Chrome is closed after `max_requests` pages so the shared lock is
let go and a sibling run (another state's harvest) can take its turn.

Library use:
    from mn_browser import Browser
    b = Browser()
    status, mime, text = b.get(url)       # JSON or HTML as text ("" on failure)
    path = b.download(url, dest_path)     # saved file path, or None
    b.close()
"""
from __future__ import annotations

import base64
import contextlib
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))

try:  # websocket-client is needed to drive Chrome; tests that never open a browser still import this
    import cf_clearance as cf
except Exception:  # noqa: BLE001
    cf = None

PORT = 9344
PROFILE = HERE / "work" / "chrome_profile"


class BrowserError(RuntimeError):
    pass


def _prefs(profile: Path, dl: Path) -> None:
    d = profile / "Default"
    d.mkdir(parents=True, exist_ok=True)
    (d / "Preferences").write_text(json.dumps({
        "plugins": {"always_open_pdf_externally": True},
        "download": {"default_directory": str(dl), "prompt_for_download": False},
    }))


class Browser:
    def __init__(self, wait: int = 60, max_requests: int = 12, port: int = PORT):
        self.wait = wait
        self.max_requests = max_requests
        self.port = port
        self._stack = None
        self._cdp = None
        self._proc = None
        self._session = None
        self._tid = None
        self._count = 0
        self._dl_root = None

    # ------------------------------------------------------------ lifecycle
    def _open(self):
        if cf is None:
            raise BrowserError("scripts/cf_clearance.py could not be imported")
        if not cf.browser_allowed():
            raise BrowserError("browser launch forbidden by LNGCT_NO_BROWSER")
        self._dl_root = Path(tempfile.mkdtemp(prefix="mn_dl_"))
        _prefs(PROFILE, self._dl_root)
        self._stack = contextlib.ExitStack()
        self._stack.enter_context(cf._browser_lock())
        self._old_profile = cf.profile_dir
        cf.profile_dir = lambda: PROFILE
        try:
            self._proc, version = cf._launch_chrome(self.port)
        except Exception:
            cf.profile_dir = self._old_profile
            self._stack.close()
            raise
        self._cdp = cf._CDP(version["webSocketDebuggerUrl"])
        self._tid = cf._new_tab(self._cdp, "about:blank", cf.browser_mode())
        self._session = self._cdp.send("Target.attachToTarget", {"targetId": self._tid, "flatten": True})["sessionId"]
        self._cdp.send("Network.enable", {}, session=self._session)
        self._count = 0

    def close(self):
        if self._cdp is not None:
            with contextlib.suppress(Exception):
                self._cdp.send("Target.closeTarget", {"targetId": self._tid})
            with contextlib.suppress(Exception):
                cf._stop_chrome(self._cdp, self._proc)
            self._cdp = self._proc = None
            cf.profile_dir = self._old_profile
        if self._stack is not None:
            self._stack.close()
            self._stack = None
        if self._dl_root and Path(self._dl_root).exists():
            shutil.rmtree(self._dl_root, ignore_errors=True)
        self._dl_root = None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    def get(self, url: str) -> tuple[str, str, str]:
        """_get, and when Chrome dies mid-call (a lost websocket, a crashed tab) start a fresh Chrome and try once more."""
        for attempt in (1, 2):
            try:
                return self._get(url)
            except Exception as e:  # noqa: BLE001 - any driver failure means Chrome is gone
                if attempt == 2:
                    return "000", "", f"Chrome failed twice: {type(e).__name__}"
                self.close()
        return "000", "", ""

    def download(self, url: str, dest: Path, timeout: int = 90) -> Path | None:
        for attempt in (1, 2):
            try:
                return self._download(url, dest, timeout)
            except Exception:  # noqa: BLE001
                if attempt == 2:
                    return None
                self.close()
        return None

    def _ready(self):
        if self._cdp is not None and self._count >= self.max_requests:
            self.close()
        if self._cdp is None:
            self._open()
        self._count += 1

    # ----------------------------------------------------------------- pages
    def _get(self, url: str) -> tuple[str, str, str]:
        """(status, mime, text) of the page once any bot check has run. JSON is returned as the
        response body, HTML as the rendered document. ("000", "", "") when nothing cleared."""
        self._ready()
        cdp, s = self._cdp, self._session
        cdp.events.clear()
        cdp.send("Page.navigate", {"url": url}, session=s)
        deadline = time.time() + self.wait
        last_len, stable = -1, 0
        while time.time() < deadline:
            time.sleep(1.5)
            main = cf._main_document(cdp.events, s, self._tid)
            if main is None:
                continue
            resp = main.get("response", {})
            mime = (resp.get("mimeType") or "").lower()
            status = str(resp.get("status") or "000")
            final = resp.get("url", "")
            if "perfdrive" in final or "captcha" in final:
                continue
            if not mime.startswith("text/html"):
                try:
                    r = cdp.send("Network.getResponseBody", {"requestId": main["requestId"]}, session=s)
                except cf.ClearanceError:
                    continue
                data = r.get("body", "")
                raw = base64.b64decode(data) if r.get("base64Encoded") else data.encode()
                return status, mime, raw.decode("utf-8", "replace")
            html = cf._page_html(cdp, s)
            title = ""
            for t in cdp.send("Target.getTargets")["targetInfos"]:
                if t["targetId"] == self._tid:
                    title = t.get("title", "")
            if cf._is_challenge_body(html) or title.lower().startswith(("security check", "just a moment", "radware")):
                stable = 0
                continue
            stable = stable + 1 if len(html) == last_len else 0
            last_len = len(html)
            if stable >= 1:
                return status, mime, html
        return "000", "", ""

    def _download(self, url: str, dest: Path, timeout: int = 90) -> Path | None:
        """Save the file at url to dest (a PDF, spreadsheet or Word file Chrome would download).
        Returns dest, or None when the file did not arrive."""
        self._ready()
        cdp, s = self._cdp, self._session
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix="one_", dir=self._dl_root))
        cdp.send("Browser.setDownloadBehavior", {"behavior": "allow", "downloadPath": str(folder)})
        cdp.events.clear()
        try:
            cdp.send("Page.navigate", {"url": url}, session=s)
        except cf.ClearanceError:
            return None
        end = time.time() + timeout
        got = None
        while time.time() < end:
            time.sleep(1.5)
            files = [p for p in folder.iterdir()
                     if not p.name.endswith((".crdownload", ".tmp")) and not p.name.startswith(".")
                     and p.name != "downloads.html"]
            if files:
                try:
                    size = files[0].stat().st_size
                    time.sleep(1.0)
                    if files[0].stat().st_size == size and size > 0:
                        got = files[0]
                        break
                except FileNotFoundError:
                    continue
            # a bot-check page that did not turn into a download: wait for it to clear and navigate again once
        if got is None:
            return None
        shutil.move(str(got), str(dest))
        return dest
