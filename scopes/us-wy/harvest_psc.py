"""
Harvest Wyoming Public Service Commission dockets that name a power plant, for a research sweep.

The commission keeps its dockets in the Docket Management System at https://dms.wyo.gov (the old address
dms.psc.wyo.gov no longer answers and has no saved copy; psc.wyo.gov links to the new one). It is an
ASP.NET WebForms site with a cookieless session in the address path. No sign-in: the "public users" page
takes one button press. Worked out by hand on 2026-12-01:

  1. GET /external/publicusers.aspx (it redirects to /(S(<session>))/external/publicusers.aspx), POST its
     hidden fields with btnSubmit=Submit; that opens /(S(<session>))/SearchDocket.aspx.
  2. The search is a POST of every hidden field back, plus the radio ctl00$ContentPlaceHolder$G=rdbSearchDockets
     and fields under ctl00$ContentPlaceHolder$uctSearchDockets$ (txtCompanyName, ddlDocketType, ddlCaseType,
     ddlDocketStatus and ddlStaff, empty when not used, and btnSearch=Search). Docket type 2 is Electric, 1 is
     Co-op electric; case type 13 is the certificate of public convenience and necessity, 5 is authority.
     The result is one table (record number, docket type, case type, company id, company), no caption.
  3. A docket opens with a POST of __EVENTTARGET=...dgDockets$ctlNN$lnkDcktId that answers 302 to
     ManageDocket.aspx?DocketId=<encrypted>. The page is read with the search page's address in the Referer
     header; without it the site says "Your session is expired".
  4. The page gives the caption, short description, docket numbers and filing date, the orders and the
     docket attachments. An attachment opens with a POST of the page's fields plus the image button
     ...gvDocketAttachments$ctlNN$OpenFile.x and .y; the answer holds LoadAttachment('<file name>'), and
     <session path>/OpenAttachment.aspx?file=<name> (Referer again) returns the file.
     An order's attachment opens the same way with the link's postback (__EVENTTARGET=...rptAttachments$ctlNN$OpenFile).

Steps: (1) search by company name for each owner in OWNERS and each lead in LEADS, and by docket type and
case type for every electric and co-op electric certificate and authority docket; (2) open every docket
whose record number is recent or whose company is a known owner; (3) keep the generation dockets by the
caption and short description; (4) read each kept docket's application, testimony, orders and data request
attachments with pdftotext and keep the lines that give unit counts, megawatts, makers, places and dates.

Output: batches/<batch>/harvest/psc_dockets.json and psc_dockets.md; documents are cached under
scopes/us-wy/work/psc/ and every one is logged with harvest_lib.log_download. Nothing here stages a record.

Usage (from the repo root):
  python scopes/us-wy/harvest_psc.py --batch us-wy
  python scopes/us-wy/harvest_psc.py --batch us-wy --records 18275,18279     (named dockets only)
  python scopes/us-wy/harvest_psc.py --batch us-wy --list-only                (search results, no docket reads)
"""
import argparse
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (REPO, SIZE, clean_ws, docket_cache, log_download, merge_facts, pick,  # noqa: E402
                         report_failure, sentences)

SITE = "https://dms.wyo.gov"
ENTRY = SITE + "/external/publicusers.aspx"
SCOPE = "us-wy"
WORK = docket_cache(SCOPE)
P = "ctl00$ContentPlaceHolder$uctSearchDockets$"
M = "ctl00$ContentPlaceHolder$Manage$"
DOCKET_TYPES = {"electric": "2", "coop": "1"}
CASE_TYPES = {"cpcn": "13", "authority": "5"}

OWNERS = ["Cheyenne Light", "Black Hills", "PacifiCorp", "Rocky Mountain Power", "Basin Electric", "Powder River Basin",
          "Tri-State", "Wyoming Municipal Power", "Montana-Dakota", "MDU", "Lower Valley", "Idaho Power", "Wyrulec",
          "Carbon Power", "High West", "High Plains Power", "Niobrara", "Big Horn Rural", "Garland Light", "Powell",
          "Chugwater", "Cheyenne Power Hub", "Crusoe", "Tallgrass", "Prometheus"]
LEADS = ["Cheyenne Prairie", "Wygen", "Neil Simpson", "Cheyenne Power Hub", "Naughton", "Dave Johnston", "Jim Bridger",
         "Wyodak", "Laramie River", "Windstar", "Anticline", "Chokecherry", "Dry Fork", "Cheyenne Light Fuel", "Wygen IV",
         "Chugwater", "Project Jade", "Tallgrass", "Crusoe", "data center"]
