"""Kansas Corporation Commission (KCC) dockets on gas and oil generation, resource plans and retirements (pre-sweep step for scope us-ks).

    python scopes/us-ks/harvest_psc.py [--from-year 2022] [--no-docs] [--match-only FILE] [--docket 27-EKCE-0149-PRE]

Kansas had no docket harvester in October. The old filing system (estar.kcc.ks.gov) does not answer from this
machine: the host times out on port 443 and port 80 (checked 2026-12-10), a Chrome render fails the same way, and the
Wayback Machine holds no copy of its search page. The commission's new case system, KCC-Connect
(https://kcc-connect.kcc.ks.gov/s/, a Salesforce Experience site, also reached at kskcc.my.site.com), is open to guests
and carries the same dockets, filings and orders. This script replays the site's own Aura calls with plain requests:

  1. GET /s/ once. Its URL-encoded boot links carry the framework id (`fwuid`) and the app version for
     `siteforce:communityApp` (same method as scopes/us-mi/harvest_psc.py; the values of 2026-12-10 are the fallback).
  2. POST /s/sfsites/aura?r=1 with form fields `message`, `aura.context`, `aura.pageURI`, `aura.token=null`.
  3. Case search: the search box's `ScopedResultsDataProviderController/ACTION$getItems` with scope Case (key prefix
     500). A term matches the docket number's parts and the company name: "PRE" finds every pre-approval docket
     (25-EKCE-207-PRE, 27-EKCE-0149-PRE and 27-EKCE-0207-PRE among them), "STG" every siting docket, "CPL" the resource
     plan dockets, "Sunflower" the SEPE dockets. A docket number is the case Subject. The search does not read
     descriptions ("data center" finds nothing), so the harvest searches the docket type codes and the utility names.
  4. Case detail: `aura://RecordUiController/ACTION$getRecordWithFields` (account, description, synopsis, type, status,
     date opened).
  5. Filings and orders: `aura://RelatedListUiController/ACTION$getRelatedListRecords` with relatedListId
     `Filings__r` or `Orders__r`, paged by `pageToken`. A filing has its title, date, type, access (Public or not) and
     `PreviewUrl__c`, a plain GET on shareus11.springcm.com that returns the PDF with no sign-in. (`Document_Href__c`
     answers 401; do not use it.) An order has the same `PreviewUrl__c`.
  6. A case page is https://kcc-connect.kcc.ks.gov/s/case/<record id>/<docket>, stable and citable.

Output in batches/us-ks/harvest/: psc_dockets.json and psc_dockets.md, the shape build_state_brief.py --harvest reads
(`dockets` each with docket, utility, filed, title, facts and matched, plus `unmatched_generation`). The documents read
are saved under scopes/us-ks/work/psc/<docket>/ (never committed) and logged with log_download.
"""
import argparse
import datetime as dt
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
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean_ws, docket_cache, log_download, merge_facts,  # noqa: E402
                         report_failure, sentences)

SITE = "https://kcc-connect.kcc.ks.gov"
HOME = f"{SITE}/s/"
AURA = f"{SITE}/s/sfsites/aura?r=1"
OUT = REPO / "batches" / "us-ks" / "harvest"
FALLBACK_FWUID = "ZjkyMTR4bndvTWpXNFdfN1kxVEkxdzdQNGVGdW05cG5QWGMteGxFREp0ZFExNS4zLjE2MDEx"
FALLBACK_APP = "1946_4GtHMOOWK4LGSd__rgbUZA"

D_SEARCH = "serviceComponent://ui.search.components.forcesearch.scopedresultsdataprovider.ScopedResultsDataProviderController/ACTION$getItems"
D_RECORD = "aura://RecordUiController/ACTION$getRecordWithFields"
D_RELATED = "aura://RelatedListUiController/ACTION$getRelatedListRecords"
SCOPES = {"Case": "500", "Order__c": "a1J", "Filing__c": "a1A"}
CASE_FIELDS = ["Case.Subject", "Case.Description", "Case.Synopsis__c", "Case.Type", "Case.Status", "Case.DateOpened__c",
               "Case.fAccountName__c", "Case.Account.Name"]
