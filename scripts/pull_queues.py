"""Interconnection queues that touch one US state, gas and oil only (pre-sweep step, any state with a settings entry).

    python pull_queues.py --state MI [--scope us-mi]

A queue entry is a lead, not proof. A developer can file a request for a plant
that is never built, and the public lists leave out project names. Nothing from
here is cited as the source of a fact about a plant, except the queue page
itself when a brief says "queue entry J3923 lists a 1,414 MW combined cycle in
Washtenaw County". The aggregators (interconnection.fyi, Cleanview, Ask the
Grid) are never used.

The state's markets, transmission owners and name patterns are settings in
`scopes/us-<st>/queues.json`, not logic. A new state is a new settings file
there. Michigan is the first; North Dakota adds SPP. Mississippi's settings are carried over so the
Mississippi case (`scopes/us-ms/pull_queues_mississippi.py`, which also reads
Southern Company and TVA) can later move onto this script; until then that
script stays the one for scope us-ms and nothing here touches it.

What was found per source (2026-10-23):

MISO general interconnection queue. Same open JSON as the Mississippi script,
`https://www.misoenergy.org/api/giqueue/getprojects`, one plain GET with no
login (about 4,000 projects). Fields: project number, queue date, in-service
date, transmission owner, county, state, study cycle, point of interconnection,
summer and winter MW, fuel type, facility type, status. The citation is the queue
page `https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/`.
MISO blanks state, county, fuel and point of interconnection on its newest
entries until a study is done. Those are kept as leads, fuel unknown, when the
transmission owner is a Michigan-only owner in the settings (METC, ITC
Transmission, Consumers Energy, Wolverine and the like). American Transmission
Company serves Wisconsin as well as the Upper Peninsula, so its blanked entries
are only counted in the notes, not kept (settings key `shared_owner`). MISO has
no separate ERAS (Expedited Resource Addition Study) list. ERAS requests are in
the same JSON with a study cycle that starts "ERAS Study Cycle", so every
Michigan entry is kept whatever its study cycle.

PJM (southwest Michigan, the Indiana Michigan Power and American Electric Power
zone, plus the Michigan border counties served by ITC through PJM). PJM
publishes its queue as two open XML files, no login, no key, plain GET:
  1. `https://www.pjm.com/pjmfiles/media/planning/queues-data/PlanningQueues.xml`
     (about 23 MB, about 9,260 projects, rewritten daily, the file behind the
     "XML" button on the Serial Service Request Status page
     `https://www.pjm.com/planning/service-requests/serial-service-request-status`).
     Serial queues A01 through AJ1. Fields: project number, name (the
     interconnection point), commercial name, state, county, status,
     transmission owner, capacity and energy MW, fuel, submitted, withdrawal and
     in-service dates.
  2. The Cycle Service Request Status page
     `https://www.pjm.com/planning/m/cycle-service-request-status` serves the
     newer projects (Transition Cycle 1 and 2, and Cycle 1 which opened in 2026)
     from a form post, not a file. The "All" XML button posts an empty grid
     filter to `https://www.pjm.com/m/ProjectTransition/GenerateXMLTransitionProjectsAll`
     (field `jsonModel` with the grid name `ProjectTransition` and no filters)
     and gets back about 1,800 projects with state, county, cycle, stage,
     developer, fuel and dates. The two files do not share a project number, so
     every entry is kept once.
Tried and not used: the older static files `transitionProjects.xml` and
`clusterReports.xml` under `pjmfiles/media/planning/queues-data/` and
`pjmfiles/pub/planning/downloads/xml/` (last changed October 2024, stale); the
`services.pjm.com/PJMPlanningApi` host behind the serial page returns an error
page to a plain GET, and the post file above made it unnecessary. Both of the
files that are used came through the plain curl step of fetch.py with no
Cloudflare step. PJM fuel names: "Natural Gas", "Oil", "Natural Gas,Storage,Hybrid"
and similar count as gas or oil. "Methane" (landfill gas) does not. A blank or
"Not Specified" fuel is kept only when the project name or developer names a gas
or oil technology, as fuel unknown. Capacity is the capacity MW, or the energy MW
when capacity is zero.

SPP (western North Dakota: Basin Electric, Western Area Power and their
members; found 2026-10-29). The active generator interconnection queue is one
open CSV, plain GET, no login: `https://opsportal.spp.org/Studies/GenerateActiveCSV`
(the "Active" download on `https://opsportal.spp.org/Studies/GIActive`, about
1,020 requests, 27 in North Dakota). The first line is "Last Updated On,<date>",
the second the header; some header names carry a leading space. Fields: request
number (GEN-, ERAS- for the Expedited Resource Adequacy Study, -SR for surplus,
-GR for replacement), cluster, nearest town or county, state, transmission owner
at the point of interconnection, in-service and commercial operation dates,
capacity, summer MW, nameplate capacity, generation type, fuel type, substation
or line, request received, date withdrawn, status. Every state row is kept.
Gas or oil: a fuel of gas, CTG, combined cycle, oil or diesel. A Thermal row
with a blank fuel is a fuel-unknown lead (the Pioneer phase IV rows at Judson
are like that). Size is the nameplate capacity when above zero, else the
capacity, else the summer MW.

LBNL (utility queues with no public file of their own; built 2026-11-07 after
Kentucky). Lawrence Berkeley National Laboratory's "Queued Up" data file,
`https://emp.lbl.gov/queues`, is one open workbook (about 15 MB, plain GET, no
login) covering every ISO and about 40 utility queues, refreshed once a year
(the 2026 edition holds requests through the end of 2025). Tab "03. Complete
Queue Data" has one row per request: q_id, q_status (active, suspended,
operational, withdrawn), queue and proposed dates, county, state, point of
interconnection, entity (the queue's owner: TVA, LGE-KU, SOCO, Duke and so on),
developer, cluster, project_type (Generation or Upgrade), type_1 to type_3,
type_clean and mw_1. It is the public way into queues that sit behind a sign-in
(TVA and LG&E and KU on OATI). A settings market other than MISO, PJM and SPP
is read from this file when `lbnl_entities` maps it to the file's entity code,
for example {"TVA": "TVA", "LGEE": "LGE-KU"}; the market name stays the key
prefix ("TVA 628"). The file lags the live queue by up to a year, so a request
filed since the cutoff is missing: the `how` line says so, and the live queue is
still read by hand when it can be. The workbook is cached a week in
work/lbnl/. Gas or oil: type_clean or type_1 to type_3 naming Gas, Oil or
Diesel; a type of Other or blank is fuel not shown. Size is mw_1. An Upgrade row
is kept and its project type shown, since an uprate at a GEM plant is a Status
Detail line, not a new unit.

ERCOT (Texas; built 2026-12-10). ERCOT publishes the monthly Generator Interconnection Status (GIS)
report as a public workbook, no login. The listing is
`https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933` (about 105 KB of HTML, plain GET); each
row's title carries the posting date and file name (`RPT.00015933....20261201....GIS_Report_November2026.xlsx`)
and its link `/misdownload/servlets/mirDownload?mimic_duns=000000000&doclookupId=<id>` serves the file (about
0.7 MB, plain GET). The newest posting date wins. Cached a week in work/ercot/. Tabs read: "Project Details -
Large Gen" (a request reaches it once it has asked for a Full Interconnection Study; the header row starts
"INR") and "Project Details - Small Gen" (under 10 MW), both of which leave out inactive projects;
"Inactive Projects" and "Cancellation Update" mark gas and oil requests that left the queue (status Inactive
or Cancelled, withdrawn date set; an INR on a live tab wins); "Commissioning Update" lists the month's
approvals, and a request with a "Commercial Operation Approved" line is status "In Service". Fuel codes: GAS
and OIL count as gas or oil; a blank fuel is fuel not shown; OTH (batteries, rail traction), SOL, WIN, NUC,
HYD and WAT do not. Capacity is the "Capacity (MW)" column; zero or a negative number (a repower is reported
as net change) is size not shown. Every ERCOT request is in Texas, so only state TX keeps entries; any other
state reads the file (the completeness line still shows the rows) and keeps none. The settings need only the
market name ERCOT in `markets`. `--ercot-file FILE` reads a saved workbook with no network. The citation is
the report listing page. A brand-new request that has not asked for a Full Interconnection Study is not in
the report: the `how` line says so.

Output (batches/us-<st>/harvest/): `queues.json` and `queues.md`, the shape
`build_state_brief.py --harvest` reads (same keys as the Mississippi output).

Completeness (2026-10-30). Each source in queues.json says which market it
belongs to, how many rows the file held, how many were the state's, whether it
was reached and whether it came back short of a floor (`MIN_ROWS`: a file far
smaller than usual is a broken download, not a quiet queue). A market listed in
the settings that this script has no reader for (ERCOT, CAISO, NYISO, ISO-NE,
a utility's own queue) is written as a source with `NO READER`, so the gap
shows instead of passing silently. `needs_answer` lists every request that must
be answered in the batch's coverage.json under `queues` (state_gate.py gate
`queues`): gas, oil or fuel not shown, not withdrawn, 50 MW or more or size
not shown, and not an in-service request already matched to a GEM plant.
Downloads stay out of the repo. Run with `--match-only FILE` to re-match a saved
queues.json without the network.
"""

