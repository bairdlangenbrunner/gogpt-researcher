"""
Harvest Arizona Corporation Commission (ACC) dockets before a research sweep.

The ACC regulates APS, Tucson Electric Power (TEP) and UNS Electric. Every power plant of 100 MW or more also needs a
Certificate of Environmental Compatibility from the Power Plant and Line Siting Committee, and those cases are
dockets here too (docket numbers that start with L-). SRP, the cooperatives and WAPA are not regulated by the ACC;
their plans and projects show up only when an ACC docket names them (a siting case, an all-source request for
proposals, a resource plan comment).

Source (probed 2026-12-01, anonymous, no session, no sign-in; the eDocket web page is a browser app over this JSON):

  POST https://efiling.azcc.gov/api/edocket/searchByDocketDetailRequest
       body {"searchAsString": true|false, "descriptionContains": "...", "docketNumber": "...", "currentPageIndex": 0,
             "rowsPerPage": 25, "rowsToSkip": 0}; answer: searchResult[] (docketID, docketNumber, companyName,
       filedDate, caseType, description), totalRowCount, totalPages. searchAsString true is the exact phrase, false
       is a word search ("Desert Sun" finds nothing as a phrase, so both are run).
  GET  https://efiling.azcc.gov/api/edocket/docket/<docketID>: documents[] (documentID, filedDate, filedBy,
       description, imageNumber), events[] (hearings), decisions[], docketStatus, company, description.
  GET  https://docket.images.azcc.gov/<imageNumber>.pdf: the filed document, anonymous.

Every read goes through requests first; a failed read is retried once and then logged with report_failure so
access_audit.py retries it. Documents are saved under scopes/us-az/work/psc/<docket>/ (never committed) and read with
pdftotext -layout (OCR through fetch.py when a scan has no text layer). Each save is logged with log_download.

What is read: the hand list (SEEDS), every docket whose description names a generating facility, a certificate of
environmental compatibility, a resource plan, an all-source request for proposals, a retirement, a data center or a
large load, and every docket that names a GEM plant, a lead or an owner (searched by name). Documents of the key
dockets are listed and the application, the decision, testimony that describes a plant and the siting committee's
findings are downloaded.

Output in batches/us-az/harvest/: psc_dockets.json and psc_dockets.md, the contract build_state_brief.py --harvest reads
(the same shape as the Virginia harvester): docket, utility, title, filed, status, url, relevant, key, reasons, leads,
documents, facts, matched. The file name says psc because the brief builder reads that name.

    python scopes/us-az/harvest_acc.py --batch batches/us-az              # full harvest
    python scopes/us-az/harvest_acc.py --batch batches/us-az --dry-run    # list and classify, download nothing
    python scopes/us-az/harvest_acc.py --only L-21424A-26-0431-00271      # only the named dockets
    python scopes/us-az/harvest_acc.py --limit 5                          # read the documents of 5 key dockets
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download, merge_facts,  # noqa: E402
                         pick as line_pick, report_failure, sentences, wayback_url)

SCOPE = "us-az"
API = "https://efiling.azcc.gov/api/edocket/"
SEARCH_URL = API + "searchByDocketDetailRequest"
DOCKET_URL = API + "docket/{id}"
IMAGE_URL = "https://docket.images.azcc.gov/{image}.pdf"
PAGE_URL = "https://efiling.azcc.gov/docket/{id}"
HEADERS = {"User-Agent": CHROME_UA, "Accept-Language": "en-US,en;q=0.9", "Content-Type": "application/json"}
FROM_YEAR = 2022

# Hand list: dockets the plan names (resource plans, the all-source requests, siting cases).
SEEDS = ["E-99999A-25-0058", "E-99999A-22-0046", "E-00000A-25-0227", "RE-00000A-22-0029", "E-00000A-25-0069",
         "E-01345A-16-0131", "L-21424A-26-0431-00271", "L-21419A-26-0314-00266", "L-00000D-26-0441-00272",
         "L-00000B-26-0375-00268", "L-21323A-26-0244-00263", "L-21422A-26-0416-00270", "L-21418A-26-0282-00265",
         "L-00000B-26-0363-00267", "L-00000F-24-0056-00230", "L-00000F-24-0270-00242", "L-21304A-24-0098",
         "L-21304A-25-0169"]
OWNERS = ["Arizona Public Service", "Tucson Electric Power", "UNS Electric", "UniSource", "Salt River Project",
          "Arizona Electric Power Cooperative", "AEPCO", "Mohave Electric", "Trico Electric", "Sulphur Springs Valley",
          "Navopache", "Duncan Valley", "Pinnacle West"]
LEADS = ["Steele Energy Center", "Sunridge", "Saguaro", "Marigold", "Eagle Eye", "Pegasus", "Mariposa", "Desert Sun",
         "Saddleback", "North Loop", "Springerville", "Coronado", "Gila River", "Sundt", "Demoss Petrie", "Redhawk",
         "Ocotillo", "West Phoenix", "Four Corners", "Cholla", "Apache", "Valencia", "Black Mountain", "Copper Crossing",
         "Santan", "Kyrene", "Agua Fria", "Desert Basin", "Mesquite", "Harquahala", "Arlington Valley", "Griffith",
         "South Point", "Gila Bend", "Griffin Energy", "Cazador del Sol", "Project Baccara", "La Osa"]
# Search phrases, each run as a word search from FROM_YEAR on. A hit is only a candidate; classify() decides.
TERMS = ["combustion turbine", "natural gas", "combined cycle", "certificate of environmental compatibility",
         "power plant", "generating station", "generating facility", "energy center", "integrated resource plan",
         "all-source", "request for proposals", "retire", "coal", "data center", "large load", "battery storage"]

GEN = re.compile(r"generat|power plant|energy center|turbine|combined[- ]cycle|simple[- ]cycle|peak(er|ing)|capacity|"
                 r"certificate of environmental compatibility|resource plan|\birp\b|all[- ]source|request for proposals?|"
                 r"\brfp\b|retire|data cent|large (load|customer)|megawatt|\bMW\b|gas[- ]fired|natural gas|"
                 r"cogeneration|conversion|acqui|purchase power|power purchase|reliability must[- ]run", re.I)
GAS = re.compile(r"\bgas\b|turbine|combined|peak|reciprocating|generating (facility|station)|power plant|energy center|"
                 r"data cent|large (load|customer)|resource plan|\birp\b|all[- ]source|retire|conversion|certificate of "
                 r"environmental compatibility|cogeneration|coal", re.I)
WIRES = re.compile(r"transmission|\bkv\b|substation|\bline\b|right[- ]of[- ]way|distribution|interconnection", re.I)
WIND_SOLAR = re.compile(r"\bwind\b|solar|photovoltaic|battery|storage|hydro|net metering|energy efficiency|demand "
                        r"response|renewable|\bREST\b", re.I)
OTHER_SERVICE = re.compile(r"telecommunication|telephone|local exchange|water (company|utility)|sewer|wastewater|"
                           r"southwest gas|gas distribution|\bcc&n\b.*(water|sewer)|intrastate|rate case.*water", re.I)
GAS_OVERRIDE = re.compile(r"\bgas\b|turbine|combined|peak|generating station|reciprocating|data cent|resource plan|"
                          r"energy center|all[- ]source|power plant", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|"
                  r"aeroderivative|frame turbine|natural gas[- ]fired|gas[- ]fired|duct[- ]fir", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|"
                       r"construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission|convert", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? arizona|\bsection \d+|"
                      r"parcel|township|range \d|latitude|longitude", re.I)
LATLON = re.compile(r"\b(3[1-7]\.\d{3,})\s*[,;/ ]\s*-?\s*(109\.\d{3,}|11[0-5]\.\d{3,})\b")
DOC_APPLICATION = re.compile(r"application|petition|\bIRP\b|integrated resource plan|resource plan|request for "
                             r"proposals|\bRFP\b|all[- ]source|certificate of environmental compatibility|\bCEC\b|"
                             r"agreement|contract", re.I)
DOC_TESTIMONY = re.compile(r"testimony", re.I)
DOC_DECISION = re.compile(r"decision|\border\b|recommended opinion|findings|opinion and order", re.I)
DOC_STAFF = re.compile(r"staff report|staff memorandum|staff recommendation|comments of (staff|the utilities division)",
                       re.I)
DOC_SKIP = re.compile(r"notice of (appearance|withdrawal|hearing|filing|intervention)|certificate of (service|mailing)|"
                      r"returned (certified )?mail|proof of (publication|mailing|notice)|transcript|"
                      r"public comment|letter from|cover letter|motion (for|to)|protective|errata|service list|"
                      r"procedural order|summary of transcript|late[- ]filed|affidavit|subpoena|request for (hearing|"
                      r"leave)|intervene|correspondence", re.I)


def log(msg):
    print(msg, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- parsing ---

def date_of(s):
    """'2026-10-15T00:00:00' or '10/15/2026' to '2026-10-15', or ''."""
    s = str(s or "")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def docket_year(number):
    """Two-digit year of a docket number (E-01345A-16-0131 gives 2016); 0 when it has none."""
    m = re.search(r"-(\d{2})-\d{4}", number or "")
    return 2000 + int(m.group(1)) if m else 0


def utility_of(row):
    return clean_ws(row.get("companyName") or "")


def parse_search(data):
    """The rows of a search answer as small dicts, or [] for anything else."""
    out = []
    for r in (data or {}).get("searchResult") or []:
        out.append({"docket": r.get("docketNumber") or "", "docket_id": r.get("docketID"),
                    "utility": utility_of(r), "title": clean_ws(r.get("description") or ""),
                    "filed": date_of(r.get("filedDate")), "case_type": r.get("caseType") or "",
                    "docket_type": r.get("docketType") or ""})
    return [r for r in out if r["docket"]]


def parse_docket(data):
    """documents[] of one docket as {date, name, by, image}, newest first, plus status, hearings and decisions."""
    docs = []
    for d in (data or {}).get("documents") or []:
        if not d.get("imageNumber"):
            continue
        docs.append({"date": date_of(d.get("filedDate")), "name": clean_ws(d.get("description") or d.get("documentDesc") or ""),
                     "by": clean_ws(d.get("filedBy") or ""), "image": str(d["imageNumber"]),
                     "document_id": d.get("documentID")})
    docs.sort(key=lambda d: d["date"], reverse=True)
    status = ((data or {}).get("docketStatus") or {}).get("value") or ""
    events = [{"date": date_of(e.get("eventDateTime")), "type": e.get("eventType") or ""}
              for e in (data or {}).get("events") or []]
    return {"documents": docs, "status": status, "events": events,
            "decisions": [str(x.get("decisionNumber") or x)[:60] if isinstance(x, dict) else str(x)[:60]
                          for x in (data or {}).get("decisions") or []],
            "company": ((data or {}).get("company") or {}).get("name") or ""}


# ---------------------------------------------------------------- plants ---

GENERIC_CORE = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "arizona",
                "generating", "county", "solar", "desert", "apache", "valencia", "saguaro", "mesquite"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating "
                    r"facility|power generation station|energy facility|energy center|energy project|energy park|"
                    r"cogeneration associates power station|plant|power facility)\s*$", re.I)


def name_terms(name):
    """Lower-case phrases a docket description could use for a plant: the full name and the name without its
    generic ending. A placeholder name (an IRP row) gives nothing. A single generic word is dropped."""
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    n = re.sub(r"\s*\((az|arizona)\)", "", n, flags=re.I)
    terms = {n.lower()}
    core = n
    for _ in range(3):
        nc = SUFFIX.sub("", core).strip()
        if nc == core:
            break
        core = nc
    if core and len(core) >= 5:
        terms.add(core.lower())
    out = []
    for t in sorted(terms, key=len, reverse=True):
        if len(t.split()) == 1 and (t in GENERIC_CORE or len(t) < 5):
            continue
        out.append(t)
    return out


def term_in(term, text):
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", text))


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Arizona"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        plants.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                       "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


# --------------------------------------------------------------- classify ---

def classify(row, plants, leads=LEADS, owners=OWNERS, always=SEEDS):
    """(relevant, key, reasons, matched_plants, matched_leads) for one search row.
    relevant: the description is about generation, a certificate, a resource plan, a data center or a large load,
    names a plant, lead or owner, or is on the hand list. key: the documents are read: on the hand list, names a
    plant or lead, or is about gas generation, a resource plan or a siting case (not wires, wind, solar or
    storage only). An owner alone is relevant, never key."""
    cap = f"{row.get('title') or ''} {row.get('utility') or ''}".lower()
    num = row.get("docket", "")
    reasons = []
    mp = [p for p in plants if any(term_in(t, cap) for t in p["terms"])]
    ml = [x for x in leads if term_in(x.lower(), cap)]
    mo = [x for x in owners if term_in(x.lower(), cap)]
    if num in always:
        reasons.append("on the hand-checked list")
    if mp:
        reasons.append("its description names a GEM plant")
    if ml:
        reasons.append("its description names a lead")
    if mo:
        reasons.append("its description names an owner")
    siting = num.startswith("L-")
    gen = bool(GEN.search(cap)) or siting
    if gen:
        reasons.append("its description is about generation, a certificate, a resource plan, a data center or a large load")
    wires_only = bool(WIRES.search(cap)) and not re.search(r"generat|power plant|energy center|turbine|resource plan", cap)
    ws_only = bool(WIND_SOLAR.search(cap)) and not GAS_OVERRIDE.search(cap)
    other = bool(OTHER_SERVICE.search(cap)) and not (mp or ml)
    key = (num in always or ((bool(mp) or bool(ml) or bool(GAS.search(cap)) or siting) and gen and not wires_only
                             and not ws_only and not other))
    return bool(reasons), key, reasons, mp, ml


# -------------------------------------------------------------- documents ---

def doc_kind(name):
    """application | decision | testimony | staff | '' for a filing's description."""
    n = name or ""
    if not n or (DOC_SKIP.search(n) and not DOC_DECISION.search(n)):
        return ""
    if DOC_STAFF.search(n):
        return "staff"
    if DOC_TESTIMONY.search(n):
        return "testimony"
    if re.search(r"decision|recommended opinion|opinion and order|findings", n, re.I) or re.fullmatch(r"\s*order\s*", n, re.I):
        return "decision"
    if DOC_APPLICATION.search(n):
        return "application"
    return ""


