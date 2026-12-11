"""
Harvest North Carolina county and city meeting records before a research sweep (scope us-nc).

North Carolina has no state siting board for a plant under 300 MW outside the Utilities Commission certificate, and a data center
generator fleet shows first in a county or town planning board, commissioners' or council agenda and only later in an air permit. What
was found on 2026-12-10, with no login. Five kinds of meeting system carry the bodies below:

  CivicClerk   https://<tenant>.api.civicclerk.com/v1/Events (OData JSON with published agenda, packet and minutes files, each at
               /v1/Meetings/GetMeetingFileStream(fileId=N,plainText=false)). Tenants that answer: rowancountync, davieconc, brunswickconc,
               caldwellconc, cumberlandconc, lenoirnc.
  Legistar     https://webapi.legistar.com/v1/<client>/events (Akamai refuses plain curl; fetch.py's ladder reads it). Clients that answer:
               gaston and wake; the files are at <client>.legistar1.com.
  Laserfiche   Person County's WebLink repository (laserfiche.personcountync.gov, repo PersonCounty): folders for the Board of Commissioners,
               Planning Board and Board of Adjustment, listed through FolderListingService.aspx/GetFolderListing2.
  Index pages  CivicPlus agenda centers and county pages (Richmond, Lincoln, Davidson, Kings Mountain, Tarboro, Edgecombe, Rockingham): the page
               is fetched through the fetch ladder, then up to six sub-lists it links to, and every link that looks like an agenda, packet,
               minutes or resolution file dated 2025 or later is kept.
  Not scripted listed in NOT_SCRIPTED with what was tried.

Steps:
  1. Read every body's list of agenda, packet and minutes files since --since.
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or data
     center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-nc/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body, date,
     kind, title, url, named, leads and sentences, by_plant) and list every body no script could read.

Offline: `python scopes/us-nc/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-nc/work/local/, with no network.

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
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import nc_lib as nc  # noqa: E402
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-nc"
STATE = "North Carolina"

CIVICCLERK = {
    "rowan": ("Rowan County commissioners (Buck, Rowan power station, Duke Energy at Dukeville Road)", "rowancountync"),
    "davie": ("Davie County commissioners and planning board (Davie-Davidson combined cycle project)", "davieconc"),
    "brunswick": ("Brunswick County commissioners and planning board (Archer Daniels Midland Southport, Brunswick nuclear)", "brunswickconc"),
    "caldwell": ("Caldwell County commissioners and planning board (Google Lenoir data center)", "caldwellconc"),
    "lenoir": ("City of Lenoir council and planning board (Google Lenoir data center, Tapaha Dynamics)", "lenoirnc"),
    "cumberland": ("Cumberland County commissioners and planning board (Fayetteville NetZero data center, Butler-Warner)", "cumberlandconc"),
}
LEGISTAR = {
    "gaston": ("Gaston County commissioners and planning board (Gastonia Energy Center, Vitis, Allen)", "gaston"),
    "wake": ("Wake County commissioners and planning board (New Hill Digital Campus, Natelli, Harris)", "wake"),
}
PERSON = ("Person County commissioners, planning board and board of adjustment, Laserfiche WebLink (Roxboro, Mayo, Moriah Energy Center)",
          "https://laserfiche.personcountync.gov/WebLink/", "PersonCounty",
          {"Board of Commissioners": 37783, "Planning Board": 37113, "Board of Adjustment": 37098, "Economic Development Commission": 37102})
# key: (label, [index pages]). Pages probed on 2026-12-10.
INDEX_PAGES = {
    "richmond": ("Richmond County commissioners and planning board (Sherwood Smith, Hamlet, Amazon Energy Way Tech Campus)", ["https://www.richmondnc.com/AgendaCenter"]),
    "lincoln": ("Lincoln County commissioners and planning board (Lincoln Combustion)", ["https://www.lincolncounty.org/agendacenter"]),
    "davidson": ("Davidson County commissioners and planning board (Davie-Davidson, Lexington)", ["https://www.co.davidson.nc.us/AgendaCenter"]),
    "kings-mountain": ("City of Kings Mountain council and planning board (T5 data center, Kings Mountain energy center)", ["https://www.cityofkm.com/AgendaCenter"]),
    "tarboro": ("Town of Tarboro council and planning board (Tarboro NetZero data center, the Edgecombe court appeal)",
                ["https://www.tarboro-nc.com/departments/administration/council_agendas___minutes.php"]),
    "edgecombe": ("Edgecombe County commissioners and planning board (Tarboro and Kingsboro NetZero data centers)",
                  ["https://www.edgecombecountync.gov/residents/agendas.php"]),
    "rockingham": ("Rockingham County commissioners and planning board (Belews Creek, Reidsville, Dan River, Rockingham County CT)",
                   ["https://www.rockinghamcountync.gov/21303/Meetings-and-Agendas"]),
    "fayetteville": ("City of Fayetteville council (Fayetteville NetZero, PWC Butler-Warner)", ["https://www.fayettevillenc.gov/City-Council/Agendas-and-Minutes"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried. The sweep name-searches them by hand for the
# plants and leads in their town only.
NOT_SCRIPTED = {
    "Catawba County commissioners and planning board, Maiden, Conover, Newton and Terrell (Marshall, Apple, Microsoft data centers)":
        "catawbacountync.gov has no agenda list link on its board page (31 KB page, two links to code and a county guide); catawbacountync.civicweb.net does not resolve, "
        "the CivicClerk tenant catawbacountync answers 404, the Legistar client is not found. Routes tried: fetch ladder, CivicClerk and Legistar tenant guesses, agenda center search.",
    "Cleveland County commissioners (Rogers, Kings Mountain, Cleveland County generating facility)":
        "clevelandcounty.com agendas___minutes.php answers 404 and the board page lists a schedule PDF and YouTube recordings only; no CivicClerk or Legistar tenant found",
    "City of Gastonia council and planning board (Gastonia Energy Center, Vitis)":
        "cityofgastonia.com has no agenda link on its home page; gastonia.legistar.com and fayetteville legistar clients are refused by the API host; the county's Legistar covers the county only",
    "Town of Hamlet council and Anson County commissioners (Duke Energy Energy Way, Blewett, Anson plants)": "no agenda system found on the town or county home pages in the time allowed",
    "Halifax County and Roanoke Rapids (Rosemary Power Station)": "not probed",
    "Greenville Utilities Commission and the City of Greenville": "guc.com loads; its board packets were not scripted",
    "New Hanover County and Wilmington (L V Sutton)": "not probed",
    "Wayne County and Goldsboro (Lee, Wayne County power station)": "not probed",
}
LEAD_TERMS = re.compile(r"data cent|datacenter|hyperscale|backup generat|natural gas|combustion turbine|combined[- ]cycle|NetZero|Energy Storage Solutions|"
                        r"Natelli|Vitis|Tapaha|Compass Datacenters|CyrusOne|QTS|T5 Data|Apple\b|Microsoft|Amazon Data|Google|Meta\b|Duke Energy|NCEMC|"
                        r"peaker|megawatt|\bMW\b|Bloom|fuel cell|bitcoin|crypto|large load|substation", re.I)
POWER_ONLY = re.compile(r"data cent|datacenter|hyperscale|backup generat|natural gas|combustion turbine|combined[- ]cycle|NetZero|Vitis|Tapaha|"
                        r"Compass Datacenters|CyrusOne|QTS|T5 Data|Amazon Data|peaker|megawatt|bitcoin|crypto|large load|Bloom|fuel cell", re.I)


def log(msg):
    print(msg, flush=True)


def read_one(link, cache, lf=None):
    """(text, state) of one file; a Laserfiche file goes through the session client, the rest through the shared reader."""
    if lf and link.get("entry_id"):
        folder = cache
        folder.mkdir(parents=True, exist_ok=True)
        pdf = folder / (lib.slug(f"{lf.base.split('//')[1].split('/')[0]}_{link['entry_id']}") + ".pdf")
        txt = pdf.with_suffix(".txt")
        if txt.exists():
            return txt.read_text(encoding="utf-8", errors="replace"), "read"
        if lf.download(link["entry_id"], pdf, route="harvest_local: Laserfiche meeting record"):
            text = lib.pdf_text(pdf)
            txt.write_text(text, encoding="utf-8")
            log_download(txt, link["url"], "harvest_local: text of the saved PDF")
            return text, "read" if text.strip() else "saved, no text layer"
        return "", "not downloaded"
    return lib.read_file(get, log_download, link["url"], cache)


def body_links(key, since):
    """(links, error, body dict parts) for one body key."""
    if key in CIVICCLERK:
        label, tenant = CIVICCLERK[key]
        ev = nc.civicclerk_events(tenant, since)
        if ev is None:
            return [], f"{label}: CivicClerk events not read after three tries", {"label": label, "reader": "civicclerk", "index": f"https://{tenant}.api.civicclerk.com/v1/Events"}
        return nc.civicclerk_files(tenant, ev), "", {"label": label, "reader": "civicclerk", "index": f"https://{tenant}.portal.civicclerk.com/"}
    if key in LEGISTAR:
        label, client = LEGISTAR[key]
        ev = nc.legistar_events(client, since)
        if ev is None:
            return [], f"{label}: Legistar events not read", {"label": label, "reader": "legistar", "index": f"https://{client}.legistar.com/Calendar.aspx"}
        return nc.legistar_files(ev), "", {"label": label, "reader": "legistar", "index": f"https://{client}.legistar.com/Calendar.aspx"}
    label, urls = INDEX_PAGES[key]
    year = int(since[:4])
    links, seen, errs = [], set(), []
    for u in urls:
        got, err = lib.crawl_index(get, u, year)
        if err:
            errs.append(f"{label}: {err}")
        for x in got:
            if x["url"] not in seen:
                seen.add(x["url"])
                links.append(x)
    return links, "; ".join(errs), {"label": label, "reader": "index", "index": urls[0]}


def person_links(lf, since):
    out = []
    for folder, fid in PERSON[3].items():
        for d in lf.walk(fid, depth=2):
            blob = f"{d['path']} {d['name']}"
            years = [int(y) for y in re.findall(r"(20[12]\d)", blob)]
            if years and max(years) < int(since[:4]):
                continue
            out.append({"label": f"{folder} {d['path'].strip('/')} {d['name']}"[:140], "url": lf.file_url(d["entry_id"]), "entry_id": d["entry_id"],
                        "date": lib.link_date(d["name"], ""), "kind": lib.kind_of(d["name"], d["path"])})
    out.sort(key=lambda x: x["date"], reverse=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2025-01-01")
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
        by_plant = lib.write_local_outputs(hv, "North Carolina", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    keys = list(CIVICCLERK) + list(LEGISTAR) + list(INDEX_PAGES) + ["person"]
    for key in keys:
        if only and key not in only:
            continue
        lf = None
        if key == "person":
            lf = nc.Laserfiche(PERSON[1], PERSON[2])
            links, err, part = person_links(lf, args.since), "", {"label": PERSON[0], "reader": "laserfiche", "index": PERSON[1] + "Browse.aspx?id=37096&dbid=0&repo=PersonCounty"}
            if lf.failed:
                err = f"{PERSON[0]}: {len(lf.failed)} folder reads failed"
        else:
            links, err, part = body_links(key, args.since)
        if err:
            failed.append(err)
        links = [x for x in links if (x.get("date") or "9999") >= args.since or not x.get("date")]
        # the newest first; agendas and packets before minutes, since a packet holds the staff reports
        links.sort(key=lambda x: (x.get("date") or ""), reverse=True)
        log(f"{key}: {len(links)} file links")
        read = 0
        for ln in links[:args.max_files]:
            text, state = read_one(ln, cache, lf)
            if text.strip():
                read += 1
                rec = lib.make_record(key, ln.get("date", ""), ln["label"], ln["url"], text, state, pats, LEAD_TERMS)
                if rec["sentences"]:
                    records.append(rec)
        bodies.append({"id": key, "name": part["label"], "county": "", "reader": part["reader"], "index": part["index"], "listed": len(links), "read": read,
                       "state": f"{len(links)} files listed since {args.since}, {read} files read"})
    log(f"bodies read: {[b['id'] for b in bodies]}")
    lib.write_local_outputs(hv, "North Carolina", bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


# Hand-checked patterns; the automatic pattern is the plant name without generic words.
PLANT_EXTRA = {
    "L100000104086": [r"\broxboro\b.{0,40}(plant|station|combined|duke|generat)", r"duke energy.{0,40}roxboro"],
    "L100000104073": [r"\bbuck\b.{0,40}(plant|station|combined|combustion|duke|generat|turbine)", r"dukeville"],
    "L100000104082": [r"\bmarshall (steam|station|plant|combustion)", r"duke energy.{0,40}marshall"],
    "L100001080696": [r"belews"],
    "L100000401885": [r"sherwood h?\.? ?smith", r"richmond county (turbine|cts?|combustion)", r"energy way"],
    "L100000402129": [r"ncemc.{0,30}hamlet"],
    "L100000401861": [r"lincoln (combustion|ct)", r"\blcts\b"],
    "L100000104075": [r"\brogers energy", r"cliffside"],
    "L100000401863": [r"rockingham county (ct|comb)"],
    "L100000402425": [r"reidsville energy", r"vitis.{0,40}reidsville"],
    "L100000402128": [r"anson (county )?(plant|generat)", r"blewett"],
    "L100001080712": [r"gastonia energy", r"vitis.{0,40}gastonia"],
    "L100001080698": [r"davie[- ]davidson"],
    "L100000401883": [r"\bsutton (plant|station|electric|combined)"],
    "L100000104080": [r"h\.? ?f\.? lee", r"lee (steam|energy complex)"],
    "L100000409223": [r"rosemary (power|station)"],
    "L100001083380": [r"tapaha", r"google.{0,30}lenoir", r"lenoir.{0,30}google"],
    "L100001083381": [r"new hill digital", r"natelli"],
    "L100001080716": [r"kingsboro"],
    "L100001080720": [r"tarboro netzero", r"netzero.{0,30}tarboro"],
    "L100001080717": [r"fayetteville netzero", r"netzero.{0,30}fayetteville"],
    "L100000402282": [r"cleveland county generating"],
    "L100000402150": [r"kings mountain energy"],
    "L100000401946": [r"butler[- ]warner"],
}


if __name__ == "__main__":
    main()