FILING_FIELDS = ["Filing__c.Name", "Filing__c.FilingTitle__c", "Filing__c.FilingDate__c", "Filing__c.FilingType__c",
                 "Filing__c.AccountName__c", "Filing__c.DocumentAccess__c", "Filing__c.PreviewUrl__c"]
ORDER_FIELDS = ["Order__c.Name", "Order__c.Title__c", "Order__c.Type__c", "Order__c.Effective_Date__c", "Order__c.Synopsis__c",
                "Order__c.PreviewUrl__c", "Order__c.Order_Outcome__c"]

# Docket type codes (the last part of the number) that decide generation: pre-approval of rates for a plant (PRE),
# siting permit for a line or plant (STG), certificate or resource plan (CPL, COC), and the generation docket of 1999 (EGF).
KEY_CODES = {"PRE", "STG", "CPL", "COC", "EGF"}
ALWAYS_KEY = {"PRE", "EGF"}
TYPE_TERMS = ["PRE", "STG", "CPL", "COC", "EGF"]
UTILITY_TERMS = ["Evergy Kansas Central", "Evergy Kansas South", "Evergy Metro", "Evergy Missouri West", "Sunflower",
                 "Midwest Energy", "Kansas Power Pool", "Board of Public Utilities", "Empire District", "Liberty",
                 "Kansas Electric Power Cooperative", "Kansas Municipal Energy Agency", "Kansas Gas Service", "Mid-Kansas", "Prairie Land"]
DESC_TERMS = ["natural gas generation", "combined cycle", "combustion turbine", "large load", "data center", "retirement",
              "resource plan", "predetermination", "ratemaking principles", "generating facility", "peaking"]
GEN = re.compile(r"combined[- ]cycle|combustion turbine|natural[- ]gas[- ]fired|generating (station|facility|unit)|power plant|"
                 r"energy center|retire|large load|data center|ratemaking principles|\bK\.S\.A\. 66-1239\b|resource plan|"
                 r"generation facilit|turbine|peaking|integrated resource", re.I)
GASTECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|\bCCGT\b|\bgas turbine|reciprocating|\bRICE\b|"
                     r"natural gas[- ]fired|gas[- ]fired|\bnatural gas\b|\bdiesel\b|aeroderivative|peaker|\bCT\b|\bCC\b|\bGT\b", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|operational by|online by|begin operation|expected (in|by)|COD\b", re.I)
RETIRE = re.compile(r"retire|retirement|decommission|cease operation|convert(ed)? to (natural )?gas|conversion", re.I)
LOCATION = re.compile(r"located (at|in|on|near)|county, kansas|site (is|in)|section \d+|township|adjacent to|substation", re.I)
LATLON = re.compile(r"\b(3[6-9]\.\d{3,})\s*[,;/ ]\s*-?\s*(9[4-9]\.\d{3,}|10[0-2]\.\d{3,})\b")
SKIP_FILING = re.compile(r"notice of appearance|certificate of service|entry of appearance|pro hac|affidavit of publication|"
                         r"protective order|confidentiality|subpoena|intervention|request for (hearing|extension)", re.I)
WANT_FILING = re.compile(r"application|petition|testimony|exhibit|order|report|settlement|stipulation|plan|rebuttal|"
                         r"direct|response|data request|staff|comments|brief|notice of filing|supplement", re.I)

