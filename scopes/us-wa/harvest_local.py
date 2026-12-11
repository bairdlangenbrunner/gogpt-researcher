"""
Harvest Washington county, city and port meeting records before a research sweep (scope us-wa).

Washington has two siting paths below the state. Thermal plants of 350 MW or more (and projects that opt in) go to the Energy
Facility Site Evaluation Council; everything else, including every data center and its backup engine fleet, goes through the city or
county (zoning, conditional or special use permit, SEPA threshold determination, building permit) and then an air permit from Ecology or a
local clean air agency. SEPA determinations name engine fleets and turbines long before an air permit exists. The Quincy and Wenatchee
area data center campuses (Microsoft, Sabey, CyrusOne, Vantage, H5, NTT and others), the gas-fired prime power proposal for the Vantage
campus (VoltaGrid) and the 14-generator Grant PUD site that was cancelled in July 2026 are the live examples. What was found on
2026-12-10, no login:

  CivicPlus Agenda Center and similar index pages (Grant, Yakima, Klickitat and Chelan counties; the cities of Centralia, Richland,
  Wenatchee and the others in INDEX_PAGES): the page is fetched through the fetch ladder, then up to six sub-lists it links to, and every link that
  looks like an agenda, packet, minutes or resolution file dated 2024 or later is kept.
  CivicWeb (Quincy and Pasco): a folder tree at <city>.civicweb.net/filepro/documents/<id>; the folders are walked (year folders newest
  first) and every /document/<id> file labelled Pdf, Agenda, Packet or Minutes is kept.
  Auto bodies (AUTO_HOMES): a city or county home page is searched for its own agenda or minutes link and that page is crawled like an index.

Steps:
  1. Read every body's index and keep the agenda, packet, minutes and resolution files.
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-wa/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body,
     date, kind, title, url, named, leads and sentences, by_plant) and list every body no script could read.

Offline: `python scopes/us-wa/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-wa/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-wa"
STATE = "Washington"

# key: (label, [index pages]). Pages read 2026-12-10.
INDEX_PAGES = {
    "grant-county": ("Grant County commissioners and planning (Quincy area data centers, Grant PUD sites, Goldendale to Quincy gas proposals)",
                     ["https://www.grantcountywa.gov/AgendaCenter"]),
    "douglas-county": ("Douglas County commissioners and planning (East Wenatchee data centers: Sabey, Actapio, Blackrock)",
                       ["https://www.douglascountywa.gov/AgendaCenter", "https://www.douglascountywa.net/AgendaCenter"]),
    "chelan-county": ("Chelan County commissioners (Wenatchee data centers, Chelan PUD)",
                      ["https://www.co.chelan.wa.us/board-of-commissioners/pages/document-and-record-search"]),
    "yakima-county": ("Yakima County commissioners (Yakima Regional Clean Air Agency area, Yakima gas peaker leads)", ["https://www.yakimacounty.us/agendacenter"]),
    "klickitat-county": ("Klickitat County commissioners and planning (Goldendale generating station, data center information page)",
                         ["https://www.klickitatcounty.org/AgendaCenter"]),
    "benton-county": ("Benton County commissioners (Tri-Cities, Hanford area leads, Benton Clean Air Agency)",
                      ["https://www.co.benton.wa.us/government/agendas_minutes/commissioners.php"]),
    "centralia": ("Centralia city council and planning commission (TransAlta Centralia gas conversion)", ["https://www.cityofcentralia.com/AgendaCenter"]),
    "richland": ("Richland city council and planning commission", ["https://www.richlandwa.gov/government/agendas-and-minutes"]),
    "wenatchee": ("Wenatchee city council and planning (Wenatchee data centers: Actapio, Rocky Beach)",
                  ["https://www.wenatcheewa.gov/government/wenatchee-city-council/city-council-agendas-and-minutes"]),
    "pasco-docs": ("Pasco city council agendas and minutes (Tri-Cities data center leads)", ["https://www.pasco-wa.gov/868/City-Council-Meetings-Agendas"]),
}
# CivicWeb folder trees: key: (label, [root folder addresses])
CIVICWEB = {
    "quincy-council": ("Quincy city council (Microsoft, Sabey, CyrusOne, Vantage, H5, NTT data center campuses)", ["https://quincy.civicweb.net/filepro/documents/91"]),
    "quincy-planning": ("Quincy planning commission and planning and development files", ["https://quincy.civicweb.net/filepro/documents/76491"]),
    "pasco-civicweb": ("Pasco city council (CivicWeb)", ["https://pasco.civicweb.net/filepro/documents/"]),
}
# Home pages searched for their own agenda or minutes link (key: (label, home address)).
AUTO_HOMES = {
    "ferndale": ("Ferndale city council (Ferndale generating station, Cherry Point area)", "https://www.cityofferndale.org/"),
    "sumas": ("Sumas city council (Sumas power plant)", "https://www.cityofsumas.com/"),
    "blaine": ("Blaine city council (Whitehorn power station)", "https://www.cityofblaine.com/"),
    "anacortes": ("Anacortes city council (HF Sinclair refinery power station)", "https://www.anacorteswa.gov/"),
    "elma": ("Elma city council (Grays Harbor energy facility)", "https://www.cityofelma.com/"),
    "tukwila": ("Tukwila city council (data centers)", "https://www.tukwilawa.gov/"),
    "quincy-home": ("City of Quincy home page agenda link", "https://www.quincywashington.us/"),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried. The sweep name-searches them by hand for
# the plants and leads in their town only.
NOT_SCRIPTED = {
    "Moses Lake city council and Grant County Port District (Titan, RS Manager, Microsoft sites)":
        "cityofmoseslake.com did not answer the fetch ladder (no reply on three tries), so no agenda archive was found; the sweep searches the city's agendas by hand",
    "East Wenatchee city council (Sabey, Actapio, Blackrock, Charter, T-Mobile and VMware data center sites)":
        "eastwenatchee.org answered with a 114 character stub page and ci.east-wenatchee.wa.us did not resolve; the sweep searches the city's agendas by hand",
    "Franklin County commissioners and planning (Pasco area, Tri-Cities)":
        "the agenda page address on co.franklin.wa.us answered 404 on the fetch ladder and the home page agenda link was not found; not read",
    "Whatcom County council and planning (Ferndale, Encogen, Sumas, Whitehorn, Cherry Point)":
        "not probed in the time allowed; the sweep reads Whatcom County planning notices by hand",
    "Skagit County commissioners (Fredonia, HF Sinclair Anacortes)": "not probed in the time allowed",
    "Pierce County council and planning (Frederickson)": "not probed in the time allowed",
    "Lewis County commissioners (Centralia, Chehalis generation)":
        "lewiscountywa.gov loads but its meeting pages are recordings and legal notices, not agenda files; the crawl found no agenda links",
    "Grays Harbor County commissioners (Grays Harbor energy facility)": "not probed in the time allowed",
    "Cowlitz County commissioners (Mint Farm, Longview)": "not probed in the time allowed",
    "Clark County council and the Port of Vancouver (River Road)": "not probed in the time allowed",
    "Spokane County and city council (Northeast turbine)": "not probed in the time allowed",
    "Grant PUD, Chelan PUD and Douglas PUD commission meetings (utility-owned data center power and generation)":
        "Grant PUD commission packets are posted as PDFs at grantpud.org/block/documents (found by web search); the PUD sites were not crawled; Chelan PUD answered 522 on 2026-12-10",
}
LEAD_TERMS = re.compile(r"VoltaGrid|Volta Grid|prime power|Vantage Data|Sabey|CyrusOne|Cyrus One|H5 Data|Microsoft|NTT ?Data|Intergate|Oath|"
                        r"Quincy data|data center campus|Actapio|Rocky Beach|Titan|RS Manager|Bloom Energy|fuel cell|"
                        r"Centralia (gas|unit|conversion)|TransAlta|bridge fuel|behind-the-meter|hyperscale|Amazon Web|AWS\b|Google|Meta Platforms|"
                        r"backup generator|emergency generator|\d+ (diesel|gas|natural gas)[- ]?(fired )?generators", re.I)


def log(msg):
    print(msg, flush=True)


def civicweb_links(root, since_year=2024, max_depth=3, max_folders=40):
    """/document/<id> files in a CivicWeb folder tree: year folders older than since_year are skipped."""
    out, seen, queue, n = [], set(), [(root, 0)], 0
    while queue and n < max_folders:
        url, depth = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        n += 1
        page = get(url, timeout=120)
        if page.status != "200" or not page.text:
            continue
        for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page.text, re.S):
            label = clean_ws(clean(label))
            full = urljoin(url, href.replace("&amp;", "&"))
            if re.search(r"/document/\d+", full) and re.search(r"pdf|agenda|packet|minutes", label, re.I):
                out.append({"label": label, "url": re.sub(r"\?.*", "", full), "date": lib.link_date(label, "") or civic_date(label)})
            elif re.search(r"/filepro/documents/\d+", full) and depth < max_depth:
                yrs = [int(y) for y in re.findall(r"\b(20[12]\d)\b", label)]
                if yrs and max(yrs) < since_year:
                    continue
                queue.append((full, depth + 1))
    seen_u, uniq = set(), []
    for x in out:
        if x["url"] not in seen_u:
            seen_u.add(x["url"])
            uniq.append(x)
    uniq.sort(key=lambda x: x["date"], reverse=True)
    return uniq


MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def civic_date(label):
    """'Regular Council - 07 Apr 2026 - Minutes - Pdf' -> 2026-04-07."""
    m = re.search(r"(\d{1,2}) ([A-Z][a-z]{2}) (20\d{2})", label or "")
    return f"{m.group(3)}-{MONTHS.get(m.group(2), 1):02d}-{int(m.group(1)):02d}" if m else ""


def agenda_link(home_html, home_url):
    """The first link on a home page that leads to agendas or minutes (same host), or ''."""
    best = ""
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', home_html or "", re.S):
        text = clean_ws(clean(label)) + " " + href
        if re.search(r"agenda|minutes|council meeting|meeting archive", text, re.I) and not re.search(r"\.pdf($|\?)|facebook|youtube|calendar\.aspx", href, re.I):
            url = urljoin(home_url, href.replace("&amp;", "&"))
            if url.split("/")[2] == home_url.split("/")[2]:
                if re.search(r"agenda", text, re.I):
                    return url
                best = best or url
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=30, help="files read per body")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Washington", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
    work = []
    for key, (label, urls) in INDEX_PAGES.items():
        work.append((key, label, urls, "index"))
    for key, (label, roots) in CIVICWEB.items():
        work.append((key, label, roots, "civicweb"))
    for key, (label, home) in AUTO_HOMES.items():
        work.append((key, label, [home], "auto"))
    for key, label, urls, kind in work:
        if only and key not in only:
            continue
        links, seen = [], set()
        for u in urls:
            if kind == "civicweb":
                got, err = civicweb_links(u, year), ""
                if not got:
                    err = f"CivicWeb folder {u} listed no files"
            elif kind == "auto":
                home = get(u, timeout=120)
                target = agenda_link(home.text, u) if home.status == "200" else ""
                if not target:
                    got, err = [], f"home page {u} not read or names no agenda link (status {home.status})"
                else:
                    got, err = lib.crawl_index(get, target, year)
                    urls = [target]
            else:
                got, err = lib.crawl_index(get, u, year)
            if err:
                failed.append(f"{label}: {err}")
            for x in got:
                if x["url"] not in seen:
                    seen.add(x["url"])
                    links.append(x)
        log(f"{key}: {len(links)} file links")
        read = 0
        for ln in links[:args.max_files]:
            text, state = lib.read_file(get, log_download, ln["url"], cache)
            if text.strip():
                read += 1
                rec = lib.make_record(key, ln.get("date", ""), ln["label"], ln["url"], text, state, pats, LEAD_TERMS)
                if rec["sentences"]:
                    records.append(rec)
        bodies.append({"id": key, "name": label, "county": "", "reader": kind, "index": urls[0], "listed": len(links), "read": read,
                       "state": f"{len(links)} file links listed since {args.since}, {read} files read"})
    log(f"bodies read: {[b['id'] for b in bodies]}")
    lib.write_local_outputs(hv, "Washington", bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


# Hand-checked name patterns (the automatic pattern is the plant name without generic words).
PLANT_EXTRA = {
    "L100000104247": [r"centralia (power|steam|coal|unit|gas|generat)|transalta"],
    "L100000402185": [r"chehalis gener|chehalis power"],
    "L100000402239": [r"encogen"],
    "L100000402240": [r"ferndale (gener|power|plant)"],
    "L100000401559": [r"frederickson (power|1\b)"],
    "L100000402241": [r"frederickson (gener|peak|plant|unit)"],
    "L100000402242": [r"fredonia"],
    "L100000402243": [r"goldendale (gener|energy center|power|station)"],
    "L100000402022": [r"grays harbor (energy|gener|power)"],
    "L100001047723": [r"puget sound refin|anacortes refin"],
    "L100000402244": [r"mint farm"],
    "L100000401735": [r"northeast (combust|turbine|ct\b|gener)|\bnect\b"],
    "L100000402237": [r"river road"],
    "L100000402245": [r"sumas (power|energy|cogen|gener)|sumas plant"],
    "L100000402246": [r"whitehorn"],
}


if __name__ == "__main__":
    main()
