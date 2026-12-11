"""
Harvest New Hampshire air permit records before a research sweep (scope us-nh).

The Department of Environmental Services (NHDES) Air Resources Division issues temporary and state permits (Env-A 600 series, rule Env-A 621)
and Title V operating permits (Env-A 622). It posts no permit list. What a script can read, found on 2026-12-10 (details in nh_lib.py):

  1. Public notices. Every draft permit is announced on a news page of www.des.nh.gov, listed by the site's /content/api/news data call.
     Each notice names the applicant, town, equipment, rule and the OneStop interest ID of the application and draft permit.
  2. NHEnviro explorer sites and permits for every GEM plant and every lead name (a cross-check; it held no air files for the plants).
  3. EPA ECHO air facility list for NH (cross-check, SIC 4911).

Not scripted (nh_lib.NOT_SCRIPTED, coverage.json human_wall): the OneStop air search that holds the application and draft permit documents.

Steps:
  1. Read the notice list, then the page of every notice that names a GEM plant, a lead or power-like equipment.
  2. Search NHEnviro by each plant rule, each lead word and read the permit rows of every site found.
  3. Read ECHO. Match everything to the scope's plants.
  4. Write scopes/us-nh/work/permits/<plant_id>.md, _notices.md, _unmatched.md, index.json and the shared batches/us-nh/harvest/facilities.json
     that data_center_fleets.py and build_state_brief.py read.

A full run reads about 40 notice pages, 20 site searches and one ECHO call, under 10 minutes. Nothing here is cited; the addresses it prints
are the addresses a note may cite.
Offline: `python scopes/us-nh/harvest_permits.py --offline` rebuilds the files from the saved notices (work/permits/notices.json), no network.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, get, harvest_out, log_download  # noqa: E402

H = load_scope_module("us-nh", "nh_lib")
NE = H.NE
SCOPE = "us-nh"
STATE = "New Hampshire"
LEAD_SEARCHES = ["Schiller", "Seabrook Station", "Merrimack Station", "Burgess", "Newington", "Lost Nation", "Granite Ridge", "data center"]
# a site found by a lead search is listed only when its name matches one of these
SITE_KEEP = re.compile(r"Schiller|Seabrook Station|Merrimack Station|Burgess|Berlin Station|Lost Nation|Newington (?:Station|Energy)|Granite Ridge Energy|data cent|Essential Power|Granite Shore", re.I)


def is_power_notice(n):
    return bool(H.POWER_NOTICE.search(n["title"] + " " + n["summary"]) or H.LEAD_TERMS.search(n["title"] + " " + n["summary"]))


def notice_item(n, page):
    """One facilities.json dict for a notice. page is nh_lib.parse_notice_page output or {}."""
    name = (page.get("applicant") or re.sub(r"^(?:Public (?:Comment )?Notice:\s*)", "", n["title"])).strip()
    name = re.sub(r"\s+(?:One Community Street|\d+ .*)$", "", name) if page.get("applicant") else name
    codes = [c for c in (page.get("rule"), "OneStop " + page["interest_id"] if page.get("interest_id") else "") if c]
    return NE.contract_facility({"key": "des-" + NE.slug(n["url"].rsplit("/", 1)[-1]), "name": re.sub(r"\s+(Title V )?Draft Permit.*$", "", name).strip(),
                                 "source": "NHDES public notice", "city": "", "codes": codes,
                                 "permits": [{"number": page.get("rule") or "notice", "type": "Title V" if "Title V" in n["title"] else "state or temporary permit",
                                              "status": "draft", "date": n["posted"]}]},
                                docs=[{"name": n["title"], "url": n["url"], "date": n["posted"]}])


def run(notices, pages, sites, echo, plants, out_dir, hv_dir, stamp=None):
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    rules = NE.resolve_rules(plants, H.RULES)
    by_plant = {p["id"]: {"notices": [], "sites": [], "echo": []} for p in plants}
    matched, unmatched, un_lines = [], [], []
    for n in notices:
        if not H.AIR_NOTICE.search(n["title"] + " " + n["summary"]) or not is_power_notice(n):
            continue
        page = pages.get(n["url"], {})
        blob = n["title"] + " " + n["summary"] + " " + page.get("applicant", "") + " " + page.get("text", "")[:1500]
        pid = next((p["id"] for p in plants if rules.get(p["id"]) and re.search(rules[p["id"]]["rx"], blob, re.I)), "")
        item = notice_item(n, page)
        if pid:
            by_plant[pid]["notices"].append((n, page))
            matched.append(item)
        else:
            unmatched.append(item)
            un_lines.append(f"- {n['posted']}: {n['title']}, {n['url']}" + (f"; equipment: {page['equipment'][0]}" if page.get("equipment") else ""))
    for s in sites:
        pid = NE.plant_of(rules, s["name"] + " " + s.get("holder", ""), s["city"])
        if pid:
            by_plant[pid]["sites"].append(s)
        elif SITE_KEEP.search(s["name"]):
            un_lines.append(f"- NHEnviro site {s['name']} ({s['city']}), permits: {', '.join(p['number'] + ' ' + p['status'] for p in s.get('permits', [])) or 'none'}")
    for e in echo or []:
        pid = NE.plant_of(rules, e["name"], e["city"])
        if pid:
            by_plant[pid]["echo"].append(e)
        unmatched_item = NE.contract_facility({"key": f"echo-{NE.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "county": e["county"], "city": e["city"],
                                               "address": e["street"], "codes": ["SIC 4911"] + ([f"NAICS {e['naics']}"] if e["naics"] else []), "permits": []})
        (matched if pid else unmatched).append(unmatched_item)
    for p in plants:
        d = by_plant[p["id"]]
        lines = [f"# {p['name']} ({p['id']}), {p['city']}, {p['county']} County", "", f"Air permit records read {stamp}. Addresses are citable as they stand.", ""]
        for n, page in d["notices"]:
            lines.append(f"- NHDES public notice posted {n['posted']}: {n['title']}, {n['url']}")
            lines += [f"  - rule {page['rule']}, OneStop interest ID {page.get('interest_id') or 'not shown'}"] if page.get("rule") else []
            lines += [f"  - equipment: {x}" for x in page.get("equipment", [])[:3]] + [f"  - size: {x}" for x in page.get("sizes", [])[:3]]
        for s in d["sites"]:
            lines.append(f"- NHEnviro site {s['name']} ({s['city']}): {H.NHENVIRO}/DEFAULT/nsite/map")
            lines += [f"  - permit {x['number']}, {x['category']}, {x['status']}, effective {x['effective'] or 'not shown'}" for x in s.get("permits", [])]
        lines += [f"- EPA ECHO row (cross-check only): {e['name']}, {e['street']}, {e['city']}, status {e['status']}" for e in d["echo"]]
        if not (d["notices"] or d["sites"]):
            lines.append("- No public notice or NHEnviro air file matched this plant. The air permit documents are in the OneStop air search (human wall in coverage.json): search 'Air-related interests' by the plant name.")
        (out_dir / f"{p['id']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    air = [n for n in notices if H.AIR_NOTICE.search(n["title"] + " " + n["summary"])]
    (out_dir / "_notices.md").write_text("\n".join([f"# NHDES air permit notices, {stamp}", "", f"{len(notices)} notices read, {len(air)} look like air permit notices.", ""] +
                                                   [f"- {n['posted']}: {n['title']}: {n['summary'][:300]} {n['url']}" for n in air]) + "\n", encoding="utf-8")
    (out_dir / "_unmatched.md").write_text("\n".join([f"# Power-like notices and sites that match no GEM plant, {stamp}", ""] + (un_lines or ["None."])) + "\n", encoding="utf-8")
    (out_dir / "index.json").write_text(json.dumps({"stamp": stamp, "notices": len(notices), "air_notices": len(air), "sites": len(sites), "echo_rows": len(echo or []),
                                                    "matched_plants": [pid for pid, d in by_plant.items() if d["notices"] or d["sites"]]}, indent=1), encoding="utf-8")
    NE.write_facilities(hv_dir, matched, unmatched)
    return by_plant


def collect(plants, out_dir):
    """The network part: notices, notice pages, NHEnviro sites with permits, ECHO."""
    import requests
    notices = H.read_des_notices()
    H.log(f"{len(notices)} notices")
    pages = {}
    for n in notices:
        if H.AIR_NOTICE.search(n["title"] + " " + n["summary"]) and is_power_notice(n):
            r = get(n["url"], timeout=120)
            if r.status == "200":
                pages[n["url"]] = H.parse_notice_page(r.text)
                f = out_dir / "notices" / (NE.slug(n["url"].rsplit("/", 1)[-1]) + ".html")
                f.parent.mkdir(exist_ok=True)
                f.write_text(r.text, encoding="utf-8")
                log_download(f, n["url"], "harvest_permits: NHDES notice page")
    s = requests.Session()
    terms = sorted({LEAD for LEAD in LEAD_SEARCHES} | {re.sub(r"\b(station|power|energy|plant)\b", "", p["name"], flags=re.I).strip() for p in plants})
    sites, seen = [], set()
    for t in terms:
        for site in H.nhenviro_search(t, s):
            if site["site_id"] in seen or not SITE_KEEP.search(site["name"]):
                continue
            seen.add(site["site_id"])
            site["permits"] = H.nhenviro_permits(site["site_id"], s)
            sites.append(site)
    H.log(f"{len(sites)} NHEnviro sites")
    echo = NE.read_echo("NH")
    H.log(f"{len(echo)} ECHO rows")
    (out_dir / "notices.json").write_text(json.dumps({"notices": notices, "pages": pages, "sites": sites, "echo": echo}, indent=1), encoding="utf-8")
    return notices, pages, sites, echo


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--offline", action="store_true", help="rebuild from work/permits/notices.json, no network")
    args = ap.parse_args()
    out_dir = REPO / "scopes" / args.scope / "work" / "permits"
    harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = NE.load_plants(STATE)
    if args.offline:
        saved = json.loads((out_dir / "notices.json").read_text(encoding="utf-8"))
        notices, pages, sites, echo = saved["notices"], saved["pages"], saved["sites"], saved["echo"]
    else:
        notices, pages, sites, echo = collect(plants, out_dir)
    run(notices, pages, sites, echo, plants, out_dir, hv)
    H.log("done")


if __name__ == "__main__":
    main()
