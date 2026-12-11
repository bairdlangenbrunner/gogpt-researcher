"""
Harvest North Carolina air permit records before a research sweep (scope us-nc).

North Carolina's Division of Air Quality (DAQ, in the Department of Environmental Quality) issues every air permit outside tribal land.
What was found on 2026-12-10, all with no login:

  1. Active permit list (open, one file). https://files.nc.gov/deq/Air%20Quality/permits/aapa_reports/all_permitted.xlsx holds every
     active permit (about 1,625 rows): facility name, seven digit Facility ID, address, county, SIC, permit number, class and the
     address of the facility's latest permit in the records system.
  2. Applications under review (open, one file). .../aapa.xlsx lists every application DAQ is working (about 360 rows): facility,
     application number and type, received date, current status, public notice and hearing dates. A new data center or plant shows
     here before it has a permit.
  3. The records system. https://edocs.deq.nc.gov/AirQuality/ is a Laserfiche WebLink repository (same product as the Oklahoma
     Corporation Commission site). A session cookie from Welcome.aspx, then JSON posts to SearchService.aspx/GetSearchListing.
     A search by Facility ID answers in a few seconds ({[]:[Facility ID]="7300029", [Document Group]="Permitting"}); a facility name
     search ({[]:[Facility Name]="*Data Center*"}) can take over a minute. Files download from ElectronicFile.aspx?docid=<id>.
  4. The notice feed. https://www.deq.nc.gov/public-notices-hearings?field_agency_department_target_id=122 lists the air quality
     notices and comment periods (it lists only permits that went to public notice; it is not the permit record).

Steps:
  1. Read the active list and the applications list.
  2. Match every facility to the scope's GEM plants (PLANTS below: a name pattern and the hand-checked Facility IDs) and flag every
     facility that looks like a power plant or a data center (SIC, name) as a lead.
  3. For each matched plant facility and each lead, list its Permitting and Public Participation documents in the records system,
     download the newest signed permit, application, permit review, draft permit, public notice and fact sheet (--docs of them, newest
     first), extract the text with pdftotext and keep the engine, turbine, boiler and size lines.
  4. Name-search the records system for data center words (a facility the active list does not hold: an exempt site, a facility with
     only an application) and read the notice feed.
  5. Write scopes/us-nc/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and batches/us-nc/harvest/facilities.json
     (the shared file data_center_fleets.py and build_state_brief.py read: matched and unmatched lists of dicts with name, srn, codes,
     city, county, permits, applications and docs).

Offline: `python scopes/us-nc/harvest_permits.py --match-only` rebuilds every output from the saved list files, the saved document
lists and the saved texts under scopes/us-nc/work/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import nc_lib as nc  # noqa: E402
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, SIZE, clean, clean_ws, harvest_out, log_download, pick, report_failure  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-nc"
STATE = "North Carolina"
FILES = "https://files.nc.gov/deq/Air%20Quality/permits/aapa_reports/"
ACTIVE = FILES + "all_permitted.xlsx"
PENDING = FILES + "aapa.xlsx"
NOTICES = "https://www.deq.nc.gov/public-notices-hearings?field_agency_department_target_id=122&title="
EDOCS = "https://edocs.deq.nc.gov/AirQuality/"

# GEM plant -> name pattern and the DAQ Facility IDs checked by hand on 2026-12-10 against the active list (name, city, county).
# A plant with no ID is matched by its pattern on a power-like row only.
PLANTS = {
    "L100000402128": {"rx": r"ncemc.*anson|anson county gener", "ids": ["0400050"]},
    "L100000104071": {"rx": r"asheville", "ids": []},
    "L100001080696": {"rx": r"belews creek", "ids": ["8500004"]},
    "L100000104073": {"rx": r"buck (steam|combined)", "ids": ["8000004"]},
    "L100000401946": {"rx": r"butler[- ]warner", "ids": ["2600094"]},
    "L100000402282": {"rx": r"cleveland county gener", "ids": ["2300372"]},
    "L100000104076": {"rx": r"dan river", "ids": ["7900015"]},
    "L100001080698": {"rx": r"davie[- ]davidson", "ids": []},
    "L100001080717": {"rx": r"fayetteville netzero", "ids": []},
    "L100001080712": {"rx": r"gastonia energy center", "ids": []},
    "L100001083380": {"rx": r"tapaha|google.*lenoir", "ids": ["1400204"]},
    "L100000402129": {"rx": r"ncemc.*hamlet|hamlet gener", "ids": ["7700082"]},
    "L100000104075": {"rx": r"cliffside|rogers energy", "ids": ["8100028"]},
    "L100000402150": {"rx": r"kings mountain energy", "ids": ["2300383"]},
    "L100001080716": {"rx": r"kingsboro", "ids": []},
    "L100000401883": {"rx": r"l\.? ?v\.? sutton|sutton electric", "ids": ["6500036"]},
    "L100000104080": {"rx": r"h\.? ?f\.? lee|lee steam", "ids": ["9600017"]},
    "L100000401861": {"rx": r"lincoln comb|lcts", "ids": ["5500082"]},
    "L100000104082": {"rx": r"marshall steam", "ids": ["1800073"]},
    "L100001083381": {"rx": r"new hill digital", "ids": []},
    "L100000402425": {"rx": r"reidsville energy", "ids": []},
    "L100000401863": {"rx": r"rockingham co.*comb", "ids": ["7900156"]},
    "L100000409223": {"rx": r"rosemary power", "ids": ["4200170"]},
    "L100000402288": {"rx": r"plant rowan county|rowan power", "ids": ["8000163"]},
    "L100000104086": {"rx": r"roxboro steam", "ids": ["7300029"]},
    "L100000401885": {"rx": r"richmond county turbines|sherwood", "ids": ["7700070"]},
    "L100001080720": {"rx": r"tarboro netzero", "ids": []},
    "L100000401886": {"rx": r"wayne county (power|plant|station)|wayne county cts?", "ids": []},
}
POWER_SIC = ("4911", "4931", "4939", "4961")
DC_SIC = ("7374", "7375", "7379", "7389")
POWER_NAME = re.compile(r"power|electric|energy|generat|cogen|turbine|fuel cell|peak|steam station|combined cycle|bloom|duke|ncemc|municipal power|"
                        r"public works comm|rng|biogas|landfill gas", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|digital|netzero|tech campus|cloud|colocation|"
                     r"microsoft|amazon data|apple inc|google|meta platforms|facebook|qts|t5 data|cyrone|cyrusone|vantage|aligned|switch|equinix|"
                     r"tapaha|natelli|vitis", re.I)
NOISE = re.compile(r"school|hospital|univers|church|college|prison|nursing|crematory|landfill gas-to|compressor station|pet |poultry power|"
                   r"wood products|lumber|quarry|asphalt|concrete|terminal|brewing|bakery", re.I)
# What a document's type means for the sweep, in the order the harvester downloads them.
WANT_TYPES = [("Permit Final Signed", 2), ("Permit Application", 2), ("Permit Review", 1), ("Draft Permit", 1), ("Public Notice", 1),
              ("Fact Sheet", 1), ("Permit Addendum", 1)]
ENGINE_LINE = re.compile(r"\b(ES|IS|IES)[- ]?\w*\b.*\b(generator|engine|turbine|boiler|heater|combustion|emergency|stationary)\b|"
                         r"\b(generators?|engines?|turbines?)\b.*\b(kW|MW|MMBtu|hp|horsepower)\b", re.I)
NAME_SEARCHES = ["*Data Center*", "*Datacenter*", "*NetZero*", "*Digital Campus*", "*Compute*", "*Tech Campus*", "*Crypto*", "*Bitcoin*"]


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------- the lists ---

def _xlsx_rows(path):
    import openpyxl
    import warnings
    warnings.simplefilter("ignore")
    ws = openpyxl.load_workbook(path, read_only=True).active
    return list(ws.iter_rows(values_only=True))


def _day(v):
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%Y-%m-%d")
    return clean_ws(v)


def parse_active(path):
    """Active permit list rows -> facility dicts."""
    rows = _xlsx_rows(path)
    head = next(i for i, r in enumerate(rows) if r and r[0] == "Facility Name")
    cols = {c: i for i, c in enumerate(rows[head])}
    out = []
    for r in rows[head + 1:]:
        if not r or not r[0]:
            continue
        g = lambda k: clean_ws(r[cols[k]]) if k in cols and r[cols[k]] is not None else ""  # noqa: E731
        out.append({"id": g("Facility ID"), "name": g("Facility Name"), "address": g("Facility Address Line 1"), "city": g("Facility City"),
                    "county": g("County"), "sic": g("SIC"), "permit": g("Permit #"), "class": g("Permit Class"),
                    "issued": _day(r[cols["Issue Date"]]) if "Issue Date" in cols else "", "expires": _day(r[cols["Expiration Date"]]) if "Expiration Date" in cols else "",
                    "lat": g("Latitude"), "lon": g("Longitude"), "latest": g("Link to Latest Permit (if avail)"), "region": g("Regional Office")})
    return out


def parse_pending(path):
    """Applications under review -> application dicts (facility id is the application number before the dot)."""
    rows = _xlsx_rows(path)
    head = next(i for i, r in enumerate(rows) if r and str(r[0]).startswith("Facility (Applicant)"))
    cols = {clean_ws(c): i for i, c in enumerate(rows[head]) if c}
    out = []
    for r in rows[head + 1:]:
        if not r or not r[0]:
            continue
        g = lambda k: clean_ws(r[cols[k]]) if k in cols and r[cols[k]] is not None else ""  # noqa: E731
        app = g("Permit Application No.")
        out.append({"name": g("Facility (Applicant) Name"), "city": g("City"), "county": g("County"), "sic": g("Standard Industrial Classification (SIC)"),
                    "permit": g("Facility Existing Permit No."), "class": g("Facility Classification"), "number": app, "id": app.split(".")[0],
                    "type": g("Permit Application Type"), "schedule": g("Permit Application Schedule"),
                    "received": _day(r[cols["Permit Application Received Date"]]) if "Permit Application Received Date" in cols else "",
                    "status": g("Current Status"), "public_notice": _day(r[cols["Public Notice Published Date"]]) if "Public Notice Published Date" in cols else "",
                    "hearing": _day(r[cols["Public Hearing Date"]]) if "Public Hearing Date" in cols else ""})
    return out


def parse_notices(html):
    """Event cards of the DAQ notice feed: title, address, comment period."""
    out = []
    for m in re.finditer(r'<a href="(/news/events/[^"]+)"[^>]*title="([^"]*)".*?<time>([^<]*)</time>', html, re.S):
        out.append({"title": clean_ws(clean(m.group(2))), "url": "https://www.deq.nc.gov" + m.group(1), "when": clean_ws(m.group(3))})
    return out


# ---------------------------------------------------------------- matching ---

def is_dc(f):
    return bool(DC_NAME.search(f["name"])) or f.get("sic", "") in DC_SIC


def is_power(f):
    if is_dc(f):
        return True
    if NOISE.search(f["name"]) and not re.search(r"duke|ncemc|municipal power|public works", f["name"], re.I):
        return False
    return f.get("sic", "") in POWER_SIC or bool(POWER_NAME.search(f["name"]))


def plant_of(f):
    for pid, p in PLANTS.items():
        if f["id"] and f["id"] in p["ids"]:
            return pid
    for pid, p in PLANTS.items():
        if not p["ids"] and re.search(p["rx"], f["name"], re.I) and is_power(f):
            return pid
    return ""


def doc_rank(d):
    for i, (t, _) in enumerate(WANT_TYPES):
        if d["type"].startswith(t):
            return i
    return len(WANT_TYPES)


def choose_docs(docs, limit):
    """The newest documents of each wanted type, wanted types first, at most `limit`."""
    picked, count = [], {}
    for d in sorted(docs, key=lambda d: d["date"], reverse=True):
        r = doc_rank(d)
        if r >= len(WANT_TYPES):
            continue
        t, cap = WANT_TYPES[r]
        if count.get(t, 0) < cap:
            count[t] = count.get(t, 0) + 1
            picked.append(d)
    picked.sort(key=lambda d: d["date"], reverse=True)
    picked.sort(key=doc_rank)
    return picked[:limit]


def pdf_facts(text):
    return {"equipment": pick(text, ENGINE_LINE, 16, lo=20, hi=300), "sizes": pick(text, SIZE, 12, lo=20, hi=300)}


def edocs_search_link(fid):
    return (EDOCS + "Search.aspx?dbid=0&searchcommand=%7B%5BFacility%5D%3A%5BFacility%20ID%5D%20%3D%20%22" + fid +
            "%22%7D&view=search")


# ----------------------------------------------------------------- records ---

def read_facility(lf, f, cache, limit, download=True):
    """Document list and saved texts of one facility. Returns {docs, read} (docs: every Permitting and Public Participation record)."""
    docs = []
    for group in ("Permitting", "Public Participation"):
        res = lf.search_all(f'{{[]:[Facility ID]="{f["id"]}", [Document Group]="{group}"}}', cap=400)
        if res is None:
            return {"docs": docs, "read": [], "error": f"records search for {group} failed three times"}
        docs += [nc.lf_doc(r, lf) for r in res]
    read = []
    folder = cache / f["id"]
    folder.mkdir(parents=True, exist_ok=True)
    for d in choose_docs(docs, limit):
        pdf, txt = folder / f"{d['entry_id']}.pdf", folder / f"{d['entry_id']}.txt"
        text = txt.read_text(encoding="utf-8", errors="replace") if txt.exists() else ""
        state = "read" if text.strip() else "not downloaded"
        if not text and download and lf.download(d["entry_id"], pdf):
            text = lib.pdf_text(pdf)
            txt.write_text(text, encoding="utf-8")
            log_download(txt, d["url"], "harvest_permits: text of the saved PDF")
            state = "read" if text.strip() else "saved, no text layer"
        read.append({**d, "state": state, "facts": pdf_facts(text) if text.strip() else {}})
    return {"docs": docs, "read": read}


def name_search(lf, term, since="1/1/2023"):
    """Facilities whose name matches term, from the records system (each is {id, name, county, city, docs})."""
    res = lf.search_all(f'{{[]:[Facility Name]="{term}", [Document Date]>="{since}"}}', cap=600)
    if res is None:
        return None
    by = {}
    for r in res:
        d = nc.lf_doc(r, lf)
        if not d["facility_id"]:
            continue
        f = by.setdefault(d["facility_id"], {"id": d["facility_id"], "name": d["facility"], "county": d["county"], "city": d["city"], "sic": "",
                                              "docs": []})
        f["docs"].append(d)
    return list(by.values())


# ------------------------------------------------------------------ output ---

def doc_dicts(docs, n=40):
    keep = [d for d in sorted(docs, key=lambda d: d["date"], reverse=True) if doc_rank(d) < len(WANT_TYPES)][:n]
    return [{"name": f"{d['type']} {d['name']}".strip(), "url": d["url"], "date": d["date"]} for d in keep]


def contract_facility(f, apps, docs):
    return {"key": f"daq-{f['id']}", "name": f["name"], "source": "NC DAQ active permit list and records system", "company": "", "county": f.get("county", ""),
            "city": f.get("city", ""), "address": f.get("address", ""), "srn": f["id"], "codes": [c for c in (f.get("sic"), f.get("class")) if c],
            "permits": [{"number": f["permit"], "type": f.get("class", ""), "status": "active", "issued": f.get("issued", "")}] if f.get("permit") else [],
            "applications": [{"number": a["number"], "type": f"{a['type']} {a['schedule']}".strip(), "received": a["received"]} for a in apps],
            "docs": docs, "activities": []}


def fac_line(f):
    return (f"- DAQ facility {f['name']}, Facility ID {f['id']}, {f.get('address') or 'address not shown'}, {f.get('city', '')}, {f.get('county', '')} County, "
            f"SIC {f.get('sic') or 'blank'}, permit {f.get('permit') or 'none listed'} ({f.get('class') or 'class not shown'}), "
            f"issued {f.get('issued') or 'date not shown'}, expires {f.get('expires') or 'date not shown'}")


def write_plant(path, plant, facs, apps_by, rec_by, stamp):
    L = [f"# North Carolina air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the DAQ active permit list, the applications under review list and the DAQ records system "
         "(edocs.deq.nc.gov/AirQuality). Every address below is citable as it stands. A text line is a lead: open the document and cite it there.", "",
         f"Harvested: {stamp}", "",
         f"GEM statuses: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs:
        L += ["No DAQ facility matched this plant by Facility ID or name. A planned or cancelled project often has none. Check _unmatched.md by city, "
              "county and owner, and the applications list in index.json.", ""]
    for f in facs:
        L += [fac_line(f), f"- Records system, every document of this facility: {edocs_search_link(f['id'])}"]
        if f.get("latest"):
            L.append(f"- Latest permit (address the DAQ list gives): {f['latest']}")
        for a in apps_by.get(f["id"], []):
            L.append(f"- Application under review {a['number']}: {a['type']} ({a['schedule']}), received {a['received'] or 'date not shown'}, "
                     f"status {a['status'] or 'not shown'}, public notice {a['public_notice'] or 'none yet'}, hearing {a['hearing'] or 'none'}")
        rec = rec_by.get(f["id"]) or {}
        if rec.get("error"):
            L.append(f"- Records not read: {rec['error']}")
        for d in rec.get("read", []):
            L.append(f"- {d['date'] or 'date not shown'} {d['type']} ({d['state']}): {d['url']} {d['name']}")
            for k, lab in (("equipment", "Equipment line"), ("sizes", "Size line")):
                L += [f"  - {lab}: {x}" for x in (d.get("facts") or {}).get(k, [])[:6]]
        n = len(rec.get("docs", []))
        if n > len(rec.get("read", [])):
            L.append(f"- {n} permitting and public participation documents in all; the rest are listed in batches/us-nc/harvest/facilities.json")
        L.append("")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def run(active, pending, notices, plants, rec_by, name_hits, out_dir, hv_dir, stamp=None):
    """Match and write everything. No network here. rec_by: {facility_id: {docs, read}}; name_hits: facilities found by name search."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    leads = []
    for f in active:
        pid = plant_of(f)
        if pid in by_plant:
            by_plant[pid].append(f)
        elif is_power(f):
            leads.append(f)
    known = {f["id"] for f in active}
    apps_by = {}
    for a in pending:
        apps_by.setdefault(a["id"], []).append(a)
    # applications from a facility the active list does not hold (a new site), and records found only by name
    new_sites = {}
    for a in pending:
        if a["id"] not in known and (is_power({"name": a["name"], "sic": a["sic"]})):
            new_sites.setdefault(a["id"], {"id": a["id"], "name": a["name"], "city": a["city"], "county": a["county"], "sic": a["sic"], "permit": a["permit"],
                                           "class": a["class"], "address": "", "issued": "", "expires": "", "latest": ""})
    for h in name_hits or []:
        if h["id"] not in known and h["id"] not in new_sites:
            new_sites[h["id"]] = {**h, "permit": "", "class": "", "address": "", "issued": "", "expires": "", "latest": ""}
    for f in new_sites.values():
        pid = plant_of(f)
        (by_plant[pid].append(f) if pid in by_plant else leads.append(f))
    notes_lines = []
    for n in notices:
        blob = n["title"]
        hit = [p["name"] for p in plants if re.search(PLANTS.get(p["id"], {}).get("rx", r"\Zx"), blob, re.I)]
        flag = " (names a GEM plant: " + ", ".join(hit) + ")" if hit else (" (power or data center name)" if is_power({"name": blob, "sic": ""}) else "")
        notes_lines.append(f"- {n['title']}, {n['when']}: {n['url']}{flag}")
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "active_rows": len(active), "pending_rows": len(pending), "notices": len(notices), "plants": {}}
    matched_out = []
    for p in plants:
        facs = by_plant[p["id"]]
        write_plant(out_dir / f"{p['id']}.md", p, facs, apps_by, rec_by, stamp)
        for f in facs:
            matched_out.append(contract_facility(f, apps_by.get(f["id"], []), doc_dicts((rec_by.get(f["id"]) or {}).get("docs", []))))
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["id"] for f in facs],
                                    "applications": [a["number"] for f in facs for a in apps_by.get(f["id"], [])]}
    leads.sort(key=lambda f: (not is_dc(f), f["class"] != "Title V", f["name"]))
    L = ["# North Carolina facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all (landfill gas and biogas engines are listed too: read the size). Check engines or turbines of 50 MW or more in "
         "total (generating capacity only, 20 MW in the EU and UK). Each facility's records are one search away.", ""]
    for f in leads:
        L += [f"## {f['name']} ({f['id']})", fac_line(f), f"- Records system: {edocs_search_link(f['id'])}"]
        L += [f"- Application under review {a['number']}: {a['type']} ({a['schedule']}), received {a['received'] or 'date not shown'}, status {a['status']}"
              for a in apps_by.get(f["id"], [])]
        rec = rec_by.get(f["id"]) or {}
        for d in rec.get("read", []):
            L.append(f"- {d['date'] or 'date not shown'} {d['type']} ({d['state']}): {d['url']}")
            L += [f"  - Equipment line: {x}" for x in (d.get("facts") or {}).get("equipment", [])[:6]]
            L += [f"  - Size line: {x}" for x in (d.get("facts") or {}).get("sizes", [])[:4]]
        L.append("")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out_dir / "_notices.md").write_text("# North Carolina DAQ public notices and comment periods\n\nThe feed lists only permits that went to public notice. "
                                         "It is not the permit record.\n\n" + ("\n".join(notes_lines) or "None read.") + "\n", encoding="utf-8")
    index["unmatched"] = [f["id"] for f in leads]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(f, apps_by.get(f["id"], []), doc_dicts((rec_by.get(f["id"]) or {}).get("docs", []))) for f in leads]
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "NC DAQ active permit list, applications under review and the DAQ records system (Laserfiche)",
                         {"plants": index["plants"], "notices": notices})
    S = [f"# North Carolina air permit harvest, {stamp}", "",
         f"Active permit rows: {len(active)}. Applications under review: {len(pending)}. Notices: {len(notices)}. Plants: {len(plants)}. Unmatched power or data center facilities: {len(leads)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} DAQ facilities")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


