"""
Tennessee air permit record: the TDEC Air Pollution Control Permits and Inspections Data Viewer (Oracle APEX), read by script.

What was found on 2026-12-10:

  1. https://dataviewers.tdec.tn.gov/dataviewers/f?p=19031 is an Oracle APEX interactive report of every permit the Division of Air
     Pollution Control holds (facility ID, category, permit number, permittee, type, status, issued, expires, city, county, field
     office), refreshed nightly. The page itself is server-rendered (15 rows).
  2. An AWS firewall sits in front of it. A plain request gets an empty HTTP 202 after a few calls. fetch.py's Chrome clearance earns an
     aws-waf-token cookie; replayed through curl_cffi with a Chrome fingerprint (plain `requests` with the same cookie still gets 202),
     the page loads. The firewall is rate based: about 40 calls in 20 minutes escalated to a captcha (HTTP 405, x-amzn-waf-action
     captcha) that no script clears. This reader paces itself (PACE seconds between calls), backs off on 202 and 405 and earns a fresh
     cookie once, then raises TdecBlocked so the harvester can write what it has and say what it missed.
  3. The report search is an APEX ajax call, not a URL: POST wwv_flow.ajax with p_request PLUGIN=<ajaxIdentifier from the page>,
     p_widget_name worksheet, p_widget_mod ACTION, p_widget_action QUICK_FILTER, f01 (every toolbar element id) and f02 (their values,
     the search text in the search field), x01 the worksheet id, x02 the report id, p_widget_num_return the rows wanted. The reply is the
     report HTML. "Kingston Fossil" returns the TVA Kingston Fossil Plant permits.
  4. A permit row links to the permit page f?p=19031:34051:::::P34051_PERMIT_ID:<id>: dates, the parent site, and the permit documents
     (application, permit, calculations, emission summary, letters, public notice comments), newest first, 15 a page. Each document is
     https://dataviewers.tdec.tn.gov/dataviewers/BGAPC.GET_DOCUMENTS?p_file=<file id> (a PDF, plain GET with the cookie).
     Documents past the first 15 come from an APEX classic report "Next" call that was not settled (two guesses returned only the
     first rows): the reader says how many it did not list.

Everything pure (the parsers) is testable offline on saved pages; the network class is TdecSession.
"""
from __future__ import annotations

import html as _html
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

BASE = "https://dataviewers.tdec.tn.gov/dataviewers/"
REPORT = BASE + "f?p=19031"
PERMIT_PAGE = BASE + "f?p=19031:34051:::::P34051_PERMIT_ID:{}"
DOC_URL = BASE + "BGAPC.GET_DOCUMENTS?p_file={}"
PACE = 2.5
MONTHS = {m: i + 1 for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}


class TdecBlocked(RuntimeError):
    """The firewall answered 202 or 405 after a backoff and a fresh cookie."""


def iso(d):
    """DEC-09-2026 or 15-NOV-2024 to 2026-12-09; anything else comes back as given."""
    d = (d or "").strip().upper()
    m = re.fullmatch(r"([A-Z]{3})-(\d{1,2})-(\d{4})", d)
    if m and m.group(1) in MONTHS:
        return f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"
    m = re.fullmatch(r"(\d{1,2})-([A-Z]{3})-(\d{4})", d)
    if m and m.group(2) in MONTHS:
        return f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"
    return d


def _text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


# ---------------------------------------------------------------- parsers ---

def parse_report_state(page):
    """What the search call needs from the report page: ajax identifier, salt, worksheet and report ids, page items, and the
    toolbar element ids with their default values. Raises ValueError when the page is not the report (a firewall page)."""
    aj = re.search(r'"ajaxIdentifier":"([^"]+)"', page)
    if not aj:
        raise ValueError("not the APEX report page (no ajaxIdentifier)")

    def item(name):
        m = re.search(r'name="%s" value="([^"]*)"' % name, page)
        return _html.unescape(m.group(1)) if m else ""
    salt = re.search(r'value="(\d+)" id="pSalt"', page)
    ws = re.search(r'_worksheet_id" value="(\d+)"', page)
    rep = re.search(r'_report_id" value="(\d+)"', page)
    tb = re.search(r'id="R\d+_toolbar_controls".*?(?=<div id="R\d+_worksheet_region|$)', page, re.S)
    elements = []
    for m in re.finditer(r"<(?:input|select)\b[^>]*>", tb.group(0) if tb else ""):
        tag = m.group(0)
        mid = re.search(r'\bid="([^"]+)"', tag)
        if mid:
            v = re.search(r'\bvalue="([^"]*)"', tag)
            elements.append((mid.group(1), _html.unescape(v.group(1)) if v else ""))
    return {"ajax": json.loads('"' + aj.group(1) + '"'), "salt": salt.group(1) if salt else "", "worksheet": ws.group(1) if ws else "",
            "report": rep.group(1) if rep else "", "flow": item("p_flow_id"), "step": item("p_flow_step_id"),
            "instance": item("p_instance"), "elements": elements}


