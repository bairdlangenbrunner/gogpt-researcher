"""
Harvest Massachusetts Department of Public Utilities (DPU) and Energy Facilities Siting Board (EFSB) dockets before a research
sweep (scope us-ma).

The DPU runs one docket system for both bodies: the Fileroom (https://eeaonline.eea.state.ma.us/dpu/fileroom/), an Angular app over a
JSON service at https://eeaonline.eea.state.ma.us/dpu/fileroom/api. What was found on 2026-12-09, no sign-in:

  1. Docket list. GET api/dockets/GetAll returns every docket the Fileroom holds (11,650 on 2026-12-09, a 16 MB reply): number
     (D.P.U. 24-152, efsb25-08), opened and closed dates, the full description, the petitioner, the type and the industry.
     The service wants the x-api-key header the app's own page script sends with every call (a public client key, not a login).
     EFSB dockets are numbered efsb<yy>-<nn>; 148 exist, the newest efsb26-02 (Hillman Energy Center, a 125 MW battery in Tewksbury).
  2. Filings. The docket detail and filing calls the app makes are not reachable by a plain GET (the routes answer the app shell).
     Three routes were tried: the JSON paths for a docket by id, the app's filing search POST, and the Chrome step on the app's docket
     page, which lands on the dashboard. Filed documents are therefore NOT downloaded here; see the human wall in coverage.json.

Steps:
  1. Download the docket list once (cached under scopes/us-ma/work/psc/, reused for a day).
  2. Keep every EFSB docket and every D.P.U. docket opened since --since whose description looks like generation, a plant, an energy
     facility, a power purchase, a retirement or a large load.
  3. Match each to the scope's GEM plants (name pattern in the description or petitioner) and write
     batches/us-ma/harvest/psc_dockets.json (the shared shape build_state_brief.py reads) and psc_dockets.md.

Offline: `python scopes/us-ma/harvest_psc.py --match-only` rebuilds the json and md from the saved list, no network.
Nothing here is cited; the Fileroom address of each docket is the address a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, log_download, report_failure  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-ma"
STATE = "Massachusetts"
API = "https://eeaonline.eea.state.ma.us/dpu/fileroom/api"
APP = "https://eeaonline.eea.state.ma.us/dpu/fileroom/"
API_KEY = "36c05d9f-a2d0-4f6d-a986-db3ab4c7a9d6"  # sent by the Fileroom page's own script to every public call

GEN = re.compile(r"generating (?:facility|plant|unit|station)|generation facilit|power plant|energy center|combustion|turbine|cogeneration|combined cycle|"
                 r"power purchase|long-term contract|data cent|large load|\bMW\b|megawatt|energy facilit|zoning exemption|G\.L\. c\. 40A|retire|"
                 r"station|jet|peaker", re.I)
EXCLUDE = re.compile(r"adjustment factor|decoupling|service quality|gas system enhancement|money pool|net metering|rate case|billing|tariff|"
                     r"gas adjustment|distribution adjustment|storm|time.?of.?use|energy efficiency|energy storage|pension|PBOP|municipal aggregation|"
                     r"gas company|local distribution|\bLDC\b|service territory|franchise|clean energy center|rulemaking|notice of inquiry|informal resolution|"
                     r"point of delivery|gas storage|pipeline|substation|transmission line|public awareness", re.I)
STORAGE_SOLAR = re.compile(r"solar|photovoltaic|battery|energy storage|\bBESS\b|transmission line|substation|wind", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|turbine|combined cycle|peak|cogeneration|power plant|retire|data cent", re.I)
PLANT_RX = {
    "ANP Bellingham Energy Project": r"\banp\b|bellingham power|bellingham energy",
    "ANP Blackstone Energy Project": r"blackstone (?:energy|power)|\banp blackstone",
    "Berkshire power station": r"berkshire power|agawam",
    "Canal power station": r"\bcanal\b|sandwich",
    "Cleary Flood power station": r"cleary|flood|taunton municipal",
    "Dartmouth Power Associates power station": r"dartmouth power",
    "Dighton power plant": r"dighton",
    "Essential Power Massachusetts station": r"essential power|west springfield",
    "Exelon Medway LLC  power  station": r"medway",
    "Exelon West Medway II power station": r"medway",
    "Fore River generating station": r"fore river|calpine",
    "Kendall Square power station": r"kendall",
    "M Street Jet power station": r"m street|mbta",
    "MMWEC Simple Cycle Gas Turbine power station": r"mmwec|massachusetts municipal wholesale",
    "Masspower power station": r"masspower|indian orchard",
    "Milford power station": r"milford power|lotus infrastructure",
    "Millennium power station": r"millennium power|charlton",
    "Mystic generating station": r"mystic",
    "Pittsfield Generating power station": r"pittsfield generating",
    "Potter Station 2 power station": r"potter|braintree electric",
    "Salem Harbor Station": r"salem harbor",
    "Stony Brook power station": r"stony brook|ludlow",
    "Tanner Street Generation power station": r"tanner street|heorot",
    "Toronto Pearson Airport cogeneration complex": r"northeast energy associates",
    "Waters River power station": r"waters river",
}


# ---------------------------------------------------------------- parsers ---

def docket_id(number):
    """'efsb25-08' -> 'EFSB 25-08'; '24-152' or 'D.P.U. 24-152' -> 'D.P.U. 24-152'."""
    n = clean_ws(number)
    m = re.match(r"(?i)efsb\s*(\d\d)-?\s*(\d+)", n)
    if m:
        return f"EFSB {m.group(1)}-{int(m.group(2)):02d}"
    m = re.search(r"(\d\d)-(\d+[A-Za-z-]*)", n)
    return f"D.P.U. {m.group(1)}-{m.group(2)}" if m else f"D.P.U. {n}"


def year_of(number):
    m = re.search(r"(\d\d)-", number)
    return 2000 + int(m.group(1)) if m else 0


def parse_dockets(rows):
    """The GetAll rows -> docket dicts in the shared shape (docket, utility, filed, title, status, url, plus the Fileroom id)."""
    out = []
    for r in rows or []:
        number = str(r.get("Number") or "")
        pet = r.get("Petitioner") or {}
        title = clean_ws(clean(r.get("Description") or ""))
        out.append({"docket": docket_id(number), "number": number, "fileroom_id": r.get("Id"), "utility": clean_ws(pet.get("Name") or ""), "filed": (r.get("OpenedDate") or "")[:10],
                    "closed": (r.get("ClosedDate") or "")[:10], "title": title[:1500], "status": "closed" if r.get("ClosedDate") else "open or no close date listed",
                    "kind": "efsb" if number.lower().startswith("efsb") else "dpu", "url": f"{APP}dockets/docket/{r.get('Id')}"})
    return out


def is_key(d):
    t = d.get("title") or ""
    if EXCLUDE.search(t):
        return False
    if d["kind"] == "efsb":
        return not (STORAGE_SOLAR.search(t) and not GAS_WORDS.search(t))
    if STORAGE_SOLAR.search(t) and not GAS_WORDS.search(t):
        return False
    return bool(GEN.search(t))


def keep(d, since):
    return (d["kind"] == "efsb" or (d["filed"] or "0") >= since) and (d["filed"] or "0") >= since


def plant_rules(plants):
    return L.resolve_rules(plants, PLANT_RX)


def match_docket(plant, d, rules=None):
    rx = (rules or {}).get(plant["id"], {}).get("rx")
    head = f"{d.get('title', '')} {d.get('utility', '')}"
    if rx and re.search(rx, head, re.I) and (is_key(d) or d["kind"] == "efsb"):
        return "plant name, town or owner in the docket description or petitioner"
    return None


# ------------------------------------------------------------------ build ---

def download_list(cache, max_age=86400):
    path = cache / "dpu_dockets_all.json"
    if path.exists() and time.time() - path.stat().st_mtime < max_age:
        return json.loads(path.read_text(encoding="utf-8"))
    last = ""
    for i in range(3):
        try:
            r = requests.get(f"{API}/dockets/GetAll", headers={"x-api-key": API_KEY, "Accept": "application/json", **L.UA}, timeout=300)
            if r.status_code == 200:
                rows = r.json()
                path.write_text(json.dumps(rows), encoding="utf-8")
                log_download(path, f"{API}/dockets/GetAll", "harvest_psc: DPU Fileroom docket list")
                return rows
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:
            last = type(e).__name__
        time.sleep(5 * (i + 1))
    report_failure(f"{API}/dockets/GetAll", "000", f"GET failed three times: {last}")
    return None


def write_outputs(hv, since, dockets, plants, stamp, harvested=None):
    rules = plant_rules(plants)
    return L.write_psc(hv, "Massachusetts DPU and Energy Facilities Siting Board dockets", since, dockets, plants, stamp,
                       lambda p, d: match_docket(p, d, rules), is_key, harvested)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2020-01-01", help="keep D.P.U. dockets opened on or after this date (every EFSB docket since it too)")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved list, no network")
    args = ap.parse_args()
    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), saved.get("dockets") or [], plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        L.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched")
        return
    rows = download_list(cache, 86400)
    if rows is None:
        sys.exit("docket list not read after three tries")
    allrows = parse_dockets(rows)
    rules = plant_rules(plants)
    dockets = [d for d in allrows if keep(d, args.since) and (is_key(d) or any(match_docket(p, d, rules) for p in plants))]
    L.log(f"{len(allrows)} dockets in the Fileroom, {len(dockets)} kept")
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    L.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    L.log("done")


if __name__ == "__main__":
    main()