ALWAYS = []

GEN = re.compile(r"generat|power plant|power station|turbine|combined[- ]cycle|simple[- ]cycle|peak(er|ing)|reciprocating|"
                 r"\bCPCN\b|certificate of public convenience|resource plan|\bIRP\b|data cent|large load|natural gas|"
                 r"gas[- ]fired|\bCT\b|capacity|battery|storage|megawatt|\bMW\b|power purchase|acquisition|"
                 r"wygen|neil simpson|naughton|bridger|dave johnston|wyodak|prairie|power hub|cheyenne", re.I)
WIRES = re.compile(r"transmission line|kv\b|substation|right[- ]of[- ]way|pipeline|distribution", re.I)
NOT_GEN = re.compile(r"cost adjustment|tariff|rate case|general rate|fuel cost|annual report|\bTCAM\b|\bECA\b|\bDSM\b|"
                     r"line extension|customer service|net metering|energy efficiency", re.I)
GAS = re.compile(r"\bgas\b|turbine|combined[- ]cycle|simple[- ]cycle|peak|reciprocating|data cent|large load", re.I)
UNITS = re.compile(r"\b(\d+|one|two|three|four|five|six|eight|ten)\s+\(?\d*\)?\s*(combined[- ]cycle|simple[- ]cycle|"
                   r"combustion turbine|reciprocating|gas turbine|units?)\b", re.I)
MAKER = re.compile(r"Mitsubishi|MHI|M501|Siemens|SGT-?\d|General Electric|\bGE\b|7F|7HA|LM ?\d{4}|Wartsila|Caterpillar|"
                   r"Cummins|Solar Turbines|Titan \d|Baker Hughes|Jenbacher|Rolls[- ]Royce|Aeroderivative|Frame", re.I)
PLACE = re.compile(r"\b[A-Z][a-z]+ County\b|Section \d+|T\d+N|Cheyenne|Gillette|Casper|Evanston|Rock Springs|Glenrock|"
                   r"Medicine Bow|Wheatland|Wright|Sweetwater|Converse|Campbell|Laramie", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|begin operat|start[- ]up|online by|"
                       r"20[2-3]\d", re.I)
SKIP_DOC = re.compile(r"certificate of service|service list|notice of (appearance|hearing|filing|public)|affidavit|"
                      r"transmittal|publication|petition for confidential|confidential|cover", re.I)
DOC_RANK = [("application", 0), ("testimony", 1), ("exhibit", 2), ("order", 3), ("data request", 4), ("report", 5)]


def log(msg):
    print(f"[harvest-wy-psc] {msg}", file=sys.stderr, flush=True)


def us_date(s):
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")).replace("\xa0", " "))


# ------------------------------------------------------------- parsers ---

def hidden_fields(page):
    """Every input the page would post back (VIEWSTATE and the rest), without submit and image buttons."""
    d = {}
    for tag in re.findall(r"<input[^>]*>", page):
        n = re.search(r'name="([^"]*)"', tag)
        ty = (re.search(r'type="([^"]*)"', tag, re.I) or [None, "text"])[1].lower()
        v = re.search(r'value="([^"]*)"', tag)
        if n and ty in ("hidden", "text"):
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return d


def parse_results(page):
    """Search result rows: record number, docket type, case type, company id, company and the postback target."""
    rows = []
    for m in re.finditer(r'<tr class="(?:Odd|Even)Row">(.*?)</tr>', page, flags=re.S):
        row = m.group(1)
        t = re.search(r'WebForm_PostBackOptions\(&quot;([^&]*lnkDcktId)&quot;', row)
        cells = [text_of(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)]
        if t and len(cells) >= 5:
            rows.append({"record": cells[0], "docket_type": cells[1], "case_type": cells[2], "company_id": cells[3],
                         "company": cells[4], "target": html.unescape(t.group(1))})
    return rows


def span(page, ident):
    m = re.search(r'id="[^"]*' + ident + r'"[^>]*>(.*?)</(?:span|textarea|a)>', page, flags=re.S)
    return text_of(m.group(1)) if m else ""


