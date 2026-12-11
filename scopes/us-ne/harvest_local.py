"""
Harvest Nebraska utility board and local government records before a sweep (scope us-ne).

Nebraska generation is public power, so the board packets and minutes of the utilities are the primary local records: the Omaha
Public Power District (OPPD), the Nebraska Public Power District (NPPD), the Lincoln Electric System (LES) and NMPP Energy (the
Municipal Energy Agency of Nebraska, MEAN). City and county bodies add the land use, tax and development records for data
center and gas sites. Nothing needs a sign-in (probed 2026-12-10). The harvester reads every posted agenda, packet, resolution and
minutes file since --since (default 2024-01-01) and keeps the sentences that name a GEM plant, a lead or a power or data center project.

Routes:

  agenda_center  A CivicPlus Agenda Center (Sarpy County, Papillion, Fremont, Hastings): UpdateCategoryList per category and year.
  linkpage       An index page whose links are the agenda, packet, resolution and minutes files (OPPD's four board and committee
                 pages, LES's board page with its monthly board items, NMPP Energy's board meetings page, Grand Island's Granicus archive). A "wrapped" address such as /index.php/https://www.nmppenergy.org/... is unwrapped.
  subpages       An index page whose links are month pages that hold the files (NPPD's monthly board presentations: one page per
                 month, files on docs.nppd.com/FileDownload.aspx). The newest --max-files month pages are read.

Bodies no script could list are named in NOT_SCRIPTED with what was tried (the sweep name-searches them by hand for the leads in
their county). Scanned documents are read by the fetch ladder's OCR. Documents are saved under scopes/us-ne/work/local/ (not
committed) and logged with log_download.

Output, in batches/us-ne/harvest/: local_records.json and local_records.md (same contract as Arizona, Virginia and West Virginia).

Usage (from the repo root):
    python scopes/us-ne/harvest_local.py                              # every body since 2024
    python scopes/us-ne/harvest_local.py --only oppd-board,nppd-board --max-files 6
    python scopes/us-ne/harvest_local.py --match-only                 # rebuild from the saved json and saved texts, no network
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import unquote, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, clean, clean_ws, get, log_download, report_failure, sentences  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

SCOPE = "us-ne"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

AGENDA_CENTERS = {
    "sarpy-county": ("Sarpy County board and planning commission (Turtle Creek, Sarpy County power station, Meta, Google Papillion)", "https://www.sarpy.gov"),
    "papillion": ("City of Papillion council and planning commission (Meta and Google data center campuses)", "https://www.papillion.org"),
    "fremont": ("City of Fremont council and utilities (Lon Wright Power Plant)", "https://www.fremontne.gov"),
    "hastings": ("City of Hastings council and utilities (Whelan Energy Center, Hastings Utilities)", "https://www.cityofhastings.org"),
}
AC_BODY_RX = re.compile(r"city council|county board|planning commission|zoning|utilit|board of adjustment|redevelopment|board of public works", re.I)
# key: (label, index address, route, options)
INDEX_PAGES = {
    "oppd-board": ("OPPD board meeting agendas and materials (resolutions, President's report)", "https://www.oppd.com/about/leadership/board-meeting-agenda-material/", "linkpage"),
    "oppd-board-minutes": ("OPPD board meeting schedule and minutes", "https://www.oppd.com/about/leadership/board-meeting-schedule-minutes/", "linkpage"),
    "oppd-committee": ("OPPD committee meeting packages (New Generation and Transmission Update, Integrated System Plan updates)", "https://www.oppd.com/about/leadership/committee-meeting-agendas/", "linkpage"),
    "oppd-committee-minutes": ("OPPD committee meeting schedule and minutes", "https://www.oppd.com/about/leadership/committee-meeting-schedule-minutes/", "linkpage"),
    "oppd-workshops": ("OPPD board workshops (Integrated System Plan)", "https://www.oppd.com/about/leadership/board-workshops/", "linkpage"),
    "nppd-board": ("NPPD monthly board presentations (Princeton Road Station, Beatrice, new generation updates)", "https://www.nppd.com/monthly-board-presentations", "subpages"),
    "nppd-legal-notice": ("NPPD board legal notice and agenda", "https://www.nppd.com/board-legal-notice", "linkpage"),
    "les-board": ("LES Administrative Board minutes and board items (Terry Bundy, resource planning)", "https://www.les.com/company/board", "linkpage"),
    "nmpp-board": ("NMPP Energy and MEAN board and committee meetings (2027 integrated resource plan)", "https://www.nmppenergy.org/about/board-meetings", "linkpage"),
    "grand-island-council": ("City of Grand Island council agenda packets (Platte, C W Burdick, Whelan)", "https://grand-island.granicus.com/ViewPublisher.php?view_id=6", "linkpage"),
}
SUBPAGE_RX = {"nppd-board": re.compile(r"/monthly-board-presentations/[a-z]+-\d{4}", re.I)}
# Bodies no script could list on 2026-12-10, with what was tried. The sweep name-searches them by hand for the leads in their county.
NOT_SCRIPTED = {
    "Omaha City Council and Planning Board (omaha.legistar.com)":
        "the Legistar web API answered Access Denied to curl and to the Chrome step on 2026-12-10, and the Chrome load of Calendar.aspx returned a stub page ('Invalid parameters')",
    "Lincoln City Council and Planning Commission (lincoln.legistar.com)":
        "same Legistar answers as Omaha on 2026-12-10; the city's own site lincoln.ne.gov lists no agenda archive a script could walk",
    "Douglas County board, Cass County board, Lancaster County board, Gage County board and Nebraska City council":
        "douglascounty-ne.gov answered a 2.7 KB stub, cassne.gov and cityofnebraskacity.com did not connect, and lancaster.ne.gov and gagecountyne.gov open but no agenda list was found in the time allowed",
    "Bellevue, La Vista and Gretna councils and planning commissions":
        "bellevue.net, cityoflavista.org and gretnane.org open but no agenda archive was found in the time allowed",
}
BUDGET = 900   # seconds a body may spend reading files in one run; a rerun skips files already saved
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|hyperscale|crypto|bitcoin|backup generator|on-?site generation|energy center|"
                         r"large load|behind[- ]the[- ]meter|peaker|reciprocating|combustion|integrated (system|resource) plan|resource adequacy", re.I)
LEAD_TERMS = re.compile(r"Princeton Road|Beatrice Power|Olive Creek|Cass County (Balancing|Station|Power)|Turtle Creek|Standing Bear|Terry Bundy|"
                        r"North Omaha|Nebraska City Station|Sheldon Station|Gerald Gentleman|Whelan|Platte Generating|Burdick|Lon Wright|"
                        r"Tenaska|Tallgrass|Meta (Platforms|data)|Facebook|Google (data|LLC)|Papillion data|Sarpy data|Microsoft data|Amazon Web|"
                        r"Switch|QTS|Aligned|Prime Data|Gage County data|Hallam|Rokeby|ERAS-2025|GEN-20\d\d-\d+|PRB-\d{4}", re.I)
FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|\.pdf|\.docx|FileDownload|/media/|public-files|private-files|board", re.I)
FILE_URL = re.compile(r"\.pdf|\.docx|FileDownload|/media/\d+|public-files|private-files|ViewFile|DocumentCenter", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


# --------------------------------------------------------------- parsers ---

def unwrap(url):
    """NMPP Energy wraps some files as /index.php/https://www.nmppenergy.org/...: return the inner address."""
    u = unquote(url)
    m = re.search(r"/index\.php/(https?://.+)$", u)
    return m.group(1) if m else url


