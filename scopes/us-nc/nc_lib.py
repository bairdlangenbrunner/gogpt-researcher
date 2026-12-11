"""
Readers shared by the three North Carolina harvesters (scopes/us-nc/harvest_permits.py, harvest_psc.py, harvest_local.py).
Duke-wide readers that a South Carolina scope can reuse live in duke_lib.py in this folder; the generic ones here (a Laserfiche
WebLink client, a CivicClerk client, a Legistar client) have no North Carolina names in them except the defaults.

  - Laserfiche: the NC Division of Air Quality electronic records (https://edocs.deq.nc.gov/AirQuality/). A session cookie from
    Welcome.aspx, then JSON posts to SearchService.aspx/GetSearchListing (a search by Facility ID answers in a few seconds, a
    name search can take over a minute), and ElectronicFile.aspx?docid= for the PDF. Probed 2026-12-10.
  - NCUC: the North Carolina Utilities Commission docket system (https://starw1.ncuc.gov). Behind a Cloudflare managed challenge:
    scripts/fetch.py earns a clearance cookie through a real Chrome, and the same cookie and User-Agent replayed from curl_cffi
    open every page and every ViewFile.aspx PDF. The docket search is an ASP.NET form (VIEWSTATE is empty; the server keeps
    the state in its session cookie), the Documents tab pages with GridView postbacks.
  - CivicClerk: https://<tenant>.api.civicclerk.com/v1/Events (OData JSON with publishedFiles) and
    /v1/Meetings/GetMeetingFileStream(fileId=N,plainText=false) for the PDF.
  - Legistar: https://webapi.legistar.com/v1/<client>/events. The host answers Akamai "Access Denied" to plain curl, so it is read
    through fetch.py's ladder.

Nothing here is cited; the addresses it returns are the addresses a note may cite.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import clean, clean_ws, get, log_download, report_failure  # noqa: E402

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def log(msg):
    print(msg, flush=True)


def us_date(s):
    """'10/27/2026' -> '2026-10-27' ('' when not a date)."""
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


# ------------------------------------------------------------- Laserfiche ---

class Laserfiche:
    """A Laserfiche WebLink 'repo' (the DEQ air quality records by default)."""

    def __init__(self, base="https://edocs.deq.nc.gov/AirQuality/", repo="AirQuality"):
        self.base, self.repo = base, repo
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.warm = False
        self.failed = []

    def _warm(self):
        if not self.warm:
            self.s.get(f"{self.base}Welcome.aspx?dbid=0&repo={self.repo}", timeout=60)
            self.warm = True

    def search(self, syn, start=0, end=100):
        """(hit count, results) of one page of a search, or (None, []) after three tries."""
        body = {"repoName": self.repo, "searchSyn": syn, "searchUuid": "", "sortColumn": "", "startIdx": start, "endIdx": end,
                "getNewListing": True, "sortOrder": 0, "displayInGridView": True}
        err = ""
        for i in range(3):
            try:
                self._warm()
                r = self.s.post(self.base + "SearchService.aspx/GetSearchListing",
                                headers={"Content-Type": "application/json; charset=utf-8", "Accept": "application/json",
                                         "X-Requested-With": "XMLHttpRequest"}, data=json.dumps(body), timeout=300)
                if r.status_code == 200:
                    d = (r.json() or {}).get("data") or {}
                    return int(d.get("hitCount") or 0), d.get("results") or []
                err = f"HTTP {r.status_code}"
            except Exception as e:  # noqa: BLE001
                err = str(e)[:120]
            self.warm = False
            time.sleep(3 * (i + 1))
        self.failed.append(f"{syn} [{start}-{end}]: {err}")
        report_failure(self.base + "SearchService.aspx/GetSearchListing", "000", f"{syn}: {err}")
        return None, []

    def search_all(self, syn, page=100, cap=2000):
        hits, results = self.search(syn, 0, page)
        if hits is None:
            return None
        out = list(results)
        while len(out) < min(hits, cap) and results:
            _, results = self.search(syn, len(out), len(out) + page)
            out += results
            time.sleep(0.2)
        return out

    def folder(self, folder_id, start=0, end=300):
        """Entries of one folder (FolderListingService.aspx/GetFolderListing2): [{name, entryId, type (0 is a folder), extension}]."""
        body = {"repoName": self.repo, "folderId": folder_id, "getNewListing": True, "start": start, "end": end, "sortColumn": "", "sortAscending": True}
        for i in range(3):
            try:
                self._warm()
                r = self.s.post(self.base + "FolderListingService.aspx/GetFolderListing2",
                                headers={"Content-Type": "application/json; charset=utf-8", "Accept": "application/json",
                                         "X-Requested-With": "XMLHttpRequest"}, data=json.dumps(body), timeout=120)
                if r.status_code == 200:
                    return (r.json().get("data") or {}).get("results") or []
            except Exception:  # noqa: BLE001
                pass
            self.warm = False
            time.sleep(3 * (i + 1))
        report_failure(self.base + "FolderListingService.aspx/GetFolderListing2", "000", f"folder {folder_id} failed three times")
        return None

    def walk(self, folder_id, depth=2, path=""):
        """Every document under a folder, to `depth` levels of subfolders: [{name, entry_id, path, extension}]."""
        out = []
        for e in self.folder(folder_id) or []:
            if e.get("type") == 0:
                if depth > 0:
                    out += self.walk(e["entryId"], depth - 1, f"{path}/{e['name']}")
            else:
                out.append({"name": e.get("name") or "", "entry_id": e["entryId"], "path": path, "extension": e.get("extension") or ""})
        return out

    def file_url(self, entry_id):
        return f"{self.base}ElectronicFile.aspx?docid={entry_id}&dbid=0&repo={self.repo}"

    def download(self, entry_id, path, max_bytes=80_000_000, route="harvest_permits: DEQ air quality record"):
        """Save one PDF; False when the answer is not a PDF or is larger than max_bytes."""
        url = self.file_url(entry_id)
        err = ""
        for i in range(2):
            try:
                self._warm()
                r = self.s.get(url, timeout=300)
                if r.status_code == 200 and r.content[:5] == b"%PDF-" and len(r.content) <= max_bytes:
                    Path(path).write_bytes(r.content)
                    log_download(path, url, route)
                    return True
                err = f"HTTP {r.status_code}, {len(r.content)} bytes" + ("" if r.content[:5] == b"%PDF-" else ", not a PDF")
                if r.status_code == 200:
                    break
            except Exception as e:  # noqa: BLE001
                err = str(e)[:120]
            self.warm = False
            time.sleep(3 * (i + 1))
        report_failure(url, "000", err)
        return False


def lf_meta(r):
    """{field: 'value; value'} of one Laserfiche search result."""
    return {m["name"]: "; ".join(m.get("values") or []) for m in r.get("metadata") or []}


def lf_doc(r, lf):
    """One Laserfiche result as a document record (name, type, group, date, address)."""
    m = lf_meta(r)
    return {"entry_id": r.get("entryId"), "name": r.get("name") or "", "type": m.get("Document Type", ""),
            "group": m.get("Document Group", ""), "date": us_date(m.get("Document Date", "")),
            "facility": m.get("Facility Name", ""), "facility_id": m.get("Facility ID", ""),
            "county": m.get("County", ""), "city": m.get("City/Town", ""), "note": m.get("Note", ""),
            "url": lf.file_url(r.get("entryId"))}


# ------------------------------------------------------------------ NCUC ---

NCUC_HOST = "https://starw1.ncuc.gov"
NCUC_SEARCH = NCUC_HOST + "/NCUC/page/Dockets/portal.aspx"
NCUC_DOCS = NCUC_HOST + "/NCUC/page/docket-docs/PSC/DocketDetails.aspx?DocketId="
NCUC_DETAIL = NCUC_HOST + "/NCUC/PSC/DocketDetails.aspx?DocketId="
NCUC_FILE = NCUC_HOST + "/NCUC/ViewFile.aspx?Id="
SEARCH_P = "ctl00$ContentPlaceHolder1$PortalPageControl1$ctl86$DocketSearchControlNCUC1$"
DOCS_P = "ctl00$ContentPlaceHolder1$PortalPageControl1$ctl91$"
FORM_FIELDS = ("__EVENTTARGET", "__EVENTARGUMENT", "__LASTFOCUS", "__VIEWSTATE1", "__VIEWSTATE", "__VIEWSTATEGENERATOR",
               "__VIEWSTATEENCRYPTED", "__EVENTVALIDATION", "ctl00$ContentPlaceHolder1$hdnDocketid")


def _hidden(html, name):
    m = re.search(r'name="%s"[^>]*value="([^"]*)"' % re.escape(name), html) or re.search(r'value="([^"]*)"[^>]*name="%s"' % re.escape(name), html)
    return m.group(1) if m else ""


def parse_docket_results(html):
    """Docket rows of one search result page: id (the GUID), docket, description, filed (yyyy-mm-dd)."""
    start = html.find("resultsGrid\"")
    body = html[start:] if start > 0 else html
    out = []
    for m in re.finditer(r'<a [^>]*href="https://starw1\.ncuc\.gov/NCUC/PSC/DocketDetails\.aspx\?DocketId=([0-9a-f-]+)"[^>]*>([^<]+)</a>(.*?)(?=<a [^>]*DocketDetails\.aspx|\Z)',
                         body, re.S):
        text = clean_ws(clean(m.group(3)))
        dm = re.search(r"Date Filed:\s*(\d{1,2}/\d{1,2}/\d{4})", text)
        desc = re.split(r"Date Filed:", text)[0].strip()
        out.append({"id": m.group(1), "docket": clean_ws(m.group(2)), "title": desc, "filed": us_date(dm.group(1)) if dm else "",
                    "url": NCUC_DETAIL + m.group(1)})
    return out


def parse_docket_detail(html):
    """Docket number, opened date, status, description and companies of one docket page."""
    t = clean_ws(clean(html))
    num = re.search(r"Docket Number:\s*(.*?)\s*Date Opened:", t)
    opened = re.search(r"Date Opened:\s*(\d{1,2}/\d{1,2}/\d{4})", t)
    status = re.search(r"Status:\s*(\w[\w ]*?)\s*Description:", t)
    desc = re.search(r"Description:\s*(.*?)\s*Synopsis:", t)
    comp = re.search(r"Companies Involved:\s*(.*)$", t)
    return {"docket": num.group(1) if num else "", "opened": us_date(opened.group(1)) if opened else "",
            "status": status.group(1).strip() if status else "", "title": desc.group(1).strip() if desc else "",
            "companies": comp.group(1)[:600] if comp else ""}


def parse_docket_docs(html):
    """Document rows of a docket's Documents tab: kind (Order, Filing), description, filed and the ViewFile addresses."""
    out = []
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        row = m.group(1)
        if "documentDetailsLink" not in row:
            continue
        kind = re.search(r'text-middle ">([^<]*)</td>', row)
        desc = re.search(r'docDescLabel">(.*?)</span>', row, re.S)
        date = re.search(r'DocSrchDateCol">([^<]*)<', row)
        files = [{"id": fm.group(1), "url": NCUC_FILE + fm.group(1), "name": clean_ws(fm.group(2))}
                 for fm in re.finditer(r'href="https://starw1\.ncuc\.gov/NCUC/ViewFile\.aspx\?Id=([0-9a-f-]+)"[^>]*title="View Document Details([^"]*)"', row)]
        doc_id = re.search(r"DocumentId=([0-9a-f-]+)", row)
        out.append({"kind": clean_ws(kind.group(1)) if kind else "", "description": clean_ws(clean(desc.group(1))) if desc else "",
                    "date": us_date(date.group(1)) if date else "", "document_id": doc_id.group(1) if doc_id else "", "files": files})
    return out


