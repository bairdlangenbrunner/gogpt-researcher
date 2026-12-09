"""
Harvest Arkansas air permits before a research sweep (scope us-ar).

The Arkansas Division of Environmental Quality (DEQ, the old ADEQ site at adeq.state.ar.us) keeps
air permits in four places that answer without a login. What was found on 2026-12-08:

  1. Permit Data System (PDS), https://adeq.state.ar.us/home/pdssql/pds.aspx. An ASP.NET form that
     takes a plain POST (fields T_Name, T_City, D_County, T_SICCode, T_NAICSCode, T_PmtNbr,
     PageNo, RecordsPerPage up to 100, Sort, SortASC). One row per permit with the permit status,
     the media and type, and, for permits with a copy online, the PDF at
     /downloads/WebDatabases/PermitsOnline/Air/<permit>.pdf. A permit with status "In SEEK" is no
     longer kept here (see 4). This is the complete permit record system for older permits.
  2. Air Permit Applications Processing Data, https://adeq.state.ar.us/air/permits/applications.aspx
     (form 1, fields T_FacName, T_FacCity, D_County, T_NAICSCode, T_PmtNbr, FormNo=1). One row per
     application: dates received, administratively complete and final, permit number, permit type,
     request type, a description, PSD yes or no, status. It lists applications that are not yet
     permits, so it is where a new plant first shows.
  3. Draft permits and notices of intent, https://adeq.state.ar.us/air/permits/draft_noi.aspx
     (the notice feed). It lists the drafts issued in the past 75 days, with the draft permit and
     statement of basis PDFs under /downloads/WebDatabases/PermitsOnline/AirDrafts/. POST fields
     PageNo, RecordsPerPage=100, Sort=FACILITY, SortASC=True.
  4. SEEK, https://seek.ee.arkansas.gov (a Windsor Solutions NCORE site). Only the public notice list
     answers anonymously: GET /ext/ncore/ss/publicnoticeslist is gzipped JSON of the notices now
     open (all programs, so air is filtered here). Every other SEEK list (sites, permits,
     documents) answers 401 without a login. Permits issued since the move to SEEK are documents a
     person must open in SEEK; the PDS row says "In SEEK" for them.
  5. EPA ECHO air facility service as a cross-check of active electric utility facilities.

Steps:
  1. Read the draft list and the SEEK notices (both small).
  2. For each GEM plant, search PDS and the applications database by each of its name terms, keep
     the rows whose facility name matches the plant's pattern.
  3. Statewide sweeps of PDS by SIC 4911 and NAICS 221112 and the applications database by NAICS
     221112, 221118 and 518210 list every power or data center facility, matched or not.
  4. Download the newest permit PDFs and draft PDFs of every matched facility (--docs per
     facility), extract text with pdftotext and keep the lines that give the equipment, makers,
     sizes and location.
  5. Write one index per plant under scopes/us-ar/work/permits/, the unmatched power list, and the
     summary under batches/us-ar/harvest/.

Never cites anything; the document addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, REPO, SIZE, DOCKET_MAKER, clean, clean_ws, get, harvest_out, log_download,  # noqa: E402
                         norm_county, pick, report_failure)

SCOPE = "us-ar"
BASE = "https://adeq.state.ar.us"
PDS = BASE + "/home/pdssql/pds.aspx"
APPS = BASE + "/air/permits/applications.aspx"
DRAFTS = BASE + "/air/permits/draft_noi.aspx"
SEEK_NOTICES = "https://seek.ee.arkansas.gov/ext/ncore/ss/publicnoticeslist"
ECHO = ("https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=AR&p_sic=4911&p_act=Y")
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# Name terms searched in PDS and the applications database, and the pattern a returned facility
# name must match to be tied to the plant. Hand-checked 2026-12-08 against the PDS names.
PLANTS = {
    "L100000401715": (["Carl Bailey", "Bailey"], r"carl bailey|aecc.*bailey|bailey.*(plant|station|generat)"),
    "L100000401724": (["Dell"], r"\bdell\b.*(power|energy|generat|plant|station)|associated electric.*dell"),
    "L100000401716": (["Fulton"], r"fulton.*(power|generat|plant|station|aecc)|aecc.*fulton|turk"),
    "L100000402292": (["Mattison", "Southwestern Electric"], r"mattison|swepco|southwestern electric"),
    "L100000401717": (["Oswald", "Arkansas Electric"], r"oswald|arkansas electric|aecc"),
    "L100000401909": (["Hot Spring Generating", "Hot Spring Power"], r"hot spring (generating|power|energy)|\bhsgf\b"),
    "L100001048210": (["Jefferson Power", "White Bluff", "Redfield"], r"jefferson power|white bluff|entergy arkansas.*redfield"),
    "L100000103797": (["White Bluff"], r"white bluff"),
    "L100000401818": (["Jonesboro City", "Jonesboro Water"], r"city water (and|&) light|jonesboro (city|power|water)|\bcwl\b"),
    "L100000401910": (["Lake Catherine", "Lk Catherine", "Entergy Arkansas"], r"lake catherine|lk catherine|ironwood"),
    "L100000401718": (["Magnet Cove"], r"magnet cove"),
    "L100000401719": (["McClellan"], r"mcclellan"),
    "L100000402514": (["Pine Bluff Energy", "Pine Bluff Gen"], r"pine bluff (energy|generat|cogen|power)"),
    "L100001084866": (["Solaris"], r"solaris"),
    "L100000408879": (["Syntex", "Clarksville"], r"syntex|clarksville (light|power|water|city)|city of clarksville"),
    "L100000401720": (["Fitzhugh"], r"fitzhugh"),
    "L100000401911": (["Union Power", "Union Power Station", "El Dorado"], r"union power|entergy.*union|el dorado.*(power|generat)"),
}
# The IRP placeholder plants (Entergy Arkansas 2024 IRP 1 to 7, SWEPCO 2024 IRP 1 to 3) have no
# site, so they are matched by owner only and never by name.
OWNER_TERMS = ["Entergy Arkansas", "Arkansas Electric Coop", "AECC", "Southwestern Electric", "SWEPCO",
               "Oklahoma Gas", "Empire District", "Liberty", "City Water", "Conway", "North Little Rock",
               "Paragould", "West Memphis", "Osceola", "Springdale", "Fayetteville"]
STATEWIDE_PDS = [("T_SICCode", "4911"), ("T_NAICSCode", "221112"), ("T_NAICSCode", "221118"),
                 ("T_NAICSCode", "518210"), ("T_SICCode", "7374")]
STATEWIDE_APPS = [("T_NAICSCode", "221112"), ("T_NAICSCode", "221118"), ("T_NAICSCode", "518210"),
                  ("T_NAICSCode", "221210")]
POWER_NAME = re.compile(r"power|electric|generat|energy|turbine|cogen|data ?cent|datacent|compute|bitcoin|crypto|"
                        r"hyperscal|peaking|combined cycle|entergy|aecc|swepco|oklahoma gas|liberty|empire", re.I)
POWER_NAICS = re.compile(r"^(2211|518210|221210)")
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|\bgen\b|boiler|duct burner|hrsg|combined cycle|"
                       r"simple cycle|peaking|diesel|reciprocating|genset|SN-\d+", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|"
                      r"physical address|county,? arkansas|\bAR 7[12]\d{3}", re.I)
PROJECT = re.compile(r"proposes|propose to|will consist|project (is|will|consists)|construction of|to construct|"
                     r"new (electric|power|generat)|install(ation)? of|combined cycle", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", str(s).lower()) if len(w) > 2}


# --------------------------------------------------------------- network ---

def post_form(url, data, tries=3):
    """One form POST with a browser User-Agent; '' (and a give-up record) after three failures."""
    last = ""
    time.sleep(1.5)  # DEQ's host dropped connections for a few minutes under rapid posts on 2026-12-08
    for i in range(tries):
        try:
            r = requests.post(url, data=data, headers=UA, timeout=90)
            if r.status_code == 200 and len(r.text) > 2000:
                return r.text
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"POST failed three times: {last}")
    return ""


def get_json(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers={**UA, "Accept": "application/json"}, timeout=90)
            if r.status_code == 200:
                return r.json()
        except (requests.RequestException, ValueError):
            pass
        time.sleep(3 * (i + 1))
    report_failure(url, "000", "GET failed three times")
    return None


# --------------------------------------------------------------- parsers ---

def segments(html):
    """The result rows of a DEQ database page: one chunk per row that starts a record."""
    parts = html.split("class='addfooplus'")
    return parts[1:]


def cell(seg, header):
    m = re.search(r'headers="' + re.escape(header) + r'"[^>]*>(.*?)</td>', seg, re.S)
    return clean_ws(clean(m.group(1))) if m else ""


def total_found(html):
    m = re.search(r"Recs Found</abbr>:&nbsp;(\d+)", html)
    return int(m.group(1)) if m else 0


def parse_pds(html):
    """Permit Data System rows."""
    rows = []
    for seg in segments(html):
        afin = re.search(r"AFINDash=([\d-]+)", seg)
        link = re.search(r'href="(p_permit_details[^"]*)"[^>]*>([^<]*)</a>', seg)
        pdf = re.search(r'href="(/downloads/WebDatabases/PermitsOnline/[^"]+\.pdf)"', seg)
        city_county = cell(seg, "Facility City/County")
        city = re.search(r"City:\s*(.*?)\s*County:", city_county)
        county = re.search(r"County:\s*(.*)$", city_county)
        sic = re.search(r"Primary SIC:</b>\s*(.*?)\s*(?:&nbsp;)?\s*</td>", seg, re.S)
        naics = re.search(r"Primary NAICS:</b>\s*(.*?)\s*(?:<br>|</td>)", seg, re.S)
        permit = clean_ws(link.group(2)) if link else cell(seg, "Permit/EPA ID/RST Facility Number")
        rows.append({
            "afin": afin.group(1) if afin else "", "facility": cell(seg, "Facility Name"),
            "city": city.group(1).strip() if city else "", "county": county.group(1).strip() if county else "",
            "permit": permit, "status": cell(seg, "Status"), "media": cell(seg, "Media"),
            "type": cell(seg, "Permit Type"),
            "pdf": BASE + pdf.group(1) if pdf else "",
            "sic": clean_ws(clean(sic.group(1))) if sic else "", "naics": clean_ws(clean(naics.group(1))) if naics else "",
            "source": "PDS"})
    return rows


def parse_apps(html):
    """Air permit application rows."""
    rows = []
    for seg in segments(html):
        def after(label):
            m = re.search(r"<span class='bold'>" + re.escape(label) + r"\s*</span>(?:<br>)?\s*(.*?)(?:<br|</span>)", seg, re.S)
            return clean_ws(clean(m.group(1))) if m else ""
        afin = re.search(r"AFINDash=([\d-]+)", seg)
        name = re.search(r"<span class='pSS small bold'>(.*?)</span>", seg, re.S)
        status = re.search(r"Status:\s*</span>(.*?)</span>", seg, re.S)
        desc = re.search(r"Description:</span><br>(.*?)</span>", seg, re.S)
        rows.append({
            "afin": afin.group(1) if afin else "", "facility": clean_ws(clean(name.group(1))) if name else "",
            "city": after("City:"), "county": after("County:"), "naics": after("NAICS:") or
            (re.search(r"NAICS: </abbr></span>(\d+)", seg).group(1) if re.search(r"NAICS: </abbr></span>(\d+)", seg) else ""),
            "received": after("Received:"), "admin_complete": after("Admin Complete:"), "final": after("Final:"),
            "permit": after("Permit Number:"), "type": after("Permit Type:"), "request": after("Request Type:"),
            "description": clean_ws(clean(desc.group(1))) if desc else "",
            "psd": (re.search(r"PSD:</abbr> </span>(\w+)", seg).group(1) if re.search(r"PSD:</abbr> </span>(\w+)", seg) else ""),
            "status": clean_ws(clean(status.group(1))) if status else "", "source": "applications"})
    return rows


def parse_drafts(html):
    """Draft permit and notice of intent rows."""
    rows = []
    for seg in segments(html):
        afin = re.search(r"AFIN=(\d+)'[^>]*>([\d-]+)</a>", seg)
        name = cell(seg, "Facility Name and Description")
        desc = re.search(r"Description:.*?</b>(.*?)(?:<br|$)", seg, re.S)
        pdfs = re.findall(r'href="(/downloads/WebDatabases/PermitsOnline/AirDrafts/[^"]+\.pdf)"', seg)
        rows.append({
            "afin": afin.group(2) if afin else "", "facility": clean_ws(name.split("Description:")[0]),
            "description": clean_ws(clean(desc.group(1))) if desc else "",
            "permits": [BASE + p for p in pdfs], "date": cell(seg, "Approximate Draft Date"),
            "submission": cell(seg, "Submission Identification Number"), "source": "draft list"})
    return rows


def parse_seek(notices):
    """SEEK public notices, kept as a short row each (air notices are flagged)."""
    out = []
    for n in notices or []:
        area = n.get("programAreaDescription") or ""
        out.append({
            "applicant": n.get("contactNameApplicant") or "", "city": n.get("city") or "",
            "county": n.get("countyDescription") or "", "program": area,
            "air": bool(re.search(r"\bair\b", area, re.I)),
            "start": (n.get("startDate") or "")[:10], "end": (n.get("endDate") or "")[:10],
            "permit": n.get("permitNumber") or "", "comments": n.get("comments") or "",
            "address": clean_ws(n.get("address1") or "")[:120], "lat": n.get("latitude"), "lon": n.get("longitude"),
            "id": n.get("id")})
    return out


# ---------------------------------------------------------------- search ---

def pds_search(**fields):
    """Every PDS row for one search, paged 100 at a time."""
    data = {"T_AFINDash": "", "T_Name": "", "D_County": "", "T_City": "", "T_SICCode": "", "T_NAICSCode": "",
            "T_PmtNbr": "", "T_PermitNameAddress": "", "D_MediaPlusPmtTypeCode": "", "D_PmtStatus": "",
            "Search": "Search", "RecordsPerPage": "100", "Sort": "AFINDash,MediaDesc,PmtNbr", "SortASC": "True"}
    data.update(fields)
    rows, page = [], 1
    while True:
        html = post_form(PDS + "#Display", {**data, "PageNo": str(page)})
        if not html:
            break
        rows += parse_pds(html)
        total = total_found(html)
        if len(rows) >= total or page >= 30 or not segments(html):
            break
        page += 1
    return rows


def apps_search(**fields):
    data = {"FormNo": "1", "T_AFINDash": "", "T_FacName": "", "T_FacCity": "", "D_County": "", "T_NAICSCode": "",
            "T_PmtNbr": "", "D_PermitType": "", "C_NewApps": "", "C_PSD": "", "C_ActivePermits": "",
            "Search": "Search", "RecordsPerPage": "100"}
    data.update(fields)
    rows, page = [], 1
    while True:
        html = post_form(APPS + "#collapseAirPermitApps", {**data, "PageNo": str(page)})
        if not html:
            break
        rows += parse_apps(html)
        if len(rows) >= total_found(html) or page >= 30 or not segments(html):
            break
        page += 1
    return rows


def read_drafts():
    data = {"PageNo": "1", "RecordsPerPage": "100", "Sort": "FACILITY", "SortASC": "True"}
    html = post_form(DRAFTS + "#Display", data)
    return parse_drafts(html) if html else []



def contract_facilities(unmatched):
    """The shared facilities.json list shape (as Virginia, Kentucky and Utah write it) that data_center_fleets.py
    reads: one dict per AFIN with name, codes, city, county and permits."""
    out = []
    for afin, rs in sorted(unmatched.items()):
        f = rs[0]
        codes = sorted({c.split("-")[0] for r in rs for c in (r.get("sic", ""), r.get("naics", "")) if c})
        permits, links = [], []
        for r in rs:
            if r.get("permit") and r["permit"] not in [p["number"] for p in permits]:
                permits.append({"number": r["permit"], "type": r.get("type", ""), "status": r.get("status", "")})
            if r.get("pdf") and r["pdf"] not in [d["url"] for d in links]:
                links.append({"name": r.get("permit", ""), "url": r["pdf"], "date": r.get("date", "")})
        out.append({"key": f"afin-{afin}", "name": f.get("facility", ""), "source": f.get("source", "PDS"), "company": "",
                    "county": (f.get("county") or "").title(), "city": (f.get("city") or "").title(), "address": "",
                    "codes": codes, "afin": afin, "permits": permits, "docs": links, "activities": []})
    return out

def is_power(row):
    return bool(POWER_NAME.search(row.get("facility", "")) or POWER_NAICS.search(row.get("naics", "") or "")
                or "4911" in row.get("sic", ""))


def is_air(row):
    """An air permit, application or draft (PDS also holds water, waste and tank rows)."""
    return row.get("source") != "PDS" or "air" in row.get("media", "").lower()


def matches(plant_id, row):
    pat = PLANTS.get(plant_id, ([], r"(?!)"))[1]
    return bool(re.search(pat, row.get("facility", "") + " " + row.get("description", ""), re.I))


# ------------------------------------------------------------- documents ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True,
                              timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"project": pick(text, PROJECT, 6), "equipment": pick(text, EQUIPMENT, 10),
            "makers": pick(text, DOCKET_MAKER, 8), "sizes": pick(text, SIZE, 10), "location": pick(text, LOCATION, 6)}


def fetch_doc(url, folder, name):
    """Download one PDF into the cache (reused on a later run), save its text, return facts."""
    path = folder / name
    if not path.exists():
        for i in range(3):
            try:
                r = requests.get(url, headers=UA, timeout=180)
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    path.write_bytes(r.content)
                    log_download(path, url, "harvest_permits: ADEQ permit PDF")
                    break
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        else:
            page = get(url, timeout=300)
            if page.status != "200" or not page.text.strip():
                return {"state": "not read after three tries and the fetch ladder", "facts": {}}
            path.with_suffix(".txt").write_text(page.text, encoding="utf-8")
            log_download(path.with_suffix(".txt"), url, "harvest_permits: ADEQ permit text via fetch ladder")
            return {"state": "read through the fetch ladder", "facts": doc_facts(page.text),
                    "file": str(path.with_suffix(".txt").relative_to(REPO))}
    text = pdf_text(path)
    path.with_suffix(".txt").write_text(text, encoding="utf-8")
    log_download(path.with_suffix(".txt"), url, "harvest_permits: text of the saved PDF")
    return {"state": "saved" + ("" if text.strip() else ", no text layer"), "facts": doc_facts(text),
            "file": str(path.relative_to(REPO))}


def permit_base(p):
    m = re.match(r"(\d{3,5}-[A-Z]+)", p or "")
    return m.group(1) if m else p


def newest_permits(rows, limit):
    """The newest revision of each permit base that has a PDF."""
    best = {}
    for r in rows:
        if not r.get("pdf"):
            continue
        m = re.match(r"(\d+-[A-Z]+)-?[A-Z]?(\d*)", r["permit"])
        base, rev = (m.group(1), int(m.group(2) or 0)) if m else (r["permit"], 0)
        if base not in best or rev > best[base][0]:
            best[base] = (rev, r)
    return [r for _, r in sorted(best.values(), key=lambda x: -x[0])][:limit]


# ----------------------------------------------------------------- plants ---

def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Arkansas":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"],
                                     "county": norm_county(r["Local area (taluk, county)"]).title(),
                                     "statuses": set(), "owners": set()})
            p["statuses"].add(r["Status"])
            p["owners"].add(r["Owner(s)"])
    return list(out.values())


def fac_block(rows, docs):
    L = []
    for r in rows:
        if r["source"] == "PDS":
            L.append(f"- PDS: AFIN {r['afin']}, {r['facility']} ({r['city']}, {r['county']} County), permit {r['permit']}, "
                     f"{r['media']} {r['type']}, status {r['status']}" + (f", PDF {r['pdf']}" if r["pdf"] else ""))
        elif r["source"] == "applications":
            L.append(f"- Application: AFIN {r['afin']}, {r['facility']}, permit {r['permit']} ({r['type']}), request "
                     f"{r['request']}, received {r['received']}, admin complete {r['admin_complete']}, final {r['final']}, "
                     f"PSD {r['psd']}, status {r['status']}. Description: {r['description']}")
        else:
            L.append(f"- Draft notice: AFIN {r['afin']}, {r['facility']}, {r['description']}, draft date {r['date']}, "
                     f"documents {', '.join(r['permits'])}")
    for d in docs:
        L.append(f"- Document {d['url']} ({d['state']})")
        for k, v in (d.get("facts") or {}).items():
            for line in v:
                L.append(f"    - {k}: {line}")
    return L


def write_index(path, plant, rows, docs, drafts, seek):
    L = [f"# Arkansas air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: DEQ Permit Data System, DEQ Air Permit Applications Processing Data, the DEQ draft permit list and the "
         "SEEK public notice list. A permit marked In SEEK is kept only in SEEK, which needs a login for its documents. "
         "Every address below is citable as it stands; fetch.py and url_verifier.py read it.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. "
         f"County in GEM: {plant['county'] or 'blank'}.", ""]
    if not rows and not drafts and not seek:
        L += ["Nothing matched this plant by name in PDS, the applications database, the draft list or the SEEK notices. "
              "That does not mean it has no permit. Search the facilities in _unmatched.md by county and owner, and the "
              "facility under the owner's name. If a permit is still missing, name it in the note as one a person could "
              "request from DEQ Air Permits (501-682-0762) or open in SEEK.", ""]
    L += fac_block(rows + drafts, docs)
    for s in seek:
        L.append(f"- SEEK notice open now: {s['applicant']}, {s['city']}, {s['county']} County, {s['program']}, comment period "
                 f"{s['start']} to {s['end']}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--docs", type=int, default=4, help="permit PDFs read per plant (newest revisions)")
    ap.add_argument("--no-statewide", action="store_true", help="skip the statewide power sweeps")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()

    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    stamp = time.strftime("%Y-%m-%d")

    drafts = read_drafts()
    seek = parse_seek((get_json(SEEK_NOTICES) or {}).get("queryResults"))
    log(f"draft list: {len(drafts)} rows; SEEK notices: {len(seek)} ({sum(s['air'] for s in seek)} air)")

    pool = {"PDS": [], "applications": []}
    seen = set()

    def add(kind, rows):
        for r in rows:
            k = (kind, r["afin"], r["permit"], r.get("received", ""), r.get("request", ""))
            if k not in seen:
                seen.add(k)
                pool[kind].append(r)

    for p in plants:
        for term in PLANTS.get(p["id"], ([], ""))[0]:
            add("PDS", pds_search(T_Name=term))
            add("applications", apps_search(T_FacName=term))
        log(f"searched {p['name']}")
    owners = [p for p in plants if p["id"] not in PLANTS]
    if owners:
        for term in OWNER_TERMS:
            add("PDS", [r for r in pds_search(T_Name=term) if is_power(r)])
            add("applications", [r for r in apps_search(T_FacName=term) if is_power(r)])
    statewide = {"PDS": [], "applications": []}
    if not args.no_statewide:
        for k, v in STATEWIDE_PDS:
            statewide["PDS"] += pds_search(**{k: v})
        for k, v in STATEWIDE_APPS:
            statewide["applications"] += apps_search(**{k: v})
        log(f"statewide: {len(statewide['PDS'])} PDS rows, {len(statewide['applications'])} application rows")

    allrows = pool["PDS"] + pool["applications"] + statewide["PDS"] + statewide["applications"]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "plants": {}}
    matched_afin = set()
    for p in plants:
        rows = [r for r in allrows if matches(p["id"], r)]
        uniq, seen_r = [], set()
        for r in rows:
            k = (r["source"], r["afin"], r["permit"], r.get("received", ""), r.get("request", ""))
            if k not in seen_r:
                seen_r.add(k)
                uniq.append(r)
        rows = uniq
        dr = [d for d in drafts if re.search(PLANTS.get(p["id"], ([], r"(?!)"))[1], d["facility"] + " " + d["description"], re.I)]
        sk = [s for s in seek if s["air"] and re.search(PLANTS.get(p["id"], ([], r"(?!)"))[1], s["applicant"], re.I)]
        docs = []
        if not args.no_docs:
            folder = out_dir / "docs" / slug(p["id"])
            folder.mkdir(parents=True, exist_ok=True)
            pick_rows = newest_permits([r for r in rows if r["source"] == "PDS"], args.docs)
            for r in pick_rows:
                d = fetch_doc(r["pdf"], folder, slug(r["permit"]) + ".pdf")
                d["url"] = r["pdf"]
                docs.append(d)
            for d0 in dr:
                for u in d0["permits"][: 2]:
                    d = fetch_doc(u, folder, slug(Path(u).name))
                    d["url"] = u
                    docs.append(d)
        matched_afin |= {r["afin"] for r in rows if r["afin"]} | {d["afin"] for d in dr if d["afin"]}
        write_index(out_dir / f"{p['id']}.md", p, rows, docs, dr, sk)
        index["plants"][p["id"]] = {"name": p["name"], "rows": len(rows), "drafts": len(dr), "seek": len(sk),
                                    "docs": [{k: d.get(k) for k in ("url", "state", "file")} for d in docs]}

    unmatched = {}
    for r in allrows + drafts:
        if r["afin"] and r["afin"] not in matched_afin and is_power(r) and is_air(r):
            unmatched.setdefault(r["afin"], []).append(r)
    L = ["# Arkansas facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, "
         "or not a power plant at all. Check engines or turbines of 50 MW or more in total (generating capacity only).", ""]
    for afin, rs in sorted(unmatched.items(), key=lambda kv: kv[1][0]["facility"].lower()):
        L.append(f"## {rs[0]['facility']} (AFIN {afin})")
        L += fac_block(rs[:6], []) + [""]
    if not unmatched:
        L.append("None this run.")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    D = ["# Arkansas draft permits and notices of intent, past 75 days", ""]
    for d in sorted(drafts, key=lambda d: d["facility"].lower()):
        flag = " (power or data center)" if is_power(d) else ""
        D.append(f"- {d['facility']} (AFIN {d['afin']}){flag}: {d['description']}, draft date {d['date']}, "
                 f"{', '.join(d['permits'])}")
    D += ["", "# SEEK public notices open now", ""]
    D += [f"- {s['applicant']}, {s['city']}, {s['county']} County, {s['program']}, {s['start']} to {s['end']}" for s in seek]
    (out_dir / "_notices.md").write_text("\n".join(D) + "\n", encoding="utf-8")

    index["drafts"] = len(drafts)
    index["seek_notices"] = len(seek)
    index["unmatched"] = sorted(unmatched)
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"],
                                                       "unmatched": contract_facilities(unmatched), "matched": [],
                                                       "unmatched_by_afin": {a: [{k: v for k, v in r.items()} for r in rs[:3]]
                                                                             for a, rs in unmatched.items()},
                                                       "drafts": drafts, "seek": seek}, indent=1), encoding="utf-8")
    S = [f"# Arkansas air permit harvest, {stamp}", "",
         f"Draft list rows: {len(drafts)}. SEEK notices: {len(seek)}. Plants: {len(plants)}. "
         f"Unmatched power-like facilities: {len(unmatched)}.", "",
         "SEEK documents other than public notices need a login and are not read (the PDS row says In SEEK).", "",
         "## Matches per GEM plant", ""]
    S += [f"- {v['name']} ({k}): {v['rows']} rows, {v['drafts']} drafts, {len(v['docs'])} documents" for k, v in index["plants"].items()]
    (hv_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    log("done")


if __name__ == "__main__":
    main()
