"""
Harvest Hawaii Public Utilities Commission (PUC) dockets before a research sweep (scope us-hi).

The commission moved its docket system in 2023 from the old DMS (dms.puc.hawaii.gov, which no longer answers) to CDMS, a
Salesforce site at https://hpuc.my.site.com/cdms/. Hawaii has no state power plant siting board: the PUC approves a utility's
generation projects inside the docket it opens for the project (a competitive bidding docket, an application to build, a
power purchase agreement), so every Hawaiian Electric, Maui Electric, Hawaii Electric Light and Kauai Island Utility
Cooperative (KIUC) generation project has a docket. What was found on 2026-12-10:

  1. Case pages are Lightning pages built in the browser. A plain request returns a shell titled "CDMS"; the fetch ladder's
     real-Chrome rung (scripts/cf_clearance.render) returns the finished page with the docket number, title, type, status,
     filing date and parties. Addresses look like https://hpuc.my.site.com/cdms/s/puc-case/<record id>/pc<number>.
  2. The filings list is the page's Documents tab: the same address with ?tabset-<id>=3 (the id is in the page's own tab
     links). A page of filings is a table with filing number, filed date, title, document type, filer, page count and file
     name. Chrome loads the first rows only (oldest first); newer rows load when the table is scrolled or sorted, which a
     one-shot render cannot do, and the PDFs sit behind a row action menu. Both are listed as human walls in
     scopes/us-hi/coverage.json. The commission's press releases and the utilities' own RFP pages (coverage.json) cover the
     newest events.
  3. Case addresses are found on the commission's own pages (the energy pages, the renewable energy procurement page, the
     integrated grid planning page, news releases): each links the case with its record id. SEEDS below are the cases known on
     2026-12-10, read whether or not the title looks like generation.

Steps:
  1. Collect case addresses from the commission pages and SEEDS (--cases adds more).
  2. Render each case and its Documents tab, keep the docket, title, status, filed date, parties and the filings listed.
  3. Match every docket to the scope's GEM plants and write batches/us-hi/harvest/psc_dockets.json (the shared list shape
     build_state_brief.py reads) and psc_dockets.md.

Offline: `python scopes/us-hi/harvest_psc.py --match-only` rebuilds the json and md from the saved json, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, get, log_download, report_failure  # noqa: E402

SCOPE = "us-hi"
STATE = "Hawaii"
CDMS = "https://hpuc.my.site.com/cdms/s/puc-case/"
PUC_PAGES = [
    "https://puc.hawaii.gov/energy/renewable-energy-procurement/",
    "https://puc.hawaii.gov/energy/integrated-grid-planning-docket-for-hawaiian-electric-2018-0165/",
    "https://puc.hawaii.gov/?p=9891",
    "https://puc.hawaii.gov/energy/",
    "https://puc.hawaii.gov/news/",
]
# Cases known on 2026-12-10 (docket number: why it is read). The address is found on the PUC pages above or given by --cases.
SEEDS = {
    "2025-0211": "Waiau Repowering Project: six simple-cycle combustion turbines, 253 MW, approved by the commission 2026-03-23 (replaces the Waiau steam units W3 to W8)",
    "2017-0352": "Competitive bidding for dispatchable and renewable generation (Stage 3 RFP, including 307 MW of firm capacity on Oahu)",
    "2018-0165": "Integrated grid planning docket for Hawaiian Electric",
    "2024-0258": "Integrated grid planning request for proposals (August 2026 RFP: about 111 MW of firm generation on Oahu and Hawaii Island)",
    "2026-0001": "Commission response of 2026-08-06 to Hawaiian Electric's July 2026 request to open a 500 MW firm generation RFP docket (JERA's Oahu LNG plant proposal)",
}
WANT_TITLE = re.compile(r"generat|power plant|resource plan|integrated|firm|capacity|rfp|request for proposal|competitive bid|power purchase|ppa|"
                        r"interconnect|retire|combustion|turbine|repower|lng|natural gas|fuel|biodiesel|data cent|large load|renewable|energy storage|"
                        r"battery|kahe|waiau|kalaeloa|maalaea|keahole|hamakua|port allen|kauai island utility|jera", re.I)


def log(msg):
    print(msg, flush=True)


# ----------------------------------------------------------------- parsers ---

def case_links(html):
    """CDMS case addresses on a commission page: {url, docket guess from the pc number is not reliable, so only the address}."""
    out, seen = [], set()
    for m in re.finditer(r"https://hpuc\.my\.site\.com/cdms/s/puc-case/([A-Za-z0-9]{15,18})/(pc\d+)", html):
        if m.group(0) not in seen:
            seen.add(m.group(0))
            out.append({"url": m.group(0), "record_id": m.group(1), "pc": m.group(2)})
    return out


def tab_param(html):
    """The query name of the Documents tab (tabset-a3299=3 style), or ''."""
    m = re.search(r'href="\?(tabset-[a-z0-9]+)=3"', html)
    return m.group(1) + "=3" if m else ""


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def parse_case(html):
    """Docket facts of a rendered CDMS case page: docket, title, status, filed, type, utilities and parties."""
    text = clean_ws(clean(re.sub(r"<head>.*?</head>", "", html, flags=re.S)))
    g = lambda rx: (re.search(rx, text) or [None, ""])[1].strip()  # noqa: E731
    title = g(r"\bTitle\s+(.*?)\s+Account Name")
    status = g(r"Public Status Help Public Status\s+(\w+)") or g(r"\bStatus\s+(Open|Closed|Pending)\b")
    utilities = g(r"Utilities Help Utilities\s+(.*?)\s+Originating Account")
    parties = g(r"Organization Name Title Firm\s+(.*?)\s+(?:Party Navigation|About Us)")
    names = sorted(set(re.findall(r"(Hawaiian Electric Company, Inc\.|Hawaii Electric Light Company, Inc\.|Maui Electric Company, Limited|"
                                  r"Kauai Island Utility Cooperative|JERA[A-Za-z ,.]*?(?:LLC|Inc\.)|Division of Consumer Advocacy)", text)))
    return {"docket": g(r"Docket No\s+(\d{4}-\d{4})"), "title": title, "status": status, "type": g(r"Type\s+(Application|Petition|Complaint|Investigation|Other)\b"),
            "filed": us_date(g(r"Filing Date\s+(\d{1,2}/\d{1,2}/\d{4})")), "utility": ", ".join(names), "parties": parties[:400], "utilities": utilities}


def parse_filings(html):
    """Filings in the Documents tab table: number, filed date, title, document type, filer, pages, file name."""
    rows, cur = [], {}
    for lab, val in re.findall(r'data-label="([^"]+)"[^>]*?data-cell-value="([^"]*)"', html):
        if lab == "Filing Number":
            if cur:
                rows.append(cur)
            cur = {"number": val}
        elif cur:
            key = {"Filed Date": "date", "Filing Title": "description", "Document Type": "type", "Filer": "filer", "Page Count": "pages",
                   "Document Name": "file_name"}.get(lab)
            if key:
                cur[key] = clean_ws(val)[:240]
    if cur:
        rows.append(cur)
    for r in rows:
        r["date"] = (r.get("date") or "")[:10]
    return rows


# ------------------------------------------------------------ live readers ---

def render(url):
    """HTML of a Lightning page through Chrome ('' on failure)."""
    try:
        import cf_clearance
        r = cf_clearance.render(url, wait=60)
        return r["html"] if r.get("status") == "200" else ""
    except Exception as e:  # noqa: BLE001
        report_failure(url, "000", f"Chrome render failed: {type(e).__name__}")
        return ""


def discover(extra=()):
    found = {}
    for u in PUC_PAGES:
        page = get(u, timeout=120)
        if page.status == "200" and page.text:
            for c in case_links(page.text):
                found.setdefault(c["url"], c)
    for u in extra:
        found.setdefault(u, {"url": u, "record_id": "", "pc": ""})
    return list(found.values())


def read_case(c, cache):
    html = render(c["url"])
    if not html:
        return None
    base = parse_case(html)
    base["url"] = c["url"]
    tab = tab_param(html)
    filings = []
    if tab:
        h2 = render(f"{c['url']}?{tab}")
        if h2:
            filings = parse_filings(h2)
            p = cache / f"{base['docket'] or c['pc']}_filings.html"
            p.write_text(h2, encoding="utf-8")
            log_download(p, f"{c['url']}?{tab}", "harvest_psc: rendered Documents tab")
    base["filings"] = [{"description": f"{f.get('type', '')}: {f.get('description', '')}"[:200], "date": f.get("date", ""), "filer": f.get("filer", ""),
                        "url": c["url"], "file": "", "state": "listed only (the PDF opens from the row menu in Chrome)", "number": f.get("number", "")} for f in filings]
    return base


def make_record(base):
    return {"docket": base["docket"], "matter_id": base.get("url", "").rsplit("/", 2)[-2], "utility": base.get("utility") or base.get("parties", "")[:80],
            "filed": base["filed"], "title": base["title"], "status": base["status"], "url": base["url"], "terms": ["PUC page link"],
            "seed": SEEDS.get(base["docket"], ""), "filings": base.get("filings", [])}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--cases", default="", help="comma-separated extra CDMS case addresses")
    ap.add_argument("--max-cases", type=int, default=40)
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json, no network")
    args = ap.parse_args()
    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    terms = ["links on the commission's energy pages", "seeds"]
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, "Hawaii Public Utilities Commission", saved.get("since", ""), saved.get("terms") or terms, dockets, plants,
                                                    pats, time.strftime("%Y-%m-%d"), set(SEEDS), saved.get("harvested"), base_note=NOTE)
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return
    cases = discover([u for u in args.cases.split(",") if u])[:args.max_cases]
    log(f"case addresses: {len(cases)}")
    dockets = []
    for c in cases:
        base = read_case(c, cache)
        if not base or not base["docket"]:
            log(f"not read: {c['url']}")
            continue
        if not (WANT_TITLE.search(base["title"]) or base["docket"] in SEEDS):
            continue
        dockets.append(lib.docket_record(make_record(base), cache))
        log(f"{base['docket']}: {base['title'][:90]} ({len(base.get('filings', []))} filings listed)")
    seen = {d["docket"] for d in dockets}
    for sd, why in SEEDS.items():
        if sd not in seen:
            log(f"seed {sd} has no case address yet: {why[:70]}; add it with --cases")
    by_plant, unmatched = lib.write_psc_outputs(hv, "Hawaii Public Utilities Commission", "2017-01-01", terms, dockets, plants, pats,
                                                time.strftime("%Y-%m-%d"), set(SEEDS), base_note=NOTE)
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


NOTE = "Filings listed are the first rows of each Documents tab only (see scopes/us-hi/coverage.json, source puc-cdms)."

# Hand-checked name patterns (a docket title or filing names the plant).
PLANT_EXTRA = {
    "L100000409218": [r"campbell industrial|\bCIP\b"],
    "L100000409220": [r"hamakua"],
    "L100000409250": [r"\bkahe\b"],
    "L100000409221": [r"kalaeloa"],
    "L100000409226": [r"keahole"],
    "L100000409206": [r"maalaea|ma[ʻ‘']?alaea"],
    "L100001083293": [r"jera", r"firm generation rfp"],
    "L100001047665": [r"port allen|kauai island utility|\bkiuc\b"],
    "L100000409249": [r"\bwaiau\b"],
}


if __name__ == "__main__":
    main()