import argparse
import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import fetch_page  # noqa: E402
from harvest_lib import CSV, REPO, clean_ws, log_download, norm_county  # noqa: E402
from paths import SCOPES_DIR  # noqa: E402

MISO_API = "https://www.misoenergy.org/api/giqueue/getprojects"
MISO_PAGE = "https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/"
PJM_SERIAL_XML = "https://www.pjm.com/pjmfiles/media/planning/queues-data/PlanningQueues.xml"
PJM_SERIAL_PAGE = "https://www.pjm.com/planning/service-requests/serial-service-request-status"
PJM_CYCLE_POST = "https://www.pjm.com/m/ProjectTransition/GenerateXMLTransitionProjectsAll"
PJM_CYCLE_PAGE = "https://www.pjm.com/planning/m/cycle-service-request-status"
SPP_CSV = "https://opsportal.spp.org/Studies/GenerateActiveCSV"
SPP_PAGE = "https://opsportal.spp.org/Studies/GIActive"
LBNL_PAGE = "https://emp.lbl.gov/queues"
LBNL_SHEET = "03. Complete Queue Data"
LBNL_CACHE = REPO / "work" / "lbnl"
LBNL_MAX_AGE_DAYS = 7
ERCOT_LIST = "https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933"
ERCOT_DOWNLOAD = "https://www.ercot.com/misdownload/servlets/mirDownload?mimic_duns=000000000&doclookupId="
ERCOT_CACHE = REPO / "work" / "ercot"
ERCOT_MAX_AGE_DAYS = 7

READERS = ("MISO", "PJM", "SPP", "ERCOT")
# rows each full file held when last seen, roughly halved: fewer means a broken download
MIN_ROWS = {"MISO": 2000, "PJM serial": 4500, "PJM cycle": 900, "SPP": 500, "LBNL": 20000, "ERCOT": 800}
WITHDRAWN = re.compile(r"withdrawn|terminated|cancel+ed|deactivated", re.I)
IN_SERVICE = re.compile(r"^\s*in service\s*$|commercial operation|^operational$", re.I)  # not "partially in service"

GAS_OIL = re.compile(r"natural gas|\bgas\b|ulsd|fuel oil|\boil\b|diesel|syngas|combustion turbine|"
                     r"combined cycle|reciprocating", re.I)
NOT_FOSSIL = re.compile(r"solar|battery|batteries|storage|wind|hydro|biomass|photovoltaic|inverter|methane|nuclear", re.I)

# One settings file per state, scopes/us-<st>/queues.json (moved out of this file 2026-10-29).
# Everything that differs by state lives there; its "_about" key explains each setting.
def load_states(root=None):
    """Postal code -> settings, from every scopes/*/queues.json."""
    out = {}
    for f in sorted((Path(root) if root else SCOPES_DIR).glob("*/queues.json")):
        cfg = json.loads(f.read_text(encoding="utf-8"))
        cfg["settings_file"] = str(f.relative_to(REPO)) if f.is_relative_to(REPO) else str(f)
        out[cfg["state"]] = cfg
    return out


STATES = load_states()


