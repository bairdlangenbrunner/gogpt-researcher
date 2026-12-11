"""
Harvest Maine local planning and meeting records before a research sweep (scope us-me).

Towns with a GEM plant or a lead post select board, council and planning board agendas, packets and minutes. A town agenda names data
center projects, generator fleets and plant changes long before a state license exists (the Jay mill data center was in front of the
Jay select board and planning board before DEP had the application). What was found on 2026-12-10:

  1. CivicPlus Agenda Center (the same reader Connecticut, Arkansas and Arizona use): Westbrook (westbrookmaine.gov), Veazie
     (veazie.net), Wiscasset (wiscasset.gov) and Lewiston (lewistonmaine.gov) answer /AgendaCenter with category lists.
  2. Plain document pages: Jay and Rumford (WordPress) and Bucksport and Yarmouth (Revize) post agendas and minutes as links to PDFs
     on a board's page, with the year in the folder or the file name. PAGE_BODIES lists each page; the reader takes every PDF or
     Word link on it.

Steps:
  1. Read each Agenda Center's categories and meetings since --since (default 2024-01-01) and each document page's links.
  2. Download each file, extract the text, keep the sentences that name a GEM plant, a lead (LEAD_TERMS) or power with a size or fuel.
  3. Write batches/us-me/harvest/local_records.json (bodies, records, by_plant, the shape build_state_brief.py reads) and .md.

Bodies no script could list are in NOT_SCRIPTED with what was tried; the sweep name-searches them by hand for the leads in their town.
Offline: `python scopes/us-me/harvest_local.py --match-only` rescans the saved texts, no network.
A full run reads about 200 files and takes about 25 minutes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import unquote, urljoin

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module, scope_work  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-me"
STATE = "Maine"

AGENDA_CENTERS = {
    "westbrook": ("Westbrook city council and boards (Cumberland County: Westbrook Energy Center)", "https://www.westbrookmaine.gov", None),
    "veazie": ("Veazie town council and boards (Penobscot County: Maine Independence, Casco Bay Energy)", "https://www.veazie.net", None),
    "wiscasset": ("Wiscasset select board and boards (Lincoln County: the former Maine Yankee site and gas pipeline leads)", "https://www.wiscasset.gov", None),
    "lewiston": ("Lewiston city council and boards (Androscoggin County: Androscoggin River corridor leads)", "https://www.lewistonmaine.gov", None),
}
# key: (label, [page addresses]). Pages that list agenda, packet and minutes files as plain links.
PAGE_BODIES = {
    "jay": ("Jay select board and planning board (Franklin County: the former Androscoggin mill, JGT2 data center)",
            ["https://www.jay-maine.org/planning-board", "https://www.jay-maine.org/government/planning-board"]),
    "rumford": ("Rumford select board and planning board (Oxford County: Rumford Power, the paper mill)",
                ["https://rumfordme.org/planning-board/"]),
    "bucksport": ("Bucksport town council and planning board (Hancock County: Bucksport Generation, the former mill site)",
                  ["https://www.bucksportmaine.gov/government/boards___committees/planning_board/agendas___minutes.php",
                   "https://www.bucksportmaine.gov/government/town_council/agendas___minutes.php"]),
    "yarmouth": ("Yarmouth planning board (Cumberland County: the Wyman station site)",
                 ["https://yarmouth.me.us/government/boards_and_committees/planning_board/index.php"]),
}
# Bodies no script listed on 2026-12-10. One real attempt each; the sweep name-searches them by hand.
NOT_SCRIPTED = {
    "Bucksport planning board and town council": "the Revize agenda pages load but hold no file links in the saved HTML (the meeting list is drawn by the page's scripts); harvest_local.py lists them as a document page and gets zero rows, so a person or the Chrome step reads the pages",
    "Orrington (the Holtrachem and Penobscot River site) and Baileyville (Woodland Pulp)": "orringtonmaine.org, orringtonmaine.gov and townoforrington.org did not connect from here through curl or the fetch ladder; Baileyville was not probed",
    "Portland, South Portland and Auburn": "portlandmaine.gov loads but its agendas sit on a separate Legistar-style host that was not identified; auburnmaine.gov answers /AgendaCenter 404",
    "Land Use Planning Commission (unorganized territory) and county commissioners": "the LUPC site loads (www.maine.gov/dacf/lupc/) but its project and hearing lists are not scripted; the sweep reads them by name",
}
LEAD_TERMS = re.compile(r"JGT2|Sentinel Data|Pixelle|Androscoggin (?:mill|Energy)|Verso|data cent|hyperscale|bitcoin|crypto|Bloom Energy|fuel cell|"
                        r"natural gas (?:pipeline|plant|turbine)|Maine Yankee|Wyman|combustion turbine|backup generator|NextEra|Calpine|JERA|"
                        r"Summit (?:Utilities|Natural Gas)|Northern Maine Independent|Aroostook", re.I)
KEEP = re.compile(r"agenda|minutes|packet|meeting|planning|council|select ?board|hearing|application|permit|ordinance|staff|memo|"
                  r"jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\\d{1,2}[-_.]\\d{1,2}[-_.](?:20)?\\d\\d", re.I)
DOC_RX = re.compile(r'href="([^"]+\.(?:pdf|docx?))"[^>]*>(.*?)</a>', re.I | re.S)


def log(msg):
    print(msg, flush=True)


def plant_patterns(plants):
    ps = load_scope_module("us-me", "harvest_psc")
    rules = ps.plant_rules(plants)
    return {pid: [r["rx"]] for pid, r in rules.items()}


def doc_date(url, text):
    """A date from the address (wp-content/uploads/2025/10/..., a 2025-10-14 or 10-14-2025 name) or the link text."""
    u = unquote(url)
    m = re.search(r"(20\d\d)[-_](\d{1,2})[-_](\d{1,2})", u) or re.search(r"(\d{1,2})[-_.](\d{1,2})[-_.](20\d\d)", u)
    if m:
        a, b, c = m.groups()
        y, mo, d = (a, b, c) if len(a) == 4 else (c, a, b)
        if 1 <= int(mo) <= 12 and 1 <= int(d) <= 31:
            return f"{y}-{int(mo):02d}-{int(d):02d}"
    m = re.search(r"/uploads/(20\d\d)/(\d\d)/", u)
    if m:
        return f"{m.group(1)}-{m.group(2)}-01"
    m = re.search(r"(20\d\d)", f"{u} {text}")
    return f"{m.group(1)}-01-01" if m else ""


def parse_doc_links(html, base, since, body=""):
    """Every PDF or Word link on a board's page that looks like an agenda, packet, minutes or staff document -> meeting-shaped rows."""
    out, seen = [], set()
    for m in DOC_RX.finditer(html):
        url = urljoin(base, m.group(1).replace(" ", "%20"))
        title = clean_ws(clean(m.group(2))) or unquote(url.rsplit("/", 1)[-1])
        if url in seen or not L.FILE_LINK.search(url + " " + title) or not KEEP.search(unquote(url.rsplit("/", 1)[-1]) + " " + title):
            continue
        d = doc_date(url, title)
        if d and d < since:
            continue
        seen.add(url)
        out.append({"date": d, "title": title[:200], "body": body, "files": [url], "page": base})
    return sorted(out, key=lambda r: r["date"], reverse=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=30, help="meetings read per category or page")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rescan the saved texts and rebuild the files, no network")
    args = ap.parse_args()
    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    pats = plant_patterns(plants)
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = L.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = L.write_local(hv, STATE, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    only = set(args.only.split(",")) if args.only else None
    bodies, records, failed = [], [], []
    for key, (label, base, cats) in AGENDA_CENTERS.items():
        if only and key not in only:
            continue
        meetings, err = L.read_agenda_center(label, base, cats, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = L.scan_meetings(key, label, meetings, cache, pats, LEAD_TERMS, args.max_files * 3)
        b["index"] = base + "/AgendaCenter"
        bodies.append(b)
        records += rs
    for key, (label, pages) in PAGE_BODIES.items():
        if only and key not in only:
            continue
        meetings = []
        for url in pages:
            p = get(url, timeout=180)
            if p.status != "200" or not p.text:
                failed.append(f"{label}: {url} not read (status {p.status})")
                continue
            meetings += parse_doc_links(p.text, url, args.since, key)
        log(f"{key}: {len(meetings)} documents")
        if not meetings:
            continue
        b, rs = L.scan_meetings(key, label, meetings, cache, pats, LEAD_TERMS, args.max_files * 3)
        b["index"] = pages[0]
        bodies.append(b)
        records += rs
    L.write_local(hv, STATE, bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