def parse_detail(page):
    """A ManageDocket page: caption, descriptions, docket numbers and filing dates, orders and attachments."""
    companies = []
    for m in re.finditer(r'lblDocketNo">([^<]*)</span>.*?<a href=\'[^\']*\'>([^<]*)</a>.*?lblDtFld">([^<]*)</span>', page, flags=re.S):
        companies.append({"docket_number": clean_ws(m.group(1)), "company": text_of(m.group(2)), "filed": us_date(m.group(3))})
    orders = []
    og = re.search(r'id="[^"]*gvOrders"(.*?)</table>\s*</div>', page, flags=re.S)
    for m in re.finditer(r'<tr class="(?:Odd|Even)Row">(.*?)</tr>\s*(?=<tr class=|</table>\s*</div>|$)', og.group(1) if og else "", flags=re.S):
        row = m.group(1)
        num = re.search(r"OrderNumber=\"\+this\.innerText[^>]*>(\d+)</a>", row)
        att = [{"name": text_of(n), "target": html.unescape(t)} for t, n in
               re.findall(r"__doPostBack\(&#39;([^&]*rptAttachments[^&]*OpenFile)&#39;[^>]*>([^<]*)</a>", row)]
        tail = re.search(r"</table>\s*</td><td>([^<]*)</td><td>([^<]*)</td>", row)
        orders.append({"number": num.group(1) if num else "", "issued": us_date(tail.group(1)) if tail else "",
                       "comment": text_of(tail.group(2)) if tail else "", "attachments": att})
    attachments = []
    ag = re.search(r'id="[^"]*gvDocketAttachments"(.*?)</table>\s*</div>', page, flags=re.S)
    for m in re.finditer(r'<tr class="(?:Odd|Even)Row">(.*?)</tr>', ag.group(1) if ag else "", flags=re.S):
        row = m.group(1)
        btn = re.search(r'name="([^"]*gvDocketAttachments\$ctl\d+\$OpenFile)"', row)
        name = re.search(r'lnkAttachmentName"[^>]*>([^<]*)</a>', row)
        kind = re.search(r'lblType"[^>]*>([^<]*)</span>', row)
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)
        attachments.append({"name": text_of(name.group(1)) if name else "", "type": text_of(kind.group(1)) if kind else "",
                            "date": us_date(text_of(cells[-1])) if cells else "",
                            "confidential": "checked" in (re.search(r"<input[^>]*checkconf[^>]*>", row) or [""])[0],
                            "button": btn.group(1) if btn else ""})
    return {"record": span(page, "fvDocket_txtRecordNo"), "docket_type": span(page, "fvDocket_lblDocketType"),
            "case_type": span(page, "fvDocket_lblCaseType"), "short": span(page, "fvDocket_txtShortDescription"),
            "status": span(page, "fvDocket_lblStatus"), "caption": span(page, "fvDocket_txtCaption"),
            "companies": companies, "orders": orders, "attachments": attachments}


def load_attachment_name(page):
    m = re.search(r"LoadAttachment\('([^']+)'\)", page)
    return m.group(1) if m else ""


def is_generation(detail):
    """True when the caption or short description is about generation, not a rate or tariff matter."""
    text = f"{detail.get('caption', '')} {detail.get('short', '')}"
    if NOT_GEN.search(text) and not GAS.search(text) and "certificate" not in text.lower():
        return False
    if WIRES.search(text) and not GAS.search(text):
        return False
    return bool(GEN.search(text))


def doc_rank(name):
    for word, r in DOC_RANK:
        if word in name.lower():
            return r
    return 9


def pick_attachments(att, cap):
    keep = [a for a in att if not a["confidential"] and a["button"] and not SKIP_DOC.search(a["name"])
            and a["type"] not in ("CON", "COV", "PUN", "PETC")]
    return sorted(keep, key=lambda a: (doc_rank(a["name"]), a["date"]))[:cap]


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"units": pick(text, UNITS, 8), "makers": pick(text, MAKER, 8), "sizes": pick(text, SIZE, 12),
            "places": pick(text, PLACE, 8), "dates": pick(text, INSERVICE, 8)}


# --------------------------------------------------------------- session ---