# Plant name patterns the generic derivation misses (hand checked 2026-12-10). Keys are GEM plant ids.
KNOWN = {
    "L100001043000": [r"viola", r"chisholm trail"], "L100001023601": [r"mc ?new"], "L100001023564": [r"walnut energy"],
    "L100000103924": [r"lawrence energy"], "L100000103922": [r"jeffrey energy", r"\bjec\b"], "L100000401931": [r"hutchinson energy", r"hutchinson (gt|power)"],
    "L100000401930": [r"emporia energy"], "L100000401933": [r"gordon evans"], "L100000401792": [r"\bkaw (power|station|valley)"],
    "L100000103925": [r"nearman"], "L100000103926": [r"quindaro"], "L100000401615": [r"clifton"], "L100000401614": [r"cimarron river"],
    "L100000401616": [r"fort dodge (power|station)"], "L100000401617": [r"great bend (power|station)"], "L100000402306": [r"garden city (power|station)"],
    "L100000409259": [r"rubart"], "L100000401799": [r"mcpherson (power|plant|station|no\. ?[23])"], "L100000401800": [r"mcpherson (power|plant|station|no\. ?[23])"],
    "L100000401782": [r"chanute"], "L100000409214": [r"coffeyville"], "L100000103927": [r"riverton"], "L100000401935": [r"osawatomie"],
    "L100000401936": [r"west gardner"], "L100000409209": [r"goodman energy"], "L100001088911": [r"crooked creek", r"buchanan bluffs"],
    "L100001088900": [r"sherlock"],
}


def log(msg):
    print(f"[psc-ks] {msg}", file=sys.stderr, flush=True)


# ------------------------------------------------------------------ parsing ---

def boot_context(html_text):
    """(fwuid, app version) from the URL-encoded boot links of the /s/ page, or the fallback pair."""
    t = urllib.parse.unquote(html_text or "")
    fw = re.search(r'"fwuid":"([^"]+)"', t)
    app = re.search(r'"APPLICATION@markup://siteforce:communityApp":"([^"]+)"', t)
    return (fw.group(1) if fw else FALLBACK_FWUID), (app.group(1) if app else FALLBACK_APP)


def parse_aura(text):
    """The JSON of an Aura answer (some start with `*/`); None when it is not JSON."""
    t = (text or "").strip()
    if t.startswith("*/"):
        t = t[2:]
    try:
        return json.loads(t)
    except ValueError:
        return None


def action_value(answer):
    acts = (answer or {}).get("actions") or []
    if not acts:
        return None, None
    return acts[0].get("state"), acts[0].get("returnValue")


def case_hit(rec):
    """One Case search result flattened: {id, docket, status, created, year, code}."""
    subj = rec.get("Subject") or ""
    m = re.match(r"(\d{2})-([A-Z]{4})-0*(\d+)-([A-Z]{3})$", subj)
    yy = int(m.group(1)) if m else None
    year = (2000 + yy) if yy is not None and yy < 70 else (1900 + yy if yy is not None else None)
    return {"id": rec.get("Id") or "", "docket": subj, "status": rec.get("Status") or "", "created": (rec.get("CreatedDate") or "")[:10],
            "year": year, "utility_code": m.group(2) if m else "", "code": m.group(4) if m else ""}


def search_results(answer):
    """(records, more) from a search answer."""
    state, rv = action_value(answer)
    if state != "SUCCESS" or not rv:
        return None, False
    return [x.get("record") or {} for x in rv.get("result") or []], bool(rv.get("moreResultsAvailable"))


def field(rec, name):
    return ((rec.get("fields") or {}).get(name) or {}).get("value")


def related_rows(answer, kind):
    """(rows, next page token) of one related list answer. kind is 'filing' or 'order'."""
    state, rv = action_value(answer)
    if state != "SUCCESS" or not rv:
        return None, None
    rows = []
    for r in rv.get("records") or []:
        g = lambda k: (field(r, k) or "") if field(r, k) is not None else ""  # noqa: E731
        if kind == "filing":
            rows.append({"name": g("Name"), "title": clean_ws(g("FilingTitle__c")), "date": g("FilingDate__c")[:10],
                         "type": g("FilingType__c"), "for": g("AccountName__c"), "public": g("DocumentAccess__c").lower() == "public",
                         "url": g("PreviewUrl__c")})
        else:
            rows.append({"name": g("Name"), "title": clean_ws(g("Title__c")), "date": g("Effective_Date__c")[:10], "type": g("Type__c"),
                         "synopsis": clean_ws(g("Synopsis__c")), "outcome": g("Order_Outcome__c"), "url": g("PreviewUrl__c")})
    return rows, rv.get("nextPageToken")