class NCUC:
    def __init__(self):
        from curl_cffi import requests as cr
        self.s = cr.Session(impersonate="chrome")
        self.ua = UA
        self._cookie()

    def _cookie(self, refresh=False):
        """Put the Cloudflare clearance cookie from fetch.py's store into the session; earn one through the fetch ladder if none."""
        import cf_clearance
        hit = None if refresh else cf_clearance.cookie_for(NCUC_HOST + "/NCUC/ViewFile.aspx")
        if not hit:
            get(NCUC_SEARCH, timeout=180)  # the ladder opens a real Chrome and stores the clearance
            hit = cf_clearance.cookie_for(NCUC_HOST + "/NCUC/ViewFile.aspx")
        if not hit:
            raise RuntimeError("no Cloudflare clearance cookie for starw1.ncuc.gov")
        ck, self.ua = hit
        k, v = ck.split("=", 1)
        self.s.cookies.set(k, v, domain="starw1.ncuc.gov")

    def request(self, method, url, **kw):
        for i in range(3):
            try:
                r = self.s.request(method, url, headers={"User-Agent": self.ua}, timeout=kw.pop("timeout", 120), **kw)
                if r.status_code == 200:
                    return r
                if r.status_code in (403, 503):
                    self._cookie(refresh=True)
                err = f"HTTP {r.status_code}"
            except Exception as e:  # noqa: BLE001
                err = type(e).__name__
            time.sleep(3 * (i + 1))
        report_failure(url, "000", f"{method} failed three times: {err}")
        return None

    def form(self, html):
        return {k: _hidden(html, k) for k in FORM_FIELDS}

    def search(self, max_pages=30, **fields):
        """Docket rows for a search (docketNumberTextBox, companyNameTextBox, filedOnOrAfterTextBox ...), all pages."""
        r = self.request("GET", NCUC_SEARCH)
        if not r:
            return []
        d = self.form(r.text)
        d.update({SEARCH_P + k: v for k, v in fields.items()})
        d[SEARCH_P + "searchButton"] = "Search"
        r = self.request("POST", NCUC_SEARCH, data=d)
        rows, seen = [], set()
        page = 1
        while r:
            new = [x for x in parse_docket_results(r.text) if x["id"] not in seen]
            if not new:
                break
            for x in new:
                seen.add(x["id"])
            rows += new
            page += 1
            if page > max_pages:
                break
            targets = re.findall(r"__doPostBack\(&#39;([^&]*resultsGrid\$ctl\d+\$ctl\d+)&#39;,&#39;&#39;\)[^>]*>\s*(\.\.\.|\d+)\s*<", r.text)
            nxt = [t for t, label in targets if label == str(page)] or [t for t, label in targets if label == "..."][-1:]
            if not nxt:
                break
            d = self.form(r.text)
            d["__EVENTTARGET"] = nxt[0]
            r = self.request("POST", NCUC_SEARCH, data=d)
            time.sleep(0.3)
        return rows

    def docket_page(self, docket_id):
        r = self.request("GET", NCUC_DETAIL + docket_id)
        return parse_docket_detail(r.text) if r else None

    def docket_documents(self, docket_id, max_pages=12):
        """Every document row of a docket (Documents tab, 100 a page)."""
        url = NCUC_DOCS + docket_id
        r = self.request("GET", url)
        out, seen = [], set()
        for page in range(1, max_pages + 1):
            if not r:
                break
            rows = parse_docket_docs(r.text)
            key = tuple(x["document_id"] for x in rows)
            if not rows or key in seen:
                break
            seen.add(key)
            out += rows
            if f"documentsGridView&#39;,&#39;Page${page + 1}" not in r.text:
                break
            d = self.form(r.text)
            d["__EVENTTARGET"] = DOCS_P + "documentsGridView"
            d["__EVENTARGUMENT"] = f"Page${page + 1}"
            d[DOCS_P + "perPageTextbox"] = "100"
            r = self.request("POST", url, data=d)
            time.sleep(0.3)
        return out

    def download(self, file_id, path, route="harvest_psc: NCUC filed document"):
        """Save one ViewFile PDF; True when a PDF is on disk."""
        path = Path(path)
        if path.exists():
            return True
        url = NCUC_FILE + file_id
        r = self.request("GET", url, timeout=300)
        if r and r.content[:4] == b"%PDF":
            path.write_bytes(r.content)
            log_download(path, url, route)
            return True
        return False