def log(msg):
    print(f"[queues] {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- MISO ---

def is_gas_oil_miso(p):
    fuel = f"{p.get('fuelType') or ''} {p.get('facilityType') or ''}"
    if re.search(r"\b(gas|oil|diesel)\b", p.get("fuelType") or "", re.I):
        return True
    return bool(GAS_OIL.search(fuel)) and not NOT_FOSSIL.search(fuel)


def miso_mw(p):
    """Summer net MW, else the largest study MW (a study-phase request can show 0 summer MW
    and its size only in the ERIS and NRIS fields), else None."""
    for v in [p.get("summerNetMW"), max((p.get(k) or 0 for k in
              ("dp2NrisMw", "dp2ErisMw", "dp1NrisMw", "dp1ErisMw", "winterNetMW")), default=0)]:
        try:
            if v and float(v) > 0:
                return float(v)
        except (TypeError, ValueError):
            continue
    return None


def miso_entries(projects, cfg, state):
    """State entries, plus blank-state entries owned by one of the state's own owners.
    Returns (entries, count of blank-state entries held back as a shared owner's)."""
    owner_re = re.compile(cfg.get("owner") or r"(?!)", re.I)
    shared_re = re.compile(cfg.get("shared_owner") or r"(?!)", re.I)
    out, shared = [], 0
    for p in projects:
        st = (p.get("state") or "").strip()
        owner = clean_ws(p.get("transmissionOwner"))
        hidden = not st and bool(owner_re.search(owner))
        if not st and not hidden and shared_re.search(owner):
            shared += 1
        if st != state and not hidden:
            continue
        out.append({
            "source": "MISO",
            "queue_id": p.get("projectNumber"),
            "project_name": "",
            "county": (p.get("county") or "").strip(),
            "state": st or "(hidden by MISO)",
            "fuel": (p.get("fuelType") or "").strip() or "(not shown)",
            "facility_type": (p.get("facilityType") or "").strip(),
            "mw": miso_mw(p),
            "status": p.get("applicationStatus") or "",
            "stage": " / ".join(x for x in [p.get("studyCycle"), p.get("studyPhase")] if x),
            "queue_date": (p.get("queueDate") or "")[:10],
            "in_service": (p.get("inService") or "")[:10],
            "withdrawn": "",
            "poi": clean_ws(p.get("poiName")),
            "owner": owner,
            "url": MISO_PAGE,
            "gas_oil": is_gas_oil_miso(p),
            # a blank fuel on a state-shown row too: surplus requests (S numbers) leave it blank
            "fuel_unknown": not (p.get("fuelType") or "").strip(),
        })
    return out, shared


def fetch_miso():
    page = fetch_page(MISO_API, timeout=120)
    if page.status != "200":
        raise RuntimeError(f"MISO API HTTP {page.status}")
    return json.loads(page.text)


# ----------------------------------------------------------------- PJM ---

def pjm_date(s):
    """'4/24/2026' -> '2026-04-24'; anything else comes back as it was."""
    s = clean_ws(s)
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else s


def pjm_projects(xml_text):
    """[{tag: text}] from a PJM queue XML file (text, with or without the byte order mark)."""
    root = ET.fromstring(xml_text.lstrip("﻿").encode("utf-8"))
    return [{c.tag: (c.text or "").strip() for c in p} for p in root]


def pjm_fuel_class(p):
    """('gas_oil'|'unknown'|'other', fuel text)."""
    fuel = clean_ws(p.get("Fuel"))
    if re.search(r"natural gas|\bgas\b|\boil\b|diesel", fuel, re.I) and not re.fullmatch(r"methane", fuel, re.I):
        return "gas_oil", fuel
    if fuel in ("", "Not Specified", "Other") or "Other" in fuel.split(","):
        text = f"{p.get('Name', '')} {p.get('CommercialName', '')} {p.get('Developer', '')}"
        if GAS_OIL.search(text):
            return "unknown", fuel or "(not shown)"
    return "other", fuel


def pjm_mw(p):
    for key in ("MWCapacity", "MWEnergy"):
        try:
            v = float(p.get(key) or "")
        except ValueError:
            continue
        if v > 0:
            return v
    return None


def pjm_entries(projects, cfg, kind):
    """Gas, oil and thermal-unknown entries of the state's PJM states.
    `kind` is "serial" or "cycle" and picks the citation page."""
    out = []
    for p in projects:
        if clean_ws(p.get("State")) not in cfg["pjm_states"]:
            continue
        cls, fuel = pjm_fuel_class(p)
        if cls == "other":
            continue
        cycle = clean_ws(p.get("Cycle"))
        stage = " / ".join(x for x in [cycle, clean_ws(p.get("Stage"))] if x)
        notes = []
        if p.get("Developer"):
            notes.append(f"Developer: {clean_ws(p['Developer'])}")
        if p.get("MWEnergy") and p.get("MWCapacity"):
            notes.append(f"Energy MW {p['MWEnergy']}, capacity MW {p['MWCapacity']}")
        out.append({
            "source": "PJM",
            "queue_id": p.get("ProjectNumber"),
            "project_name": clean_ws(p.get("CommercialName")),
            "county": clean_ws(p.get("County")),
            "state": clean_ws(p.get("State")),
            "fuel": fuel,
            "facility_type": clean_ws(p.get("ProjectType")),
            "mw": pjm_mw(p),
            "status": clean_ws(p.get("Status")),
            "stage": stage,
            "queue_date": pjm_date(p.get("SubmittedDate")),
            "in_service": pjm_date(p.get("ActualInServiceDate") or p.get("ProjectedInServiceDate")
                                   or p.get("RequestedInServiceDate")),
            "withdrawn": pjm_date(p.get("WithdrawalDate") or p.get("WithdrawnDate")),
            "poi": clean_ws(p.get("Name")),
            "owner": clean_ws(p.get("TransmissionOwner")),
            "note": "; ".join(notes),
            "url": PJM_CYCLE_PAGE if kind == "cycle" else PJM_SERIAL_PAGE,
            "gas_oil": cls == "gas_oil",
            "fuel_unknown": cls == "unknown",
        })
    return out


def fetch_pjm():
    """(serial XML text, cycle XML text). The cycle file is a form post, so it goes through curl."""
    import subprocess
    from fetch import CHROME_UA
    serial = fetch_page(PJM_SERIAL_XML, timeout=180)
    if serial.status != "200":
        raise RuntimeError(f"PJM serial queue XML HTTP {serial.status}")
    model = json.dumps({"GridName": "ProjectTransition", "ItemType": 0, "Items": [], "Paginator": None,
                        "Sort": "", "SortDirection": "", "RelatedGridsFilters": ""})
    r = subprocess.run(["curl", "-s", "--compressed", "-m", "180", "-A", CHROME_UA, "-X", "POST",
                        "--data-urlencode", f"jsonModel={model}", PJM_CYCLE_POST],
                       capture_output=True, text=True)
    if "<Projects>" not in r.stdout:
        raise RuntimeError("PJM cycle XML post returned no projects")
    return serial.text, r.stdout


# ----------------------------------------------------------------- SPP ---

SPP_GAS_OIL = re.compile(r"\bgas\b|\bctg?\b|combined cycle|combustion turbine|\boil\b|diesel|reciprocating", re.I)


def spp_rows(text):
    """(rows as dicts with stripped header names, 'Last Updated On' date) from the SPP active CSV."""
    import csv
    import io
    lines = text.lstrip("﻿").splitlines()
    updated = ""
    if lines and lines[0].startswith(('"Last Updated', "Last Updated")):
        updated = pjm_date(next(csv.reader([lines[0]]))[1])
        lines = lines[1:]
    rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items()}
            for r in csv.DictReader(io.StringIO("\n".join(lines)))]
    return rows, updated