def record_detail(answer):
    """The case fields of a getRecordWithFields answer: {account, description, synopsis, type, status, opened}."""
    state, rv = action_value(answer)
    if state != "SUCCESS" or not rv:
        return {}
    fl = rv.get("fields") or {}
    val = lambda k: (fl.get(k) or {}).get("value")  # noqa: E731
    acct = fl.get("Account") or {}
    acct_name = ((acct.get("value") or {}).get("fields") or {}).get("Name", {}).get("value") if isinstance(acct.get("value"), dict) else ""
    return {"account": acct_name or val("fAccountName__c") or "", "description": clean_ws(val("Description")),
            "synopsis": clean_ws(val("Synopsis__c")), "type": val("Type") or "", "status": val("Status") or "",
            "opened": (val("DateOpened__c") or "")[:10]}


def is_relevant(hit, detail=None):
    """(relevant, key) for a docket since 2022. Pre-approval (PRE) and generation (EGF) dockets of an electric company are key.
    Any other docket is key only when its synopsis names generation or a resource plan: most siting (STG) dockets are
    transmission lines and most certificate (COC) dockets are small utilities or telecoms."""
    detail = detail or {}
    text = f"{detail.get('synopsis', '')} {detail.get('description', '')} {detail.get('type', '')} "
    text += " ".join(x for x in [(hit.get("title") or "")] if x)
    if (hit.get("year") or 0) < 2022:
        return False, False
    electric = hit.get("utility_code", "E")[-1:] == "E"          # the fourth letter E marks an electric company
    gen = bool(GEN.search(text))
    if hit.get("code") in ALWAYS_KEY and electric:
        return True, True
    if hit.get("code") in KEY_CODES:
        return gen, gen
    return gen, gen and bool(re.search(r"generat|turbine|combined|plant|retire", text, re.I))


# ---------------------------------------------------------------- portal ---

class Portal:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA})
        try:
            html = self.s.get(HOME, timeout=60).text
        except requests.RequestException:
            html = ""
        self.fwuid, self.app = boot_context(html)
        self.calls = 0

    def call(self, descriptor, params, tries=4):
        msg = {"actions": [{"id": "1;a", "descriptor": descriptor, "callingDescriptor": "UNKNOWN", "params": params}]}
        ctx = {"mode": "PROD", "fwuid": self.fwuid, "app": "siteforce:communityApp",
               "loaded": {"APPLICATION@markup://siteforce:communityApp": self.app}, "dn": [], "globals": {}, "uad": True}
        data = {"message": json.dumps(msg), "aura.context": json.dumps(ctx), "aura.pageURI": "/s/", "aura.token": "null"}
        last = ""
        for i in range(tries):
            self.calls += 1
            try:
                r = self.s.post(AURA, data=data, timeout=180)
                ans = parse_aura(r.text)
                if ans and action_value(ans)[0] == "SUCCESS":
                    return ans
                last = f"HTTP {r.status_code} {r.text[:80]}"
            except requests.RequestException as e:
                last = str(e)[:80]
            time.sleep(2 + 3 * i)
        report_failure(AURA, "000", f"KCC-Connect call failed {tries} times ({descriptor.split('/')[-1]}: {last})")
        return None

    def search(self, scope, term, max_pages=6):
        out = []
        for page in range(1, max_pages + 1):
            ans = self.call(D_SEARCH, {"scopeMap": {"label": scope, "keyPrefix": SCOPES[scope], "name": scope, "namespace": "forceCommunity",
                                                    "cacheable": "Y", "id": f"forceCommunity:{scope}", "labelPlural": scope},
                                       "term": term, "pageSize": 50, "currentPage": page, "sortBy": None, "enableRowActions": False,
                                       "context": {"persistedContextParams": {"feeds": {}}}, "withSpellCorrection": False})
            recs, more = search_results(ans)
            if recs is None:
                break
            out += recs
            if not more:
                break
        return out

    def detail(self, case_id):
        return record_detail(self.call(D_RECORD, {"recordId": case_id, "fields": CASE_FIELDS}))

    def related(self, case_id, rel, kind):
        rows, token = [], "0"
        fields = FILING_FIELDS if kind == "filing" else ORDER_FIELDS
        for _ in range(40):
            ans = self.call(D_RELATED, {"parentRecordId": case_id, "relatedListId": rel, "pageSize": 50, "pageToken": token, "fields": fields})
            got, token = related_rows(ans, kind)
            if got is None:
                return rows or None
            rows += got
            if not token or token == "0" or not got:
                break
        return rows