# ------------------------------------------------------------- CivicClerk ---

def civicclerk_events(tenant, since, until=None, page=15, cap=1500):
    """Events of a CivicClerk tenant dated since..until (yyyy-mm-dd, default 30 days ahead), newest first, with their published files.
    The service answers at most 15 events a call whatever $top says, so the list is paged with $skip."""
    import datetime as dt
    until = until or (dt.date.today() + dt.timedelta(days=30)).isoformat()
    out, skip = [], 0
    while skip < cap:
        url = (f"https://{tenant}.api.civicclerk.com/v1/Events?$filter=startDateTime+ge+{since}T00:00:00Z+and+startDateTime+le+{until}T00:00:00Z"
               f"&$orderby=startDateTime+desc&$skip={skip}")
        got, err = None, ""
        for i in range(3):
            try:
                r = requests.get(url, headers={"User-Agent": UA}, timeout=90)
                if r.status_code == 200:
                    got = r.json().get("value") or []
                    break
                err = f"HTTP {r.status_code}"
            except Exception as e:  # noqa: BLE001
                err = type(e).__name__
            time.sleep(3 * (i + 1))
        if got is None:
            report_failure(url, "000", f"civicclerk events failed three times: {err}")
            return None if not out else out
        out += got
        if len(got) < page:
            break
        skip += len(got)
    return out