def parse_links(page_html, base, min_year=2024):
    """File links on an index page that look like a meeting record dated min_year or later."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', page_html or "", re.S | re.I):
        text = clean_ws(clean(label))
        url = unwrap(urljoin(base, html.unescape(href)))
        blob = text + " " + url
        if not url.startswith("http") or url in seen or not FILE_URL.search(url):
            continue
        if not FILE_LINK.search(blob):
            continue
        years = [int(y) for y in re.findall(r"(20[12]\d)", blob)]
        if years and max(years) < min_year:
            continue
        seen.add(url)
        out.append({"label": text[:140], "url": url})
    return out


def parse_subpages(page_html, base, rx):
    """Month pages linked from an index page (NPPD), newest first by the year and month in the address."""
    months = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
    out, seen = [], set()
    for href in re.findall(r'<a [^>]*href="([^"#]+)"', page_html or ""):
        u = urljoin(base, html.unescape(href))
        if rx.search(u) and u not in seen:
            seen.add(u)
            m = re.search(r"/([a-z]+)-(\d{4})", u)
            key = (int(m.group(2)), months.index(m.group(1)) if m and m.group(1) in months else 0) if m else (0, 0)
            out.append((key, u))
    return [u for _k, u in sorted(out, reverse=True)]


def parse_agenda_center(page_html, base, since, body=""):
    """Rows of a CivicPlus Agenda Center page: date, label and the PDF, packet and minutes addresses of each meeting."""
    out = []
    for m in re.finditer(r'<tr[^>]*class="catAgendaRow"[^>]*>(.*?)</tr>', page_html or "", re.S):
        row = m.group(1)
        link = re.search(r'href="(/AgendaCenter/ViewFile/Agenda/_(\d{2})(\d{2})(\d{4})-(\d+))"[^>]*>(.*?)</a>', row, re.S)
        if not link:
            continue
        href, mm, dd, yy, _id, label = link.groups()
        date = f"{yy}-{mm}-{dd}"
        if date < since:
            continue
        files = [urljoin(base, href)]
        mins = re.search(r'href="(/AgendaCenter/ViewFile/Minutes/[^"]+)"', row)
        if mins:
            files.append(urljoin(base, mins.group(1)))
        out.append({"date": date, "title": clean_ws(clean(label))[:200], "body": body, "files": files, "page": urljoin(base, "/AgendaCenter")})
    return out


def parse_agenda_center_cats(page_html):
    """{category id: name} of an Agenda Center page (each category is an h2 followed by its category-panel-<id>)."""
    cats = {}
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", page_html or "", re.S):
        near = re.search(r"category-panel-(\d+)", page_html[m.end(): m.end() + 8000])
        name = clean_ws(clean(m.group(1)))
        if near and name and name not in ("Tools", "Loading") and not name.startswith("Search Agendas"):
            cats.setdefault(int(near.group(1)), name)
    return cats


# ----------------------------------------------------------------- reads ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def docx_text(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
    except (zipfile.BadZipFile, KeyError):
        return ""
    return clean(re.sub(r"</w:p>", ". ", xml))


def read_file(url, folder):
    """Download one file into the cache, return (text, state)."""
    path = folder / (slug(url.split("://")[-1]) + ".pdf")
    txt = path.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    ok = False
    for i in range(3):
        try:
            r = requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=90)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_local: meeting record PDF")
                ok = True
                break
            if r.status_code == 200 and r.content[:2] == b"PK":
                text = docx_text(r.content)
                txt.write_text(text, encoding="utf-8")
                log_download(txt, url, "harvest_local: text of a Word record")
                return text, "read" if text.strip() else "saved, no text"
            if r.status_code in (200, 403, 404):
                break   # an HTML page or a block: the fetch ladder below reads it
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    if not ok:
        page = get(url, timeout=120)
        if page.status == "200" and (page.text or "").strip():
            txt.write_text(clean(page.text) if "<html" in page.text[:500].lower() else page.text, encoding="utf-8")
            log_download(txt, url, "harvest_local: record read through the fetch ladder")
            return txt.read_text(encoding="utf-8"), "read through the fetch ladder"
        report_failure(url, page.status, "local record read failed")
        return "", "not read after three tries and the fetch ladder"
    text = pdf_text(path)
    txt.write_text(text, encoding="utf-8")
    log_download(txt, url, "harvest_local: text of the saved PDF")
    return text, "read" if text.strip() else "saved, no text layer"


def read_agenda_center(key, since, max_files):
    label, base = AGENDA_CENTERS[key]
    page = get(base + "/AgendaCenter", timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: Agenda Center not read (status {page.status})"
    cats = {k: v for k, v in parse_agenda_center_cats(page.text).items() if AC_BODY_RX.search(v)}
    if not cats:
        return None, f"{label}: the Agenda Center at {base}/AgendaCenter lists no council, board or planning category (county board agendas are posted elsewhere)"
    rows = []
    for cid, name in cats.items():
        for year in range(int(since[:4]), time.localtime().tm_year + 1):
            url = f"{base}/AgendaCenter/UpdateCategoryList?year={year}&catID={cid}&startDate=&endDate=&term=&prevVersionScreen=false"
            r = get(url, timeout=180)
            if r.status == "200" and r.text:
                rows += parse_agenda_center(r.text, base, since, name)
    seen, out = set(), []
    for r in sorted(rows, key=lambda x: x["date"], reverse=True):
        if r["files"][0] not in seen:
            seen.add(r["files"][0])
            out.append(r)
    return out[:max_files * max(1, len(cats))], ""


def read_index(key, since, max_files):
    """(meetings, error) for a linkpage or subpages index."""
    label, url, route = INDEX_PAGES[key][:3]
    page = get(url, timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: index page {url} not read (status {page.status})"
    links = parse_links(page.text, url, int(since[:4]))
    if route == "subpages":
        for sub in parse_subpages(page.text, url, SUBPAGE_RX[key])[:max_files]:
            sp = get(sub, timeout=180)
            if sp.status == "200" and sp.text:
                links += [{**ln, "label": f"{sub.rsplit('/', 1)[-1]}: {ln['label']}"} for ln in parse_links(sp.text, sub, int(since[:4]))]
    seen, out = set(), []
    for ln in links:
        if ln["url"] not in seen:
            seen.add(ln["url"])
            out.append({"date": "", "title": ln["label"], "body": label, "files": [ln["url"]], "page": url})
    return out, ""


# -------------------------------------------------------------- findings ---

def plant_patterns():
    """{plant_id: [regex]} for the scope's named GEM plants (the Power Review Board harvester's list)."""
    return dict(load_scope_module(SCOPE, "harvest_psc").PSC_KNOWN)


def load_plants():
    plants, seen = [], set()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Nebraska" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "county": r.get("Local area (taluk, county)") or ""})
    return plants


def kind_of(label, url=""):
    blob = f"{label} {url}".lower()
    for k in ("minutes", "packet", "agenda", "resolution", "ordinance", "staff report", "update", "plan"):
        if k in blob:
            return k
    return "record"


def findings(text, pats, county_plants=()):
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text or "")):
        if len(s) < 25 or len(s) > 500:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for m in LEAD_TERMS.finditer(s):
            leads.add(m.group(0))
            hit = True
        if (hit or (POWER_TERMS.search(s) and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant|crypto|combustion|reciprocating", s, re.I))) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep else [], "sentences": keep[:12]}


def make_record(body, date, title, url, text, state, pats):
    r = {"body": body, "date": date, "kind": kind_of(title, url), "title": title[:200], "url": url, "state": state}
    r.update(findings(text, pats))
    return r


def cached_text(cache, url):
    t = (cache / (slug(url.split("://")[-1]) + ".pdf")).with_suffix(".txt")
    return t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""


def from_saved(saved, cache, pats):
    """The saved local_records.json (bodies list, records) with each record's findings rescanned from the saved text."""
    bodies, records = saved.get("bodies") or [], saved.get("records") or []
    for r in records:
        text = cached_text(cache, r["url"]) or " ".join(r.get("sentences") or [])
        r.update(findings(text, pats))
    return bodies, [r for r in records if r["sentences"]]


