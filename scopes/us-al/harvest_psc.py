"""
Harvest the Alabama Public Service Commission (PSC) dockets and the Tennessee Valley Authority (TVA) record that name power plants,
before a research sweep (scope us-al).

The PSC's filing system is Public Access (https://www.pscpublicaccess.alabama.gov/pscpublicaccess/, an ASP.NET application; the bare host
answers an IIS start page). What was found on 2026-12-10, no sign-in:

  1. The search page (/page/psc-searches/portal.aspx) is a form post: docketNumber, docNumber (an exact tracking number such as TR2438426),
     companyName (a prefix, "ALABAMA POWER%") and a filed-on-or-after date. Results are 10 a page with the filing title, its kind and a
     "Filed In" docket number; each item links its document page and its docket page.
  2. The result page links an RSS feed (/RSS/PSC/DocumentSearchRssfeed.aspx?arg0=<guid>|Guid&arg3=<docket>|String&arg4=<company>%|String&
     arg6=<date>|DateTime ...) that returns EVERY matching filing in one request with a title ("TR2438426 - REQUEST APPROVAL OF ..."), a link
     and a publication date. Alabama Power filed since 2024-01-01: 341 items in one 157 KB answer. This is the scan.
  3. A document page (/PSC/PSCDocumentDetailsPage.aspx?DocumentId=<guid>&Class=Filing) names the filer and lists its files as
     /ViewFile.aspx?Id=<guid>, plain GET, a PDF. A docket page (/PSC/DocketDetailsPage.aspx?DocketId=<guid>) gives the opened date, status,
     description and companies; /page/docket-docs/PSC/DocketDetails.aspx?DocketId=<guid> lists every document with its date.
  4. Docket numbers worth knowing: 32953 (the 2019 certificate for Barry unit 8, the Central Alabama purchase and Hog Bayou), 33513 (the 2025
     certificate petitions of Alabama Power, found by a docket-of-filing lookup; confirm what it covers), 33709 (the 2025 generic proceeding for data center contracts of 150 MW or more). The Lindsay Hill certificate and
     the new turbine certificates are found by the scan (titles with CERTIFICATE OF CONVENIENCE AND NECESSITY).

TVA is a federal corporation, no state commission regulates it, so its plant record is its own website: environmental reviews, the final 2026
integrated resource plan and board meetings, read by scopes/us-tn/tva_lib.py (shared with Tennessee, Mississippi and Kentucky; imported by path, never
edited). Colbert, Widows Creek and the Alabama turbines are in that list.

Steps:
  1. Scan the RSS for each utility (--companies) since --since, keep every filing whose title says generation, a certificate, a resource plan, a
     large load, a data center, a purchase or retirement, and every seed docket in full.
  2. For each kept filing read its document page, find its docket (a docNumber search), download its PDFs (up to --max-downloads a docket and
     --max-mb a file), extract text and keep the megawatt, equipment, in service and retirement lines.
  3. Read TVA's reviews for Alabama, the board meetings since --board-since and the plan page.
  4. Write batches/us-al/harvest/psc_dockets.json and .md in the shape build_state_brief.py reads, and psc_index.json.

Offline: `python scopes/us-al/harvest_psc.py --match-only` rebuilds the shared files from the saved docket records and saved texts, no network.

Nothing here is cited; the docket and document addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import al_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, docket_cache, get, log_download, report_failure  # noqa: E402
from paths import load_scope_module  # noqa: E402

SCOPE = "us-al"
STATE = "Alabama"
BASE = "https://www.pscpublicaccess.alabama.gov/pscpublicaccess"
SEARCH = BASE + "/page/psc-searches/portal.aspx"
RSS = BASE + "/RSS/PSC/DocumentSearchRssfeed.aspx"
RSS_GUID = "22c2e074-0b54-494e-8630-6a1f595d6fd6"  # the search control's own id, the same for every query
P = "ctl00$ContentPlaceHolder1$PortalPageControl1$ctl31$"
UA = {"User-Agent": lib.UA}
COMPANIES = ["ALABAMA POWER", "POWERSOUTH", "ALABAMA MUNICIPAL ELECTRIC", "SOUTHERN POWER", "TENASKA", "MOBILE ENERGY", "SOUTHERN ELECTRIC GENERATING"]

SEEDS = {
    "32953": "Alabama Power's 2019 certificate of convenience and necessity for Barry unit 8, the Central Alabama purchase and the Hog Bayou power purchase agreement.",
    "33513": "Alabama Power's 2025 certificate of convenience and necessity docket (petitions filed 2025-01-28; the Alabama Power filings are titled Petition for Certificate of Convenience and Necessity; confirm in the filings whether it is the Lindsay Hill acquisition, Gaston or new turbines).",
    "33709": "The 2025 generic proceeding for Alabama Power contracts with large load data center customers (150 MW or more); names the load Alabama Power plans for.",
}
TERMS = ["CERTIFICATE OF CONVENIENCE", "CERTIFICATE", "INTEGRATED RESOURCE", "LARGE LOAD", "DATA CENTER", "GENERATING", "GENERATION", "COMBUSTION TURBINE",
         "COMBINED CYCLE", "ACQUISITION", "PURCHASE OF", "POWER PURCHASE", "RETIRE", "REPOWER", "CONVERSION", "UNIT"]
KEY_TITLE = re.compile(r"certificate|convenience and necessity|integrated resource|resource plan|large load|data center|generating|generation|combustion|"
                       r"combined cycle|acquisition|purchase of|power purchase|retire|repower|conver|natural gas|battery|capacity", re.I)
SKIP_TITLE = re.compile(r"securities|energy cost recovery|rate (rsr|cnp|pae|ecr)|fuel cost|interlocking|storm|tariff|rider|billing|safety|"
                        r"affiliate|annual report|meeting|notice of (hearing|appearance)|motion|transcript|subpoena|discovery", re.I)


def log(msg):
    print(msg, file=sys.stderr, flush=True)


# ------------------------------------------------------------------ parsers ---

def rss_url(docket="", company="", after=""):
    """The RSS feed address for a docket number, a company-name prefix and a filed-on-or-after date (m/d/yyyy)."""
    def arg(v, kind):
        return f"{quote(v)}|{kind}" if v else "|DBNull"
    return (f"{RSS}?arg0={RSS_GUID}|Guid&arg1=|DBNull&arg2=|DBNull&arg3={arg(docket, 'String')}&arg4={arg(company + '%' if company else '', 'String')}"
            f"&arg5=|DBNull&arg6={arg(after + ' 12:00:00 AM' if after else '', 'DateTime')}&arg7=|DBNull&arg8=1|Int32&arg9=0|Int32")


def parse_rss(xml):
    """[{tracking, title, url, date (ISO), doc_id, kind}] from the RSS answer."""
    out = []
    for it in re.finditer(r"<item><title>(.*?)</title>.*?<link>(.*?)</link><pubDate>(.*?)</pubDate>", xml or "", re.S):
        title = htmllib.unescape(it.group(1)).strip()
        link = htmllib.unescape(it.group(2))
        m = re.match(r"([A-Z]{2}\d{2}-?\d+) - (.*)", title)
        d = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", it.group(3))
        did = re.search(r"DocumentId=([0-9a-f-]+)", link)
        kind = re.search(r"Class=(\w+)", link)
        out.append({"tracking": m.group(1) if m else "", "title": clean_ws(m.group(2) if m else title), "url": link,
                    "date": f"{d.group(3)}-{int(d.group(1)):02d}-{int(d.group(2)):02d}" if d else "", "doc_id": did.group(1) if did else "",
                    "kind": kind.group(1) if kind else ""})
    return out


def parse_search_results(page):
    """(count, items) from a search results page: items carry title, kind, docket, docket_guid, doc_id, class."""
    m = re.search(r"Items Count: (\d+)", page or "")
    count = int(m.group(1)) if m else 0
    items = []
    for blk in re.split(r'<tr class="SearchResultsItem">', page or "")[1:]:
        title = re.search(r'<td colspan="2">([^<]+)</td>\s*</tr>\s*<tr>\s*<td colspan="2">([^<]*)</td>', blk)
        dk = re.search(r'DocketId=([0-9a-f-]+)">(\d+)</a>', blk)
        doc = re.search(r"DocumentId=([0-9a-f-]+)&amp;Class=(\w+)", blk)
        if title:
            items.append({"title": clean_ws(htmllib.unescape(title.group(1))), "kind": title.group(2).strip(), "docket": dk.group(2) if dk else "",
                          "docket_guid": dk.group(1) if dk else "", "doc_id": doc.group(1) if doc else "", "class": doc.group(2) if doc else ""})
    return count, items


def parse_docket_details(page):
    """{docket, opened, status, description, companies} from a docket details page."""
    t = clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", page or "", flags=re.S))))
    g = lambda rx: (re.search(rx, t) or [None, ""])[1].strip()  # noqa: E731
    return {"docket": g(r"Docket Number: (\d+) Date Opened"), "opened": g(r"Date Opened: (\S+)"), "status": g(r"Status: (\w+)"),
            "description": g(r"Description: (.*?) Synopsis:"), "companies": g(r"Companies Involved: (.*?) (?:Nothing|ELECTRICITY)")}


def parse_document_details(page):
    """{title, received, filer, files: [{name, url}]} from a document details page."""
    t = clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", page or "", flags=re.S))))
    title = (re.search(r"Document Details (.*?) Date Received", t) or [None, ""])[1]
    rec = (re.search(r"Date Received (\d{1,2}/\d{1,2}/\d{4})", t) or [None, ""])[1]
    filer = (re.search(r"Filed By (.*?) (?:Telephone|E-Mail|Means Received)", t) or [None, ""])[1]
    files = []
    for m in re.finditer(r'href="([^"]*ViewFile\.aspx\?Id=[0-9a-f-]+)"[^>]*>(.*?)</a>', page or "", re.S):
        files.append({"name": clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", m.group(2)))), "url": htmllib.unescape(m.group(1))})
    d = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", rec)
    return {"title": title, "received": f"{d.group(3)}-{int(d.group(1)):02d}-{int(d.group(2)):02d}" if d else "", "filer": filer, "files": files}


def is_key_title(title):
    return bool(KEY_TITLE.search(title or "")) and not SKIP_TITLE.search(title or "")


# ------------------------------------------------------------------ network ---

class Pac:
    """A Public Access session. `http(method, url, data)` returning text is injectable (tests)."""

    def __init__(self, http=None, pause=0.6):
        self.s = requests.Session()
        self.s.headers.update(UA)
        self.http = http
        self.pause = pause

    def req(self, method, url, data=None, tries=3):
        last = ""
        for i in range(tries):
            try:
                if self.http:
                    return self.http(method, url, data)
                r = self.s.request(method, url, data=data, timeout=120)
                if r.status_code == 200:
                    return r.text
                last = f"HTTP {r.status_code}"
            except requests.RequestException as e:
                last = type(e).__name__
            time.sleep(5 * (i + 1))
        report_failure(url, last, "Alabama PSC Public Access")
        return ""

    def rss(self, **kw):
        return parse_rss(self.req("GET", rss_url(**kw)))

    def find_docket_of(self, tracking):
        """The docket number and guid a filing (an exact tracking number) was filed in."""
        page = self.req("GET", SEARCH)
        form = {}
        for m in re.finditer(r"<input[^>]*type=\"hidden\"[^>]*>", page):
            n = re.search(r'name="([^"]+)"', m.group(0))
            v = re.search(r'value="([^"]*)"', m.group(0))
            if n:
                form[n.group(1)] = htmllib.unescape(v.group(1)) if v else ""
        form[P + "searchesDropDownList"] = "~/UserControls/Searches/PSC/PSCDocumentSearchControl.ascx"
        form[P + "PSCDocumentSearchControl1$docNumber"] = tracking
        form[P + "PSCDocumentSearchControl1$searchButton"] = "Search"
        time.sleep(self.pause)
        _, items = parse_search_results(self.req("POST", SEARCH, form))
        return (items[0]["docket"], items[0]["docket_guid"]) if items and items[0]["docket"] else ("", "")


def pdf_text(url, path, session=None):
    """Download a filing to `path` (plain GET) and return (text, state); the text copy stays beside it."""
    txt = path.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = (session or requests).get(url, headers=UA, timeout=240)
    except requests.RequestException:
        return "", "not read (connection failed)"
    if r.status_code != 200 or r.content[:4] != b"%PDF":
        return "", f"not read (status {r.status_code})"
    path.write_bytes(r.content)
    log_download(path, url, "harvest_psc: Alabama PSC filing")
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    txt.write_text(text, encoding="utf-8")
    log_download(txt, url, "harvest_psc: text of the saved filing")
    return text, "read" if text.strip() else "saved, no text layer"


def build_dockets(pac, items, cache, since, max_docs, max_downloads, max_mb):
    """Group the kept filings by docket, read their pages and files, and return docket records in the shared shape."""
    by_docket = {}
    for it in items[:max_docs]:
        docket, guid = pac.find_docket_of(it["tracking"]) if it["tracking"] else ("", "")
        key = docket or "unfiled-" + it["tracking"]
        d = by_docket.setdefault(key, {"docket": key, "case_id": key, "utility": "", "filed": "", "title": "", "status": "", "terms": [],
                                       "url": (f"{BASE}/PSC/DocketDetailsPage.aspx?DocketId={guid}" if guid else ""), "filings": [], "guid": guid})
        det = parse_document_details(pac.req("GET", f"{BASE}/PSC/PSCDocumentDetailsPage.aspx?DocumentId={it['doc_id']}&Class={it['kind'] or 'Filing'}"))
        time.sleep(pac.pause)
        d["filings"].append({"description": it["title"], "date": it["date"], "url": it["url"], "kind": it["kind"], "state": "listed", "file": "",
                             "filer": det["filer"], "files": det["files"]})
        d["terms"] = sorted(set(d["terms"]) | {t.lower() for t in TERMS if t in it["title"].upper()})
        d["utility"] = d["utility"] or det["filer"][:70]
    for d in by_docket.values():
        if d["guid"]:
            det = parse_docket_details(pac.req("GET", d["url"]))
            d.update({"title": det["description"] or d["title"], "status": det["status"], "filed": det["opened"]})
        d["title"] = d["title"] or (d["filings"][0]["description"] if d["filings"] else "")
        n = 0
        for f in sorted(d["filings"], key=lambda x: x["date"], reverse=True):
            for fl in f.get("files", [])[:2]:
                if n >= max_downloads:
                    break
                name = lib.slug(f"{f['date']}_{fl['name']}") + ".pdf"
                text, state = pdf_text(fl["url"], cache / lib.slug(d["docket"]) / name)
                if text.strip():
                    f["file"] = name.replace(".pdf", ".txt")
                    f["state"] = state
                    f["url"] = fl["url"]
                    n += 1
        d["filings"] = [{k: v for k, v in f.items() if k not in ("files",)} for f in d["filings"]]
        d.pop("guid", None)
    return list(by_docket.values())


def seed_items(pac, since):
    """Every filing of the seed dockets (RSS by docket number)."""
    out = []
    for n in SEEDS:
        out += [dict(x, seed=n) for x in pac.rss(docket=n)]
    return out


# ------------------------------------------------------------------ main ---

PLANT_NOTE = ("Alabama Power, PowerSouth, the Alabama Municipal Electric Authority and the merchant plants are read in the commission's Public "
              "Access system; TVA is not regulated by the commission, so its record is its own environmental review, board and plan pages. A docket "
              "address and a filing address below are citable as they stand; open the filing PDF and cite that.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="1/1/2024", help="m/d/yyyy; filings filed on or after")
    ap.add_argument("--board-since", default="2025-01-01")
    ap.add_argument("--max-docs", type=int, default=150)
    ap.add_argument("--max-downloads", type=int, default=6, help="filing files downloaded per docket")
    ap.add_argument("--max-mb", type=int, default=120)
    ap.add_argument("--no-tva", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and texts, no network")
    a = ap.parse_args()
    cache = docket_cache(a.scope)
    hv = REPO / "batches" / a.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = lib.load_all_plants()
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if a.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, "Alabama PSC dockets and TVA records", saved.get("since", a.since), saved.get("terms") or [], dockets,
                                                    plants, pats, stamp, set(SEEDS), saved.get("harvested"), PLANT_NOTE)
        log(f"{sum(1 for v in by_plant.values() if v)} plants with records; {len(unmatched)} unmatched generation dockets")
        return
    pac = Pac()
    scan, seen = [], set()
    for co in COMPANIES:
        for it in pac.rss(company=co, after=a.since):
            if it["doc_id"] not in seen and is_key_title(it["title"]):
                seen.add(it["doc_id"])
                scan.append(it)
        log(f"{co}: {len(scan)} key filings so far")
    scan += [x for x in seed_items(pac, a.since) if x["doc_id"] not in seen]
    (hv / "psc_index.json").write_text(json.dumps({"harvested": stamp, "since": a.since, "filings": scan}, indent=1), encoding="utf-8")
    dockets = [lib.docket_record(d, cache) for d in build_dockets(pac, sorted(scan, key=lambda x: x["date"], reverse=True), cache, a.since,
                                                                   a.max_docs, a.max_downloads, a.max_mb)]
    for d in dockets:
        d["seed"] = SEEDS.get(d["docket"], "")
    if not a.no_tva:
        tva = load_scope_module("us-tn", "tva_lib", alias="tva_lib_loaded_for_us_al")
        fetch = load_scope_module("us-tn", "harvest_psc", alias="tn_harvest_psc_loaded_for_us_al")
        from fetch import download  # noqa: E402
        reviews, errors = tva.fetch_reviews(get, ("AL",), set(fetch.SEEDS), log)
        for rev in reviews[:40]:
            rec = tva.docket_from_review(rev)
            rec["seed"] = fetch.SEEDS.get(rev["slug"], "")
            rec["location"] = rev.get("location", "")
            rec["filings"] = tva.read_review_documents(rev, cache, 4, log_download, get, download)
            dockets.append(lib.docket_record(rec, cache))
        for m in tva.fetch_board_meetings(get, a.board_since, 6, log)[0]:
            d = tva.board_docket(m, cache, log_download, get, download)
            if d:
                dockets.append(lib.docket_record(d, cache))
        dockets.append(lib.docket_record(fetch.irp_docket(get), cache))
        if errors:
            (hv / "psc_dockets_errors.txt").write_text("\n".join(errors) + "\n", encoding="utf-8")
    by_plant, unmatched = lib.write_psc_outputs(hv, "Alabama PSC dockets and TVA records", a.since, ["alabama psc rss scan", "tva reviews"], dockets, plants,
                                                pats, stamp, set(SEEDS), None, PLANT_NOTE)
    log(f"{len(dockets)} dockets; {sum(1 for v in by_plant.values() if v)} plants with records; {len(unmatched)} unmatched generation dockets")


if __name__ == "__main__":
    main()
