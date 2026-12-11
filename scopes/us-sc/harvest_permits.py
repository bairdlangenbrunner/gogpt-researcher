"""
Harvest South Carolina air permit records before a research sweep (scope us-sc).

The South Carolina Department of Environmental Services (SCDES, formerly DHEC) Bureau of Air Quality permits the whole state. What was found
on 2026-12-10 (the attempts are in scopes/us-sc/access_attempts.jsonl):

  1. Public notices. ePermitting (https://epermitting.des.sc.gov/ext/ncore/external/publicnotice/search) is an Angular app whose own data call is
     open JSON: GET /ext/ncore/ss/publicnoticeslist?queryParams={"filter":[]} lists every notice open now (program area, applicant site,
     county, address, dates, referenceNumber, siteProfileUrl), and /ss/publicnoticedocuments?publicNoticeId=<id> lists its documents
     (draft permit, statement of basis, application). A document is a PDF at /ext/ncore/downloadpdf/<document id> (the downloaddocument address
     answers the app page, downloadpdf and downloadfile answer the file). No sign-in. The list keeps only notices still open, so each run saves
     what is open; the apps.des.sc.gov/PublicNotices page and the gis.des.sc.gov/publicnotice map show the same notices.
  2. Department decisions. https://des.sc.gov/programs/bureau-air-quality/air-quality-department-decisions links, for each construction permit
     that went to public notice and was decided, the decision, response to comments, permit and statement of basis PDFs (Valara Holdings high
     performance compute center, Duke Energy Carolinas, quarries and others). The links are read from the page and every PDF is downloaded.
  3. EPA ECHO (https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=SC&p_sic=<code>, then get_qid) is the facility
     list: every South Carolina air facility with an SIC code for power or data processing, with its state source ID (SC00004200006 is A M Williams
     Station, state number 4200-0006), address, county, permit status and the dates of its compliance record. It is the cross-check for the
     permit-by-permit record.
  4. Not reachable by script (see plan.md, Human walls): the Environmental Application Tracker (apps.dhec.sc.gov) holds no air rows at all (a
     search for the Air program returns an empty file; air applications moved to ePermitting), and the nSITE Explorer behind ePermitting (the
     facility profile with permits and documents) answers 400 and 404 to its own data calls from outside the app.

Steps:
  1. Read the open notices and their documents, the decisions page, and the ECHO lists (SIC codes in POWER_SICS and every name word in NAME_WORDS).
  2. Match each to a GEM South Carolina plant by its hand-checked name patterns (sc_lib.PLANT_EXTRA); keep the unmatched power, engine and data
     center facilities and notices as leads.
  3. Download and read each matched or lead document (the equipment lines, counts, sizes and makers).

Output, in scopes/us-sc/work/permits/ (what the sweep agents read): one plain-text index per plant (<GEM location id>.md), _unmatched.md,
_notices.md, index.json; PDFs and text in work/permits/docs/ (never committed). batches/us-sc/harvest/facilities.json is the shared shape
data_center_fleets.py and build_state_brief.py read. Nothing here stages a record and nothing is cited; the addresses it prints are the
addresses a note may cite.

Usage (from the repo root):
    python scopes/us-sc/harvest_permits.py
    python scopes/us-sc/harvest_permits.py --match-only    # rebuild the outputs from the saved lists, no network
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sc_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, get, log_download, pick, report_failure  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-sc"
STATE = "South Carolina"
NCORE = "https://epermitting.des.sc.gov/ext/ncore"
DECISIONS = "https://des.sc.gov/programs/bureau-air-quality/air-quality-department-decisions"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
UA = {"User-Agent": lib.UA, "Accept": "application/json"}

# SIC codes whose facilities can hold generating capacity: electric services, combination utilities, steam and gas supply, cogeneration, and data
# processing and hosting (the data center code).
POWER_SICS = ["4911", "4931", "4932", "4939", "4961", "4991", "7374"]
NAME_WORDS = ["Power", "Energy", "Generat", "Electric", "Cogen", "Data", "Cloud", "Compute", "Digital", "QTS", "Microsoft", "Amazon", "Google", "Meta",
              "Vantage", "Switch", "Stack", "Aligned", "Equinix", "CyrusOne", "Duke", "Dominion", "Santee", "Central Electric", "Valara", "Turbine",
              "Peaking", "Combined", "Ballast", "Bethune", "Project"]
POWER_NAME = re.compile(r"power|electric|generat|energy|cogen|turbine|peaking|combined|data ?cent|datacent|cloud|compute|digital|hyperscal|\bqts\b|"
                        r"microsoft|amazon|google|\bmeta\b|vantage|aligned|equinix|cyrusone|duke|dominion|santee|central electric|valara|ballast|"
                        r"canadys|winyah|cross generating|williams station|wateree", re.I)
POWER_DROP = re.compile(r"concrete|paving|asphalt|collision|body shop|printing|plating|fiberglass|contractor|sawmill|lumber|veneer|landfill|"
                        r"compressor|water|sewer|school|hospital|brick|glass|foods?\b|farm|pellet|cotton|terminal|pipeline|fixture|rentals?|"
                        r"powertrain|power systems|quarry|stone|sand\b", re.I)
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|genset|boiler|duct burner|hrsg|combined[- ]cycle|peaking|diesel|reciprocating|"
                       r"emergency|source codes?", re.I)
MAKER = re.compile(r"model\b|caterpillar|wartsila|w[äa]rtsil[äa]|jenbacher|general electric|\bGE\b|siemens|solar turbines|mitsubishi|cummins|rolls[- ]royce|"
                   r"mtu\b|kohler|generac|waukesha|pratt|hitachi|7ea|7fa|7ha|f-?class|h-?class|lm ?\d{4}", re.I)
LOCATION = re.compile(r"latitude|longitude|\bUTM\b|located (at|in|on|near)|facility address|street address|county\)", re.I)
PROJECT = re.compile(r"purpose of application|construction and operation|proposes|will consist|for a total of|additional .*generators|data center|"
                     r"high performance compute", re.I)
SIZE_RX = re.compile(r"\d[\d,.]*\s*(MW|MWe|kW|kWe|megawatt|kilowatt|MMBtu|hp|horsepower|bhp)\b", re.I)
RANGE_RX = re.compile(r"\b\d{1,3}\)? (diesel|natural gas)[- ]fired (emergency )?(generators?|engines?)", re.I)
SKIP_PLANT = re.compile(r"IRP power station", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ parsers ---

def doc_facts(text):
    """Equipment lines of one permit or statement of basis."""
    return {"equipment": pick(text, EQUIPMENT, 14, hi=240), "counts": pick(text, RANGE_RX, 8, hi=240), "sizes": pick(text, SIZE_RX, 10, hi=240),
            "maker_model": pick(text, MAKER, 8, hi=240), "project": pick(text, PROJECT, 8, hi=320), "location": pick(text, LOCATION, 5, hi=300)}


def is_power(name, sic=""):
    if any(c in (sic or "") for c in POWER_SICS):
        return True
    return bool(POWER_NAME.search(name or "")) and not POWER_DROP.search(name or "")


def day(s):
    return (s or "")[:10]


def parse_notices(data):
    """[{id, site, county, city, address, program, type, start, end, reference, permit, url}] from a publicnoticeslist answer."""
    out = []
    for x in (data or {}).get("queryResults") or []:
        if not isinstance(x, dict) or "siteName" not in x:
            continue
        out.append({"id": x.get("id"), "site": x.get("siteName") or "", "county": x.get("countyDescription") or "", "city": x.get("city") or "",
                    "address": clean_ws(f"{x.get('address1') or ''} {x.get('address2') or ''}"), "program": x.get("programAreaDescription") or "",
                    "program_id": x.get("programAreaId") or "", "type": x.get("publicNotificationTypeDescription") or "",
                    "start": day(x.get("startDate")), "end": day(x.get("endDate")), "reference": x.get("referenceNumber") or x.get("submissionRefNumber") or "",
                    "permit": x.get("permitNumber") or "", "comments": clean_ws(x.get("comments") or ""), "lat": x.get("latitude"), "lon": x.get("longitude"),
                    "site_url": x.get("siteProfileUrl") or ""})
    return out


def is_air(n):
    return n["program_id"].upper().startswith("AIR") or n["program"].strip().lower() in ("air", "air quality")


def parse_notice_docs(data):
    return [{"id": d.get("id"), "name": d.get("documentName") or "", "mime": d.get("mimeType") or "", "url": f"{NCORE}/downloadpdf/{d.get('id')}"}
            for d in (data or {}).get("queryResults") or [] if isinstance(d, dict) and d.get("id")]


def parse_decisions(page_html, base=DECISIONS):
    """[{facility, docs: [{label, url}]}]: the decision PDF groups on the Department Decisions page, one per folder of /Documents/..."""
    groups = {}
    for href, label in re.findall(r'href="([^"]+\.pdf)"[^>]*>\s*([^<]{3,60}?)\s*<', page_html or "", re.I):
        m = re.search(r"/Documents/(?:BAQ/)?(?:DepartmentDecisions/)?([^/]+)/[^/]+\.pdf", href)
        if not m or "BAQ" not in href and "Duke" not in href:
            continue
        url = urljoin(base, href.replace("&amp;", "&"))
        groups.setdefault(m.group(1), []).append({"label": htmllib.unescape(label), "url": url})
    return [{"facility": re.sub(r"%20", " ", k), "docs": v} for k, v in groups.items()]


def parse_echo(rows):
    """[{name, source_id, address, city, county, sic, status}] from a get_qid page of facilities."""
    out = []
    for f in rows or []:
        out.append({"name": f.get("AIRName") or "", "source_id": f.get("SourceID") or "", "address": f.get("AIRStreet") or "", "city": f.get("AIRCity") or "",
                    "county": f.get("AIRCounty") or "", "sic": f.get("FacSICCodes") or "", "registry": f.get("RegistryID") or "",
                    "status": f.get("AIRComplStatus") or f.get("CurrCompStatus") or ""})
    return out


# ------------------------------------------------------------------ network ---

def http_json(url, params=None, timeout=90, tries=3):
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200:
                return r.json()
            last = r.status_code
        except (requests.RequestException, ValueError) as e:
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    report_failure(url, last or "error", f"harvest_permits {SCOPE}")
    return None


def read_notices():
    data = http_json(f"{NCORE}/ss/publicnoticeslist", {"queryParams": json.dumps({"filter": []})})
    return parse_notices(data) if data else []


def read_echo(sic):
    first = http_json(f"{ECHO}.get_facilities", {"output": "JSON", "p_st": "SC", "p_sic": sic})
    qid = ((first or {}).get("Results") or {}).get("QueryID")
    if not qid:
        return []
    rows, page = [], 1
    while True:
        d = http_json(f"{ECHO}.get_qid", {"output": "JSON", "qid": qid, "pageno": page})
        got = ((d or {}).get("Results") or {}).get("Facilities") or []
        rows += got
        if len(got) < 100 or page > 20:
            break
        page += 1
    return parse_echo(rows)


def fetch_pdf_text(url, pdf_path):
    """Download one PDF to pdf_path (plain GET, then the fetch ladder) and return (text, state); the text copy is kept beside it."""
    txt = pdf_path.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = requests.get(url, headers={"User-Agent": lib.UA}, timeout=180)
    except requests.RequestException:
        r = None
    if r is not None and r.status_code == 200 and r.content[:4] == b"%PDF":
        pdf_path.write_bytes(r.content)
        log_download(pdf_path, url, "harvest_permits: SCDES air permit PDF")
        text = subprocess.run(["pdftotext", "-layout", str(pdf_path), "-"], capture_output=True, text=True, timeout=300).stdout
        txt.write_text(text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: text of the saved PDF")
        return text, "read" if text.strip() else "saved, no text layer"
    page = get(url, timeout=300)
    if page.status == "200" and page.text.strip():
        txt.write_text(page.text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: read through the fetch ladder")
        return page.text, "read through the fetch ladder"
    return "", f"not read (status {r.status_code if r is not None else 'no answer'})"


# ------------------------------------------------------------------ matching ---

def match_plants(plants, pats, name, county=""):
    """[(plant, how)] for plants whose hand-checked or name-word pattern matches a facility or notice name."""
    low = (name or "").lower()
    out = []
    for p in plants:
        for rx in pats.get(p["id"], []):
            if re.search(rx, low):
                out.append((p, "name matches, check it is this plant"))
                break
    return out


def facility_dict(key, name, source, county="", city="", address="", codes=(), srn="", permits=(), docs=(), applications=(), extra=None):
    d = {"key": key, "name": name, "source": source, "company": "", "county": county, "city": city, "address": address, "codes": list(codes), "srn": srn,
         "permits": list(permits), "docs": list(docs), "applications": list(applications), "activities": []}
    d.update(extra or {})
    return d


def run(plants, notices, notice_docs, decisions, echo, out_dir, hv_dir, stamp, fetch=None, doc_limit=6):
    """Write every output. `notice_docs` is {notice id: [doc]}, `decisions` the parse_decisions list, `echo` the parse_echo list.
    `fetch(url, path)` is injectable for tests."""
    fetch = fetch or fetch_pdf_text
    out_dir.mkdir(parents=True, exist_ok=True)
    docs_dir = out_dir / "docs"
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    by_plant = {p["id"]: {"echo": [], "notices": [], "decisions": []} for p in plants}
    echo_un, notice_un, dec_un = [], [], []
    for e in echo:
        hits = match_plants(plants, pats, e["name"], e["county"])
        for p, _ in hits:
            by_plant[p["id"]]["echo"].append(e)
        if not hits and is_power(e["name"], e["sic"]):
            echo_un.append(e)
    for n in notices:
        if not is_air(n):
            continue
        hits = match_plants(plants, pats, n["site"] + " " + n["comments"], n["county"])
        for p, _ in hits:
            by_plant[p["id"]]["notices"].append(n)
        if not hits:
            notice_un.append(n)
    for d in decisions:
        hits = match_plants(plants, pats, d["facility"])
        for p, _ in hits:
            by_plant[p["id"]]["decisions"].append(d)
        if not hits:
            dec_un.append(d)

    def read_docs(items, label, limit):
        out = []
        for i, d in enumerate(items[:limit]):
            text, state = fetch(d["url"], docs_dir / f"{lib.slug(label)}_{lib.slug(d.get('id') or i)}.pdf")
            out.append({"name": d.get("name") or d.get("label") or "document", "url": d["url"], "date": d.get("date", ""), "state": state,
                        "facts": doc_facts(text) if text else {}})
        return out

    matched_out, unmatched_out, index = [], [], {"harvested": stamp, "plants": {}}
    for p in plants:
        b = by_plant[p["id"]]
        L = [f"# South Carolina air permit files for {p['name']} ({p['id']})", "",
             "Sources: SCDES ePermitting public notices, the Bureau of Air Quality department decisions page and the EPA ECHO air facility list. Every "
             "address below is citable as it stands. A permit PDF names staff and company contacts; the PDFs stay under work/ and are never committed.", "",
             f"Harvested: {stamp}. GEM status: {p['status'] or 'not shown'}. City in GEM: {p['city'] or 'blank'}. County in GEM: {p['county'] or 'blank'}.", ""]
        if not (b["echo"] or b["notices"] or b["decisions"]):
            L += ["No ECHO facility, open notice or department decision matched this plant by name. That does not mean it has no permit: the "
                  "permit-by-permit record (nSITE Explorer) cannot be read by script. Search _unmatched.md by city, county and owner.", ""]
        for e in b["echo"]:
            L += [f"- ECHO facility {e['source_id']} {e['name']} ({e['county']} County, {e['city']}), SIC {e['sic']}",
                  f"  - Address: https://echo.epa.gov/detailed-facility-report?fid={e['registry']}"]
            matched_out.append(facility_dict(f"echo-{e['source_id']}", e["name"], "EPA ECHO air facility list", e["county"], e["city"], e["address"],
                                             e["sic"].split(), e["source_id"]))
        for n in b["notices"]:
            docs = read_docs(notice_docs.get(n["id"], []), n["reference"] or n["id"], doc_limit)
            L += [f"- Public notice {n['reference']} ({n['type']}), {n['start']} to {n['end']}: {n['site']}, {n['county']} County, {n['address']}. {n['comments']}"]
            for d in docs:
                L.append(f"  - {d['name']} ({d['state']}): {d['url']}")
                for k, lab in (("project", "Project"), ("counts", "Engine counts"), ("equipment", "Equipment"), ("sizes", "Sizes"), ("maker_model", "Maker or model")):
                    L += [f"    - {lab}: {x}" for x in (d.get("facts") or {}).get(k, [])[:5]]
            matched_out.append(facility_dict(f"notice-{n['id']}", n["site"], "SCDES ePermitting public notice", n["county"], n["city"], n["address"], (), "",
                                             docs=[{"name": d["name"], "url": d["url"], "date": n["start"]} for d in docs],
                                             applications=[{"number": n["reference"], "type": n["type"], "received": n["start"]}]))
        for d in b["decisions"]:
            docs = read_docs(d["docs"], d["facility"], doc_limit)
            L.append(f"- Department decision folder {d['facility']}:")
            for x in docs:
                L.append(f"  - {x['name']} ({x['state']}): {x['url']}")
                L += [f"    - {y}" for y in ((x.get("facts") or {}).get("project", [])[:2] + (x.get("facts") or {}).get("counts", [])[:2])]
            matched_out.append(facility_dict(f"decision-{lib.slug(d['facility'])}", d["facility"], "SCDES air quality department decision",
                                             codes=(["7374"] if re.search(r"compute|data ?cent|valara|cloud", d["facility"], re.I) else []), docs=[
                {"name": x["name"], "url": x["url"], "date": ""} for x in docs]))
        (out_dir / f"{p['id']}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        index["plants"][p["id"]] = {"name": p["name"], "echo": [e["source_id"] for e in b["echo"]], "notices": [n["reference"] for n in b["notices"]],
                                    "decisions": [d["facility"] for d in b["decisions"]]}
    U = ["# South Carolina facilities, notices and decisions that look like power or data center sites but match no GEM plant in this batch", "",
         "From the EPA ECHO air facility list (SIC codes for power and data processing), the open ePermitting notices and the department decisions. Each may be "
         "a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. Check engines "
         "or turbines of 50 MW or more in total (generating capacity only).", ""]
    for e in sorted(echo_un, key=lambda x: (not "7374" in x["sic"], x["name"])):
        U += [f"- ECHO {e['source_id']} {e['name']} ({e['county']} County, {e['city']}, {e['address']}), SIC {e['sic']}"]
        unmatched_out.append(facility_dict(f"echo-{e['source_id']}", e["name"], "EPA ECHO air facility list", e["county"], e["city"], e["address"],
                                           e["sic"].split(), e["source_id"]))
    U += ["", "## Open public notices (air) matching no GEM plant", ""]
    for n in notice_un:
        docs = read_docs(notice_docs.get(n["id"], []), n["reference"] or n["id"], doc_limit) if is_power(n["site"] + " " + n["comments"]) else []
        U.append(f"- {n['reference']} {n['site']}, {n['county']} County, {n['address']}, {n['type']}, {n['start']} to {n['end']}. {n['comments']}")
        for d in docs:
            U.append(f"  - {d['name']} ({d['state']}): {d['url']}")
            U += [f"    - {y}" for y in ((d.get("facts") or {}).get("project", [])[:2] + (d.get("facts") or {}).get("counts", [])[:2])]
        if is_power(n["site"] + " " + n["comments"]) and not POWER_DROP.search(n["site"]):
            unmatched_out.append(facility_dict(f"notice-{n['id']}", n["site"], "SCDES ePermitting public notice", n["county"], n["city"], n["address"], (), "",
                                               docs=[{"name": d["name"], "url": d["url"], "date": n["start"]} for d in docs],
                                               applications=[{"number": n["reference"], "type": n["type"], "received": n["start"]}]))
    U += ["", "## Department decisions matching no GEM plant", ""]
    for d in dec_un:
        U.append(f"- {d['facility']}: " + "; ".join(f"{x['label']} {x['url']}" for x in d["docs"][:6]))
    (out_dir / "_unmatched.md").write_text("\n".join(U) + "\n", encoding="utf-8")
    N = ["# Open air-quality public notices on SCDES ePermitting", "", f"Harvested {stamp}. The list keeps only notices still open, so every run saves what is open. "
         "A notice lists a draft permit, statement of basis and application with the facility address.", ""]
    N += [f"- {n['reference']} ({n['type']}), {n['start']} to {n['end']}: {n['site']}, {n['county']} County, {n['address']}. {n['comments']}" for n in notices if is_air(n)] or ["None open."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "SCDES ePermitting public notices, department decisions and the EPA ECHO air facility list")
    return index


# --------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--match-only", action="store_true", help="rebuild the outputs from the saved lists, no network")
    args = ap.parse_args()
    out = scope_work(args.scope) / "permits"
    hv = REPO / "batches" / args.scope / "harvest"
    saved = out / "lists.json"
    plants = [p for p in lib.load_plants(STATE) if not SKIP_PLANT.search(p["name"])]
    stamp = time.strftime("%Y-%m-%d")
    out.mkdir(parents=True, exist_ok=True)
    if args.match_only:
        d = json.loads(saved.read_text(encoding="utf-8"))
        notices, notice_docs, decisions, echo = d["notices"], d["notice_docs"], d["decisions"], d["echo"]
    else:
        notices = read_notices()
        log(f"{len(notices)} open notices, {sum(1 for n in notices if is_air(n))} air")
        notice_docs = {}
        for n in notices:
            if is_air(n):
                dd = http_json(f"{NCORE}/ss/publicnoticedocuments", {"publicNoticeId": n["id"], "includeMetadataInResponse": "false"})
                notice_docs[n["id"]] = parse_notice_docs(dd)
        page = get(DECISIONS, timeout=120)
        decisions = parse_decisions(page.text) if page.status == "200" else []
        log(f"{len(decisions)} department decision folders")
        echo, seen = [], set()
        for sic in POWER_SICS:
            for e in read_echo(sic):
                if e["source_id"] not in seen:
                    seen.add(e["source_id"])
                    echo.append(e)
        log(f"{len(echo)} ECHO facilities")
        saved.write_text(json.dumps({"notices": notices, "notice_docs": notice_docs, "decisions": decisions, "echo": echo}, indent=1), encoding="utf-8")
    idx = run(plants, notices, notice_docs, decisions, echo, out, hv, stamp)
    log(f"done: {len(idx['plants'])} plants")


if __name__ == "__main__":
    main()
