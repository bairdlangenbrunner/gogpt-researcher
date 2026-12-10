"""
Harvest West Virginia Public Service Commission cases on generation before a research sweep.

The commission rules on every certificate of convenience and necessity for a new utility generating unit (case
suffix E-CN, E-ACN, E-ECN), every siting certificate for a merchant or exempt wholesale plant (E-CS, E-SCS), every
integrated resource plan (E-IRP) and the general investigations and contracts about large loads and data centers
(E-GI and cases whose description says so). Nothing needs a sign-in (probed 2026-12-08, plain requests work):

  1. The formal case search, https://www.psc.state.wv.us/scripts/WebDocket/viewCaseForWebList.cfm, is a GET form.
     Case number "contains" E-CN and the others above, and case description "contains" data center, large load,
     microgrid, combined cycle, generating and similar words, each paged with Page=n. A row is the case number, the
     date filed, the date closed, the case name and the case description, with a CaseID for the pages below.
  2. The activity list of a case, tblCaseActivitiesList.cfm?CaseID=<id>&MaxRecs=<n>&Page=<n>: one entry per filing
     with the date, the type, a summary and a ViewDocument.cfm?CaseActivityID=<id>&NotType=WebDocket link that serves
     the PDF. (ViewText.cfm answers an error page to a script, so the PDF is read with pdftotext.)

Steps:
  1. Run every search above, keep cases filed since --from-year (the case number starts with the two-digit year)
     whose name or description is about generation, a resource plan, a retirement or a large load, plus the hand-checked
     list KNOWN_CASES.
  2. For each key case read the activity list and download the application, the orders, testimony, plans and
     settlements (capped, orders and the application first, then newest), into scopes/us-wv/work/psc/<case>/ (not
     committed), and keep the lines that give technology, megawatts, maker and model, in-service and retirement years
     and location. Letters from the public are counted, not read or kept.
  3. Match cases to the West Virginia plants in the scoped GEM export: the hand-checked list, a plant's name in the
     case name or description (strong), or in the documents read three or more times.

Output, in batches/us-wv/harvest/: psc_dockets.json (read by build_state_brief.py --harvest; one entry per case, "docket"
is the case number) and psc_dockets.md. Nothing here stages a record.

    python scopes/us-wv/harvest_psc.py                      # from 2021, read key documents
    python scopes/us-wv/harvest_psc.py --no-docs            # list cases, download nothing
    python scopes/us-wv/harvest_psc.py --cases 26-0108-E-CN # only these cases
    python scopes/us-wv/harvest_psc.py --match-only batches/us-wv/harvest/psc_dockets.json
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download,  # noqa: E402
                         merge_facts, norm_county, report_failure, sentences)

BASE = "https://www.psc.state.wv.us/scripts/WebDocket/"
LIST = BASE + "viewCaseForWebList.cfm"
ACTIVITIES = BASE + "tblCaseActivitiesList.cfm"
OUT = REPO / "batches" / "us-wv" / "harvest"
WORK = docket_cache("us-wv")

# Searches: (field, text). Case number searches use "contains", description searches use "contains".
NUMBER_SEARCHES = ["E-CN", "E-ACN", "E-ECN", "E-CS", "E-SCS", "E-IRP", "E-GI", "EG-CN", "E-PC"]
DESCRIPTION_SEARCHES = ["data center", "large load", "microgrid", "combined cycle", "generating facility", "generating station",
                        "power plant", "gas turbine", "natural gas", "integrated resource", "electric generating", "retire", "peaking"]

# Cases read whatever the searches say, with the GEM plants each is about (hand-checked 2026-12-08 from news and the
# commission's own listings; an empty list means the case is read and matched by name).
KNOWN_CASES = {
    "26-0108-E-CN": ["L100000104250"],   # Mon Power and Potomac Edison, 1,200 MW combined cycle at Fort Martin, order 2026-11-17
    "25-0859-E-IRP": ["L100001083287", "L100001083288"],  # Appalachian Power 2025 integrated resource plan
    "25-0860-E-IRP": [],                 # Wheeling Power 2025 integrated resource plan
}

PSC_KNOWN = {
    "L100000104250": [r"fort martin", r"ft\.? martin"], "L100000104252": [r"harrison (power )?station", r"\bharrison\b.{0,30}(gas|unit 4)"],
    "L100000104255": [r"longview"], "L100000402402": [r"wolf summit"], "L100000408875": [r"cpv shay", r"\bshay\b"],
    "L100000401706": [r"ceredo"], "L100000401600": [r"pleasants (energy|power)"], "L100000402401": [r"empire green", r"esc brooke"],
    "L100001080757": [r"monarch", r"point pleasant"], "L100001080767": [r"adams fork", r"transgas"], "L100001080765": [r"adams fork", r"harless"],
    "L100001046933": [r"ridgeline", r"fundamental data"], "L100001080768": [r"moundsville"], "L100000402446": [r"natrium", r"axiall"],
    "L100001083287": [r"appalachian power.{0,40}(irp|integrated resource)"], "L100001083288": [r"appalachian power.{0,40}(irp|integrated resource)"],
}

GEN = re.compile(r"generat|power plant|certificate of (public )?convenience|\bCPCN\b|siting certificate|merchant|capacity|turbine|"
                 r"combined[- ]cycle|simple[- ]cycle|peak|acqui|integrated resource|\bIRP\b|resource plan|request for proposal|\bRFP\b|"
                 r"data cent|large load|microgrid|retire|cogenerat|megawatt|\bMW\b|power station|gas[- ]fired|special contract|"
                 r"gas plant", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way", re.I)
WIND_SOLAR = re.compile(r"\bwind\b|solar|photovoltaic|battery|storage", re.I)
GAS = re.compile(r"\bgas\b|turbine|combined[- ]cycle|simple[- ]cycle|peak|reciprocating|generat|power plant|power station|data cent|"
                 r"large load|microgrid|resource plan|integrated resource|\bIRP\b|convenience|siting|acqui|retire|capacity", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|aeroderivative|"
                  r"frame turbine|natural gas[- ]fired|gas[- ]fired|duct[- ]fir|co-?fir|gas conversion|convert(ed|ing)? to (natural )?gas", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|"
                       r"commence(ment of)? construction|construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? west virginia|latitude|longitude|acres? (site|parcel|tract)", re.I)
LATLON = re.compile(r"\b(3[7-9]\.\d{3,}|40\.[0-6]\d{2,})[\s,;/°N-]{1,12}-?(7[7-9]\.\d{3,}|8[0-2]\.\d{3,})\b")
DOC_PRIORITY = re.compile(r"application|testimony|order|report|settlement|stipulation|exhibit|resource plan|\bIRP\b|request for proposal|"
                          r"\bRFP\b|supplement|siting|site assessment|certificate|joint|staff", re.I)
DOC_SKIP = re.compile(r"letter of (protest|support)|comment|appearance|certificate of service|affidavit|proof of publication|transcript|"
                      r"motion (for|to) (confidential|intervene|withdraw|extend|leave)|petition to intervene|notice of (appearance|filing)|"
                      r"cover letter|exhibit list|witness list|service list|public notice", re.I)


def log(msg):
    print(f"[harvest-wv-psc] {msg}", file=sys.stderr, flush=True)


def iso(s):
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", str(s or ""))
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")).replace("\xa0", " "))


def year_of(docket):
    m = re.match(r"(\d{2})-\d{4}-", docket or "")
    return 2000 + int(m.group(1)) if m else 0


# ---------------------------------------------------------------- parsers ---

def parse_case_list(page):
    """A formal case list page: ([{docket, case_id, filed, closed, name, description, url}], total, pages)."""
    out = []
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", page or "", re.S)
    i = 0
    while i < len(rows):
        m = re.search(r'href="viewCaseForWebViewForm\.cfm\?CaseID=(\d+)">([^<]+)</a>', rows[i])
        if m and i + 2 < len(rows):
            tds = re.findall(r"<td[^>]*>(.*?)</td>", rows[i], re.S)
            name = re.search(r'class="case-name">(.*?)</td>', rows[i + 1], re.S)
            desc = re.search(r'class="case-desc">(.*?)</td>', rows[i + 2], re.S)
            out.append({"docket": m.group(2).strip(), "case_id": m.group(1), "filed": iso(text_of(tds[1])) if len(tds) > 1 else "",
                        "closed": iso(text_of(tds[2])) if len(tds) > 2 else "", "name": text_of(name.group(1)) if name else "",
                        "description": text_of(desc.group(1)) if desc else "",
                        "url": BASE + f"tblCaseActivitiesList.cfm?CaseID={m.group(1)}"})
            i += 3
        else:
            i += 1
    total = re.search(r"\((\d+) records?\)", page or "")
    pages = [int(p) for p in re.findall(r"[?&]Page=(\d+)", page or "")]
    return out, int(total.group(1)) if total else len(out), max(pages) if pages else 1


def parse_activities(page):
    """An activity list page: ([{docket, date, type, summary, activity_id, document}], total, pages). A row with no PDF has
    no document. Summaries of letters from the public are kept as written (the pages name no private details)."""
    out = []
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", page or "", re.S)
    heads = re.findall(r'<tr class="(?:Odd|Even)Row record-first">(.*?)</tr>', page or "", re.S)
    for tr in heads:
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 4:
            continue
        a = re.search(r'ViewDocument\.cfm\?CaseActivityID=(\d+)&amp;NotType=WebDocket|ViewDocument\.cfm\?CaseActivityID=(\d+)&NotType=WebDocket', tr)
        aid = (a.group(1) or a.group(2)) if a else ""
        j = page.find(tr) + len(tr)
        summ = re.search(r'class="activity-summary">(.*?)</td>', page[j:j + 4000], re.S)
        out.append({"docket": text_of(tds[0]), "date": iso(text_of(tds[1])), "type": text_of(tds[2]),
                    "summary": text_of(summ.group(1)) if summ else "", "activity_id": aid,
                    "document": BASE + f"ViewDocument.cfm?CaseActivityID={aid}&NotType=WebDocket" if aid else ""})
    total = re.search(r"\((\d+) records?\)", page or "")
    pages = [int(p) for p in re.findall(r"[?&]Page=(\d+)", page or "")]
    del rows
    return out, int(total.group(1)) if total else len(out), max(pages) if pages else 1


# ---------------------------------------------------------------- network ---

class PSC:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA})
        self.failed = []

    def page(self, url, params=None):
        for attempt in range(3):
            try:
                r = self.s.get(url, params=params, timeout=120)
                if r.status_code == 200:
                    return r.text
                err = str(r.status_code)
            except requests.RequestException as e:
                err = "000"
                log(f"  {url}: {str(e)[:100]}")
            time.sleep(2 * (attempt + 1))
        self.failed.append(url)
        report_failure(url, err, "commission page failed three times")
        return None

    def search(self, field, text):
        """Every case a search returns, all pages. field is 'number' or 'description'."""
        base = {"chkActiveOperator": "EQUAL", "chkActiveCriteria": ""}
        if field == "number":
            base.update(txtCaseNumberOperator="CONTAINS", txtCaseNumberCriteria=text)
        else:
            base.update(memCaseDescrOperator="CONTAINS", memCaseDescrCriteria=text)
        out, page_no, last = [], 1, 1
        while page_no <= last:
            page = self.page(LIST, {**base, "Page": page_no})
            if page is None:
                return out or None
            rows, _total, pages = parse_case_list(page)
            out += rows
            last = max(last, pages)
            page_no += 1
            if page_no > 40:
                break
        return out

    def activities(self, case_id, per_page=100):
        out, page_no, last = [], 1, 1
        while page_no <= last:
            page = self.page(ACTIVITIES, {"CaseID": case_id, "MaxRecs": per_page, "Page": page_no})
            if page is None:
                break
            rows, _total, pages = parse_activities(page)
            out += rows
            last = max(last, pages)
            page_no += 1
            if page_no > 30:
                break
        return out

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

def classify(d):
    """(relevant, key, reasons). key = a generation case whose documents are read (not only wires, wind or solar)."""
    title = f"{d.get('name', '')} {d.get('description', '')}"
    reasons = []
    if d["docket"] in KNOWN_CASES:
        reasons.append("on the hand-checked list")
    gen = bool(GEN.search(title)) and re.search(r"-E[A-Z]*-", d["docket"]) is not None
    if gen:
        reasons.append("its name or description is about generation, a resource plan, a retirement or a large load")
    wires_only = bool(WIRES.search(title)) and not re.search(r"generat|plant|station|turbine|resource plan", title, re.I)
    ws_only = bool(WIND_SOLAR.search(title)) and not re.search(r"\bgas\b|turbine|combined|peak|generating station", title, re.I)
    key = d["docket"] in KNOWN_CASES or (gen and bool(GAS.search(title)) and not wires_only and not ws_only)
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


def pick_docs(acts, cap):
    """Activities with a PDF, ranked: orders and the application first, then testimony, plans and settlements, newest
    first within a rank. Letters from the public and procedural filings are never read."""
    scored = []
    for a in acts:
        if not a["document"]:
            continue
        own = f"{a['type']} {a['summary']}"
        if DOC_SKIP.search(own):
            continue
        s = 2 if DOC_PRIORITY.search(own) else 0
        if re.search(r"application|petition", own, re.I) and a["type"].lower().startswith("incoming"):
            s += 6
        if re.search(r"new case filing", own, re.I):
            s += 12   # the application or resource plan itself is filed under this summary
        if re.search(r"order", own, re.I):
            s += 8
        if re.search(r"testimony|resource plan|\bIRP\b|settlement|stipulation|siting|staff", own, re.I):
            s += 3
        scored.append((-s, "".join(chr(255 - ord(c)) for c in a["date"]), a))
    return [a for *_, a in sorted(scored, key=lambda x: x[:2])][:cap]


def doc_file(folder, a):
    return folder / f"{a['date'] or 'nodate'}_activity{a['activity_id']}.pdf"


def read_doc(psc, a, folder, max_bytes):
    pdf = doc_file(folder, a)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(errors="replace"), txt
    text = ""
    if (pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-") or psc.download(a["document"], pdf, max_bytes):
        text = pdf_text(pdf)
    if text.strip():
        txt.write_text(text)
        log_download(txt, a["document"], "harvest_psc: text of the downloaded document")
    return text, txt


def read_case(psc, d, cap, max_bytes, read_docs=True):
    acts = psc.activities(d["case_id"])
    d["url"] = BASE + f"tblCaseActivitiesList.cfm?CaseID={d['case_id']}"
    d["activities_listed"] = len(acts)
    d["latest_filing"] = max((a["date"] for a in acts if a["date"]), default="")
    d["public_letters"] = sum(1 for a in acts if re.search(r"letter of (protest|support)|comment", a["summary"], re.I))
    d["orders"] = [{"date": a["date"], "title": a["summary"][:200], "url": a["document"]} for a in acts
                   if a["document"] and re.search(r"order", f"{a['type']} {a['summary']}", re.I)][:12]
    if not read_docs:
        return
    folder = WORK / d["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    docs, parts = [], []
    for a in pick_docs(acts, cap):
        text, txt = read_doc(psc, a, folder, max_bytes)
        rec = {"title": (a["summary"] or a["type"])[:200], "kind": a["type"], "date": a["date"], "url": a["document"],
               "saved": str(txt.relative_to(REPO)) if txt.exists() else "", "read": len(text.strip()) >= 300}
        if rec["read"]:
            rec["facts"] = doc_facts(text)
            parts.append(rec["facts"])
        docs.append(rec)
        time.sleep(0.3)
    d["documents"], d["facts"] = docs, merge_facts(parts)
    d["store_state"] = f"{len(acts)} activities listed, {len(docs)} documents chosen"
    d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt")))


# ------------------------------------------------------------------ plants ---

GENERIC = {"power", "station", "plant", "energy", "center", "generating", "generation", "facility", "campus", "county", "west", "virginia"}


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in GENERIC and len(w) > 2}


def load_plants(args=None, csv_path=None):
    import pandas as pd
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "West Virginia"]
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
    """How a case matches a plant, or None (same rules as the Kentucky harvester)."""
    known = KNOWN_CASES.get(d["docket"])
    if plant["id"] in (known or []):
        return "on the hand-checked case list"
    head = f"{d.get('name', '')} {d.get('description', '')} {' '.join(o.get('title', '') for o in d.get('orders', []))}".lower()
    pats = PSC_KNOWN.get(plant["id"])
    if not pats:
        ws = plant["name_words"]
        return "name words in the case name or description, check it is this plant" if ws and ws <= words(head) else None
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the case name, description or an order"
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
    title = f"{d.get('name', '')}: {d.get('description', '')}"
    L = [f"- **{d['docket']}**, {title[:360]}",
         f"  - filed {d.get('filed') or 'unknown'}" + (f", closed {d['closed']}" if d.get("closed") else ", open")
         + (f"; newest filing {d['latest_filing']}" if d.get("latest_filing") else "")
         + (f"; {d['public_letters']} letters from the public (counted, not read)" if d.get("public_letters") else "")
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
    L = [f"# West Virginia Public Service Commission cases on generation ({today})", "",
         f"Formal electric cases filed {from_year} or later whose name or description is about generation, a resource plan, a "
         "retirement or a large load, plus the hand-checked list. A document's ViewDocument address on www.psc.state.wv.us is a "
         "public link and can be cited with the case number. Copies of documents read are in scopes/us-wv/work/psc/ and are not "
         "committed. Letters from the public are counted, not listed.", "", "## Sources", ""]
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
    L += ["", "## Other generation-related cases (lines, wind, solar; not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


# ------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2021)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--cases", help="comma-separated case numbers: read only these (searched by number)")
    ap.add_argument("--docs-per-docket", type=int, default=10)
    ap.add_argument("--max-mb", type=float, default=300, help="skip documents larger than this")
    ap.add_argument("--no-docs", action="store_true", help="list cases and their activities, download nothing")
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
        write_outputs(Path(a.out), plants, dockets, by_plant, matched, saved["sources"], today.isoformat(), saved.get("from_year", a.from_year))
        return

    psc = PSC()
    cases, ran, failed = {}, [], []
    searches = [("number", k.strip()) for k in a.cases.split(",")] if a.cases else \
        [("number", t) for t in NUMBER_SEARCHES] + [("description", t) for t in DESCRIPTION_SEARCHES]
    if a.max_searches:
        searches = searches[:a.max_searches]
    for field, text in searches:
        rows = psc.search(field, text)
        if rows is None:
            failed.append(text)
            continue
        ran.append(f"{field} {text} ({len(rows)})")
        for r in rows:
            if year_of(r["docket"]) >= a.from_year or r["docket"] in KNOWN_CASES:
                cases[r["docket"]] = r
    for k in KNOWN_CASES:
        if k not in cases and not a.cases:
            for r in psc.search("number", k) or []:
                cases[r["docket"]] = r
    log(f"searches: {', '.join(ran) or 'none'}; {len(cases)} cases")

    dockets = []
    for d in cases.values():
        d["relevant"], d["key"], d["reasons"] = classify(d)
        if a.cases:
            d["relevant"] = d["key"] = True
            d["reasons"].append("named on the command line")
        elif not d["key"] and re.search(r"-E[A-Z]*-", d["docket"]) and not WIRES.search(d["name"] + d["description"]) \
                and any(match_docket(p, {**d, "text_blob": ""}) for p in plants):
            d["relevant"] = d["key"] = True
            d["reasons"].append("its name or description names a GEM plant")
        if d["relevant"]:
            dockets.append(d)
    log(f"{len(dockets)} generation related; {sum(1 for d in dockets if d['key'])} key")

    for n, d in enumerate(dockets, 1):
        d.setdefault("documents", [])
        d.setdefault("facts", {})
        d["text_blob"] = ""
        if not d["key"]:
            d["url"] = BASE + f"tblCaseActivitiesList.cfm?CaseID={d['case_id']}"
            continue
        read_case(psc, d, a.docs_per_docket, int(a.max_mb * 1e6), read_docs=not a.no_docs)
        log(f"({n}/{len(dockets)}) {d['docket']}: {d['name'][:70]}; {len(d['documents'])} documents")

    sources = [
        {"name": "West Virginia PSC formal case search", "url": LIST,
         "how": ("cases named on the command line" if a.cases else f"{len(ran)} searches ({', '.join(ran)})")
                + (f"; searches that did not load: {', '.join(failed)}" if failed else "")},
        {"name": "West Virginia PSC case activity lists and ViewDocument PDFs", "url": ACTIVITIES,
         "how": f"every key case, up to {a.docs_per_docket} documents read per case"
                + ("; documents not downloaded (--no-docs)" if a.no_docs else "")
                + (f"; pages that did not load: {len(psc.failed)}" if psc.failed else "")}]
    by_plant, matched = match_all(plants, dockets)
    unmatched = write_outputs(Path(a.out), plants, dockets, by_plant, matched, sources, today.isoformat(), a.from_year)
    log(f"{len(matched)} cases matched to plants; {len(unmatched)} key cases unmatched")
    for p in plants:
        if by_plant[p["id"]]:
            log(f"  {p['name']}: {', '.join(by_plant[p['id']])}")


if __name__ == "__main__":
    main()