def pick_docs(docs, cap):
    """The filings to read, best first: the application or plan, the decision, staff's report, then testimony.
    Attachments, exhibits and errata rank low. At most `cap`."""
    rank = {"application": 0, "decision": 1, "staff": 2, "testimony": 3}
    scored = []
    for d in docs:
        kind = doc_kind(d.get("name"))
        if not kind or not d.get("image"):
            continue
        pen = 1 if re.search(r"appendix|exhibit|attachment|errata|redacted|confidential", d["name"], re.I) else 0
        scored.append((rank[kind] + pen, d["date"] or "", d["image"], kind, d))
    scored.sort(key=lambda x: (x[0], x[1] == "", [-ord(c) for c in x[1]]))
    return [{**s[-1], "kind": s[-2]} for s in scored[:cap]]


FACT_JUNK = re.compile(r"certificate of service|service list|notice of (hearing|appearance|filing)|please (contact|direct)|"
                       r"sincerely|\bpage \d+ of \d+|Docket Control|W\. Washington", re.I)
PLACE = re.compile(r"\b[A-Z][a-z]+ County\b|\bCity of [A-Z]|\bTown of [A-Z]|parcel|township|range \d|latitude|longitude", re.I)
EQUIP = re.compile(r"\b(units?|turbines?|engines?|CTs?|generators?|plant|station|facility|project|center|boilers?)\b", re.I)
COST = re.compile(r"\$\s?\d[\d,.]*(\s?(million|billion))?", re.I)
COST_CUE = re.compile(r"cost|capital|estimated|budget|price|investment", re.I)
OWNER = re.compile(r"\b(owned|operated|developed|applicant|applies|seeks|requests|joint(ly)? own|acquire[sd]?|"
                   r"purchase[sd]? (of|a|the)|will own|ownership)\b", re.I)


