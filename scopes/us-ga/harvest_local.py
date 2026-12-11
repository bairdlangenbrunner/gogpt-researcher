"""
Harvest Georgia county and city meeting records before a research sweep (scope us-ga).

Georgia has no state siting board for a plant of any size. A data center campus with on-site generation, or a new gas plant, first shows in
a county commission, planning commission, board of zoning appeals, development authority or city council agenda, and then in an air
permit. What was found on 2026-12-10, no login (the probe is scopes/us-ga/work/local_bodies_probe.json, the attempts are in
scopes/us-ga/access_attempts.jsonl):

  CivicClerk (Douglas, Coweta, Cobb, Columbia, Henry, Jackson, Floyd, Carroll, Macon-Bibb, Butts, Greene, Putnam, Mitchell): the portal is a
  JavaScript app, but its own data call is open JSON, https://<tenant>.api.civicclerk.com/v1/Events with an OData filter on startDateTime
  (15 events a call, $skip pages). Each event carries publishedFiles (agenda, agenda packet, minutes), each a fileId; the file is at
  https://<tenant>.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=<id>,plainText=false). Ask for events up to today: the default
  order puts scheduled meetings years ahead first, and those hold no files.
  Index pages (CivicPlus AgendaCenter, Revize and plain PDF lists, Municode Meetings, WordPress pages): the page is fetched through the fetch
  ladder, then up to six sub-lists it links to, and every link that looks like an agenda, packet, minutes or resolution file dated 2024
  or later is kept (ga_lib.crawl_index).

Steps:
  1. Read every body's meeting list (CivicClerk JSON or index page).
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-ga/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body, date,
     kind, title, url, named, leads and sentences, by_plant), and list every body no script could read with what a person asks the clerk for.

Offline: `python scopes/us-ga/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-ga/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ga_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-ga"
STATE = "Georgia"
UA = {"User-Agent": lib.UA}

# key: (label, tenant). Tenants read on 2026-12-10; each returned events with files except where noted.
CIVICCLERK = {
    "douglas-bocc": ("Douglas County Board of Commissioners and Planning and Zoning (DCB Atlanta West, Microsoft FTY01)", "douglascountyga"),
    "coweta-bocc": ("Coweta County Board of Commissioners, Zoning Appeals and authorities (Yates)", "cowetacoga"),
    "cobb-boc": ("Cobb County Board of Commissioners (McDonough steam plant)", "cobbcoga"),
    "columbia-boc": ("Columbia County Board of Commissioners (data center lead)", "columbiacoga"),
    "henry-boc": ("Henry County Board of Commissioners", "henrycoga"),
    "jackson-boc": ("Jackson County Board of Commissioners (Dahlberg)", "jacksoncoga"),
    "floyd-bocc": ("Floyd County Commission (data center lead)", "floydcountyga"),
    "carroll-boc": ("Carroll County Board of Commissioners (Wansley area)", "carrollcoga"),
    "bibb-boc": ("Macon-Bibb County Commission", "maconbibbcoga"),
    "butts-boc": ("Butts County Board of Commissioners", "buttsco"),
    "greene-boc": ("Greene County Commission and Development Authority", "greenecoga"),
    "putnam-boc": ("Putnam County Commission and Development Authority", "putnamcoga"),
    "mitchell-boc": ("Mitchell County Commission (Baconton, Sowega; tenant lists events with no files)", "mitchellcoga"),
}
# key: (label, [index pages]). Addresses confirmed to list 2025 and 2026 meeting files on 2026-12-10.
INDEX_PAGES = {
    "fayette-bocc": ("Fayette County Board of Commissioners (QTS Fayetteville)", ["https://www.fayettecountyga.gov/government/board_of_commissioners/agendas_minutes.php"]),
    "newton-bocc": ("Newton County Board of Commissioners and boards (VoltaGrid, Stanton Springs)", ["https://www.newtoncountyga.gov/AgendaCenter"]),
    "covington-council": ("City of Covington City Council (data center leads)", ["https://www.cityofcovington.org/index.php?section=Council-Meetings"]),
    "effingham-boc": ("Effingham County Board of Commissioners (McIntosh)", ["https://www.effinghamcounty.org/AgendaCenter"]),
    "heard-boc": ("Heard County Board of Commissioners (Enon Grove, Wansley, Hawk Road, Tenaska)", ["https://www.heardcountyga.com/boardAgenda.html"]),
    "south-fulton-council": ("City of South Fulton City Council (data centers)", ["https://www.cityofsouthfultonga.gov/AgendaCenter"]),
    "walton-boc": ("Walton County Board of Commissioners (Doyle, MPC, Walton County power)", ["https://waltoncounty-ga.municodemeetings.com/"]),
    "morgan-boc": ("Morgan County Board of Commissioners (Stanton Springs)", ["https://www.morgancountyga.gov/AgendaCenter"]),
    "rockdale-boc": ("Rockdale County Board of Commissioners (DCB Atlanta East)", ["https://www.rockdalecountyga.gov/rockdale-board-of-commissioners-meeting-agenda/"]),
    "hart-boc": ("Hart County Board of Commissioners (Hartwell)", ["https://www.hartcountyga.gov/agenda.html"]),
    "polk-boc": ("Polk County Board of Commissioners (Sewell Creek)", ["https://polkga.org/government/agendas_and_minutes.php"]),
    "cedartown-commission": ("City of Cedartown City Commission", ["https://cedartowngeorgia.gov/our-government/meet-our-city-manager/meeting-minutes/"]),
    "whitfield-boc": ("Whitfield County Board of Commissioners", ["https://www.whitfieldcountyga.gov/government/elected_officials/board_of_commissioners/agenda_minutes_videos.php"]),
    "gordon-boc": ("Gordon County Board of Commissioners", ["https://www.gordoncountyga.gov/agendacenter"]),
    "houston-boc": ("Houston County Board of Commissioners (Mid-Georgia cogeneration, Robins)", ["https://www.houstoncountyga.gov/commissioner/meeting-minutes.cms"]),
    "burke-boc": ("Burke County Board of Commissioners (Wilson)", ["https://www.burkecounty-ga.gov/departments/board_of_commissioners/meetings_agendas_minutes.php"]),
    "washington-boc": ("Washington County Board of Commissioners (AL Sandersville, Washington County power)", ["https://www.washingtoncountyga.gov/AgendaCenter"]),
    "sandersville-council": ("City of Sandersville City Council", ["https://www.sandersvillega.org/agenda-center.cfm"]),
    "upson-boc": ("Upson County Board of Commissioners (Addison)", ["https://upsoncountyga.org/AgendaCenter"]),
    "thomaston-council": ("City of Thomaston Mayor and Council", ["https://www.cityofthomaston.com/AgendaCenter"]),
    "decatur-boc": ("Decatur County Board of Commissioners (Walton Bainbridge)", ["https://www.decaturcountyga.gov/minutes/"]),
    "lagrange-council": ("City of LaGrange", ["https://www.lagrangega.gov/government/minutes_and_agendas/index.php"]),
    "meriwether-boc": ("Meriwether County Board of Commissioners", ["https://www.meriwethercountyga.gov/agendacenter"]),
    "lowndes-boc": ("Lowndes County Board of Commissioners", ["https://www.lowndescounty.com/AgendaCenter"]),
    "forsyth-boc": ("Forsyth County Board of Commissioners", ["https://www.forsythco.com/government/forsyth-county-meetings/"]),
    "hall-boc": ("Hall County Board of Commissioners", ["https://agendapub.hallcounty.org/"]),
    "talbot-boc": ("Talbot County Board of Commissioners (Talbot County Energy)", ["https://www.talbotcountyga.org/meetings", "https://www.talbotcountyga.org/meetings/recent"]),
    "stanton-springs-jda": ("Stanton Springs Joint Development Authority (Meta, Stanton Springs data center)", ["https://www.stantonsprings.com/meetings--notices.html"]),
    "dafc": ("Development Authority of Fulton County (data centers)", ["https://www.developfultoncounty.com/meetings-and-minutes.php"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried and what a person asks for. The sweep name-searches
# them by hand for the plants and leads in their county only.
NOT_SCRIPTED = {
    "Bartow County Board of Commissioners (Plant Bowen)":
        "the index page builds its file list by script; agenda files sit at cms2.revize.com/revize/bartowcounty/CommissionerOffice/AGENDA.PUBLIC_MEETING_<M-D-YYYY>.pdf (the 9-2-2026 agenda returns 200), so the sweep builds addresses from the meeting schedule",
    "Fulton County Board of Commissioners and City of Atlanta council (Microsoft ATL06, CCO06, data centers)":
        "fultoncountyga.gov and citycouncil.atlantaga.gov list files by script; needs a render or the agenda system's own call. Ask the clerk for agendas that name data center generators",
    "Monroe County Board of Commissioners (Smarr)": "monroecoga.org loads but lists no dated files in its static page; ask the clerk (Forsyth) for 2025 and 2026 agendas and minutes naming Smarr or Oglethorpe",
    "Clayton County Board of Commissioners": "claytoncountyga.gov answers a Sucuri script challenge to curl and the fetch ladder; the clerk is the fallback",
    "Warner Robins and Bainbridge city councils": "wrga.gov and bainbridgecity.com answer a 3 KB 'Client Challenge' page to curl and the fetch ladder; not rendered",
    "Twiggs, Lamar, Glynn, Early and Chatham counties and Savannah": "their agenda pages build file lists by script (Chatham posts packets on savannahagenda.com); a data center lead in Twiggs County is the one to settle by hand",
    "Palmetto, Kathleen, Camilla, Baconton, Port Wentworth, Pike County and the Douglas and Coweta development authorities":
        "no website a script can read was found; ask the clerk or authority for agendas, minutes and board packets that name a plant, generator or data center",
    "Paulding, Cherokee, Spalding, Troup, East Point, Monroe (city) and other Municode, Granicus and IQM2 sites":
        "the index pages load but their file lists are built by script or served as pages; the sweep reads them by name search",
    "Georgia Department of Economic Development announcements": "no announcements address found; georgia.org loads through the fetch ladder",
}
LEAD_TERMS = re.compile(r"data ?cent(er|re)s?[^.]{0,60}(generat|turbine|engine)|backup generat|on-?site generation|behind-the-meter|"
                        r"Stack Infrastructure|Vantage Data|Aligned Data|QTS|CyrusOne|EdgeConneX|Compass Datacenters|Meta Platforms|Facebook|"
                        r"Amazon Data Services|VoltaGrid|Bloom Energy|hyperscale|Prologis"
                        r"|Crusoe|CoreWeave|xAI|OpenAI|Stargate|Enon Grove|Flint River|McIntosh|Smarr|Talbot|Bowen|Wansley|Yates", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ CivicClerk ---

def civicclerk_url(tenant, skip, since, until):
    flt = quote(f"startDateTime ge {since}T00:00:00Z and startDateTime le {until}T23:59:59Z", safe="")
    return (f"https://{tenant}.api.civicclerk.com/v1/Events?$filter={flt}&$orderby={quote('startDateTime desc')}&$top=15&$skip={skip}")


def civicclerk_file_url(tenant, file_id):
    return f"https://{tenant}.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId={file_id},plainText=false)"


def parse_civicclerk(data, tenant):
    """[{date, title, files: [{label, url, kind}]}] from one Events response (events with no published file are dropped)."""
    out = []
    for e in (data or {}).get("value") or []:
        files = [{"label": f"{e.get('eventName', '')} {f.get('name', '')}".strip(), "kind": (f.get("type") or "record").lower(),
                  "url": civicclerk_file_url(tenant, f["fileId"])} for f in e.get("publishedFiles") or [] if f.get("fileId")]
        if files:
            out.append({"date": (e.get("startDateTime") or "")[:10], "title": clean_title(e), "files": files})
    return out


def clean_title(e):
    return f"{e.get('eventName', '')} ({e.get('categoryName', '')})".strip()


def read_civicclerk(tenant, since, until, max_events, http=None):
    """Events with files, newest first, paging with $skip until `max_events` or the list ends."""
    http = http or (lambda u: requests.get(u, headers=UA, timeout=90))
    rows, skip, err = [], 0, ""
    while len(rows) < max_events:
        try:
            r = http(civicclerk_url(tenant, skip, since, until))
            if r.status_code != 200:
                err = f"events call returned {r.status_code}"
                break
            data = r.json()
        except (requests.RequestException, ValueError) as e:
            err = f"events call failed: {type(e).__name__}"
            break
        got = (data or {}).get("value") or []
        rows += parse_civicclerk(data, tenant)
        if len(got) < 15:
            break
        skip += 15
        time.sleep(0.2)
    return rows[:max_events], err


# ------------------------------------------------------------------ records ---

def civicclerk_records(key, tenant, rows, cache, pats, max_files):
    recs, read = [], 0
    for ev in rows:
        for f in ev["files"]:
            if read >= max_files:
                return recs, read
            text, state = lib.read_file(get, log_download, f["url"], cache)
            if text.strip():
                read += 1
                rec = lib.make_record(key, ev["date"], f"{f['label']}"[:200], f["url"], text, state, pats, LEAD_TERMS)
                rec["kind"] = {"agenda packet": "packet", "agenda": "agenda", "minutes": "minutes"}.get(f["kind"], rec["kind"])
                if rec["sentences"]:
                    recs.append(rec)
    return recs, read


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
    plants = [p for p in lib.load_plants(STATE) if not re.search(r"IRP (CC|CT) power station", p["name"])]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Georgia", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, stamp)
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
    for key, (label, tenant) in CIVICCLERK.items():
        if only and key not in only:
            continue
        rows, err = read_civicclerk(tenant, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        recs, read = civicclerk_records(key, tenant, rows, cache, pats, args.max_files)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "civicclerk", "index": f"https://{tenant}.portal.civicclerk.com/",
                       "listed": sum(len(r["files"]) for r in rows), "read": read,
                       "state": f"{len(rows)} meetings with files since {args.since}, {read} files read"})
        log(f"{key}: {len(rows)} meetings, {read} files read")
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
        log(f"{key}: {len(links)} file links, {read} read")
    lib.write_local_outputs(hv, "Georgia", bodies, records, plants, args.since, failed, NOT_SCRIPTED, stamp)
    log("done")


if __name__ == "__main__":
    main()