# ---------------------------------------------------------------- documents ---

def download(url, path):
    """Plain GET of a public filing; True when a PDF arrived (the springcm preview address needs no sign-in)."""
    try:
        r = requests.get(url, timeout=600, headers={"User-Agent": CHROME_UA})
    except requests.RequestException:
        return False
    if r.status_code == 200 and r.content[:5] == b"%PDF-":
        path.write_bytes(r.content)
        log_download(path, url, "harvest_psc: KCC-Connect filing preview address")
        return True
    return False


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=900).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def pick_s(sents, rx, limit, need=None, lo=20, hi=420):
    out = []
    for s in sents:
        if lo < len(s) < hi and rx.search(s) and (need is None or need.search(s)) and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    sents = sentences(text or "")
    return {"technology": sorted({m.group(0).lower() for m in GASTECH.finditer(text or "")})[:8],
            "equipment_maker_model": pick_s(sents, DOCKET_MAKER, 8, need=GASTECH),
            "megawatts": pick_s(sents, DOCKET_SIZE, 10, need=GASTECH),
            "in_service": [s for s in pick_s(sents, INSERVICE, 40) if YEAR.search(s)][:6],
            "retirement": [s for s in pick_s(sents, RETIRE, 60) if YEAR.search(s)][:8],
            "location": pick_s(sents, LOCATION, 6, need=GASTECH),
            "coords": [f"{a}, -{b}" for a, b in LATLON.findall(text or "")][:3]}


def pick_filings(filings, orders, cap):
    """Orders first, then the filings most likely to hold plant facts (applications, testimony, exhibits, plans)."""
    chosen = [{"kind": "order", **o} for o in orders if o["url"]]
    pool = [f for f in filings if f["public"] and f["url"] and not SKIP_FILING.search(f["title"] + " " + f["type"])
            and WANT_FILING.search(f["title"] + " " + f["type"])]
    for f in sorted(pool, key=lambda x: (x["date"], x["name"])):
        if len(chosen) >= cap:
            break
        chosen.append({"kind": "filing", **f})
    return chosen[:cap]