def pick(text, rx, limit, lo=20, hi=420, need=None):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and (need is None or need.search(s)) and not FACT_JUNK.search(s) and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    """Sentences that state plant facts: size, equipment, fuel, dates, cost, owner and place."""
    yr = r"(?:.*\b20[2-5]\d\b|\b20[2-5]\d\b.*)"
    return {
        "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
        "equipment_maker_model": pick(text, DOCKET_MAKER, 8, need=re.compile(r"\b[A-Z]{2,}\b|\d")),
        "megawatts": pick(text, DOCKET_SIZE, 10),
        "in_service": pick(text, re.compile(f"({INSERVICE.pattern}){yr}({INSERVICE.pattern})?", re.I), 6,
                           need=re.compile(EQUIP.pattern + r"|commercial operation|construction", re.I)),
        "retirement": pick(text, re.compile(f"({RETIRE.pattern}){yr}({RETIRE.pattern})?", re.I), 8, need=EQUIP),
        "location": pick(text, LOCATION, 6, need=PLACE),
        "cost": pick(text, COST, 6, need=COST_CUE),
        "owner": pick(text, OWNER, 4, need=re.compile(r"\b(LLC|Inc\.?|Company|Corporation|Cooperative|Energy|Power|Electric|Utilit\w+)\b")),
        "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3],
    }


