"""
Harvest Hawaii county, city and state land use meeting records before a research sweep (scope us-hi).

Hawaii has no state siting board for a gas plant: the Public Utilities Commission approves a utility's project, the Department of
Health permits the air emissions, and the counties decide land use (Honolulu's Department of Planning and Permitting and Planning
Commission, the Maui, Hawaii and Kauai planning commissions, and the State Land Use Commission for conservation and agricultural
district land). A power plant repowering, an LNG plant, a firm renewable site or a data center first shows in a council or
planning commission agenda, a special management area permit or an environmental assessment. Live examples: the Waiau Repower
Project and the JERA Oahu plant proposal (Kalaeloa and Kapolei), Hawaiian Electric's firm renewable projects on Maui and Hawaii
Island, and KIUC's Port Allen site. What was found on 2026-12-10 with no login:

  Index pages (Maui County AgendaCenter and Legistar calendar, Hawaii County council meetings, calendar and council records, Kauai
  County Planning Commission and Council, Honolulu DPP and clerk pages, the State Land Use Commission meetings page and KIUC board
  agendas): each page is fetched through the fetch ladder (mauicounty.gov, hawaiicounty.gov and kauai.gov answer a Cloudflare or
  Akamai block to plain curl and open with the browser fingerprint), then up to six sub-lists it links to, and every link that looks
  like an agenda, packet, minutes or resolution file dated 2024 or later is kept.

Steps:
  1. Read every body's index and keep the agenda, packet, minutes and resolution files.
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-hi/harvest/local_records.md and .json in the shared shape build_state_brief.py reads and list every body no script
     could read.

Offline: `python scopes/us-hi/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-hi/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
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
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-hi"
STATE = "Hawaii"

# key: (label, [index pages]). Pages read on 2026-12-10.
INDEX_PAGES = {
    "maui-county": ("Maui County Council, Planning Commission and boards (Maalaea power station, Maui firm renewable sites, Maui data center leads)", [
        "https://www.mauicounty.gov/AgendaCenter", "https://mauicounty.legistar.com/Calendar.aspx"]),
    "hawaii-county": ("Hawaii County Council and planning (Keahole and Hamakua plants, Hawaii Island firm and renewable sites)", [
        "https://www.hawaiicounty.gov/our-county/council-meetings", "https://www.hawaiicounty.gov/our-county/county-calendar/calendar-meeting-list",
        "https://www.hawaiicounty.gov/our-county/council-records"]),
    "kauai-county": ("Kauai County Planning Commission and Council (Port Allen site, KIUC projects)", [
        "https://www.kauai.gov/Government/Boards-and-Commissions/Planning-Commission", "https://www.kauai.gov/Government/Council"]),
    "honolulu": ("Honolulu City Council, clerk and Department of Planning and Permitting (Kahe, Waiau, Campbell Industrial Park, Kalaeloa, JERA)", [
        "https://www.honolulu.gov/clerk/", "https://www.honolulu.gov/dpp/", "https://hnldoc.ehawaii.gov/hnldoc/"]),
    "state-luc": ("State Land Use Commission meetings (district boundary and special use permit dockets)", ["https://luc.hawaii.gov/meetings/"]),
    "kiuc-board": ("KIUC board of directors agendas and minutes (Port Allen, firm generation and renewable contracts)", ["https://kiuc.coop/meetings-agendasminutes"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried. The sweep name-searches them by hand for
# the plants and leads in their area only.
NOT_SCRIPTED = {
    "Honolulu City Council bills, resolutions and committee reports (hnldoc.ehawaii.gov search)":
        "the home page loads but the document search is a form that posts to a session page; not scripted in Stage A. A person searches it for Kahe, Waiau, Kalaeloa, Kapolei, JERA, data center and generator",
    "Honolulu Planning Commission and Department of Planning and Permitting hearing agendas":
        "honolulu.gov/dpp loads but its agenda archive link was not found in the time allowed; the sweep searches the Planning Commission by name for the leads in Kapolei and Kalaeloa",
    "Hawaii County Planning Commission, Maui Planning Commission and Kauai Planning Commission packets":
        "the pages load through the ladder but the commission packets are behind per-meeting pages; read by name for the leads on each island",
    "Hawaii Office of Planning and Sustainable Development special management area and State Land Use Commission dockets":
        "luc.hawaii.gov meetings page is read; docket files are not listed on it",
}
LEAD_TERMS = re.compile(r"JERA|Kalaeloa|Kapolei|Waiau repower|repowering|Kahe|Campbell Industrial|firm (generation|capacity|renewable)|LNG|"
                        r"liquefied natural gas|hyperscale|data cent(er|re)|Par Hawaii|Aloha Petroleum|Hamakua|Keahole|Maalaea|Port Allen|"
                        r"biodiesel|combustion turbine|battery energy storage", re.I)


def log(msg):
    print(msg, flush=True)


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
        by_plant = lib.write_local_outputs(hv, "Hawaii", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
    for key, (label, urls) in INDEX_PAGES.items():
        if only and key not in only:
            continue
        links, seen = [], set()
        for u in urls:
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
        bodies.append({"id": key, "name": label, "county": "", "reader": "index", "index": urls[0], "listed": len(links), "read": read,
                       "state": f"{len(links)} file links listed since {args.since}, {read} files read"})
    log(f"bodies read: {[b['id'] for b in bodies]}")
    lib.write_local_outputs(hv, "Hawaii", bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


# Hand-checked name patterns (the docket and permit harvesters keep the same list).
PLANT_EXTRA = {
    "L100000409218": [r"campbell industrial"],
    "L100000409220": [r"hamakua energy"],
    "L100000409250": [r"\bkahe\b"],
    "L100000409221": [r"kalaeloa partners|kalaeloa cogen"],
    "L100000409226": [r"keahole"],
    "L100000409206": [r"maalaea|ma[\u02bb\u2018']?alaea"],
    "L100001083293": [r"\bjera\b"],
    "L100001047665": [r"port allen"],
    "L100000409249": [r"\bwaiau\b"],
}


if __name__ == "__main__":
    main()