# -------------------------------------------------------------------- main ---

def download_list(url, path):
    for i in range(3):
        try:
            r = requests.get(url, headers={"User-Agent": nc.UA}, timeout=120)
            if r.status_code == 200 and r.content[:2] == b"PK":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_permits: DAQ list")
                return True
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    report_failure(url, "000", "list download failed three times")
    return False


def read_notices(pages=8):
    out, seen = [], set()
    for p in range(pages):
        try:
            r = requests.get(NOTICES + (f"&page={p}" if p else ""), headers={"User-Agent": nc.UA}, timeout=90)
        except requests.RequestException:
            report_failure(NOTICES, "000", "notice page failed")
            break
        got = [n for n in parse_notices(r.text) if n["url"] not in seen]
        if r.status_code != 200 or not got:
            break
        for n in got:
            seen.add(n["url"])
        out += got
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--docs", type=int, default=5, help="documents downloaded per facility (newest of each wanted type)")
    ap.add_argument("--max-leads", type=int, default=40, help="unmatched power or data center facilities whose documents are listed")
    ap.add_argument("--no-docs", action="store_true", help="lists and document lists only, no PDF downloads")
    ap.add_argument("--no-name-search", action="store_true", help="skip the slow facility-name searches")
    ap.add_argument("--match-only", action="store_true", help="rebuild every output from the saved lists and texts, no network")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    work = scope_work(args.scope)
    work.mkdir(parents=True, exist_ok=True)
    cache = work / "daq"
    cache.mkdir(parents=True, exist_ok=True)
    plants = lib.load_plants(STATE)
    if args.plants:
        want = set(args.plants.split(","))
        plants = [p for p in plants if p["id"] in want]
    if args.match_only:
        saved = json.loads((cache / "records.json").read_text(encoding="utf-8")) if (cache / "records.json").exists() else {"records": {}, "name_hits": []}
        notices = json.loads((cache / "notices.json").read_text(encoding="utf-8")) if (cache / "notices.json").exists() else []
        index = run(parse_active(work / "all_permitted.xlsx"), parse_pending(work / "aapa.xlsx"), notices, plants, saved["records"], saved["name_hits"],
                    out_dir, hv_dir)
        log(f"match only: {len(index['unmatched'])} unmatched power or data center facilities")
        return
    for url, name in ((ACTIVE, "all_permitted.xlsx"), (PENDING, "aapa.xlsx")):
        if not download_list(url, work / name):
            sys.exit(f"ERROR: {url} not read")
    active, pending = parse_active(work / "all_permitted.xlsx"), parse_pending(work / "aapa.xlsx")
    notices = read_notices()
    (cache / "notices.json").write_text(json.dumps(notices), encoding="utf-8")
    log(f"active {len(active)}, applications {len(pending)}, notices {len(notices)}")
    lf = nc.Laserfiche()
    name_hits = []
    if not args.no_name_search:
        for t in NAME_SEARCHES:
            hits = name_search(lf, t)
            log(f"name search {t}: {'failed' if hits is None else len(hits)}")
            name_hits += hits or []
    seen = set()
    name_hits = [h for h in name_hits if not (h["id"] in seen or seen.add(h["id"]))]
    # facilities whose records are listed: every matched plant facility, then the leads
    targets, tid = [], set()
    for f in active + [{**h, "permit": "", "class": "", "address": ""} for h in name_hits]:
        pid = plant_of(f)
        if pid in {p["id"] for p in plants} and f["id"] not in tid:
            tid.add(f["id"])
            targets.append(f)
    leads = [f for f in active if not plant_of(f) and is_power(f) and f["id"] not in tid]
    leads.sort(key=lambda f: (not is_dc(f), f["class"] != "Title V", f["name"]))
    for f in leads[:args.max_leads] + [h for h in name_hits if h["id"] not in tid and h["id"] not in {x["id"] for x in leads}][:20]:
        if f["id"] not in tid:
            tid.add(f["id"])
            targets.append(f)
    rec_by = {}
    for i, f in enumerate(targets):
        rec = read_facility(lf, f, cache, args.docs, download=not args.no_docs)
        rec_by[f["id"]] = {k: v for k, v in rec.items()}
        log(f"{i + 1}/{len(targets)} {f['name']} ({f['id']}): {len(rec['docs'])} documents, {len(rec['read'])} read" + (f", {rec['error']}" if rec.get("error") else ""))
    (cache / "records.json").write_text(json.dumps({"records": rec_by, "name_hits": name_hits}), encoding="utf-8")
    index = run(active, pending, notices, plants, rec_by, name_hits, out_dir, hv_dir)
    log(f"done: {len(index['unmatched'])} unmatched power or data center facilities; failed searches: {len(lf.failed)}")


if __name__ == "__main__":
    main()