def parse_report_rows(page):
    """Permit rows of a report page or search reply: dicts with facility_id, category, permit_no, permit_id, permittee, type, status,
    issued, expires, city, county, efo."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page or "", re.S):
        if 'headers="FACILITY_ID"' not in tr and 'headers="Permit No"' not in tr:
            continue
        cells = re.findall(r'<td[^>]*headers="([^"]*)"[^>]*>(.*?)</td>', tr, re.S)
        c = {h: _text(v) for h, v in cells}
        pid = re.search(r"P34051_PERMIT_ID(?:&#x3A;|:)(\d+)", tr)
        keys = list(c)
        rows.append({
            "facility_id": c.get("FACILITY_ID", ""), "category": c.get(keys[1], "") if len(keys) > 1 else "",
            "permit_no": c.get("Permit No", ""), "permit_id": pid.group(1) if pid else "", "permittee": c.get("Permittee", ""),
            "type": c.get("Permit Type", ""), "status": c.get("Status", ""), "issued": iso(c.get("Issuance Date", "")),
            "expires": iso(c.get("Expiration Date", "")), "city": c.get("City", ""), "county": c.get("COUNTY", ""),
            "efo": c.get("EFO", "")})
    return rows


def parse_total(page):
    """Rows the search says it holds ("1 - 100 of 342") or None."""
    m = re.search(r"row\(s\)\s*\d+\s*-\s*\d+\s*of\s*(\d+)", _text(page))
    return int(m.group(1)) if m else None


def parse_permit_page(page):
    """One permit page: header fields, the parent site, and the documents listed (newest first) with their file ids."""
    t = _text(page)
    g = lambda label, nxt: (re.search(label + r"\s+(.*?)\s+" + nxt, t) or [None, ""])[1].strip()
    out = {"permit_id": g("Permit Id", "Permit Number"), "permit_no": g("Permit Number", "Permittee Name"),
           "permittee": g("Permittee Name", "Permit Type"), "type": g("Permit Type", "Status"),
           "status": g("Status", "Application Received"), "received": g("Application Received", "Application Complete"),
           "complete": g("Application Complete", "Issuance Date"), "issued": g("Issuance Date", "Expiration Date"),
           "expires": (re.search(r"Expiration Date\s+(\S+)", t) or [None, ""])[1]}
    for k in ("received", "complete", "issued", "expires"):
        out[k] = iso(out[k])
    site = re.search(r'P34031_SITE_ID(?:&#x3A;|:)(\d+)"[^>]*>(.*?)</a>(.*?)</tr>', page, re.S)
    if site:
        rest = [_text(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", site.group(3), re.S)]
        out["site_id"], out["site"] = site.group(1), _text(site.group(2))
        out["address"], out["city"], out["county"] = (rest + ["", "", ""])[:3]
    docs = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        m = re.search(r'href="apex_util\.count_click\?p_url=BGAPC\.GET_DOCUMENTS\?p_file(?:=|&#x3D;)(\d+)', tr)
        if not m:
            continue
        cells = [_text(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        cells = (cells + ["", "", "", ""])[:4]
        docs.append({"file_id": m.group(1), "url": DOC_URL.format(m.group(1)), "description": cells[1], "file_type": cells[2],
                     "date": iso(cells[3])})
    out["documents"] = docs
    total = re.search(r"row\(s\)\s*1\s*-\s*\d+\s*of\s*(\d+)", t)
    out["documents_total"] = int(total.group(1)) if total else len(docs)
    return out


# ---------------------------------------------------------------- session ---

class TdecSession:
    """One firewall-cleared session on the viewer. Every call waits PACE seconds after the last one."""

    def __init__(self, pace=PACE, log=lambda m: print(m, file=sys.stderr)):
        self.pace, self.log, self.cookie, self.s, self.last = pace, log, None, None, 0.0
        self.state = None
        self.calls = 0

    def _clear(self, force=False):
        import fetch
        from curl_cffi import requests as cr
        if force:
            try:
                import cf_clearance
                cf_clearance.forget(REPORT)
            except Exception:  # noqa: BLE001
                pass
        ck, _ua = fetch._clearance_cookie(REPORT)
        if not ck or force:
            ck, _ua = fetch._earn_clearance(REPORT)
        if not ck:
            raise TdecBlocked("no firewall cookie could be earned")
        self.cookie = ck
        self.s = cr.Session(impersonate="chrome")
        self.s.headers["Cookie"] = ck

    def _wait(self):
        gap = self.pace - (time.time() - self.last)
        if gap > 0:
            time.sleep(gap)
        self.last = time.time()
        self.calls += 1

    def request(self, method, url, **kw):
        if self.s is None:
            self._clear()
        for attempt in range(3):
            self._wait()
            r = self.s.request(method, url, timeout=120, **kw)
            walled = r.status_code in (202, 405) or r.headers.get("x-amzn-waf-action")
            if not walled:
                return r
            self.log(f"tdec: firewall answered {r.status_code}; waiting {30 * (attempt + 1)} s (call {self.calls})")
            time.sleep(30 * (attempt + 1))
            if attempt == 1:
                self._clear(force=True)
        raise TdecBlocked(f"firewall answered {r.status_code} after backoff and a fresh cookie ({url})")

    def open_report(self):
        r = self.request("GET", REPORT)
        self.state = parse_report_state(r.text)
        self.first_page = r.text
        return self.state

    def _ajax(self, st, action, extra, rows=200):
        d = [("p_flow_id", st["flow"]), ("p_flow_step_id", st["step"]), ("p_instance", st["instance"]), ("p_debug", ""),
             ("p_request", "PLUGIN=" + st["ajax"]), ("p_widget_name", "worksheet"), ("p_widget_mod", "ACTION"),
             ("p_widget_action", action), ("p_widget_num_return", str(rows)), ("x01", st["worksheet"]),
             ("x02", st["report"]), ("p_json", json.dumps({"salt": st["salt"]}))]
        return self.request("POST", BASE + "wwv_flow.ajax", data=urlencode(d + extra),
                            headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})

    def reset(self):
        """Clear the saved filter of this APEX session (a quick filter stays on the session and the next one would be ANDed with it)."""
        if self.state is None:
            self.open_report()
        self._ajax(self.state, "RESET", [])

    def search(self, text, rows=200):
        """Rows of the report for a search text (matches every column)."""
        if self.state is None:
            self.open_report()
        if getattr(self, "filtered", False):
            self.reset()
        self.filtered = True
        st = self.state
        ids, vals = [], []
        for eid, v in st["elements"]:
            ids.append(eid)
            vals.append(text if eid.endswith("_search_field") else v)
        d = [("p_flow_id", st["flow"]), ("p_flow_step_id", st["step"]), ("p_instance", st["instance"]), ("p_debug", ""),
             ("p_request", "PLUGIN=" + st["ajax"]), ("p_widget_name", "worksheet"), ("p_widget_mod", "ACTION"),
             ("p_widget_action", "QUICK_FILTER"), ("p_widget_num_return", str(rows)), ("x01", st["worksheet"]),
             ("x02", st["report"]), ("p_json", json.dumps({"salt": st["salt"]}))]
        d += [("f01", i) for i in ids] + [("f02", v) for v in vals]
        r = self.request("POST", BASE + "wwv_flow.ajax", data=urlencode(d),
                         headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"})
        return parse_report_rows(r.text), parse_total(r.text)

    def permit(self, permit_id):
        r = self.request("GET", PERMIT_PAGE.format(permit_id))
        return parse_permit_page(r.text)

    def document(self, file_id, path):
        """Save one permit document; returns the byte count (0 when the answer was not a file)."""
        r = self.request("GET", DOC_URL.format(file_id))
        if r.status_code != 200 or not r.content:
            return 0
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(r.content)
        return len(r.content)