def read_case(d, filings, orders, cap, folder):
    folder = Path(folder) / d["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    docs, parts = [], []
    for f in pick_filings(filings or [], orders or [], cap):
        rec = {"file": f["name"], "kind": f["kind"], "title": f["title"], "type": f["type"], "received": f["date"], "url": f["url"],
               "saved": "", "read": False}
        pdf, txt = folder / f"{f['name']}.pdf", folder / f"{f['name']}.txt"
        if not (pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-") and not download(f["url"], pdf):
            rec["state"] = "not downloaded; open the case page by hand"
            docs.append(rec)
            continue
        if not txt.exists():
            t = pdf_text(pdf)
            if t.strip():
                txt.write_text(t, encoding="utf-8")
                log_download(txt, f["url"], "harvest_psc: text taken from the saved PDF")
        text = txt.read_text(encoding="utf-8", errors="replace") if txt.exists() else ""
        rec["saved"] = str(pdf.relative_to(REPO)) if pdf.is_relative_to(REPO) else str(pdf)
        rec["read"] = len(text.strip()) >= 300
        rec["state"] = "read" if rec["read"] else "no text layer (a scan; read it by OCR)"
        if rec["read"]:
            rec["facts"] = doc_facts(text)
            parts.append(rec["facts"])
        docs.append(rec)
    return docs, merge_facts(parts)


# ------------------------------------------------------------------ match ---

def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Kansas"]
    drop = r"\b(power|station|plant|plants|generating|generation|facility|energy|center|data|centers|ks|kansas|the|of|project|unit|units|cc|ct|irp|\d+)\b"
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        n = re.sub(r"\s+", " ", re.sub(drop, " ", re.sub(r"[()/-]", " ", str(r["Plant name"])), flags=re.I)).strip()
        pats = KNOWN.get(pid) or ([rf"\b{re.escape(n)}\b"] if len(n) >= 5 and "IRP power station" not in str(r["Plant name"]) else [])
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": str(county) if isinstance(county, str) else "", "patterns": pats})
    return plants


def match_case(plant, d, texts):
    """(how, where) when a case names a plant: in the case title or synopsis, or three times in the documents read."""
    pats = plant["patterns"]
    if not pats:
        return None
    head = f"{d['docket']} {d['title']} {d.get('synopsis', '')} {d.get('description', '')}"
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the case title or synopsis", []
    n = sum(len(re.findall(p, t, re.I)) for t in texts.values() for p in pats)
    if n < 3:
        return None
    where = [name for name, t in texts.items() if any(re.search(p, t, re.I) for p in pats)]
    return f"named {n} times in the documents read ({', '.join(where[:3])})", where


def match_all(plants, dockets, texts_by_case=None):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        texts = (texts_by_case or {}).get(d["docket"], {})
        d["matched"] = []
        for p in plants:
            hit = match_case(p, d, texts)
            if hit:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": hit[0], "where": hit[1]})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def texts_of(d):
    out = {}
    for doc in d.get("docs") or []:
        if doc.get("saved"):
            p = (REPO / doc["saved"]).with_suffix(".txt")
            if p.exists():
                out[doc["file"]] = p.read_text(encoding="utf-8", errors="replace")
    return out


# ----------------------------------------------------------------- output ---

def make_docket(hit, detail, filings, orders):
    return {"docket": hit["docket"], "year": hit.get("year"), "utility": detail.get("account") or "", "title": detail.get("synopsis") or detail.get("description") or hit["docket"],
            "synopsis": detail.get("synopsis", ""), "description": detail.get("description", ""), "filed": detail.get("opened") or hit.get("created", ""),
            "status": detail.get("status") or hit.get("status", ""), "case_type": detail.get("type", ""), "code": hit.get("code", ""),
            "case_id": hit["id"], "case_url": f"{SITE}/s/case/{hit['id']}",
            "doc_count": len(filings or []), "order_count": len(orders or []),
            "latest_filing": max((f["date"] for f in filings or []), default=""),
            "orders": [{k: o.get(k) for k in ("name", "title", "date", "type", "outcome", "url")} for o in orders or []],
            "filings": [{k: f.get(k) for k in ("name", "title", "date", "type", "for", "url")} for f in (filings or [])[:400]],
            "docs": [], "facts": {}}


def docket_block(d, full=True):
    L = [f"- **{d['docket']}**, {d['utility'] or 'applicant not shown'}: {d['title'][:300]}",
         f"  - Opened {d.get('filed') or 'date not shown'}; status {d.get('status') or 'not shown'}; type {d.get('case_type') or 'not shown'}; "
         f"filings {d['doc_count']}; orders {d['order_count']}; case page: {d.get('case_url')}"]
    if full and d.get("facts"):
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"), ("equipment_maker_model", "Equipment"),
                         ("in_service", "In service"), ("retirement", "Retirements"), ("location", "Location"), ("coords", "Coordinates")]:
            if d["facts"].get(k):
                L.append(f"  - {label}: " + " | ".join(x[:300] for x in d["facts"][k][:4]))
    for o in d.get("orders", [])[:6]:
        L.append(f"  - Order {o['name']} ({o['date']}): {o['title'][:140]}. Link: {o['url']}")
    for doc in d.get("docs", []):
        if doc.get("read"):
            L.append(f"  - Read {doc['file']}, {doc['type'] or doc['kind']} (filed {doc['received']}): {doc['title'][:140]}. Link: {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, from_year):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    unmatched = [d for d in dockets if d["key"] and d["docket"] not in matched]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": dockets, "by_plant": by_plant,
            "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Kansas Corporation Commission dockets on generation, resource plans and retirements ({today})", "",
         f"Dockets from {from_year} on with a pre-approval, siting, certificate or resource plan code, or a generation word in the synopsis. Each case "
         "has a stable case page and each filing and order a download link. Copies of the documents read are in scopes/us-ks/work/psc/ and are not "
         "committed. The old filing system (estar.kcc.ks.gov) does not answer from this machine, so every address here is KCC-Connect.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        ids = by_plant.get(p["id"], [])
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city not shown'}, {p['county'] or 'county not shown'} County", ""]
        if not ids:
            L += ["No docket matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            m = next(x for x in d["matched"] if x["plant_id"] == p["id"])
            L += [f"- **{d['docket']}**, {d['utility']}, opened {d['filed']} ({d.get('status') or 'status not shown'}): {d['title'][:200]}",
                  f"  - Match: {m['how']}"]
        L.append("")
    L += ["## Generation dockets that match no GEM plant (possible new plants, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Dockets read in full", ""]
    for d in sorted((d for d in dockets if d["key"] and d["docket"] in matched), key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other generation-related dockets (not read in full)", ""]
    for d in sorted((d for d in dockets if d["relevant"] and not d["key"]), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2022)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--docs-per-case", type=int, default=12)
    ap.add_argument("--docs-per-plan", type=int, default=30, help="filings read per resource plan (CPL) docket")
    ap.add_argument("--no-docs", action="store_true", help="list dockets and filings, download nothing")
    ap.add_argument("--docket", help="comma-separated docket numbers to add to the scan (for example 27-EKCE-0149-PRE)")
    ap.add_argument("--match-only", metavar="JSON", help="re-match a saved psc_dockets.json, no network")
    a = ap.parse_args()
    plants = load_plants()
    out = Path(a.out)
    today = dt.date.today().isoformat()
    if a.match_only:
        data = json.loads(Path(a.match_only).read_text(encoding="utf-8"))
        by_plant, matched = match_all(plants, data["dockets"], {d["docket"]: texts_of(d) for d in data["dockets"]})
        write_outputs(out, plants, data["dockets"], by_plant, matched, data["sources"], today, data["from_year"])
        return
    portal = Portal()
    hits = {}
    for scope, terms in (("Case", TYPE_TERMS + UTILITY_TERMS + DESC_TERMS),):
        for term in terms:
            for rec in portal.search(scope, term, max_pages=8 if term in TYPE_TERMS else 4):
                h = case_hit(rec)
                if h["docket"] and (h["year"] or 0) >= a.from_year:
                    hits.setdefault(h["docket"], h)
            log(f"search '{term}': {len(hits)} dockets so far")
    for num in (a.docket or "").split(","):
        if num.strip():
            for rec in portal.search("Case", num.strip(), max_pages=1):
                h = case_hit(rec)
                if h["docket"] == num.strip():
                    hits.setdefault(h["docket"], h)
    dockets = []
    for h in sorted(hits.values(), key=lambda x: x["docket"]):
        detail = portal.detail(h["id"])
        relevant, key = is_relevant(h, detail)
        if not relevant:
            continue
        filings = portal.related(h["id"], "Filings__r", "filing")
        orders = portal.related(h["id"], "Orders__r", "order")
        d = make_docket(h, detail, filings, orders)
        d["relevant"], d["key"] = relevant, key
        if key and not a.no_docs:
            d["docs"], d["facts"] = read_case(d, filings, orders, a.docs_per_plan if h["code"] == "CPL" else a.docs_per_case, docket_cache("us-ks"))
        dockets.append(d)
        log(f"{d['docket']}: {d['title'][:70]}; {d['doc_count']} filings, {d['order_count']} orders")
    by_plant, matched = match_all(plants, dockets, {d["docket"]: texts_of(d) for d in dockets})
    sources = [{"name": "KCC-Connect case search", "how": f"Aura search over docket type codes and utility names, {portal.calls} calls",
                "url": HOME}]
    write_outputs(out, plants, dockets, by_plant, matched, sources, today, a.from_year)
    log(f"{len(dockets)} relevant dockets; outputs in {out}")


if __name__ == "__main__":
    main()