def civicclerk_files(tenant, events):
    """Published agenda, packet and minutes files as {label, url, date, kind} (newest first)."""
    out = []
    for e in events:
        for f in e.get("publishedFiles") or []:
            if not f.get("fileId"):
                continue
            out.append({"label": f"{e.get('eventName', '')} {f.get('name', '')}".strip()[:140], "date": (e.get("startDateTime") or "")[:10],
                        "kind": (f.get("type") or "").lower(),
                        "url": f"https://{tenant}.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId={f['fileId']},plainText=false)"})
    return out


# --------------------------------------------------------------- Legistar ---

def legistar_events(client, since):
    """Events of a Legistar client dated since (yyyy-mm-dd) through the fetch ladder (the API host refuses plain curl)."""
    url = (f"https://webapi.legistar.com/v1/{client}/events?$filter=EventDate+ge+datetime'{since}'&$orderby=EventDate+desc&$top=300")
    page = get(url, timeout=180)
    if page.status != "200" or not (page.text or "").lstrip().startswith("["):
        return None
    try:
        return json.loads(page.text)
    except ValueError:
        return None


def legistar_files(events):
    out = []
    for e in events or []:
        for key, kind in (("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes"), ("EventAgendaPacketFile", "packet")):
            if e.get(key):
                out.append({"label": f"{e.get('EventBodyName', '')} {kind}".strip()[:140], "date": (e.get("EventDate") or "")[:10], "kind": kind,
                            "url": e[key]})
    return out


def fetch_bytes(url, headers=None, timeout=240):
    for i in range(2):
        try:
            r = requests.get(url, headers={"User-Agent": UA, **(headers or {})}, timeout=timeout)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    return None