def spp_mw(r):
    for key in ("Nameplate Capacity", "Capacity", "MAX Summer MW"):
        try:
            v = float(r.get(key) or "")
        except ValueError:
            continue
        if v > 0:
            return v
    return None


def spp_fuel_class(r):
    """('gas_oil'|'unknown'|'other', fuel text)."""
    fuel, gen = r.get("Fuel Type", ""), r.get("Generation Type", "")
    if SPP_GAS_OIL.search(fuel):
        return "gas_oil", fuel
    if re.fullmatch(r"thermal", gen, re.I) and not fuel:
        return "unknown", "(not shown)"
    return "other", fuel or gen


def spp_entries(rows, cfg, state):
    """Every row of the state; gas or oil flagged, Thermal with no fuel kept as a fuel-unknown lead."""
    out = []
    for r in rows:
        if r.get("State") != state:
            continue
        cls, fuel = spp_fuel_class(r)
        notes = []
        if r.get("Commercial Operation Date"):
            notes.append(f"Commercial operation date {pjm_date(r['Commercial Operation Date'])}")
        if r.get("Nameplate Capacity") not in ("", "0") and r.get("Capacity"):
            notes.append(f"Nameplate {r['Nameplate Capacity']} MW, capacity {r['Capacity']} MW")
        out.append({
            "source": "SPP",
            "queue_id": r.get("Generation Interconnection Number"),
            "project_name": "",
            "county": r.get("Nearest Town or County", ""),
            "state": state,
            "fuel": fuel,
            "facility_type": r.get("Generation Type", ""),
            "mw": spp_mw(r),
            "status": r.get("Status", ""),
            "stage": r.get("Current Cluster", ""),
            "queue_date": pjm_date(r.get("Request Received")),
            "in_service": pjm_date(r.get("In-Service Date")),
            "withdrawn": pjm_date(r.get("Date Withdrawn")),
            "poi": r.get("Substation or Line", ""),
            "owner": r.get("TO at POI", ""),
            "note": "; ".join(notes),
            "url": SPP_PAGE,
            "gas_oil": cls == "gas_oil",
            "fuel_unknown": cls == "unknown",
        })
    return out


def fetch_spp():
    page = fetch_page(SPP_CSV, timeout=120)
    if page.status != "200" or "Generation Interconnection Number" not in page.text:
        raise RuntimeError(f"SPP active queue CSV HTTP {page.status}")
    return page.text


# ---------------------------------------------------------------- LBNL ---

LBNL_GAS_OIL = re.compile(r"\b(gas|oil|diesel)\b", re.I)


def lbnl_file_url():
    """The current data file's address, read from the Queued Up page (the file name carries the year)."""
    page = fetch_page(LBNL_PAGE, timeout=60)
    if page.status != "200":
        raise RuntimeError(f"LBNL page HTTP {page.status}")
    m = re.search(r'href="([^"]*LBNL_Ix_Queue_Data_File[^"]*\.xlsx)"', page.text, re.I)
    if not m:
        raise RuntimeError("LBNL page names no LBNL_Ix_Queue_Data_File*.xlsx link")
    href = m.group(1)
    return href if href.startswith("http") else "https://emp.lbl.gov" + href


def fetch_lbnl():
    """Path to the cached workbook and its address; downloads again when older than a week."""
    import subprocess
    LBNL_CACHE.mkdir(parents=True, exist_ok=True)
    url = lbnl_file_url()
    dest = LBNL_CACHE / url.rsplit("/", 1)[-1]
    fresh = dest.exists() and (dt.datetime.now().timestamp() - dest.stat().st_mtime) < LBNL_MAX_AGE_DAYS * 86400
    if not fresh:
        tmp = dest.with_suffix(".part")
        subprocess.run(["curl", "-sSL", "--compressed", "-A", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
                        "-o", str(tmp), "--fail", url], check=True, timeout=600)
        if tmp.read_bytes()[:4] != b"PK\x03\x04":
            raise RuntimeError(f"LBNL download is not a workbook: {url}")
        tmp.replace(dest)
    return dest, url