class DMS:
    """One session on the docket system."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = CHROME_UA
        self.errors = []
        self.search_url = ""
        self.search_html = ""
        self.base = ""
        self.start()

    def start(self):
        for i in range(3):
            try:
                r = self.s.get(ENTRY, timeout=60)
                d = hidden_fields(r.text)
                d["btnSubmit"] = "Submit"
                r = self.s.post(r.url, data=d, timeout=60)
                if "SearchDocket" in r.url:
                    self.search_url, self.search_html = r.url, r.text
                    self.base = r.url.rsplit("/", 1)[0]
                    return
            except requests.RequestException as e:
                self.errors.append(f"start: {e}")
            time.sleep(5 * (i + 1))
        report_failure(ENTRY, "000", "Wyoming PSC docket system")

    def search(self, company="", docket_type="", case_type="", record=""):
        d = hidden_fields(self.search_html)
        d["ctl00$ContentPlaceHolder$G"] = "rdbSearchDockets"
        for n in ("ddlDocketType", "ddlCaseType", "ddlDocketStatus", "ddlStaff"):
            d[P + n] = ""
        d[P + "ddlDocketType"], d[P + "ddlCaseType"] = docket_type, case_type
        d[P + "txtCompanyName"], d[P + "txtRecordNo"], d[P + "btnSearch"] = company, record, "Search"
        for i in range(3):
            try:
                r = self.s.post(self.search_url, data=d, timeout=180)
                self.results_html = r.text
                self.results_url = r.url
                return parse_results(r.text)
            except requests.RequestException as e:
                self.errors.append(f"search {company or record}: {e}")
                time.sleep(6 * (i + 1))
        return []

    def open(self, row):
        """Open one docket from the latest search results; returns (detail, page, url)."""
        d = hidden_fields(self.results_html)
        d["ctl00$ContentPlaceHolder$G"] = "rdbSearchDockets"
        d["__EVENTTARGET"] = row["target"]
        for i in range(3):
            try:
                r = self.s.post(self.results_url, data=d, timeout=120, allow_redirects=False)
                loc = r.headers.get("location")
                if not loc:
                    self.errors.append(f"docket {row['record']}: no redirect ({r.status_code})")
                    time.sleep(4)
                    continue
                url = loc if loc.startswith("http") else SITE + loc
                r2 = self.s.get(url, headers={"Referer": self.results_url}, timeout=120)
                if "session is expired" in r2.text.lower():
                    self.errors.append(f"docket {row['record']}: session expired")
                    time.sleep(4)
                    continue
                return parse_detail(r2.text), r2.text, r2.url
            except requests.RequestException as e:
                self.errors.append(f"docket {row['record']}: {e}")
                time.sleep(6 * (i + 1))
        return None, "", ""

    def download(self, page, url, att, path):
        """Open an attachment (image button or order link) and save the file."""
        path = Path(path)
        if path.exists() and path.stat().st_size > 0:
            return "saved (from an earlier run)"
        d = hidden_fields(page)
        if att.get("button"):
            d[att["button"] + ".x"], d[att["button"] + ".y"] = "5", "5"
        else:
            d["__EVENTTARGET"] = att["target"]
        for i in range(3):
            try:
                r = self.s.post(url, data=d, headers={"Referer": url}, timeout=120, allow_redirects=False)
                name = load_attachment_name(r.text)
                if not name:
                    self.errors.append(f"{att['name']}: no file name in the answer ({r.status_code})")
                    time.sleep(4)
                    continue
                f = self.s.get(f"{url.rsplit('/', 1)[0]}/OpenAttachment.aspx?file={urllib.parse.quote(name)}",
                               headers={"Referer": url}, timeout=(30, 300))
                if f.status_code != 200 or not f.content:
                    self.errors.append(f"{att['name']}: file answer {f.status_code}")
                    time.sleep(4)
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(f.content)
                log_download(path, f"{url.rsplit('/', 1)[0]}/OpenAttachment.aspx?file={urllib.parse.quote(name)}",
                             "harvest_psc.py docket system attachment, session path")
                return "downloaded"
            except requests.RequestException as e:
                self.errors.append(f"{att['name']}: {e}")
                time.sleep(6 * (i + 1))
        return "download failed"


# ------------------------------------------------------------------ main ---

def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:60]


def read_docket(dms, row, max_docs):
    detail, page, url = dms.open(row)
    if not detail:
        return None
    detail["company_list"] = row["company"]
    detail["url"] = "https://dms.wyo.gov/external/publicusers.aspx"
    detail["docs"] = []
    if not is_generation(detail):
        return detail
    for a in pick_attachments(detail["attachments"], max_docs):
        path = WORK / detail["record"] / f"{slug(a['name'])}_{a['date']}.pdf"
        state = dms.download(page, url, a, path)
        d = {"name": a["name"], "type": a["type"], "date": a["date"], "state": state,
             "file": str(path.relative_to(REPO)) if path.exists() else ""}
        if path.exists() and path.read_bytes()[:4] == b"%PDF":
            txt = pdf_text(path)
            path.with_suffix(".txt").write_text(txt, encoding="utf-8")
            log_download(path.with_suffix(".txt"), "", "pdftotext of the saved attachment")
            d["facts"] = doc_facts(txt)
        detail["docs"].append(d)
    return detail


def write_report(path, dockets, errors):
    L = ["# Wyoming Public Service Commission generation dockets", "",
         "Source: the commission's Docket Management System (https://dms.wyo.gov, public users page; the search is a "
         "session, so a docket has no stable address: search by the record number there). Each entry gives the caption, "
         "the docket numbers and the facts read from the saved filings under scopes/us-wy/work/psc/.", "",
         f"Dockets kept: {len(dockets)}. Harvested {time.strftime('%Y-%m-%d %H:%M %Z')}.", ""]
    for d in sorted(dockets, key=lambda d: int(d["record"] or 0), reverse=True):
        nums = ", ".join(f"{c['docket_number']} ({c['filed']})" for c in d["companies"])
        L += [f"- Record {d['record']}, {d['docket_type']}, {d['case_type']}, {d['status']}: {d['short']}",
              f"    - caption: {d['caption'][:500]}", f"    - docket numbers: {nums}"]
        for o in d["orders"][:6]:
            L.append(f"    - order {o['number']} of {o['issued']}: {o['comment']}")
        for doc in d["docs"]:
            L.append(f"    - filing ({doc['state']}): {doc['name']} ({doc['date']}), {doc['file']}")
            for key, label in (("units", "units"), ("makers", "maker or model"), ("sizes", "size"), ("places", "place"), ("dates", "dates")):
                for line in (doc.get("facts") or {}).get(key, []):
                    L.append(f"        - {label}: {line}")
    if errors:
        L += ["", "Calls that failed after three tries (retry before concluding anything):", ""] + [f"- {e}" for e in errors[:30]]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--batch", required=True)
    ap.add_argument("--records", help="comma-separated record numbers to open (default: the whole search)")
    ap.add_argument("--list-only", action="store_true")
    ap.add_argument("--docs-per-docket", type=int, default=5)
    ap.add_argument("--recent-from", type=int, default=17000, help="open unnamed dockets only from this record number up")
    ap.add_argument("--max-dockets", type=int, default=120)
    args = ap.parse_args()
    out = REPO / "batches" / args.batch / "harvest"
    out.mkdir(parents=True, exist_ok=True)

    dms = DMS()
    rows = {}
    if args.records:
        for rec in args.records.split(","):
            for r in dms.search(record=rec.strip()):
                rows.setdefault(r["record"], r)
    else:
        for name in OWNERS + LEADS:
            for r in dms.search(company=name):
                rows.setdefault(r["record"], r)
            log(f"{name}: {len(rows)} dockets so far")
        for dt in DOCKET_TYPES.values():
            for ct in CASE_TYPES.values():
                for r in dms.search(docket_type=dt, case_type=ct):
                    rows.setdefault(r["record"], r)
        for rec in ALWAYS:
            for r in dms.search(record=rec):
                rows.setdefault(r["record"], r)
    log(f"{len(rows)} dockets found")
    (out / "psc_search.json").write_text(json.dumps(list(rows.values()), indent=1), encoding="utf-8")
    dockets = []
    if not args.list_only:
        todo = [r for r in rows.values() if args.records or r["record"] in ALWAYS
                or (r["record"].isdigit() and int(r["record"]) >= args.recent_from
                    and re.search(r"Certificate|Authority|Non-Traditional|General", r["case_type"], re.I))]
        todo = sorted(todo, key=lambda r: int(r["record"] or 0), reverse=True)[:args.max_dockets]
        for k, r in enumerate(todo, 1):
            # a docket opens from the latest results page, so re-run the search that holds it
            hit = next((x for x in dms.search(record=r["record"]) if x["record"] == r["record"]), None)
            d = read_docket(dms, hit, args.docs_per_docket) if hit else None
            log(f"({k}/{len(todo)}) {r['record']} {r['company']}: " + ("not opened" if not d else f"{len(d['docs'])} filings read"))
            if d and (d["docs"] or is_generation(d)):
                dockets.append(d)
    result = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "searched": len(rows), "errors": dms.errors[:60],
              "dockets": dockets}
    (out / "psc_dockets.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    write_report(out / "psc_dockets.md", dockets, dms.errors)


if __name__ == "__main__":
    main()