def pdf_text(path):
    """Plain text of a PDF (pdftotext -layout); a scanned one goes through fetch.py's OCR."""
    t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    if len(t.strip()) < 300:
        try:
            import fetch
            ocr = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            ocr = ""
        if len(ocr.strip()) > len(t.strip()):
            t = ocr
    return t


def is_pdf(data):
    return bytes(data[:5]) == b"%PDF-"


# ------------------------------------------------------------------ fetch ---

class Acc:
    """The ACC eDocket JSON service and the image host. A browser User-Agent is enough; nothing needs a session."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update(HEADERS)
        self.calls = 0

    def search(self, body, retries=2):
        """One page of search rows (parse_search) and the total page count, or (None, 0) after the retries."""
        for i in range(retries + 1):
            try:
                self.calls += 1
                r = self.s.post(SEARCH_URL, json=body, timeout=120)
                if r.status_code == 200:
                    d = r.json()
                    return parse_search(d), int(d.get("totalPages") or 0)
            except (requests.RequestException, ValueError) as e:
                log(f"retry {i + 1}: {str(e)[:80]}")
            time.sleep(3 * (i + 1))
        report_failure(SEARCH_URL, "000", "ACC eDocket search")
        return None, 0

    def terms(self, term, exact=False, pages=3, size=50):
        """Rows whose description holds the term, newest pages first, up to `pages` pages."""
        out = []
        for p in range(pages):
            rows, total = self.search({"searchAsString": exact, "descriptionContains": term, "currentPageIndex": p,
                                       "rowsPerPage": size, "rowsToSkip": p * size})
            if rows is None:
                return out, False
            out += rows
            if p + 1 >= total:
                break
            time.sleep(0.3)
        return out, True

    def number(self, docket):
        rows, _ = self.search({"searchAsString": True, "docketNumber": docket, "currentPageIndex": 0, "rowsPerPage": 5,
                               "rowsToSkip": 0})
        return next((r for r in rows or [] if r["docket"] == docket), None)

    def docket(self, docket_id, retries=2):
        url = DOCKET_URL.format(id=docket_id)
        for i in range(retries + 1):
            try:
                self.calls += 1
                r = requests.get(url, timeout=120, headers={"User-Agent": CHROME_UA, "Accept": "application/json"})
                if r.status_code == 200:
                    return parse_docket(r.json())
            except (requests.RequestException, ValueError) as e:
                log(f"retry {i + 1}: {str(e)[:80]}")
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "ACC eDocket docket")
        return None

    def _fetch(self, url, dest, max_bytes):
        try:
            # the session's JSON Content-Type makes the image host answer 404, so a download sends its own headers
            r = requests.get(url, timeout=300, stream=True, headers={"User-Agent": CHROME_UA, "Accept-Language": "en-US,en;q=0.9"})
            if r.status_code != 200:
                return False, f"status {r.status_code}"
            data = b""
            for chunk in r.iter_content(1 << 20):
                data += chunk
                if len(data) > max_bytes:
                    return False, "above the size cap"
            if not is_pdf(data):
                return False, f"not a PDF ({r.headers.get('content-type', '')[:30]})"
            dest.write_bytes(data)
            log_download(dest, url, "harvest_acc: ACC filed document")
            return True, ""
        except requests.RequestException as e:
            return False, str(e)[:100]

    def download(self, image, dest, max_bytes):
        """The filed document as a PDF at dest. Falls back to the newest Wayback copy; a give-up is logged for
        access_audit.py. Returns (ok, address read)."""
        url = IMAGE_URL.format(image=image)
        ok, why = self._fetch(url, dest, max_bytes)
        if ok:
            return True, url
        if why == "above the size cap":
            return False, url
        wb = wayback_url(url)
        if wb:
            ok2, why2 = self._fetch(wb, dest, max_bytes)
            if ok2:
                return True, wb
            why = f"{why}; Wayback {why2}"
        else:
            why += "; no Wayback copy"
        report_failure(url, "000", why[:140])
        return False, url


# ------------------------------------------------------------------- main ---

def read_docket(acc, row, cap, max_bytes, work):
    """Fill row['documents'], row['status'], row['hearings'] and row['facts'] from the docket page and its PDFs."""
    info = acc.docket(row["docket_id"])
    if info is None:
        row["documents"] = []
        row["read_error"] = "the docket page did not answer"
        return
    row["status"] = info["status"]
    row["hearings"] = [e for e in info["events"] if e["date"]][:6]
    row["documents_listed"] = len(info["documents"])
    folder = work / row["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    parts, out = [], []
    for d in pick_docs(info["documents"], cap):
        dest = folder / f"{d['date']}_{d['image']}.pdf"
        ok, addr = (True, IMAGE_URL.format(image=d["image"])) if dest.exists() else acc.download(d["image"], dest, max_bytes)
        entry = {"name": d["name"], "date": d["date"], "kind": d["kind"], "url": addr, "saved": ""}
        if ok:
            txt = pdf_text(dest)
            entry["saved"] = str(dest.relative_to(REPO)) if dest.is_relative_to(REPO) else str(dest)
            if txt.strip():
                txt_path = dest.with_suffix(".txt")
                txt_path.write_text(txt, encoding="utf-8")
                log_download(txt_path, addr, "harvest_acc: text of the filed document")
                f = doc_facts(txt)
                entry["facts"] = {k: v for k, v in f.items() if v}
                parts.append(f)
        else:
            entry["state"] = "not downloaded (above the size cap, or the host refused); open the address by hand"
        out.append(entry)
        time.sleep(0.3)
    row["documents"] = out
    row["facts"] = merge_facts(parts) if parts else {}


def collect(acc, plants, only=None, from_year=FROM_YEAR):
    """Every candidate docket: the hand list, then each search phrase, then each plant, lead and owner name."""
    found = {}

    def add(rows, how):
        for r in rows or []:
            if docket_year(r["docket"]) and docket_year(r["docket"]) < from_year and r["docket"] not in SEEDS:
                continue
            found.setdefault(r["docket"], {**r, "found_by": []})["found_by"].append(how)

    for s in (only or SEEDS):
        add([acc.number(s)] if acc.number(s) else [], f"hand list {s}")
    if only:
        return found, True
    ok = True
    for t in TERMS:
        rows, good = acc.terms(t)
        ok &= good
        add(rows, f"search: {t}")
    names = sorted({t for p in plants for t in p["terms"]} | {x.lower() for x in LEADS} | {x.lower() for x in OWNERS})
    for n in names:
        for exact in (True, False):
            rows, good = acc.terms(n, exact=exact, pages=1)
            ok &= good
            add(rows, f"name: {n}")
    return found, ok


def build_dockets(acc, plants, args, work):
    found, ok = collect(acc, plants, only=[args.only] if args.only else None)
    dockets, read = [], 0
    for num, r in sorted(found.items()):
        relevant, key, reasons, mp, ml = classify(r, plants)
        if not relevant:
            continue
        row = {"docket": num, "docket_id": r["docket_id"], "utility": r["utility"], "title": r["title"],
               "filed": r["filed"], "status": "", "case_type": r["case_type"], "url": PAGE_URL.format(id=r["docket_id"]),
               "relevant": relevant, "key": key, "reasons": reasons, "leads": ml, "documents": [], "facts": {},
               "matched": [{"plant_id": p["id"], "plant": p["name"],
                            "how": "name in the docket description, check it is this plant and not a place"} for p in mp],
               "found_by": sorted(set(r["found_by"]))[:6]}
        if key and not args.dry_run and (not args.limit or read < args.limit):
            read_docket(acc, row, args.cap, args.max_bytes, work)
            read += 1
        dockets.append(row)
    return dockets, ok


def write_outputs(out_dir, dockets, ok, calls, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    matched = {m["plant_id"] for d in dockets for m in d["matched"]}
    unmatched = [d["docket"] for d in dockets if d["key"] and not d["matched"] and re.search(
        r"generat|power plant|energy center|turbine|combined|certificate of environmental", d["title"], re.I)]
    data = {"generated": today, "from_year": FROM_YEAR, "complete": ok,
            "sources": [{"name": "ACC eDocket search", "url": SEARCH_URL,
                         "how": f"{len(dockets)} relevant dockets from the hand list, {len(TERMS)} phrases and every plant, lead and owner name"},
                        {"name": "ACC eDocket docket and documents", "url": API + "docket/<docketID>",
                         "how": "documents listed for each key docket; the application, decision, staff report and testimony downloaded"},
                        {"name": "ACC filed document images", "url": "https://docket.images.azcc.gov/<imageNumber>.pdf",
                         "how": "anonymous PDF downloads"}],
            "dockets": dockets, "unmatched_generation": unmatched, "calls": calls}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    L = [f"# Arizona Corporation Commission dockets, {today}", "",
         f"{len(dockets)} relevant dockets since {FROM_YEAR} plus the hand list. {sum(d['key'] for d in dockets)} are key (their filings are read). "
         f"{len(matched)} GEM plants are named in a docket description. Calls: {calls}."
         + ("" if ok else " Some searches failed; run again before concluding anything."), "",
         "A docket description is a lead, not proof. Open the docket page and the filing, and cite the filing.", ""]
    for d in dockets:
        if not d["key"]:
            continue
        L += [f"## {d['docket']} {d['utility']}", "", f"- Filed {d['filed'] or 'date not shown'}; status {d['status'] or 'not read'}. {d['url']}",
              f"- {d['title'][:400]}"]
        if d["matched"]:
            L.append("- Matches GEM plants: " + "; ".join(f"{m['plant']} ({m['plant_id']})" for m in d["matched"]))
        for x in d["documents"]:
            L.append(f"- Read: {x['date']} {x['kind']}, {x['name']}: {x['url']}")
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"  - {k}: {s[:240]}")
        L.append("")
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-az")
    ap.add_argument("--only", help="one docket number")
    ap.add_argument("--limit", type=int, default=0, help="read the documents of this many key dockets only")
    ap.add_argument("--cap", type=int, default=8, help="documents read per key docket")
    ap.add_argument("--max-bytes", type=int, default=200 * 1024 * 1024)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    work = docket_cache(SCOPE)
    acc = Acc()
    plants = load_plants()
    dockets, ok = build_dockets(acc, plants, args, work)
    if args.dry_run:
        for d in dockets:
            print(("KEY " if d["key"] else "    ") + f"{d['docket']} {d['utility'][:30]} {d['title'][:90]}")
        return 0
    out_dir = (REPO / args.batch / "harvest") if not Path(args.batch).is_absolute() else Path(args.batch) / "harvest"
    write_outputs(out_dir, dockets, ok, acc.calls, dt.date.today().isoformat())
    print(f"wrote {out_dir}/psc_dockets.json: {len(dockets)} dockets, {sum(d['key'] for d in dockets)} key")
    return 0


if __name__ == "__main__":
    sys.exit(main())
