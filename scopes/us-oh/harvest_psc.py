"""
Harvest Ohio Power Siting Board and Public Utilities Commission cases on generation before a research sweep.

Both agencies keep their dockets in one system, the Public Utilities Commission's Docketing Information System (DIS,
dis.puc.state.oh.us; see oh_dis.py for how it is reached). The Power Siting Board certifies every electric generating
plant of 50 MW or more (case suffix EL-BGN, amendments EL-BGA, no-further-consent EL-BGC, jurisdictional findings
EL-BJF) and takes letters of notification for smaller projects (EL-BLN). The Commission itself rules on the tariff, contract
and investigation cases about large loads, data centers and behind-the-meter generation (EL-ATA, EL-UNC, EL-AEC, EL-COI,
EL-RDR, EL-AIR) and on each utility's long-term forecast (EL-FOR). Probed 2026-12-10:

  1. Case lists by industry, purpose and status: CasesByIndustryPurposeStatus.aspx?indcode=EL&purpcode=BGN lists the
     statuses with counts, and &status=OPEN (also AR, CL, VOID) lists every case with its number, title and open and
     closed dates. This is the complete record of a case type; no keyword search is needed.
  2. The case record, CaseRecord.aspx?CaseNo=23-0045 (the serial number is enough), with the status, the purpose
     code and the filing list. Caseno=...&link=DIVA is the same list with every filing on one page. Each filing links
     to DocumentRecord.aspx?DocID=<guid>, whose "View Document" link is ViewImage.aspx?CMID=<id>, the PDF.
  3. The PDF itself needs a real Chrome (reCAPTCHA); oh_dis.py hands it to oh_browser.py.

Steps:
  1. Read the case lists above, keep cases opened since --from-year (the case number starts with the two-digit year).
     Generation case types are all kept; the Commission case types are kept only when the title is about a data
     center, a large load, generation, a fuel cell, a microgrid or the like, plus the hand-checked list KNOWN_CASES.
  2. For each key case read the case record (every filing), then download and read the application, staff report,
     opinion and order, certificate and notices (capped, orders and the application first), into
     scopes/us-oh/work/psc/<case>/ (not committed), and keep the lines that give technology, megawatts, maker and
     model, in-service and retirement years and location. Letters from the public are counted, not read.
  3. Match cases to the Ohio plants in the scoped GEM export: the hand-checked list, a plant's name in the case title or
     the filings (strong), or in the documents read three or more times.

Output, in batches/us-oh/harvest/: psc_dockets.json (read by build_state_brief.py --harvest; one entry per case,
"docket" is the case number) and psc_dockets.md. Nothing here stages a record.

    python scopes/us-oh/harvest_psc.py                       # from 2023, read key documents
    python scopes/us-oh/harvest_psc.py --no-docs             # list cases and filings, download nothing
    python scopes/us-oh/harvest_psc.py --cases 26-0361-EL-BGN
    python scopes/us-oh/harvest_psc.py --match-only batches/us-oh/harvest/psc_dockets.json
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

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download,  # noqa: E402
                         merge_facts, norm_county, sentences)

import oh_dis  # noqa: E402

BASE = oh_dis.BASE
LISTING = BASE + "CasesByIndustryPurposeStatus.aspx"
OUT = REPO / "batches" / "us-oh" / "harvest"
WORK = docket_cache("us-oh")

# Case types read in full (the Power Siting Board's) and the Commission's, kept by title.
SITING_PURPOSES = ["BGN", "BGA", "BGC", "BJF", "BLN"]
COMMISSION_PURPOSES = ["ATA", "UNC", "AEC", "COI", "BIN", "RDR", "AIR", "ORD", "ACE", "EDP", "FOR"]
STATUSES = ["OPEN", "CL", "AR"]          # VOID cases are skipped

# Cases read whatever the lists say, with the GEM plants each is about (hand-checked 2026-12-10 from the Power
# Siting Board's own news bulletins; an empty list means the case is read and matched by name).
KNOWN_CASES = {
    "26-0361-EL-BGN": ["L100001083725"],   # PowerConneX New Albany 3 Energy Center, hearing 2026-10-22
    "26-0196-EL-BGN": ["L100001080986"],   # PowerConneX Ashville Energy Center, approved 2026
    "26-0160-EL-BGN": ["L100001083782"],   # Fairfield Energy Center
}

PSC_KNOWN = {
    "L100000104100": [r"bay ?shore"], "L100000104108": [r"hamilton municipal", r"city of hamilton"], "L100000104113": [r"miami fort"],
    "L100000401548": [r"\bdarby\b"], "L100000401630": [r"troy energy"], "L100000401633": [r"waterford (energy|power|generat)"],
    "L100000401702": [r"fremont (energy|power)"], "L100000401708": [r"dresden (energy|power|facility)"],
    "L100000401755": [r"greenville (electric|generating|power)"], "L100000401756": [r"robert p\.? mone", r"\bmone (plant|power|station)"],
    "L100000401773": [r"carroll county energy"], "L100000401820": [r"clean energy future", r"lordstown energy"],
    "L100000401877": [r"madison (power|generating|energy)"], "L100000401880": [r"woodsdale"], "L100000401889": [r"hanging rock"],
    "L100000401891": [r"washington energy"], "L100000402035": [r"\btait (electric|generating|station|power)"],
    "L100000402151": [r"middletown energy"], "L100000402177": [r"oregon clean energy"], "L100000402249": [r"richland (power|energy|station)"],
    "L100000402255": [r"rolling hills"], "L100000402305": [r"west lorain"], "L100000402362": [r"dicks creek"], "L100000402395": [r"cadiz"],
    "L100000402406": [r"guernsey (power|station)"], "L100000402409": [r"long ridge"], "L100000402431": [r"south field energy"],
    "L100000407413": [r"middletown coke", r"sun coke.{0,20}middletown"], "L100000408878": [r"trumbull energy"], "L100000409217": [r"haverhill"],
    "L100000409224": [r"arcelor"], "L100001023662": [r"ohio state university.{0,60}(chp|cogen|combined heat)"],
    "L100001046579": [r"powerconnex (i and ii|i & ii|energy center)", r"powerconnex.{0,20}new albany energy center", r"pcx new albany energy center"],
    "L100001046650": [r"socrates north"], "L100001046651": [r"socrates south"], "L100001046658": [r"bluegrass (generat|power|energy)"],
    "L100001048117": [r"millersport"], "L100001048132": [r"cpv oregon", r"oregon energy center"], "L100001062752": [r"chestnut run"],
    "L100001080986": [r"ashville energy"], "L100001080987": [r"apollo (power|energy)"], "L100001083721": [r"cpv walker", r"walker energy"],
    "L100001083723": [r"oregon energy park"], "L100001083725": [r"new albany 3", r"powerconnex.{0,30}\b(3|iii)\b"],
    "L100001083751": [r"edgeconnex.{0,40}new albany north", r"new albany north"], "L100001083753": [r"\bneo power", r"neo (energy|generation)"],
    "L100001083782": [r"fairfield energy center"], "L100001083783": [r"powered land", r"portsmouth powered", r"portsmouth gas"],
    "L100001083797": [r"amazon.{0,40}hilliard", r"hilliard.{0,30}(data|energy|power)"],
}

COMMISSION_TITLE = re.compile(r"data ?cent|large[- ]load|behind[- ]the[- ]meter|self[- ]?generat|on-?site generat|fuel cell|microgrid|"
                              r"cogenerat|combined heat|distributed generat|new generation|generation facilit|power plant|gas[- ]fired|"
                              r"peaker|capacity (resource|auction)|bring your own|customer[- ]sited|energy storage|interconnection|"
                              r"load growth|economic development|emergency generat|natural gas generat", re.I)
GEN_TITLE = re.compile(r"generat|energy (center|facility|park|project)|power (plant|station|project|generation)|energy$|\bpower\b|"
                       r"cogenerat|behind|campus|data|neo\b|fuel cell|gas|turbine|peak|cloud|compute|\bAI\b", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|switching station|\bline\b.{0,20}(rebuild|upgrade|project)|"
                   r"conductor|pole|relay|tap\b|distribution", re.I)
WIND_SOLAR = re.compile(r"\bwind\b|solar|photovoltaic|battery|storage", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|aeroderivative|"
                  r"frame turbine|natural gas[- ]fired|gas[- ]fired|duct[- ]fir|co-?fir|fuel cell|bloom|behind[- ]the[- ]meter", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|"
                       r"commence(ment of)? construction|construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? ohio|township|latitude|longitude|acres? (site|parcel|tract)", re.I)
LATLON = re.compile(r"\b(39\.\d{3,}|4[0-2]\.\d{3,}|38\.[4-9]\d{2,})[\s,;/°N-]{1,12}-?(8[0-4]\.\d{3,})\b")
DOC_PRIORITY = re.compile(r"application|staff report|opinion|order|certificate|letter of notification|notification|public notice|"
                          r"ohio environmental|air permit|supplement|amend|stipulation|testimony|hearing", re.I)
DOC_SKIP = re.compile(r"public comment|comment (from|by)|letter from|\bletters?\b.{0,20}(opposition|support)|proof of publication|"
                      r"certificate of service|motion (for|to) (intervene|protective|extend|admit)|notice of appearance|entry.{0,30}procedural|"
                      r"cover letter|return receipt|service notice|returned mail|affidavit|petition to intervene|\bPRO ?HAC|late-filed|"
                      r"transcript", re.I)


def log(msg):
    print(f"[harvest-oh-psc] {msg}", file=sys.stderr, flush=True)


def iso(s):
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", str(s or ""))
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")).replace("\xa0", " "))


def year_of(docket):
    m = re.match(r"(\d{2})-\d+", docket or "")
    if not m:
        return 0
    yy = int(m.group(1))
    return 2000 + yy if yy <= 60 else 1900 + yy


def norm_docket(s):
    """'26-361-EL-BGN' and '26-0361-EL-BGN' are one case: serial padded to four digits, upper case."""
    m = re.match(r"(\d{2})-0*(\d+)(.*)$", clean_ws(s or ""))
    return f"{m.group(1)}-{int(m.group(2)):04d}{m.group(3).upper()}" if m else clean_ws(s).upper()


# ---------------------------------------------------------------- parsers ---

def parse_status_links(page):
    """The status rows of a purpose page: [(status code, count)], e.g. [('AR', 34), ('OPEN', 114)]."""
    return [(m.group(1), int(m.group(2))) for m in
            re.finditer(r"status=(\w+)&amp;count=\((\d+) cases?\)", page or "")]


def parse_purpose_counts(page):
    """The purpose rows of an industry page: {'BGN': 194, ...}."""
    return {m.group(1): int(m.group(3)) for m in
            re.finditer(r"purpcode=(\w+)[^>]*>([^<]*)</a>\s*\(?(\d+) cases?", page or "")}


def parse_case_list(page):
    """A case list page: [{docket, title, opened, closed}]."""
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page or "", re.S):
        m = re.search(r'CaseRecord\.aspx\?CaseNo=([\w-]+)"', tr)
        if not m:
            continue
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 4:
            continue
        out.append({"docket": norm_docket(m.group(1)), "title": text_of(tds[1]), "opened": iso(text_of(tds[2])),
                    "closed": iso(text_of(tds[3]))})
    return out


def span(page, name):
    m = re.search(r'id="ContentPlaceHolderMaster_%s"[^>]*>(.*?)</span>' % name, page or "", re.S)
    return text_of(m.group(1)) if m else ""


def parse_case_record(page):
    """A case record page: {docket, title, status, industry, purpose, opened, closed, total, filings:[{date, summary, pages,
    doc_id}]}. total is the count the page states; a "view all" page lists every filing."""
    rows = re.search(r"of (\d+) documents", page or "")
    filings = []
    t = re.search(r'id="ContentPlaceHolderMaster_gvDocketInformation".*?</table>', page or "", re.S)
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t.group(0) if t else "", re.S):
        m = re.search(r'DocumentRecord\.aspx\?DocID=([0-9a-fA-F-]{36})">([^<]*)</a>', tr)
        if not m:
            continue
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        pages = text_of(tds[2]) if len(tds) > 2 else ""
        filings.append({"doc_id": m.group(1), "date": iso(m.group(2)), "summary": text_of(tds[1]) if len(tds) > 1 else "",
                        "pages": int(pages) if pages.isdigit() else 0})
    return {"docket": norm_docket(span(page, "mlblCase")), "title": span(page, "mlblCaseDesc"), "status": span(page, "mlblStatus"),
            "industry": span(page, "mlblIndustry"), "purpose": span(page, "mlblPurpose"), "opened": iso(span(page, "mlblOpenedDate")),
            "closed": iso(span(page, "mlblClosedDate")), "total": int(rows.group(1)) if rows else len(filings), "filings": filings}


def parse_document_record(page):
    """A document record page: {cmid, filed, doc_type, pages, summary}; cmid is '' when the page has no View Document link."""
    cm = re.search(r'ViewImage\.aspx\?CMID=([A-Za-z0-9]+)', page or "")
    body = clean_ws(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page or "", flags=re.S)))
    typ = re.search(r"Document Type:\s*(.*?)\s+Link to Document", body)
    pg = re.search(r"Number of pages:\s*(\d+)", body)
    summ = re.search(r"Summary:\s*(.*?)\s+Source File", body)
    filed = re.search(r"Date Filed:\s*(\d{1,2}/\d{1,2}/\d{4})", body)
    return {"cmid": cm.group(1) if cm else "", "filed": iso(filed.group(1)) if filed else "",
            "doc_type": typ.group(1).strip() if typ else "", "pages": int(pg.group(1)) if pg else 0,
            "summary": summ.group(1).strip() if summ else ""}


# ------------------------------------------------------------ classifying ---

def purpose_of(docket):
    m = re.match(r"\d{2}-\d+-([A-Z]{2})-([A-Z]{3})$", docket or "")
    return m.group(2) if m else ""


def classify(d):
    """(relevant, key, reasons). key = a generation or large load case whose filings are read. Wind, solar and battery
    cases and wires-only letters of notification are kept but not read."""
    title = d.get("title", "")
    purpose = purpose_of(d["docket"])
    reasons = []
    gasy = re.search(r"\bgas\b|turbine|combined|peak|fuel cell|behind|data|natural", title, re.I)
    ws_only = bool(WIND_SOLAR.search(title)) and not gasy
    key = False
    if d["docket"] in KNOWN_CASES:
        reasons.append("on the hand-checked list")
        key = True
    if purpose in ("BGN", "BGA", "BGC", "BJF"):
        reasons.append("a Power Siting Board generating station case")
        key = key or not ws_only
    elif purpose == "BLN":
        wires_only = bool(WIRES.search(title)) and not re.search(r"generat|energy center|plant|campus", title, re.I)
        if GEN_TITLE.search(title) and not wires_only:
            reasons.append("a letter of notification whose title is about generation or a campus")
            key = key or not ws_only
    elif purpose in COMMISSION_PURPOSES and COMMISSION_TITLE.search(title):
        reasons.append("a Commission case whose title is about a large load, a data center or generation")
        key = True
    elif purpose == "FOR":
        reasons.append("a utility long-term forecast report (load and resource plans)")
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
        t = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, timeout=900).stdout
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
    """Filings ranked for reading: the application, staff report, opinion and order and certificate first, then notices and
    amendments, newest first within a rank. Letters from the public and procedural filings are never read."""
    scored = []
    for f in filings:
        own = f["summary"]
        if DOC_SKIP.search(own):
            continue
        s = 2 if DOC_PRIORITY.search(own) else 0
        if re.search(r"\bapplication\b|letter of notification", own, re.I):
            s += 8
        if re.search(r"staff report", own, re.I):
            s += 7
        if re.search(r"opinion,? order|opinion and order|certificate", own, re.I):
            s += 9
        if re.search(r"amend|supplement", own, re.I):
            s += 2
        if f["pages"] and f["pages"] > 1500:
            s -= 3      # appendices and exhibit sets of thousands of pages
        scored.append((-s, "".join(chr(255 - ord(c)) for c in f["date"]), f))
    return [f for *_, f in sorted(scored, key=lambda x: x[:2])][:cap]


def filing_file(folder, f):
    return folder / f"{f['date'] or 'nodate'}_{f['doc_id'][:8]}.pdf"


def read_filing(dis, f, folder, max_bytes):
    pdf = filing_file(folder, f)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(errors="replace"), txt
    text = ""
    if not (pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-"):
        rec = parse_document_record(dis.get(f"DocumentRecord.aspx?DocID={f['doc_id']}"))
        f["cmid"] = rec["cmid"]
        if not rec["cmid"]:
            return "", txt
        pdf.parent.mkdir(parents=True, exist_ok=True)
        got = dis.download(rec["cmid"], pdf)
        if not got:
            return "", txt
        if pdf.stat().st_size > max_bytes:
            pdf.unlink()
            f["skipped"] = f"larger than {max_bytes // 1_000_000} MB"
            return "", txt
        log_download(pdf, BASE + f"ViewImage.aspx?CMID={rec['cmid']}", "harvest_psc: Chrome download")
    text = pdf_text(pdf)
    if text.strip():
        txt.write_text(text)
        log_download(txt, BASE + f"DocumentRecord.aspx?DocID={f['doc_id']}", "harvest_psc: text of the downloaded document")
        pdf.unlink(missing_ok=True)      # the text copy is kept; the PDF can be fetched again from the ledger
    return text, txt


def read_case(dis, d, cap, max_bytes, read_docs=True):
    rec = parse_case_record(dis.get(f"CaseRecord.aspx?Caseno={oh_dis.case_serial(d['docket'])}&link=DIVA"))
    d["url"] = BASE + f"CaseRecord.aspx?CaseNo={oh_dis.case_serial(d['docket'])}"
    if not rec["filings"]:
        d["state"] = "the case record did not load"
        return
    d.update(status=rec["status"], purpose=rec["purpose"], opened=d.get("opened") or rec["opened"], closed=d.get("closed") or rec["closed"])
    fl = rec["filings"]
    d["filings_listed"] = len(fl)
    d["latest_filing"] = max((f["date"] for f in fl if f["date"]), default="")
    d["public_letters"] = sum(1 for f in fl if re.search(r"public comment|letter.{0,30}(opposition|support)", f["summary"], re.I))
    d["orders"] = [{"date": f["date"], "title": f["summary"][:200], "url": BASE + f"DocumentRecord.aspx?DocID={f['doc_id']}"}
                   for f in fl if re.search(r"opinion,? order|opinion and order|\border\b", f["summary"], re.I)][:12]
    d["filings"] = [{"date": f["date"], "summary": f["summary"][:240], "url": BASE + f"DocumentRecord.aspx?DocID={f['doc_id']}"}
                    for f in fl[:60] if not DOC_SKIP.search(f["summary"])]
    if not read_docs:
        return
    folder = WORK / d["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    docs, parts = [], []
    for f in pick_filings(fl, cap):
        text, txt = read_filing(dis, f, folder, max_bytes)
        r = {"title": f["summary"][:200], "kind": "filing", "date": f["date"],
             "url": BASE + f"DocumentRecord.aspx?DocID={f['doc_id']}", "pages": f["pages"],
             "saved": str(txt.relative_to(REPO)) if txt.exists() else "", "read": len(text.strip()) >= 300}
        if f.get("skipped"):
            r["note"] = f["skipped"]
        if r["read"]:
            r["facts"] = doc_facts(text)
            parts.append(r["facts"])
        docs.append(r)
        time.sleep(0.3)
    d["documents"], d["facts"] = docs, merge_facts(parts)
    d["store_state"] = f"{len(fl)} filings listed, {len(docs)} documents chosen"
    d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt")))


# ------------------------------------------------------------------ plants ---

GENERIC = {"power", "station", "plant", "energy", "center", "generating", "generation", "facility", "campus", "county", "ohio", "project"}


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in GENERIC and len(w) > 2}


def load_plants(args=None, csv_path=None):
    import pandas as pd
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "Ohio"]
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
    """How a case matches a plant, or None."""
    known = KNOWN_CASES.get(d["docket"])
    if plant["id"] in (known or []):
        return "on the hand-checked case list"
    head = f"{d.get('title', '')} {' '.join(o.get('title', '') for o in d.get('orders', []))}".lower()
    pats = PSC_KNOWN.get(plant["id"])
    if not pats:
        ws = plant["name_words"]
        return "name words in the case title, check it is this plant" if ws and ws <= words(head) else None
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the case title or an order"
    if known or others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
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
    L = [f"- **{d['docket']}**, {d.get('title', '')[:360]}",
         f"  - opened {d.get('opened') or 'unknown'}" + (f", closed {d['closed']}" if d.get("closed") else ", open")
         + (f"; newest filing {d['latest_filing']}" if d.get("latest_filing") else "")
         + (f"; {d['public_letters']} public comments (counted, not read)" if d.get("public_letters") else "")
         + f"; link {d.get('url', '')}"]
    for o in d.get("orders", [])[:6]:
        L.append(f"  - order ({o['date']}): {o['title'][:140]}, {o['url']}")
    if full and d.get("facts"):
        f = d["facts"]
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"), ("equipment_maker_model", "Equipment"),
                         ("in_service", "In service"), ("retirement", "Retirements"), ("location", "Location"), ("coords", "Coordinates")]:
            if f.get(k):
                L.append(f"  - {label}: " + " | ".join(f[k][:4]))
    for doc in d.get("documents", []):
        L.append(f"  - {'read' if doc.get('read') else 'not read'}: {doc['title'][:100]} ({doc['date']}, {doc.get('pages', 0)} pages): {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, from_year):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    for d in slim:      # the shared readers expect these names
        d.setdefault("utility", d.get("title"))
        d.setdefault("filed", d.get("opened"))
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": slim, "by_plant": by_plant,
            "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Ohio Power Siting Board and Public Utilities Commission cases on generation ({today})", "",
         f"Power Siting Board generating station cases (EL-BGN, BGA, BGC, BJF, BLN) and Commission cases about large loads, data centers and "
         f"generation opened {from_year} or later, plus the hand-checked list. A case record and its filings at dis.puc.state.oh.us are public "
         "links and can be cited with the case number. Copies of documents read are in scopes/us-oh/work/psc/ and are not committed. Public "
         "comments are counted, not listed.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city blank'}, {p['county'] or 'county blank'} County", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["No case matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            L += docket_block(d)
            L.append(f"  - Match: {next(m['how'] for m in d['matched'] if m['plant_id'] == p['id'])}")
        L.append("")
    L += ["## Generation cases that match no GEM plant (possible new plants, data center loads, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other cases kept (utility forecasts, lines, wind and solar; not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


# ------------------------------------------------------------------- lists ---

def collect_lists(dis, purposes, from_year, statuses=STATUSES):
    """Every case of the given purpose codes opened since from_year: {docket: row}, plus the lists read."""
    cases, ran, failed = {}, [], []
    for pc in purposes:
        page = dis.get(f"CasesByIndustryPurposeStatus.aspx?indcode=EL&purpcode={pc}")
        stat = dict(parse_status_links(page))
        if not page or not stat:
            failed.append(pc)
            continue
        for st in statuses:
            if st not in stat:
                continue
            rows = parse_case_list(dis.get(f"CasesByIndustryPurposeStatus.aspx?indcode=EL&purpcode={pc}&status={st}"))
            ran.append(f"EL-{pc} {st} ({len(rows)} of {stat[st]})")
            if len(rows) < stat[st]:
                failed.append(f"{pc} {st}")
            for r in rows:
                if year_of(r["docket"]) >= from_year or r["docket"] in KNOWN_CASES:
                    cases[r["docket"]] = r
    return cases, ran, failed


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2023)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--cases", help="comma-separated case numbers: read only these")
    ap.add_argument("--docs-per-docket", type=int, default=2, help="documents read for a case that names a GEM plant")
    ap.add_argument("--unmatched-docs", type=int, default=1, help="documents read for a certificate case that names no GEM plant")
    ap.add_argument("--max-mb", type=float, default=120, help="skip documents larger than this")
    ap.add_argument("--no-docs", action="store_true", help="list cases and their filings, download nothing")
    ap.add_argument("--match-only", metavar="JSON", help="re-match a saved psc_dockets.json, no network")
    ap.add_argument("--purposes", help="comma-separated purpose codes to list (default: all in SITING_PURPOSES and COMMISSION_PURPOSES)")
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
        write_outputs(Path(a.out), plants, dockets, by_plant, matched, saved["sources"], today.isoformat(), saved.get("from_year", a.from_year))
        return

    dis = oh_dis.DIS()
    try:
        if a.cases:
            cases = {}
            for c in a.cases.split(","):
                rec = parse_case_record(dis.get(f"CaseRecord.aspx?CaseNo={oh_dis.case_serial(norm_docket(c))}"))
                if rec["docket"]:
                    cases[rec["docket"]] = {"docket": rec["docket"], "title": rec["title"], "opened": rec["opened"], "closed": rec["closed"]}
            ran, failed = [f"case {c}" for c in cases], []
        else:
            purposes = a.purposes.split(",") if a.purposes else SITING_PURPOSES + COMMISSION_PURPOSES
            cases, ran, failed = collect_lists(dis, purposes, a.from_year)
        for k in KNOWN_CASES:
            if k not in cases and not a.cases:
                rec = parse_case_record(dis.get(f"CaseRecord.aspx?CaseNo={oh_dis.case_serial(k)}"))
                if rec["docket"]:
                    cases[rec["docket"]] = {"docket": rec["docket"], "title": rec["title"], "opened": rec["opened"], "closed": rec["closed"]}
        log(f"lists: {len(ran)} read; {len(cases)} cases since {a.from_year}" + (f"; short or failed: {', '.join(failed)}" if failed else ""))

        dockets = []
        for d in cases.values():
            d["relevant"], d["key"], d["reasons"] = classify(d)
            if a.cases:
                d["relevant"] = d["key"] = True
                d["reasons"].append("named on the command line")
            elif not d["key"] and purpose_of(d["docket"]) in SITING_PURPOSES + COMMISSION_PURPOSES and \
                    any(match_docket(p, {**d, "text_blob": ""}) for p in plants):
                d["relevant"] = d["key"] = True
                d["reasons"].append("its title names a GEM plant")
            if d["relevant"]:
                dockets.append(d)
        log(f"{len(dockets)} relevant; {sum(1 for d in dockets if d['key'])} key")

        for n, d in enumerate(dockets, 1):
            d.setdefault("documents", [])
            d.setdefault("facts", {})
            d["text_blob"] = ""
            d["url"] = BASE + f"CaseRecord.aspx?CaseNo={oh_dis.case_serial(d['docket'])}"
            if not d["key"]:
                continue
            # a case that names a GEM plant or is on the hand-checked list gets the full document count; an unmatched
            # generation certificate case gets one document (its application); other key cases are listed, not read
            named = d["docket"] in KNOWN_CASES or any(match_docket(p, {**d, "text_blob": ""}) for p in plants)
            n_docs = a.docs_per_docket if named else (a.unmatched_docs if purpose_of(d["docket"]) in ("BGN", "BGA") else 0)
            read_case(dis, d, n_docs, int(a.max_mb * 1e6), read_docs=not a.no_docs and n_docs > 0)
            log(f"({n}/{len(dockets)}) {d['docket']}: {d['title'][:70]}; {len(d['documents'])} documents")
    finally:
        dis.close()

    sources = [
        {"name": "Ohio Public Utilities Commission DIS case lists by purpose and status", "url": LISTING,
         "how": ("cases named on the command line" if a.cases else f"{len(ran)} lists ({'; '.join(ran[:40])})")
                + (f"; lists that were short or did not load: {', '.join(failed)}" if failed else "")},
        {"name": "Ohio DIS case records and filings (the Power Siting Board's dockets are here too)", "url": BASE + "CaseRecord.aspx",
         "how": f"every key case, up to {a.docs_per_docket} documents read per case"
                + ("; documents not downloaded (--no-docs)" if a.no_docs else "")
                + (f"; pages that did not load: {len(dis.failed)}" if dis.failed else "")}]
    by_plant, matched = match_all(plants, dockets)
    unmatched = write_outputs(Path(a.out), plants, dockets, by_plant, matched, sources, today.isoformat(), a.from_year)
    log(f"{len(matched)} cases matched to plants; {len(unmatched)} key cases unmatched")
    for p in plants:
        if by_plant[p["id"]]:
            log(f"  {p['name']}: {', '.join(by_plant[p['id']])}")


if __name__ == "__main__":
    main()