def write_outputs(hv, bodies, records, plants, since, failed, stamp):
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant.setdefault(pid, []).append(i)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "bodies": bodies, "records": records, "by_plant": by_plant,
            "not_read": failed, "not_scripted": NOT_SCRIPTED, "not_posted": [{"name": k, "why": v} for k, v in NOT_SCRIPTED.items()]}
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "local_records.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        L += [f"  - \"{x[:300]}\"" for x in r["sentences"][:5]]
        return L

    L = [f"# Nebraska local records, {stamp}", "",
         f"Records filed since {since}. Every file address below is citable as it stands. A record is a lead: open it and cite it there.",
         "", "## Bodies read", ""]
    L += [f"- {b['name']}: {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for pid, idx in by_plant.items():
        if idx:
            L += [f"### {names.get(pid, pid)} ({pid})", ""]
            for i in idx:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions", ""]
    for r in records:
        if not r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Not read by a script", ""] + [f"- {x}" for x in failed] + [f"- {k}: {v}" for k, v in NOT_SCRIPTED.items()]
    (hv / "local_records.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant


def scan_meetings(key, label, meetings, cache, pats, max_files):
    records, read, t0 = [], 0, time.time()
    for mt in meetings[:max_files]:
        if time.time() - t0 > BUDGET:
            log(f"{key}: time budget of {BUDGET}s used, rest left for a rerun (the saved texts are kept)")
            break
        for u in mt["files"][:2]:
            text, state = read_file(u, cache)
            read += 1 if text.strip() else 0
            if text.strip():
                records.append(make_record(key, mt["date"], mt["title"] or mt["body"], u, text, state, pats))
    body = {"id": key, "name": label, "county": "", "reader": "meetings", "index": "", "listed": len(meetings), "read": read,
            "state": f"{len(meetings)} files or meetings listed since the start date, {read} read"}
    return body, [r for r in records if r["sentences"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=40, help="meetings (or index files) read per body")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and saved texts, no network")
    ap.add_argument("--dry-run", action="store_true", help="list what each body offers, read nothing")
    args = ap.parse_args()

    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    only = set(args.only.split(",")) if args.only else None
    plants, pats = load_plants(), plant_patterns()
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = from_saved(saved, cache, pats)
        by_plant = write_outputs(hv, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    for key, (label, _base) in AGENDA_CENTERS.items():
        if only and key not in only:
            continue
        meetings, err = read_agenda_center(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        if args.dry_run:
            continue
        b, rs = scan_meetings(key, label, meetings, cache, pats, args.max_files * 3)
        bodies.append(b)
        records += rs
    for key, (label, url, _route) in INDEX_PAGES.items():
        if only and key not in only:
            continue
        meetings, err = read_index(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} files")
        if args.dry_run:
            continue
        b, rs = scan_meetings(key, label, meetings, cache, pats, args.max_files * 4)
        b["index"] = url
        bodies.append(b)
        records += rs
    if args.dry_run:
        return
    log(f"bodies read: {sorted(b['id'] for b in bodies)}")
    write_outputs(hv, bodies, records, plants, args.since, failed, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
