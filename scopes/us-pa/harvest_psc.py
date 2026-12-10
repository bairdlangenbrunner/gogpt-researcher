"""
Harvest Pennsylvania Public Utility Commission dockets on generation and large loads before a research sweep.

Pennsylvania utilities are wires-only (the 1996 restructuring law), so the Commission does not certify power plants. What it
does hold is the large load work that drives gas plant demand: tariffs and petitions for data center and other large
load customers, the en banc hearing on interconnection and tariffs for large load customers, the technical conferences
on resource adequacy and on large computational load cost allocation, utility petitions about generation procurement,
and cases that name a developer or a plant. Nothing needs a sign-in (probed 2026-12-10, plain requests work):

  1. The document search, https://www.puc.pa.gov/search/document-search/, is an Umbraco form. A GET of the page gives a
     hidden `ufprt` token; a POST with the token and a search field (DocumentTitle or UtilityName) answers the first 25
     rows, newest first; `?&page=N` on the same session pages the rest. A row is the docket number, the document title and its
     address (/pcdocs/<id>.pdf), the date posted, the document type, the case type, the utility and the utility type.
     The date filters of the form do not work for a script, so pages are read until the posting date is older than --since.
  2. The documents themselves are plain PDFs at /pcdocs/<id>.pdf.

Steps:
  1. Run every search above (topic words, the GEM plant names, the leads, and the utilities), keep rows posted since --since.
  2. Group rows by docket. A docket is relevant when a document title is about generation, a large load, a data center, a
     resource plan or a plant, and key when the title also names gas, a turbine, a plant, a data center or a large load.
  3. For each key docket download the petition, orders, testimony and tariffs (capped, petitions and orders first, then newest)
     into scopes/us-pa/work/psc/<docket>/ (not committed), and keep the lines that give technology, megawatts, maker and model,
     in-service and retirement years and location.
  4. Match dockets to the Pennsylvania plants in the scoped GEM export: the hand-checked list, a plant's name in a document
     title or utility name (strong), or in the documents read three or more times.

Output, in batches/us-pa/harvest/: psc_dockets.json (read by build_state_brief.py --harvest; one entry per docket, "docket"
is the docket number) and psc_dockets.md. Nothing here stages a record.

    python scopes/us-pa/harvest_psc.py                      # from 2025, read key documents
    python scopes/us-pa/harvest_psc.py --no-docs            # list dockets, download nothing
    python scopes/us-pa/harvest_psc.py --match-only batches/us-pa/harvest/psc_dockets.json
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download,  # noqa: E402
                         merge_facts, norm_county, report_failure, sentences)

BASE = "https://www.puc.pa.gov"
SEARCH = BASE + "/search/document-search/"
OUT = REPO / "batches" / "us-pa" / "harvest"
WORK = docket_cache("us-pa")
FROM_DATE = "2025-01-01"

TOPIC_SEARCHES = ["data center", "large load", "large computational", "co-location", "colocation", "behind the meter", "behind-the-meter",
                  "generation", "generating", "power plant", "natural gas", "turbine", "microgrid", "resource adequacy", "capacity",
                  "large load customer", "interconnection and tariffs", "hyperscale"]
UTILITY_SEARCHES = ["PPL Electric", "PECO Energy", "Duquesne Light", "Metropolitan Edison", "Pennsylvania Electric", "West Penn Power",
                    "Pennsylvania Power Co", "UGI Utilities", "Allegheny Electric", "Citizens Electric", "Wellsboro Electric", "Homer City",
                    "Talen", "Amazon", "Constellation", "Susquehanna", "Vistra", "Calpine", "Invenergy", "CNX", "EQT", "PJM"]
TOPIC_PAGES = 8      # pages of 25 per topic search (newest first); a search stops earlier when the rows are older than --since
UTILITY_PAGES = 10

# Dockets read whatever the searches say, with the GEM plants each is about (hand-checked 2026-12-10 from the Commission's
# own listings and news; an empty list means the docket is read and matched by name).
KNOWN_CASES = {}

PSC_KNOWN = {
    "L100000104145": [r"homer city"], "L100000104132": [r"shippingport", r"bruce mansfield"], "L100000104133": [r"brunner island"],
    "L100000104151": [r"montour"], "L100001083185": [r"amazon.{0,40}salem", r"salem township.{0,40}data", r"susquehanna.{0,40}(data|amazon|talen)"],
    "L100001083192": [r"amazon.{0,40}falls", r"falls township.{0,40}data"], "L100001083211": [r"tecfusions", r"keystone connect"],
    "L100001083213": [r"aliquippa", r"five 9s"], "L100001083214": [r"five 9s", r"midland data"], "L100001083212": [r"zediker", r"cnx.{0,40}data"],
    "L100001061737": [r"wyalusing"], "L100001061696": [r"hummingbird"], "L100001046842": [r"fort cherry"], "L100001084646": [r"project boson", r"essential energy"],
    "L100001083222": [r"gouldsboro", r"1778 rich pike"], "L100001083210": [r"greenfield road", r"lancaster data center"],
    "L100000402302": [r"springdale (energy|data)"],
}

GEN = re.compile(r"\bgenerat(ion|or|ors|ing|e)\b|power plant|turbine|combined[- ]cycle|simple[- ]cycle|peak|\bIRP\b|resource (plan|adequacy)|data ?cent|large "
                 r"(computational )?load|co-?locat|behind[- ]the[- ]meter|microgrid|cogenerat|megawatt|\bMW\b|power station|gas[- ]fired|"
                 r"special contract|\bPJM\b|capacity|energy (park|campus)|hyperscal|crypto", re.I)
GAS = re.compile(r"\bgas\b|turbine|combined[- ]cycle|simple[- ]cycle|peak|reciprocating|\bgenerat(ion|or|ors|ing)\b|power plant|power station|data ?cent|"
                 r"large (computational )?load|microgrid|resource|co-?locat|behind[- ]the[- ]meter|capacity|hyperscal", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|eminent domain|pipeline safety|water|wastewater|telephone|motor carrier", re.I)
ROUTINE = re.compile(r"certificate of service|verification|proof of publication|notice of appearance|entry of appearance|prehearing|"
                     r"hearing (notice|cancel|transcript)|public input|affidavit|cover letter|letter (of|to)|comment of an individual|"
                     r"formal complaint|answer to|interrogator|request for (extension|data)|discovery|motion (for|to) (extend|compel)", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|aeroderivative|"
                  r"frame turbine|natural gas[- ]fired|gas[- ]fired|duct[- ]fir|behind[- ]the[- ]meter|co-?locat", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|"
                       r"commence(ment of)? construction|construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? pennsylvania|latitude|longitude|acres? (site|parcel|tract)", re.I)
LATLON = re.compile(r"\b(39\.[7-9]\d{2,}|4[0-2]\.\d{3,})[\s,;/°N-]{1,12}-?(7[4-9]\.\d{3,}|80\.\d{3,})\b")
DOC_PRIORITY = re.compile(r"petition|application|order|tariff|testimony|report|settlement|joint|comments of|white paper|staff|"
                          r"resource|large load|data center|model tariff", re.I)
DOC_SKIP = ROUTINE


def log(msg):
    print(f"[harvest-pa-psc] {msg}", file=sys.stderr, flush=True)


def iso(s):
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", str(s or ""))
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")).replace("\xa0", " "))


def year_of(docket):
    m = re.match(r"[A-Z]-(\d{4})-", docket or "")
    return int(m.group(1)) if m else 0


# ---------------------------------------------------------------- parsers ---

def parse_results(page):
    """Rows of a document search results page: ([{docket, title, url, posted, doc_type, case_type, utility, utility_type}], total, last page).
    The total comes from 'Showing results 1 - 25 of 318' and the last page from the pager."""
    out = []
    i = (page or "").find('id="search-results"')
    seg = (page or "")[i:] if i >= 0 else ""
    for tr in re.findall(r"<tr class=[^>]*>(.*?)</tr>", seg, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 7:
            continue
        d = re.search(r'href="(/docket/[^"]+)"', tds[0])
        doc = re.search(r'href="([^"]+)"', tds[1])
        out.append({"docket": text_of(tds[0]), "docket_url": BASE + d.group(1) if d else "", "title": text_of(tds[1]),
                    "url": BASE + doc.group(1) if doc and doc.group(1).startswith("/") else (doc.group(1) if doc else ""),
                    "posted": iso(text_of(tds[2])), "doc_type": text_of(tds[3]), "case_type": text_of(tds[4]),
                    "utility": text_of(tds[5]), "utility_type": text_of(tds[6])})
    total = re.search(r"Showing results \d+ - \d+ of (\d+)", seg)
    pages = [int(p) for p in re.findall(r"[?&]page=(\d+)", seg)]
    return out, int(total.group(1)) if total else len(out), max(pages) if pages else 1


# ---------------------------------------------------------------- network ---

class PUC:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA})
        self.failed = []
        self.calls = 0

    def _get(self, url, params=None):
        for attempt in range(3):
            try:
                self.calls += 1
                r = self.s.get(url, params=params, timeout=120)
                if r.status_code == 200:
                    return r.text
            except requests.RequestException as e:
                log(f"  {url}: {str(e)[:100]}")
            time.sleep(2 * (attempt + 1))
        self.failed.append(url)
        report_failure(url, "000", "commission page failed three times")
        return None

    def search(self, field, text, since, max_pages):
        """Rows a search returns, newest first, until a page is older than `since` or max_pages. None when the form fails."""
        form = self._get(SEARCH)
        tok = re.search(r"name='ufprt' type='hidden' value='([^']+)'", form or "")
        if not tok:
            return None
        try:
            self.calls += 1
            r = self.s.post(SEARCH, data={field: text, "ufprt": tok.group(1)}, timeout=120)
        except requests.RequestException as e:
            log(f"  search {text}: {str(e)[:100]}")
            return None
        rows, total, last = parse_results(r.text)
        out, page_no = list(rows), 1
        while rows and page_no < min(last, max_pages) and min((x["posted"] for x in rows if x["posted"]), default="9999") >= since:
            page_no += 1
            page = self._get(SEARCH, {"": "", "page": page_no})
            if page is None:
                break
            rows, _t, _l = parse_results(page)
            out += rows
            time.sleep(0.2)
        return [x for x in out if x["posted"] >= since]

    def download(self, url, path, max_bytes):
        try:
            with self.s.get(url, timeout=300, stream=True) as r:
                if r.status_code != 200:
                    report_failure(url, r.status_code, "commission document")
                    return False
                buf = b""
                for chunk in r.iter_content(1 << 16):
                    buf += chunk
                    if len(buf) > max_bytes:
                        log(f"  skipped, larger than {max_bytes // 1_000_000} MB: {url}")
                        return False
        except requests.RequestException as e:
            report_failure(url, "000", f"commission document: {str(e)[:80]}")
            return False
        if buf[:5] != b"%PDF-":
            report_failure(url, "200", "commission document is not a PDF")
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(buf)
        log_download(path, url, "harvest_psc: plain request")
        return True


# ------------------------------------------------------------ classifying ---

def group_rows(rows):
    """Rows to dockets: {docket: {docket, utility, utility_type, case_type, filed, latest, title, documents: [rows]}}."""
    out = {}
    for r in rows:
        if not r["docket"] or not r["url"]:
            continue
        d = out.setdefault(r["docket"], {"docket": r["docket"], "url": r["docket_url"], "utility": r["utility"], "utility_type": r["utility_type"],
                                         "case_type": r["case_type"], "documents": [], "filed": r["posted"], "latest_filing": r["posted"]})
        if not any(x["url"] == r["url"] for x in d["documents"]):
            d["documents"].append({"title": r["title"], "url": r["url"], "kind": r["doc_type"], "date": r["posted"]})
        d["filed"] = min(d["filed"], r["posted"])
        d["latest_filing"] = max(d["latest_filing"], r["posted"])
    for d in out.values():
        d["documents"].sort(key=lambda x: x["date"])
        d["name"] = d["utility"]
        d["description"] = " | ".join(dict.fromkeys(x["title"] for x in d["documents"]))[:600]
        d["title"] = f"{d['utility']}: {d['documents'][0]['title']}"[:300]
    return out


def classify(d):
    """(relevant, key, reasons). key = a docket about gas generation, a data center or a large load, not only wires or water."""
    titles = " ".join(x["title"] for x in d["documents"])
    head = f"{d['utility']} {titles}"
    reasons = []
    if d["docket"] in KNOWN_CASES:
        reasons.append("on the hand-checked list")
    gen = bool(GEN.search(head)) and not re.search(r"water|wastewater|telecom|transport|motor|railroad|steam|trucking|moving|taxi|limousine|towing|ambulance|sewer",
                                                    d["utility_type"] or "", re.I)
    if gen:
        reasons.append("a document title or the utility is about generation, a resource plan, a large load or a data center")
    wires_only = bool(WIRES.search(head)) and not re.search(r"generat|plant|station|turbine|resource plan|data ?cent|large load", head, re.I)
    key = d["docket"] in KNOWN_CASES or (gen and bool(GAS.search(head)) and not wires_only)
    return bool(reasons), key, reasons


# ---------------------------------------------------------- document facts ---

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
    return {
        "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
        "equipment_maker_model": pick(text, DOCKET_MAKER, 8),
        "megawatts": pick(text, DOCKET_SIZE, 10),
        "in_service": pick(text, re.compile(f"({INSERVICE.pattern}){yr}({INSERVICE.pattern})?", re.I), 6),
        "retirement": pick(text, re.compile(f"({RETIRE.pattern}){yr}({RETIRE.pattern})?", re.I), 8),
        "location": pick(text, LOCATION, 6),
        "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3],
    }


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


def pick_docs(docs, cap):
    """Documents ranked: petitions, applications, orders, testimony and tariffs first, then newest. Procedural filings are never read."""
    scored = []
    for a in docs:
        own = f"{a['kind']} {a['title']}"
        if DOC_SKIP.search(own) or not a["url"].lower().endswith(".pdf"):
            continue
        s = 2 if DOC_PRIORITY.search(own) else 0
        if re.search(r"petition|application", own, re.I):
            s += 6
        if re.search(r"\border\b|opinion", own, re.I):
            s += 8
        if re.search(r"testimony|tariff|settlement|white paper|report", own, re.I):
            s += 3
        scored.append((-s, "".join(chr(255 - ord(c)) for c in a["date"]), a))
    return [a for *_, a in sorted(scored, key=lambda x: x[:2])][:cap]


def doc_file(folder, a):
    m = re.search(r"/pcdocs/(\d+)", a["url"])
    return folder / f"{a['date'] or 'nodate'}_{m.group(1) if m else 'doc'}.pdf"


def read_doc(puc, a, folder, max_bytes):
    pdf = doc_file(folder, a)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(errors="replace"), txt
    text = ""
    if (pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-") or puc.download(a["url"], pdf, max_bytes):
        text = pdf_text(pdf)
    if text.strip():
        txt.write_text(text)
        log_download(txt, a["url"], "harvest_psc: text of the downloaded document")
    return text, txt


def read_docket(puc, d, cap, max_bytes, read_docs=True):
    d["orders"] = [{"date": a["date"], "title": a["title"][:200], "url": a["url"]} for a in d["documents"]
                   if re.search(r"\border\b|opinion", f"{a['kind']} {a['title']}", re.I)][:12]
    if not read_docs:
        return
    folder = WORK / d["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    docs, parts = [], []
    for a in pick_docs(d["documents"], cap):
        text, txt = read_doc(puc, a, folder, max_bytes)
        rec = {"title": a["title"][:200], "kind": a["kind"], "date": a["date"], "url": a["url"],
               "saved": str(txt.relative_to(REPO)) if txt.exists() else "", "read": len(text.strip()) >= 300}
        if rec["read"]:
            rec["facts"] = doc_facts(text)
            parts.append(rec["facts"])
        docs.append(rec)
        time.sleep(0.3)
    d["read_documents"], d["facts"] = docs, merge_facts(parts)
    d["store_state"] = f"{len(d['documents'])} documents listed, {len(docs)} chosen"
    d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt")))


# ------------------------------------------------------------------ plants ---

GENERIC = {"power", "station", "plant", "energy", "center", "generating", "generation", "facility", "campus", "county", "pennsylvania", "data"}


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in GENERIC and len(w) > 2}


def load_plants(args=None, csv_path=None):
    import pandas as pd
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "Pennsylvania"]
    wanted = set(args.plants.split(",")) if args is not None and getattr(args, "plants", None) else None
    plants = []
    for pid, rows in csv.groupby("GEM location ID", sort=False):
        if wanted is not None and pid not in wanted:
            continue
        r = rows.iloc[0]
        city = r.get("City") if isinstance(r.get("City"), str) else ""
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": r["Plant name"], "city": city,
                       "county": norm_county(county).title() if isinstance(county, str) else "",
                       "statuses": sorted(set(rows["Status"].astype(str))), "name_words": words(r["Plant name"])})
    return plants


def match_docket(plant, d, others_by_title=False):
    """How a docket matches a plant, or None."""
    known = KNOWN_CASES.get(d["docket"])
    if plant["id"] in (known or []):
        return "on the hand-checked case list"
    head = f"{d.get('utility', '')} {d.get('description', '')} {' '.join(o.get('title', '') for o in d.get('orders', []))}".lower()
    pats = PSC_KNOWN.get(plant["id"])
    if not pats:
        ws = plant["name_words"]
        # one word is too loose (Bethlehem, Hummel, Warren are towns and streets); a one-word plant needs a PSC_KNOWN entry
        return "name words in the document titles or utility, check it is this plant" if len(ws) >= 2 and ws <= words(head) else None
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the document titles, utility or an order"
    if known or others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
    return f"named {n} times in the documents read, check the docket is about this plant" if n >= 3 else None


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
    L = [f"- **{d['docket']}**, {d.get('title', '')[:360]}",
         f"  - first document {d.get('filed') or 'unknown'}; newest {d.get('latest_filing') or 'unknown'}; {len(d.get('documents', []))} documents listed"
         + f"; {d.get('case_type') or 'case type not shown'}; link {d.get('url', '')}"]
    for o in d.get("orders", [])[:6]:
        L.append(f"  - order ({o['date']}): {o['title'][:140]}, {o['url']}")
    if full and d.get("facts"):
        f = d["facts"]
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"), ("equipment_maker_model", "Equipment"),
                         ("in_service", "In service"), ("retirement", "Retirements"), ("location", "Location"), ("coords", "Coordinates")]:
            if f.get(k):
                L.append(f"  - {label}: " + " | ".join(f[k][:4]))
    for doc in d.get("read_documents", []):
        L.append(f"  - {'read' if doc.get('read') else 'not read'}: {doc['title'][:100]} ({doc['kind']}, {doc['date']}): {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, since):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "since": since, "sources": sources, "dockets": slim, "by_plant": by_plant,
            "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Pennsylvania Public Utility Commission dockets on generation and large loads ({today})", "",
         f"Dockets with a document posted {since} or later whose title or utility is about generation, a resource plan, a large load or a "
         "data center. Pennsylvania utilities own no generation, so a docket here is usually a tariff, a petition about a large load, "
         "a procurement or a technical conference, and it is a lead for demand and for projects, not a plant record. A document address on "
         "www.puc.pa.gov/pcdocs is a public link and can be cited with the docket number. Copies of documents read are in "
         "scopes/us-pa/work/psc/ and are not committed.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city blank'}, {p['county'] or 'county blank'} County", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["No docket matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            L += docket_block(d)
            L.append(f"  - Match: {next(m['how'] for m in d['matched'] if m['plant_id'] == p['id'])}")
        L.append("")
    L += ["## Key dockets that match no GEM plant (possible new plants, data center loads, procurements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other generation-related dockets (not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


# ------------------------------------------------------------------- main ---

def plant_searches(plants):
    """Document-title searches for the plants and leads: a name of five characters or more, once."""
    terms = set()
    for p in plants:
        n = re.sub(r"\s+(power station|power plant|generating station|energy center|energy station|plant|data center power station)$", "", p["name"], flags=re.I)
        if len(n) >= 6 and len(n.split()) >= 2 and not re.search(r"\bIRP\b", n):
            terms.add(n)
    return sorted(terms)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default=FROM_DATE)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--docs-per-docket", type=int, default=8)
    ap.add_argument("--max-mb", type=float, default=200, help="skip documents larger than this")
    ap.add_argument("--no-docs", action="store_true", help="list dockets, download nothing")
    ap.add_argument("--match-only", metavar="JSON", help="re-match a saved psc_dockets.json, no network")
    ap.add_argument("--max-searches", type=int, default=0, help="run only this many searches (0: all), for a smoke run")
    a = ap.parse_args()
    plants = load_plants(argparse.Namespace(plants=a.plants))
    today = dt.date.today()
    if a.match_only:
        saved = json.loads(Path(a.match_only).read_text())
        dockets = saved["dockets"]
        for d in dockets:
            folder = WORK / d["docket"]
            d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt"))) if folder.exists() else ""
        by_plant, matched = match_all(plants, dockets)
        write_outputs(Path(a.out), plants, dockets, by_plant, matched, saved["sources"], today.isoformat(), saved.get("since", a.since))
        return

    puc = PUC()
    rows, ran, failed = [], [], []
    searches = [("DocumentTitle", t, TOPIC_PAGES) for t in TOPIC_SEARCHES] + [("UtilityName", t, UTILITY_PAGES) for t in UTILITY_SEARCHES] \
        + [("DocumentTitle", t, 3) for t in plant_searches(plants)]
    if a.max_searches:
        searches = searches[:a.max_searches]
    for field, text, pages in searches:
        got = puc.search(field, text, a.since, pages)
        if got is None:
            failed.append(text)
            continue
        ran.append(f"{field} {text} ({len(got)})")
        rows += got
    cases = group_rows(rows)
    log(f"{len(ran)} searches, {len(rows)} rows, {len(cases)} dockets")

    dockets = []
    for d in cases.values():
        d["relevant"], d["key"], d["reasons"] = classify(d)
        if not d["key"] and any(match_docket(p, {**d, "text_blob": ""}) for p in plants):
            d["relevant"] = d["key"] = True
            d["reasons"].append("its document titles or utility name a GEM plant")
        if d["relevant"]:
            dockets.append(d)
    log(f"{len(dockets)} generation related; {sum(1 for d in dockets if d['key'])} key")

    for n, d in enumerate(dockets, 1):
        d.setdefault("read_documents", [])
        d.setdefault("facts", {})
        d["text_blob"] = ""
        if not d["key"]:
            continue
        read_docket(puc, d, a.docs_per_docket, int(a.max_mb * 1e6), read_docs=not a.no_docs)
        log(f"({n}/{len(dockets)}) {d['docket']}: {d['title'][:70]}; {len(d['read_documents'])} documents read")

    sources = [
        {"name": "Pennsylvania PUC document search", "url": SEARCH,
         "how": f"{len(ran)} searches (topic words, plant names, utilities); rows posted since {a.since}"
                + (f"; searches that did not load: {', '.join(failed)}" if failed else "")},
        {"name": "Pennsylvania PUC filed documents (/pcdocs PDFs)", "url": BASE + "/pcdocs/",
         "how": f"every key docket, up to {a.docs_per_docket} documents read per docket"
                + ("; documents not downloaded (--no-docs)" if a.no_docs else "")
                + (f"; pages that did not load: {len(puc.failed)}" if puc.failed else "")}]
    by_plant, matched = match_all(plants, dockets)
    unmatched = write_outputs(Path(a.out), plants, dockets, by_plant, matched, sources, today.isoformat(), a.since)
    log(f"{len(matched)} dockets matched to plants; {len(unmatched)} key dockets unmatched")
    for p in plants:
        if by_plant[p["id"]]:
            log(f"  {p['name']}: {', '.join(by_plant[p['id']])}")


if __name__ == "__main__":
    main()
