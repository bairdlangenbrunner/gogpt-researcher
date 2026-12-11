"""
Harvest Public Utility Commission of Texas cases on generation before a research sweep.

The commission (PUCT) rules on generator certificates (CCNs and amendments), Texas Energy Fund loans (the In-ERCOT
Generation Loan Program, project 55826, the Completion Bonus Grant Program, project 55812, and the program rules and
reporting in 54999 and 56896), large load and data center interconnection standards, resource adequacy and reliability
rules, and every utility's own generation, purchase and retirement filings. ERCOT merchant plants need no CCN, so the cases
that name them are mostly the loan applications, large load cases and the project dockets. Nothing needs a sign-in (probed
2026-12-10, plain requests work):

  1. Interchange case search, https://interchange.puc.texas.gov/search/search/ (a GET form). Case style ("Description")
     contains a word, or the utility name contains a name, since a date: one row per case (control number, filing count,
     utility, case style). The date is a filing date, so an old case with a new filing shows too; this reads cases with
     control number 51000 or higher (2021 on) and the hand-checked KNOWN_CASES.
  2. The filing list of a case, /search/filings/?ControlNumber=<n>&UtilityType=A&ItemMatch=Equal&DocumentType=ALL: one row
     per filing (item number, date, filing party, item type, description).
  3. The documents of a filing, /search/documents/?controlNumber=<n>&itemNumber=<i>: links to /Documents/<n>_<i>_<id>.PDF
     (and ZIP bundles). A PDF is read with pdftotext; the ZIP bundles are listed, not read.

Steps: run every search, keep the cases about generation, loans, large loads, data centers or a named plant, read the filing
list of each key case, download the application, orders, loan agreements and testimony (capped; letters and procedural
filings are never read) into scopes/us-tx/work/psc/<control>/ (not committed), keep the lines that give technology,
megawatts, maker and model, in-service years and location, and match cases to Texas plants in the scoped export by the
hand-checked list, a plant's name in the case style or filing descriptions (strong), or in the documents read three times.

Output, in batches/us-tx/harvest/: psc_dockets.json (read by build_state_brief.py --harvest; "docket" is the control number)
and psc_dockets.md. Nothing here stages a record.

    python scopes/us-tx/harvest_psc.py                       # from 2021, read key documents
    python scopes/us-tx/harvest_psc.py --no-docs             # list cases and filings, download nothing
    python scopes/us-tx/harvest_psc.py --cases 55826,56896   # only these control numbers
    python scopes/us-tx/harvest_psc.py --match-only batches/us-tx/harvest/psc_dockets.json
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
                         norm_county, report_failure, sentences, tag_batch)

SCOPE = "us-tx"
BASE = "https://interchange.puc.texas.gov"
SEARCH = BASE + "/search/search/"
FILINGS = BASE + "/search/filings/"
DOCS = BASE + "/search/documents/"
OUT = REPO / "batches" / SCOPE / "harvest"
WORK = REPO / "scopes" / SCOPE / "work" / "psc"
MIN_CONTROL = 51000

# Hand-checked cases: control number -> what it is (and the plant ids it is about, when it names one).
KNOWN_CASES = {"54999": [], "55812": [], "55826": [], "56896": [], "55273": []}
KNOWN_NOTES = {"54999": "Texas Energy Fund program project (rules and reports)", "55812": "Texas Energy Fund Completion Bonus Grant Program",
               "55826": "Texas Energy Fund In-ERCOT Generation Loan Program (loan applications and agreements)",
               "56896": "Texas Energy Fund loan program applications project", "55273": "PUC request for information on the Texas Energy Fund"}
DESCRIPTION_SEARCHES = ["Texas Energy Fund", "generation", "generating", "power plant", "combined cycle", "natural gas", "turbine", "peaking",
                        "large load", "data center", "certificate of convenience and necessity", "interconnection", "resource adequacy",
                        "reliability", "dispatchable", "cogeneration", "microgrid", "retire", "mothball", "exempt wholesale", "behind the meter",
                        "co-locat", "SB 6", "Senate Bill 6", "ERCOT"]
UTILITY_SEARCHES = ["Entergy Texas", "Southwestern Public Service", "Southwestern Electric Power", "AEP Texas", "El Paso Electric", "CPS Energy",
                    "Austin Energy", "Lower Colorado River", "Brazos Electric", "Golden Spread", "Rayburn", "Texas-New Mexico Power", "Oncor",
                    "CenterPoint", "Garland", "Bryan Texas Utilities", "Denton", "Lubbock", "New Braunfels", "Georgetown", "NRG", "Vistra",
                    "Luminant", "Calpine", "Constellation", "Talen", "NextEra", "Tenaska", "Invenergy", "LS Power", "Enchanted Rock", "VoltaGrid",
                    "Crusoe", "Pacifico", "Fermi", "Kinder Morgan", "Energy Transfer", "Lancium", "Poolside", "Hunt Energy", "Atlas", "Fort Worth Power Core"]
GEN = re.compile(r"generat|power plant|combined[- ]cycle|turbine|peak(er|ing)|texas energy fund|large load|data ?cent|dispatchable|cogenerat|"
                 r"microgrid|retire|mothball|exempt wholesale|interconnection|resource adequacy|behind[- ]the[- ]meter|co-?locat|loan|"
                 r"certificate of convenience|CCN|power station|energy (center|station|facility)", re.I)
GAS = re.compile(r"\bgas\b|natural gas|combined[- ]cycle|turbine|peak|texas energy fund|loan|large load|data ?cent|dispatchable|generation", re.I)
WIRES = re.compile(r"transmission line|distribution|rate case|rate increase|tariff|fuel factor|storm|water|sewer|telecom|net metering|"
                   r"securitization|demand side|energy efficiency|advanced meter|retail electric provider|certification of", re.I)
WIND_SOLAR = re.compile(r"\bwind\b|\bsolar\b|photovoltaic|battery", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|aeroderivative|natural gas[- ]fired|gas[- ]fired|battery", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|COD|online|operational|completion date", re.I)
LOCATION = re.compile(r"located (in|at|on|near)|county|latitude|longitude|acres|substation|FM \d+|highway", re.I)
LATLON = re.compile(r"\b(2[5-9]\.\d{3,}|3[0-6]\.\d{3,})[\s,;/°N-]{1,12}-?(9[3-9]\.\d{3,}|10[0-6]\.\d{3,})\b")
DOC_PRIORITY = re.compile(r"application|order|loan agreement|term sheet|notice of intent|testimony|proposal for decision|settlement|commitment", re.I)
DOC_SKIP = re.compile(r"letter|comment|affidavit|notice of appearance|motion to|certificate of service|protective order|errata|request for hearing|"
                      r"proof of notice|publication|public comment|confidential|highly sensitive", re.I)


def log(msg):
    print(f"[harvest-tx-psc] {msg}", file=sys.stderr, flush=True)


def iso(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    return clean_ws(re.sub(r"<[^>]+>", " ", fragment or ""))


def soup(html):
    from bs4 import BeautifulSoup
    return BeautifulSoup(html or "", "html.parser")


# ---------------------------------------------------------------- parsers ---

def parse_case_list(html):
    """Case search rows as [{docket, filings, utility, name, url}]; the header row of a case list is Control, Filings, Utility, Description."""
    out = []
    for tr in soup(html).select("table tr"):
        td = [clean_ws(c.get_text(" ")) for c in tr.find_all("td")]
        if len(td) < 4 or not td[0].isdigit():
            continue
        out.append({"docket": td[0], "filings": int(td[1]) if td[1].isdigit() else 0, "utility": td[2], "name": td[3], "description": "",
                    "url": f"{FILINGS}?ControlNumber={td[0]}&UtilityType=A&ItemMatch=Equal&DocumentType=ALL"})
    return out


def parse_filings(html):
    """Filings of one case as [{item, date, party, type, description, documents_url}]."""
    out = []
    for tr in soup(html).select("table tr"):
        td = tr.find_all("td")
        if len(td) < 5:
            continue
        cells = [clean_ws(c.get_text(" ")) for c in td]
        if not cells[0].isdigit():
            continue
        a = td[0].find("a", href=True)
        out.append({"item": cells[0], "date": iso(cells[1]), "party": cells[2], "type": cells[3], "description": cells[4],
                    "documents_url": (BASE + a["href"]) if a and a["href"].startswith("/") else (a["href"] if a else "")})
    return out


def parse_documents(html):
    """Documents of one filing as [{name, url, kind, pages}]."""
    out = []
    for tr in soup(html).select("table tr"):
        td = tr.find_all("td")
        a = tr.find("a", href=True)
        if len(td) < 3 or not a or "/Documents/" not in a["href"]:
            continue
        out.append({"name": clean_ws(a.get_text(" ")), "url": a["href"] if a["href"].startswith("http") else BASE + a["href"],
                    "pages": clean_ws(td[1].get_text(" ")), "kind": clean_ws(td[2].get_text(" ")).upper()})
    return out


# ------------------------------------------------------------------- net ---

class PUC:
    """Interchange reads through requests. `responder(url, params)` returns a page body in tests."""

    def __init__(self, responder=None):
        self.responder = responder
        self.calls = 0
        self.failed = []

    def get(self, url, params=None):
        self.calls += 1
        if self.responder:
            return self.responder(url, params)
        for i in range(3):
            try:
                r = requests.get(url, params=params, timeout=120, headers={"User-Agent": CHROME_UA})
                if r.status_code == 200 and r.text.strip():
                    return r.text
            except requests.RequestException as e:
                log(f"{url}: {str(e)[:80]}")
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "Interchange page did not load")
        self.failed.append(url)
        return None

    def search(self, field, text, since):
        params = {"UtilityType": "A", "ItemMatch": "Equal", "DocumentType": "ALL", field: text, "DateFiledFrom": since}
        html = self.get(SEARCH, params)
        return None if html is None else parse_case_list(html)

    def filings(self, control):
        html = self.get(FILINGS, {"ControlNumber": control, "UtilityType": "A", "ItemMatch": "Equal", "DocumentType": "ALL"})
        return None if html is None else parse_filings(html)

    def documents(self, control, item):
        html = self.get(DOCS, {"controlNumber": control, "itemNumber": item})
        return [] if html is None else parse_documents(html)

    def download(self, url, dest, max_bytes):
        if self.responder:
            return bool(self.responder(url, str(dest)))
        try:
            r = requests.get(url, timeout=240, headers={"User-Agent": CHROME_UA}, stream=True)
            if r.status_code != 200 or int(r.headers.get("content-length") or 0) > max_bytes:
                return False
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.content)
            if dest.read_bytes()[:5] != b"%PDF-":
                dest.unlink(missing_ok=True)
                return False
            log_download(dest, url, "harvest_psc: Interchange document")
            return True
        except requests.RequestException as e:
            log(f"{url}: {str(e)[:80]}")
            report_failure(url, "000", "Interchange document did not download")
            self.failed.append(url)
            return False


# ------------------------------------------------------------ classifying ---

def classify(d):
    """(relevant, key, reasons). key = a case whose documents are read."""
    title = f"{d.get('name', '')} {d.get('description', '')}"
    reasons = []
    if d["docket"] in KNOWN_CASES:
        reasons.append("on the hand-checked list")
    gen = bool(GEN.search(title))
    if gen:
        reasons.append("its case style is about generation, a loan, a large load, a data center or interconnection")
    wires_only = bool(WIRES.search(title)) and not re.search(r"generat|plant|station|turbine|texas energy fund|large load|data ?cent", title, re.I)
    ws_only = bool(WIND_SOLAR.search(title)) and not re.search(r"\bgas\b|turbine|combined|peak|texas energy fund|large load|data ?cent", title, re.I)
    key = d["docket"] in KNOWN_CASES or (gen and bool(GAS.search(title)) and not wires_only and not ws_only)
    return bool(reasons), key, reasons


def pick(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {"technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8], "equipment_maker_model": pick(text, DOCKET_MAKER, 8),
            "megawatts": pick(text, DOCKET_SIZE, 10), "in_service": pick(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
            "location": pick(text, LOCATION, 6), "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3]}


def pdf_text(path):
    try:
        t = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        t = ""
    if len(t.strip()) < 300:
        import fetch
        try:
            ocr = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            ocr = ""
        if len(ocr.strip()) > len(t.strip()):
            t = ocr
    return t


def pick_filings(filings, cap):
    """Filings ranked: the case opener, applications, orders, loan agreements and testimony first, newest first within a rank."""
    scored = []
    for f in filings:
        own = f"{f['type']} {f['description']} {f['party']}"
        if DOC_SKIP.search(own):
            continue
        s = 6 if DOC_PRIORITY.search(own) else 0
        if f["item"] == "1" or f["type"].upper().startswith("APP"):
            s += 6
        if re.search(r"order|loan agreement", own, re.I):
            s += 4
        scored.append((-s, "".join(chr(255 - ord(c)) for c in f["date"]), f))
    return [f for *_, f in sorted(scored, key=lambda x: x[:2])][:cap]


def read_case(psc, d, cap, max_bytes, read_docs=True, work=None):
    work = work or WORK
    filings = psc.filings(d["docket"]) or []
    d["url"] = f"{FILINGS}?ControlNumber={d['docket']}&UtilityType=A&ItemMatch=Equal&DocumentType=ALL"
    d["activities_listed"] = len(filings)
    d["latest_filing"] = max((f["date"] for f in filings if f["date"]), default="")
    d["filed"] = min((f["date"] for f in filings if f["date"]), default="")
    d["public_letters"] = sum(1 for f in filings if re.search(r"letter|comment", f"{f['type']} {f['description']}", re.I) and f["type"].upper().startswith("LTR"))
    d["filing_descriptions"] = [f"{f['date']} {f['party']}: {f['description']}"[:200] for f in filings if f["description"]][:25]
    d["orders"] = []
    d["documents"], d["facts"], d["text_blob"] = [], {}, ""
    if not read_docs:
        return
    folder = work / d["docket"]
    parts = []
    for f in pick_filings(filings, cap):
        for doc in psc.documents(d["docket"], f["item"]):
            if doc["kind"] != "PDF":
                d["documents"].append({"title": f["description"][:200], "kind": f["type"], "date": f["date"], "url": doc["url"], "saved": "", "read": False})
                continue
            pdf = folder / f"{f['date'] or 'nodate'}_item{f['item']}_{doc['name'].rsplit('_', 1)[-1]}.pdf"
            txt = pdf.with_suffix(".txt")
            text = txt.read_text(errors="replace") if txt.exists() else ""
            if not text and ((pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-") or psc.download(doc["url"], pdf, max_bytes)):
                text = pdf_text(pdf) if pdf.exists() else ""
                if text.strip():
                    txt.write_text(text)
                    log_download(txt, doc["url"], "harvest_psc: text of the downloaded document")
            rec = {"title": f["description"][:200], "kind": f["type"], "date": f["date"], "url": doc["url"],
                   "saved": str(txt.relative_to(REPO)) if txt.exists() and txt.is_relative_to(REPO) else "", "read": len(text.strip()) >= 300}
            if rec["read"]:
                rec["facts"] = doc_facts(text)
                parts.append(rec["facts"])
                if re.search(r"order", f"{f['type']} {f['description']}", re.I):
                    d["orders"].append({"date": f["date"], "title": f["description"][:200], "url": doc["url"]})
            d["documents"].append(rec)
            time.sleep(0.3)
    d["facts"] = merge_facts(parts)
    d["store_state"] = f"{len(filings)} filings listed, {len(d['documents'])} documents chosen"
    d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt"))) if folder.exists() else ""


# ------------------------------------------------------------------ plants ---

GENERIC = {"power", "station", "plant", "energy", "center", "generating", "generation", "facility", "campus", "county", "texas", "project",
           "data", "gas", "peaker", "peaking"}


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in GENERIC and len(w) > 2}


def load_plants(args=None, csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Texas"]
    wanted = set(args.plants.split(",")) if args is not None and getattr(args, "plants", None) else None
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        if wanted is not None and pid not in wanted:
            continue
        r = rows.iloc[0]
        city = r.get("City") if isinstance(r.get("City"), str) else ""
        county = r.get("Local area (taluk, county)")
        county = re.sub(r"(?i)\s*county$", "", county).strip() if isinstance(county, str) else ""
        plants.append({"id": pid, "name": r["Plant name"], "city": city, "county": "" if county.lower() in ("nan", "none") else county.title(),
                       "owner": clean_ws(str(r.get("Owner(s)", "") or "")), "statuses": sorted(set(rows["Status"].astype(str))),
                       "name_words": words(r["Plant name"])})
    return plants


def match_docket(plant, d, others_by_title=False):
    known = KNOWN_CASES.get(d["docket"])
    if plant["id"] in (known or []):
        return "on the hand-checked case list"
    head = f"{d.get('name', '')} {d.get('description', '')} {d.get('utility', '')} {' '.join(d.get('filing_descriptions', []))}".lower()
    ws = plant["name_words"]
    if ws and ws <= words(head) and len(ws) >= 1 and not (len(ws) == 1 and len(next(iter(ws))) < 5):
        return "name words in the case style or a filing description, check it is this plant"
    if others_by_title:
        return None
    blob = d.get("text_blob", "")
    full = re.sub(r"\s+(power station|power plant|generating station|energy center|plant|station)$", "", str(plant["name"]), flags=re.I).strip()
    if len(full) < 6 or not blob:
        return None
    n = len(re.findall(re.escape(full), blob, re.I))
    return f"named {n} times in the documents read, check the case is about this plant" if n >= 3 else None


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants)
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


# ----------------------------------------------------------------- output ---

def docket_block(d, full=True):
    title = f"{d.get('name', '')}: {d.get('utility', '')}"
    L = [f"- **{d['docket']}**, {title[:360]}" + (f" ({KNOWN_NOTES[d['docket']]})" if d["docket"] in KNOWN_NOTES else ""),
         f"  - filed {d.get('filed') or 'unknown'}; newest filing {d.get('latest_filing') or 'unknown'}"
         + (f"; {d['public_letters']} letters from the public (counted, not read)" if d.get("public_letters") else "") + f"; link {d.get('url', '')}"]
    for o in d.get("orders", [])[:6]:
        L.append(f"  - order ({o['date']}): {o['title'][:140]}, {o['url']}")
    if full and d.get("facts"):
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"), ("equipment_maker_model", "Equipment"), ("in_service", "In service"),
                         ("location", "Location"), ("coords", "Coordinates")]:
            if d["facts"].get(k):
                L.append(f"  - {label}: " + " | ".join(d["facts"][k][:4]))
    if full:
        for s in d.get("filing_descriptions", [])[:6]:
            L.append(f"  - filing: {s}")
    for doc in d.get("documents", []):
        L.append(f"  - {'read' if doc.get('read') else 'not read'}: {doc['title'][:100]} ({doc['kind']}, {doc['date']}): {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, from_year):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": slim, "by_plant": by_plant,
            "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Texas Public Utility Commission cases on generation ({today})", "",
         f"Cases with control number {MIN_CONTROL} or higher (2021 on) and the hand-checked list whose case style is about generation, a loan, a large load, a data center or "
         "interconnection. A document's address on interchange.puc.texas.gov is a public link and can be cited with the control number. Copies of documents read are in "
         "scopes/us-tx/work/psc/ and are not committed. Letters from the public are counted, not listed.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        ids = by_plant.get(p["id"], [])
        if not ids:
            continue
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city blank'}, {p['county'] or 'county blank'} County", ""]
        for k in ids:
            d = by_id[k]
            L += docket_block(d)
            L.append(f"  - Match: {next(m['how'] for m in d['matched'] if m['plant_id'] == p['id'])}")
        L.append("")
    L += ["## Generation cases that match no GEM plant (possible new plants, data center loads, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other generation-related cases (lines, wind, solar; not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


# ------------------------------------------------------------------- main ---

def collect_cases(psc, a):
    cases, ran, failed = {}, [], []
    since = a.since
    searches = [("Description", t) for t in DESCRIPTION_SEARCHES] + [("UtilityName", t) for t in UTILITY_SEARCHES]
    if a.max_searches:
        searches = searches[:a.max_searches]
    if a.cases:
        for c in a.cases.split(","):
            cases[c.strip()] = {"docket": c.strip(), "filings": 0, "utility": "", "name": KNOWN_NOTES.get(c.strip(), ""), "description": ""}
        return cases, [f"control numbers {a.cases}"], failed
    for field, text in searches:
        rows = psc.search(field, text, since)
        if rows is None:
            failed.append(text)
            continue
        ran.append(f"{field} {text} ({len(rows)})")
        for r in rows:
            if int(r["docket"]) >= MIN_CONTROL or r["docket"] in KNOWN_CASES:
                cases[r["docket"]] = r
    for k in KNOWN_CASES:
        cases.setdefault(k, {"docket": k, "filings": 0, "utility": "PUC", "name": KNOWN_NOTES[k], "description": ""})
    return cases, ran, failed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="1/1/2022", help="filed since (m/d/yyyy; Interchange's date filter)")
    ap.add_argument("--from-year", type=int, default=2021)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--cases", help="comma-separated control numbers: read only these")
    ap.add_argument("--docs-per-docket", type=int, default=10)
    ap.add_argument("--max-mb", type=float, default=300)
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--match-only", metavar="JSON", help="re-match a saved psc_dockets.json, no network")
    ap.add_argument("--max-searches", type=int, default=0)
    a = ap.parse_args(argv)
    tag_batch(SCOPE)
    plants = load_plants(argparse.Namespace(plants=a.plants))
    today = dt.date.today().isoformat()
    if a.match_only:
        saved = json.loads(Path(a.match_only).read_text())
        dockets = saved["dockets"]
        for d in dockets:
            folder = WORK / d["docket"]
            d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt"))) if folder.exists() else ""
        by_plant, matched = match_all(plants, dockets)
        write_outputs(Path(a.out), plants, dockets, by_plant, matched, saved["sources"], today, saved.get("from_year", a.from_year))
        return 0
    docket_cache(SCOPE)
    psc = PUC()
    cases, ran, failed = collect_cases(psc, a)
    log(f"{len(ran)} searches; {len(cases)} cases")
    dockets = []
    for d in cases.values():
        d["relevant"], d["key"], d["reasons"] = classify(d)
        if a.cases:
            d["relevant"] = d["key"] = True
            d["reasons"].append("named on the command line")
        elif not d["key"] and any(match_docket(p, {**d, "text_blob": ""}) for p in plants) and not WIRES.search(d["name"]):
            d["relevant"] = d["key"] = True
            d["reasons"].append("its case style names a GEM plant")
        if d["relevant"]:
            dockets.append(d)
    log(f"{len(dockets)} generation related; {sum(1 for d in dockets if d['key'])} key")
    for n, d in enumerate(dockets, 1):
        d.setdefault("documents", [])
        d.setdefault("facts", {})
        d["text_blob"] = ""
        d["url"] = f"{FILINGS}?ControlNumber={d['docket']}&UtilityType=A&ItemMatch=Equal&DocumentType=ALL"
        if d["key"]:
            read_case(psc, d, a.docs_per_docket, int(a.max_mb * 1e6), read_docs=not a.no_docs)
            log(f"({n}/{len(dockets)}) {d['docket']}: {d['name'][:70]}; {len(d['documents'])} documents")
    sources = [{"name": "PUCT Interchange case search", "url": SEARCH,
                "how": ("cases named on the command line" if a.cases else f"{len(ran)} searches")
                + (f"; searches that did not load: {', '.join(failed)}" if failed else "")},
               {"name": "PUCT Interchange filing lists and documents", "url": FILINGS,
                "how": f"every key case, up to {a.docs_per_docket} filings read per case" + ("; documents not downloaded (--no-docs)" if a.no_docs else "")
                + (f"; pages that did not load: {len(psc.failed)}" if psc.failed else "")}]
    by_plant, matched = match_all(plants, dockets)
    unmatched = write_outputs(Path(a.out), plants, dockets, by_plant, matched, sources, today, a.from_year)
    log(f"{len(matched)} cases matched to plants; {len(unmatched)} key cases unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