def lbnl_rows(path):
    """Every row of the complete queue tab as a dict (the header is the second row)."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    it = wb[LBNL_SHEET].iter_rows(values_only=True)
    next(it)
    head = [str(h).strip() if h is not None else "" for h in next(it)]
    rows = [dict(zip(head, r)) for r in it if any(v is not None for v in r)]
    wb.close()
    return rows


def lbnl_day(v):
    return v.date().isoformat() if isinstance(v, dt.datetime) else (str(v)[:10] if v else "")


def lbnl_entries(rows, cfg, state, market, url):
    """The state's requests in one utility queue (the settings map market -> LBNL entity code)."""
    code = (cfg.get("lbnl_entities") or {}).get(market)
    out = []
    for r in rows:
        if r.get("state") != state or r.get("entity") != code:
            continue
        types = " ".join(str(r.get(k) or "") for k in ("type_clean", "type_1", "type_2", "type_3"))
        gas_oil = bool(LBNL_GAS_OIL.search(types))
        status = str(r.get("q_status") or "")
        try:
            mw = float(r["mw_1"]) if r.get("mw_1") not in (None, "") else None
        except (TypeError, ValueError):
            mw = None
        out.append({
            "source": market,
            "queue_id": str(r.get("q_id")),
            "project_name": clean_ws(r.get("project_name") or ""),
            "county": clean_ws(r.get("county") or ""),
            "state": state,
            "fuel": clean_ws(r.get("type_clean") or "") or "(not shown)",
            "facility_type": clean_ws(r.get("project_type") or ""),
            "mw": mw,
            "status": status,
            "stage": " / ".join(clean_ws(x) for x in [r.get("cluster"), r.get("IA_phase_clean")] if x),
            "queue_date": lbnl_day(r.get("q_date")),
            "in_service": lbnl_day(r.get("on_date") or r.get("prop_date")),
            "withdrawn": lbnl_day(r.get("wd_date")) if status == "withdrawn" else "",
            "poi": clean_ws(r.get("poi_name") or ""),
            "owner": clean_ws(r.get("developer") or ""),
            "url": url,
            "note": f"Berkeley Lab file row for {market} request {r.get('q_id')}, project type {r.get('project_type')}",
            "gas_oil": gas_oil,
            "fuel_unknown": not gas_oil and bool(re.fullmatch(r"\s*(other)?\s*", str(r.get("type_clean") or ""), re.I)),
        })
    return out


# --------------------------------------------------------------- ERCOT ---

def ercot_latest(listing_html):
    """(file name, doclookupId, posting date YYYYMMDD) of the newest GIS report in the MIS listing."""
    best = None
    for m in re.finditer(r"RPT\.00015933\.\d+\.(\d{8})\.\d+\.(GIS_Report[^<]*?\.xlsx)</td>.*?doclookupId=(\d+)",
                         listing_html, re.S):
        day, name, doc = m.groups()
        if best is None or day > best[2]:
            best = (name, doc, day)
    if not best:
        raise RuntimeError("ERCOT report listing names no GIS_Report workbook")
    return best


def fetch_ercot():
    """(path to the cached newest GIS workbook, its address); downloads again when not cached this week."""
    import subprocess
    ERCOT_CACHE.mkdir(parents=True, exist_ok=True)
    page = fetch_page(ERCOT_LIST, timeout=60)
    if page.status != "200":
        raise RuntimeError(f"ERCOT report listing HTTP {page.status}")
    name, doc, day = ercot_latest(page.text)
    url = ERCOT_DOWNLOAD + doc
    dest = ERCOT_CACHE / f"{day}_{name}"
    fresh = dest.exists() and (dt.datetime.now().timestamp() - dest.stat().st_mtime) < ERCOT_MAX_AGE_DAYS * 86400
    if not fresh:
        tmp = dest.with_suffix(".part")
        subprocess.run(["curl", "-sSL", "--compressed", "-A", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
                        "-o", str(tmp), "--fail", url], check=True, timeout=300)
        if tmp.read_bytes()[:4] != b"PK\x03\x04":
            raise RuntimeError(f"ERCOT download is not a workbook: {url}")
        tmp.replace(dest)
        log_download(dest, url, "pull_queues.py ERCOT GIS report")  # no-op outside scopes/, like the LBNL cache
    return dest, url


def _ercot_table(ws, first_header="INR"):
    """Dict rows of a tab whose header row starts with `first_header`; rows with no INR are dropped."""
    head, out = None, []
    for r in ws.iter_rows(values_only=True):
        if head is None:
            if r and str(r[0] or "").strip() == first_header:
                head = [clean_ws(h) if h is not None else "" for h in r]
            continue
        row = {h: v for h, v in zip(head, r) if h}
        if "INR" in str(row.get("INR") or ""):
            out.append(row)
    return out


def ercot_read(path):
    """{'large': rows, 'small': rows, 'inactive': rows, 'cancelled': rows, 'commercial': set of INR}."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    names = set(wb.sheetnames)
    out = {"large": [], "small": [], "inactive": [], "cancelled": [], "commercial": set()}
    for key, tab in (("large", "Project Details - Large Gen"), ("small", "Project Details - Small Gen"),
                     ("inactive", "Inactive Projects"), ("cancelled", "Cancellation Update")):
        if tab in names:
            out[key] = _ercot_table(wb[tab])
    if "Commissioning Update" in names:
        for r in _ercot_table(wb["Commissioning Update"], "Commissioning Category"):
            if str(r.get("Commissioning Category") or "").startswith("Commercial Operation"):
                out["commercial"].add(clean_ws(r.get("INR")))
    wb.close()
    return out


def ercot_mw(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None  # zero or a negative repower net change: size not shown


def ercot_day(v):
    if isinstance(v, dt.datetime):
        return v.date().isoformat()
    return str(v)[:10] if v else ""


def ercot_entries(data, cfg, state):
    """Gas, oil and fuel-not-shown requests of ERCOT (all in Texas, so none for another state).
    Live requests come from the large and small generator tabs; inactive and cancelled gas or oil
    requests not on those tabs are kept as withdrawn."""
    if state != "TX":
        return []
    out, seen = [], set()
    commercial = data.get("commercial") or set()

    def base(inr, name, fuel, county, mw, owner, tech):
        fuel = clean_ws(fuel)
        return {
            "source": "ERCOT", "queue_id": clean_ws(inr), "project_name": clean_ws(name),
            "county": clean_ws(county), "state": "TX",
            "fuel": fuel or "(not shown)", "facility_type": clean_ws(tech), "mw": ercot_mw(mw),
            "owner": clean_ws(owner), "url": ERCOT_LIST,
            "gas_oil": fuel.upper() in ("GAS", "OIL", "DIESEL", "NATURAL GAS"),
            "fuel_unknown": fuel == "",
        }

    for kind, rows in (("Large", data.get("large") or []), ("Small", data.get("small") or [])):
        for r in rows:
            e = base(r.get("INR"), r.get("Project Name"), r.get("Fuel") or "", r.get("County"),
                     r.get("Capacity (MW)"), r.get("Interconnecting Entity"), r.get("Technology"))
            seen.add(e["queue_id"])
            if not (e["gas_oil"] or e["fuel_unknown"]):
                continue
            e["fuel"] = {"GAS": "Gas", "OIL": "Oil"}.get(e["fuel"].upper(), e["fuel"])
            sync, ener = r.get("Approved for Synchronization"), r.get("Approved for Energization")
            if e["queue_id"] in commercial:
                status = "In Service"
            elif sync:
                status = f"Synchronized {ercot_day(sync)}, commissioning"
            elif ener:
                status = f"Energized {ercot_day(ener)}, commissioning"
            else:
                status = "Active"
            notes = []
            for label, key in (("screening study complete", "Screening Study Complete"),
                               ("full interconnection study requested", "FIS Requested"),
                               ("full interconnection study approved", "FIS Approved"),
                               ("interconnection agreement signed", "IA Signed")):
                if r.get(key):
                    notes.append(f"{label} {ercot_day(r[key])}")
            if r.get("Comment"):
                notes.append(f"ERCOT comment: {clean_ws(r['Comment'])}")
            if ercot_mw(r.get("Capacity (MW)")) is None:
                notes.append(f"capacity shown as {r.get('Capacity (MW)')} MW (a repower is reported as net change)")
            e.update({
                "status": status,
                "stage": f"{kind} generator" + (f" / {clean_ws(r.get('GIM Study Phase'))}" if r.get("GIM Study Phase") else ""),
                "queue_date": ercot_day(r.get("Screening Study Started") or r.get("FIS Requested")),
                "in_service": ercot_day(r.get("Projected COD")),
                "withdrawn": "",
                "poi": clean_ws(r.get("POI Location")),
                "note": "; ".join(notes),
            })
            out.append(e)
    for kind, rows, dkey in (("Inactive", data.get("inactive") or [], "Inactive Date"),
                             ("Cancelled", data.get("cancelled") or [], "Cancel Date")):
        for r in rows:
            inr = clean_ws(r.get("INR"))
            if inr in seen:
                continue
            e = base(inr, r.get("Project Name"), r.get("Fuel") or "", r.get("County"), r.get("MW **"),
                     "", r.get("Size Category"))
            if not (e["gas_oil"] or e["fuel_unknown"]):
                continue
            seen.add(inr)
            e.update({"status": f"{kind} (withdrawn from the queue)", "stage": f"{kind} projects tab",
                      "queue_date": "", "in_service": "", "withdrawn": ercot_day(r.get(dkey)), "poi": "",
                      "note": f"{kind} {ercot_day(r.get(dkey))}"})
            out.append(e)
    return out


# ---------------------------------------------------------------- match ---

def load_plants(state_name, known, csv_path=None):
    """One dict per plant of the state in the scoped export (unit rows grouped)."""
    d = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    d = d[d["State/Province"] == state_name]
    plants = []
    for pid, rows in d.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        if re.search(r"IRP power station", str(r["Plant name"])):
            continue
        city = r.get("City") if isinstance(r.get("City"), str) else ""
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": r["Plant name"], "city": city,
                       "county": norm_county(county) if isinstance(county, str) else "",
                       "known": known.get(pid, [])})
    return plants


def match_entry(plant, e):
    """A hand-checked pattern hits the point of interconnection, project name or developer,
    or a gas or oil entry is in the plant's county."""
    text = f"{e['poi']} {e['project_name']} {e.get('note', '')}"
    if any(re.search(p, text, re.I) for p in plant["known"]):
        return "point of interconnection or name matches the plant"
    if plant["county"] and e["gas_oil"] and norm_county(e["county"]) == plant["county"]:
        return "same county, gas or oil, check it is this plant"
    return None


def match_all(plants, entries):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for i, e in enumerate(entries):
        e["matched"] = []
        if not (e["gas_oil"] or e.get("fuel_unknown")):
            continue
        hits = [(p, match_entry(p, e)) for p in plants]
        hits = [(p, how) for p, how in hits if how and (e["gas_oil"] or not how.startswith("same county"))]
        # a hand-checked name hit beats the plants that only share the county
        if any(not how.startswith("same county") for _, how in hits):
            hits = [(p, how) for p, how in hits if not how.startswith("same county")]
        for p, how in hits:
            e["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
            by_plant[p["id"]].append(i)
            matched.add(i)
    return by_plant, matched


# --------------------------------------------------------- completeness ---

def entry_key(e):
    """The key a coverage.json `queues` answer uses: "MISO J3923"."""
    return f"{e['source']} {e['queue_id']}"


def needs_answer(entries, threshold=50):
    """Entries the batch must answer: gas, oil or fuel not shown; not withdrawn; at the
    threshold or size not shown; an in-service request only when it matched no GEM plant."""
    out = []
    for e in entries:
        if not (e.get("gas_oil") or e.get("fuel_unknown")):
            continue
        if e.get("withdrawn") or WITHDRAWN.search(str(e.get("status") or "")):
            continue
        if e.get("mw") not in (None, "") and 0 < float(e["mw"]) < threshold:  # 0 means not shown
            continue
        if IN_SERVICE.search(str(e.get("status") or "")) and e.get("matched"):
            continue
        out.append(e)
    return out


def source_record(name, market, url, how, rows=None, state_rows=None, entries=(), floor=None):
    """One sources[] item with the completeness fields the gate reads."""
    short = rows is not None and floor is not None and rows < MIN_ROWS.get(floor, 0)
    return {"name": name, "market": market, "url": url, "how": how, "reached": rows is not None,
            "rows_read": rows, "min_rows": MIN_ROWS.get(floor) if floor else None, "short": short,
            "state_rows": state_rows,
            "gas_oil": sum(1 for e in entries if e.get("gas_oil")),
            "fuel_unknown": sum(1 for e in entries if e.get("fuel_unknown"))}


def completeness_line(s):
    if not s.get("reached"):
        return f"{s['name']}: {s['how']}"
    line = (f"{s['name']}: {s['rows_read']} rows read, {s['state_rows']} for the state, "
            f"{s['gas_oil']} gas or oil, {s['fuel_unknown']} fuel not shown")
    return line + (f"; SHORT, fewer than {s['min_rows']} rows, rerun" if s.get("short") else "")


# --------------------------------------------------------------- output ---

def fmt_mw(mw):
    return "" if mw in (None, "") else f"{mw:g} MW"


def entry_line(e):
    bits = [f"{e['source']} {e['queue_id']}", e["fuel"] or e["facility_type"], fmt_mw(e["mw"]),
            ("nearest town or county: " + e["county"] if e["source"] == "SPP"
             else norm_county(e["county"]).title() + " County") if e["county"] else "", e["status"],
            f"queued {e['queue_date']}" if e["queue_date"] else "",
            f"in service {e['in_service']}" if e["in_service"] else "",
            f"point of interconnection: {e['poi']}" if e["poi"] else "", e["owner"]]
    return "; ".join(b for b in bits if b)


def write_outputs(out_dir, state_name, plants, entries, by_plant, matched, sources, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    unmatched = [e for i, e in enumerate(entries) if e["gas_oil"] and i not in matched]
    unknown = [e for e in entries if e.get("fuel_unknown")]
    data = {"generated": today, "sources": sources, "entries": entries,
            "by_plant": {pid: [entries[i]["queue_id"] for i in ix] for pid, ix in by_plant.items()},
            "unmatched_gas_oil": [e["queue_id"] for e in unmatched],
            "hidden_fuel_leads": [e["queue_id"] for e in unknown],
            "needs_answer": [entry_key(e) for e in needs_answer(entries)]}
    (out_dir / "queues.json").write_text(json.dumps(data, indent=1, default=str))
    L = [f"# {state_name} interconnection queues, gas and oil ({today})", "",
         "A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.", ""]
    L += ["## Sources", ""]
    for s in sources:
        L.append(f"- {s['name']}: {s['how']} ({s['url']})")
    L += ["", "## Completeness", ""]
    L += [f"- {completeness_line(s)}" for s in sources]
    L += ["", f"Requests to answer in coverage.json under `queues`: {len(data['needs_answer'])}.", ""]
    L += [f"- {k}" for k in data["needs_answer"]]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        ix = by_plant.get(p["id"], [])
        L.append(f"### {p['name']} ({p['id']}), {p['city']}, {p['county'].title()} County")
        L.append("")
        if not ix:
            L += ["No queue entry matched.", ""]
            continue
        for i in ix:
            e = entries[i]
            how = next(m["how"] for m in e["matched"] if m["plant_id"] == p["id"])
            L.append(f"- {entry_line(e)} ({how}). Citation: {e['url']}")
        L.append("")
    L += ["## Gas and oil entries that match no GEM plant (possible new plants or uprates)", ""]
    for e in sorted(unmatched, key=lambda x: (x["source"], str(x["queue_id"]))):
        L.append(f"- {entry_line(e)}. Citation: {e['url']}")
    L += ["", "## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)", "",
          "MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.", ""]
    for e in sorted(unknown, key=lambda x: -(x["mw"] or 0)):
        if (e["mw"] or 0) >= 50:
            L.append(f"- {entry_line(e)}")
    (out_dir / "queues.md").write_text("\n".join(L) + "\n")
    return unmatched, unknown


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--state", required=True, help="postal code with a scopes/us-<st>/queues.json, for example MI")
    ap.add_argument("--scope", help="batch scope, default us-<state>")
    ap.add_argument("--out", help="output folder, default batches/<scope>/harvest")
    ap.add_argument("--ercot-file", metavar="GIS_XLSX", help="read this saved ERCOT GIS workbook instead of downloading the newest")
    ap.add_argument("--match-only", metavar="QUEUES_JSON", help="re-match a saved queues.json, no network")
    a = ap.parse_args()
    st = a.state.upper()
    if st not in STATES:
        sys.exit(f"ERROR: no settings for {st}; add scopes/us-{st.lower()}/queues.json (known: {', '.join(STATES)})")
    cfg = STATES[st]
    scope = a.scope or f"us-{st.lower()}"
    out_dir = Path(a.out) if a.out else REPO / "batches" / scope / "harvest"
    plants = load_plants(cfg["name"], cfg["known"])
    today = dt.date.today().isoformat()
    sources = []
    if a.match_only:
        saved = json.loads(Path(a.match_only).read_text())
        entries, sources = saved["entries"], saved["sources"]
    else:
        entries = []
        if "MISO" in cfg["markets"]:
            try:
                projects = fetch_miso()
                ms, shared = miso_entries(projects, cfg, st)
                entries += ms
                eras = sum(1 for e in ms if str(e["stage"]).startswith("ERAS"))
                unplaced = sum(1 for p in projects if not (p.get("state") or "").strip()
                               and not clean_ws(p.get("transmissionOwner")))
                sources.append(source_record(
                    "MISO generator interconnection queue (includes ERAS rows)", "MISO", MISO_PAGE,
                    f"open JSON {MISO_API}, plain GET; {len(projects)} projects, "
                    f"{sum(1 for e in ms if e['state'] == st)} in {cfg['name']}, "
                    f"{sum(1 for e in ms if e['state'] != st)} state-hidden leads of the state's own owners, "
                    f"{eras} ERAS rows, {shared} state-hidden entries of owners shared with other states not kept, "
                    f"{unplaced} entries with neither state nor owner shown",
                    rows=len(projects), state_rows=len(ms), entries=ms, floor="MISO"))
            except Exception as e:  # noqa: BLE001
                log(f"MISO failed: {e}")
                sources.append(source_record("MISO", "MISO", MISO_PAGE, f"NOT REACHED: {e}"))
        if "PJM" in cfg["markets"]:
            try:
                serial_xml, cycle_xml = fetch_pjm()
                serial, cycle = pjm_projects(serial_xml), pjm_projects(cycle_xml)
                ps = pjm_entries(serial, cfg, "serial")
                pc = pjm_entries(cycle, cfg, "cycle")
                seen = {e["queue_id"] for e in ps}
                pc = [e for e in pc if e["queue_id"] not in seen]
                entries += ps + pc
                in_state = lambda ps_: sum(1 for x in ps_ if clean_ws(x.get("State")) in cfg["pjm_states"])  # noqa: E731
                sources.append(source_record(
                    "PJM serial queue (A01 through AJ1)", "PJM", PJM_SERIAL_PAGE,
                    f"open XML {PJM_SERIAL_XML}, plain GET; {len(ps)} {cfg['name']} gas, oil or thermal-unknown entries",
                    rows=len(serial), state_rows=in_state(serial), entries=ps, floor="PJM serial"))
                sources.append(source_record(
                    "PJM cycle queue (Transition Cycle 1 and 2, Cycle 1)", "PJM", PJM_CYCLE_PAGE,
                    f"open XML posted to {PJM_CYCLE_POST} with an empty grid filter; {len(pc)} {cfg['name']} gas, oil or thermal-unknown entries",
                    rows=len(cycle), state_rows=in_state(cycle), entries=pc, floor="PJM cycle"))
            except Exception as e:  # noqa: BLE001
                log(f"PJM failed: {e}")
                sources.append(source_record("PJM", "PJM", PJM_SERIAL_PAGE, f"NOT REACHED: {e}"))
        if "SPP" in cfg["markets"]:
            try:
                rows, updated = spp_rows(fetch_spp())
                sp = spp_entries(rows, cfg, st)
                entries += sp
                sources.append(source_record(
                    "SPP generator interconnection active queue (includes ERAS rows)", "SPP", SPP_PAGE,
                    f"open CSV {SPP_CSV}, plain GET; last updated {updated or 'not shown'}; "
                    f"{len(rows)} requests, {len(sp)} in {cfg['name']}, "
                    f"{sum(1 for e in sp if e['gas_oil'])} gas or oil, "
                    f"{sum(1 for e in sp if e['fuel_unknown'])} thermal with no fuel shown",
                    rows=len(rows), state_rows=len(sp), entries=sp, floor="SPP"))
            except Exception as e:  # noqa: BLE001
                log(f"SPP failed: {e}")
                sources.append(source_record("SPP", "SPP", SPP_PAGE, f"NOT REACHED: {e}"))
        if "ERCOT" in cfg["markets"]:
            try:
                path, url = (Path(a.ercot_file), ERCOT_LIST) if a.ercot_file else fetch_ercot()
                data = ercot_read(path)
                ee = ercot_entries(data, cfg, st)
                nrows = len(data["large"]) + len(data["small"])
                entries += ee
                sources.append(source_record(
                    "ERCOT Generator Interconnection Status (GIS) report", "ERCOT", ERCOT_LIST,
                    f"open workbook {path.name} from the ERCOT report listing {ERCOT_LIST}, plain GET; "
                    f"{len(data['large'])} large and {len(data['small'])} small generator requests, "
                    f"{len(data['inactive'])} inactive, {len(data['cancelled'])} cancelled this month; "
                    f"{len(ee)} {cfg['name']} gas, oil or fuel-not-shown requests"
                    + ("" if st == "TX" else " (ERCOT serves Texas only)")
                    + "; ERCOT lists a request only after it asks for a Full Interconnection Study, "
                      "so a brand-new request can be missing",
                    rows=nrows, state_rows=nrows if st == "TX" else 0, entries=ee, floor="ERCOT"))
            except Exception as e:  # noqa: BLE001
                log(f"ERCOT failed: {e}")
                sources.append(source_record("ERCOT", "ERCOT", ERCOT_LIST, f"NOT REACHED: {e}"))
        lbnl_markets = [m for m in cfg["markets"] if m in (cfg.get("lbnl_entities") or {}) and m != "ERCOT"]
        if lbnl_markets:
            try:
                path, url = fetch_lbnl()
                rows = lbnl_rows(path)
                cutoff = max((r.get("q_date") for r in rows if isinstance(r.get("q_date"), dt.datetime)), default=None)
                for m in lbnl_markets:
                    le = lbnl_entries(rows, cfg, st, m, url)
                    entries += le
                    sources.append(source_record(
                        f"{m} queue, read from the Berkeley Lab Queued Up file", m, url,
                        f"open workbook {url}, tab \"{LBNL_SHEET}\", plain GET; {len(rows)} requests in the file, "
                        f"{len(le)} {cfg['name']} requests in the {cfg['lbnl_entities'][m]} queue; newest queue date in the file "
                        f"{lbnl_day(cutoff) or 'not shown'}, so requests filed after that are missing",
                        rows=len(rows), state_rows=len(le), entries=le, floor="LBNL"))
            except Exception as e:  # noqa: BLE001
                log(f"LBNL failed: {e}")
                for m in lbnl_markets:
                    sources.append(source_record(m, m, LBNL_PAGE, f"NOT REACHED: {e}"))
        for m in cfg["markets"]:
            if m not in READERS and m not in lbnl_markets:
                sources.append(source_record(
                    m, m, "", f"NO READER: pull_queues.py cannot read the {m} queue yet; read it by hand "
                              "and answer it in coverage.json under queues, key \"market " + m + "\""))
    by_plant, matched = match_all(plants, entries)
    unmatched, unknown = write_outputs(out_dir, cfg["name"], plants, entries, by_plant, matched, sources, today)
    for src in sorted({e["source"] for e in entries}):
        es = [e for e in entries if e["source"] == src]
        log(f"{src}: {sum(1 for e in es if e['gas_oil'])} gas or oil, "
            f"{sum(1 for e in es if e['gas_oil'] and e['matched'])} matched, "
            f"{sum(1 for e in es if e['gas_oil'] and not e['matched'])} unmatched, "
            f"{sum(1 for e in es if e.get('fuel_unknown'))} fuel-unknown leads")
    log(f"{len(entries)} entries; {len(matched)} matched; {len(unmatched)} unmatched gas or oil; {len(unknown)} fuel-hidden leads")
    for s_ in sources:
        log(f"completeness: {completeness_line(s_)}")
    log(f"requests to answer in coverage.json under queues: {len(needs_answer(entries))}")
    for p in plants:
        log(f"  {p['name']}: {len(by_plant[p['id']])}")


if __name__ == "__main__":
    main()
