"""
Harvest Indiana air permits before a research sweep.

Indiana has one air permit authority outside the local programs: the Indiana Department of
Environmental Management (IDEM) Office of Air Quality. Every source below answers without a login.
What was found (2026-12-10):

  1. IDEM's Virtual File Cabinet (VFC), the complete record. vfc.idem.in.gov redirects to
     https://ecm.idem.in.gov/cs/idcplg, an Oracle WebCenter Content server. The page a person uses
     is a search form, but the same search answers as JSON when IsJson=1 is added, with every
     metadata field of every hit (no page scraping):
       GET /cs/idcplg?IdcService=GET_SEARCH_RESULTS&IsJson=1&SearchQueryFormat=UNIVERSAL
           &ResultCount=1000&StartRow=1&EndRow=1000&SortField=xDocumentDate&SortOrder=Desc
           &QueryText=(xProgram <matches> `OAQ`) <AND> (xIDEMDocumentType <matches> `Permit`)
                      <AND> (xSourceID <matches> `165-00001`)
     Program OAQ is the Office of Air Quality (about 576,000 documents). Document types include
     Permit, Compliance, Correspondence, Drawing, Enforcement, Inspection and Report. A Permit
     document's xPermitType is Application, Draft, Proposed or Final. xSourceID is the source id
     without the state prefix (the permitted sources list writes 18-165-00001). xPermitNum is the
     permit number, xAIID the agency interest id, xCounty the county, dOriginalName the file name.
     Dates compare with xDocumentDate >= `1/1/2025`. 1000 rows per call work.
       GET /cs/idcplg?IdcService=GET_FILE&dID=<dID>&dDocName=<dDocName>&Rendition=web&allowInterrupt=1
           &noSaveAs=1 returns the PDF. That address is what a note cites; fetch.py and
       url_verifier.py read it.
     The record carries no facility name, so names come from source 2 and, for a source new enough
     to be missing from it, from the document text.
  2. The permitted sources list, https://www.in.gov/idem/airpermit/files/permitted_sources.xlsx: one
     row per source with its id, company name, county, address, permit number, level and dates.
  3. The IDEM public notices page, https://www.in.gov/idem/public-notices/public-notices-all-regions/,
     one table row per notice under each county heading; the air rows ("Notice of 30-Day Public
     Comment Period for Draft Air Permit") give the permit number (063-50614-00131) and a PDF.
  4. The Air Quality Permit Status Search (CAATS, https://caats.idem.in.gov/) is a JavaServer Faces
     application whose search page did not open on 2026-12-10; the VFC holds the same permits.

Steps:
  1. Read the permitted sources list and group its rows by source id.
  2. Pull every VFC Permit document since --since (default 2025-01-01) in thousand-row pages and group
     them by source id: the statewide picture of new, draft and pending permits.
  3. Match sources to GEM Indiana plants (KNOWN holds hand-checked source ids; a plant missing there is
     matched by its name words and county, marked for checking). Pull every Permit document of each
     matched source (all years), and keep power-like and data-center-like sources as unmatched leads.
  4. The sweep: Application, Draft and Proposed permit documents since --sweep-from at sources that
     are not matched and not power-like by name, or that the sources list does not know, are read (first
     pages). A generator fleet or data center found that way becomes an unmatched lead.
  5. Read the public notices page and keep its air rows.
  6. Download and read the newest documents of every matched or power-like facility (pdftotext, OCR
     through fetch.py for a scan) and keep the lines that give the permit number, project, equipment,
     maker, sizes and location.

Output, in scopes/us-in/work/permits/ (what the sweep agents read): one plain-text index per plant
(<GEM location id>.md), _unmatched.md, _sweep.md, index.json, harvest_log.jsonl and vfc/<date>.json.
A summary and facilities.json (the file data_center_fleets.py reads) go to batches/<scope>/harvest/.
Permit PDFs name agency and company staff: the PDFs and their text stay under work/ (never
committed). Nothing here stages a record.

Usage (from the repo root):
    python scopes/us-in/harvest_permits.py --scope us-in                  # everything
    python scopes/us-in/harvest_permits.py --scope us-in --plants L100000103880
    python scopes/us-in/harvest_permits.py --scope us-in --match-only     # list matches, no documents
    python scopes/us-in/harvest_permits.py --scope us-in --no-sweep       # skip the sweep
"""
import argparse
import html
import io
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import CSV, REPO, SIZE, clean_ws, get, harvest_out, log_download, norm_county, pick, report_failure  # noqa: E402

VFC_HOME = "https://vfc.idem.in.gov/"
VFC = "https://ecm.idem.in.gov/cs/idcplg"
VFC_FILE = VFC + "?IdcService=GET_FILE&dID={did}&dDocName={name}&Rendition=web&allowInterrupt=1&noSaveAs=1"
SOURCES_XLSX = "https://www.in.gov/idem/airpermit/files/permitted_sources.xlsx"
NOTICES_URL = "https://www.in.gov/idem/public-notices/public-notices-all-regions/"
IDEM = "https://www.in.gov"
CAATS = "https://caats.idem.in.gov/home.xhtml"
RECORDS = "https://www.in.gov/idem/legal/public-records/virtual-file-cabinet"
OPEN_TYPES = ("Application", "Draft", "Proposed")

# Hand-checked source ids per GEM plant (permitted sources list and VFC, 2026-12-10). "sid" is the id
# without the 18- prefix; "check" ids are related names that may or may not be this plant. "names" match
# facility names (lower case regular expressions).
KNOWN = {
    "L100000103878": {"sid": ["129-00010"], "names": [r"\bab brown", r"a\.? ?b\.? brown"]},
    "L100000103880": {"sid": ["165-00001"], "check": ["165-00086"], "names": [r"cayuga"]},
    "L100000103885": {"sid": ["083-00003"], "names": [r"edwardsport"]},
    "L100000103886": {"sid": ["173-00001"], "names": [r"culley"]},
    "L100000103889": {"sid": ["051-00013"], "names": [r"duke energy indiana.*gibson"]},
    "L100000103891": {"sid": ["153-00005"], "names": [r"merom"]},
    "L100000103893": {"sid": ["125-00002"], "names": [r"petersburg"]},
    "L100000103895": {"sid": ["147-00020"], "names": [r"rockport"]},
    "L100000103896": {"sid": ["073-00008"], "names": [r"schahfer"]},
    "L100000401550": {"sid": ["165-00022"], "names": [r"vermillion"]},
    "L100000401562": {"sid": ["093-00028"], "names": [r"hoosier energy.*lawrence"]},
    "L100000401568": {"sid": ["029-00033"], "names": [r"lawrenceburg power"]},
    "L100000401876": {"sid": ["065-00032"], "names": [r"duke energy indiana.*henry"]},
    "L100000401878": {"sid": ["057-00004"], "names": [r"duke energy indiana.*noblesville"]},
    "L100000401879": {"sid": ["083-00041"], "names": [r"duke energy indiana.*wheatland"]},
    "L100000402005": {"sid": ["055-00034"], "check": ["055-00027"], "names": [r"hoosier energy.*worthington"]},
    "L100000407494": {"sid": ["089-00448"], "names": [r"ironside energy"]},
    "L100000402521": {"sid": ["089-00449"], "names": [r"whiting clean energy"]},
    "L100000402303": {"sid": ["141-00579"], "names": [r"saint joseph energy center", r"st joseph energy center"]},
    "L100001023645": {"sid": ["153-00062"], "names": [r"sycamore riverside"]},
    "L100001084868": {"sid": ["011-00094"], "names": [r"life cycle power"]},
    "L100001083798": {"sid": ["003-00530"], "names": [r"hatchworks"]},
    "L100000402036": {"sid": ["179-00026"], "names": [r"montpelier generating"]},
    "L100000402458": {"sid": ["129-00002"], "names": [r"sabic innovative plastics"]},
    "L100000401563": {"sid": ["097-00352"], "names": [r"georgetown"]},
    "L100000402014": {"sid": ["097-00033"], "check": ["097-00420"], "names": [r"harding street"]},
    "L100001025708": {"sid": ["153-00056"], "names": [r"maple creek energy"]},
    "L100001083815": {"sid": ["091-00195"], "names": [r"lavender fields"]},
    "L100001083816": {"sid": ["141-00642", "141-00650"], "check": ["127-00169"], "names": [r"amazon data"]},
    "L100000407444": {"sid": [], "check": ["089-00383"], "names": [r"north lake energy", r"primary energy"]},
    "L100000407459": {"sid": ["089-00121"], "names": [r"us steel corporation gary works", r"united states steel.*gary"]},
    "L100000409275": {"sid": ["127-00001"], "names": [r"cleveland-cliffs burns harbor llc$"]},
    "L100000402012": {"sid": ["095-00051"], "names": [r"municipal power agency anderson"]},
    "L100000103883": {"sid": ["109-00004"], "names": [r"eagle valley"]},
    "L100000402134": {"sid": ["167-00123"], "names": [r"sugar creek generating"]},
    "L100000103899": {"sid": ["167-00021"], "names": [r"wabash river generating"]},
}
PLACEHOLDER = re.compile(r"\b(IRP|EGR)\b.*power station|IRP EGR Settlement", re.I)

POWER_NAME = re.compile(
    r"power|electric|generat|energy center|energy facility|turbine|cogen|data ?cent|datacent|data storage|"
    r"computing|compute (campus|center)|bitcoin|crypto|hyperscal|peaking|combined cycle|duke energy|nipsco|"
    r"northern indiana public|sigeco|southern indiana gas|centerpoint|vectren|aes indiana|indianapolis power|"
    r"indiana michigan|\bi ?& ?m\b|hoosier energy|wabash valley|\bwvpa\b|\bimpa\b|municipal (utilit|power|light)|"
    r"\bcitizens (gas|energy)|cleveland[- ]cliffs|u\.? ?s\.? steel|united states steel|arcelor|\bbp (products|alt)|"
    r"whiting|hallador|tenaska|invenergy|lightstone|rockland|rocklan|amazon data|\baws\b|google|microsoft|"
    r"meta platforms|\bqts\b|vantage|cyrusone|digital realty|stack infra|aligned|radius ?dc|flexential|"
    r"core scientific|lavender|hatchworks|sabic|ironside|life cycle power|chesco|bdc power|apag", re.I)
CONTRACTOR = re.compile(r"contractor of|on behalf of|a contractor", re.I)
POWER_DROP = re.compile(
    r"cell tower|pump station|lift station|portable|pipeline|midstream|gas storage|compressor|substation|"
    r"\boffice\b|landfill(?! gas to electric)|hospital|school|university|church|crusher|quarry|asphalt|"
    r"concrete|water|senior center|tower site|electric motor|motors|plating|funeral|dry clean|cleaners|"
    r"cremation|furniture|collision|dental|marine|aircraft|stamping|foundry|lumber|grain|elevator|ethanol|"
    r"printing|cabinet|trailer|rv\b|mobile home|truck|corrugated|plastics|rubber|monument|laundry|"
    r"poultry|dairy|farm|egg|feed|seed|meat|pork|beef|bakery|candy", re.I)
NAME_NOISE = re.compile(
    r"\b(power station|power plant|generating station|generating|generation|facility|station|energy center|"
    r"energy|plant|power|indiana|in|the|municipal|of|and|city|llc|inc|incorporated|company|co|corp|corporation|"
    r"combined|cycle|county|industrial|park|campus|data|center|fossil|peaker|no|east|west|gen|stn|project)\b", re.I)
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|\bgen\b|boiler|duct burner|hrsg|"
                       r"combined cycle|simple cycle|peaking|diesel|reciprocating|genset", re.I)
MAKER = re.compile(r"model\b|caterpillar|cat g|wartsila|w[äa]rtsil[äa]|jenbacher|"
                   r"general electric|\bGE\b|siemens|solar turbines|mitsubishi|cummins|rolls[- ]royce|"
                   r"mtu\b|kohler|generac|waukesha|pratt|ansaldo|baker hughes|"
                   r"hitachi|titan \d|taurus|mars \d|lm ?\d{4}|7ea|7fa|7ha|6b\b|f-?class|h-?class", re.I)
LOCATION = re.compile(
    r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address|"
    r"site address|facility address|street address|\b\d{2,5} [A-Z0-9][\w. ]+ (road|rd|street|st|avenue|ave|"
    r"highway|hwy|drive|dr|lane|ln|blvd|boulevard|pike)\b|county,? indiana|\bIN 4[67]\d{3}|indiana 4[67]\d{3}",
    re.I)
PROJECT = re.compile(r"proposes|propose to|will consist|project (is|will|consists)|construction of|"
                     r"to construct|new (electric|power|generat)|install(ation)? of|source description", re.I)
FACILITY_LINE = re.compile(r"source name|company name|facility( name)?:|company:|applicant:|permittee|\bre:|"
                           r"permit (no|number)|source (id|location)|county,? indiana|source address", re.I)
LATLON = re.compile(r"\b(3[7-9]\.\d{3,}|4[0-2]\.\d{3,})[\s,;/°N-]{1,12}(8[4-8]\.\d{3,})\b")
PERMIT_NO = re.compile(r"\b\d{3}-\d{5}-\d{5}\b|\b(?:T|F|M|SM|S)\d{3}-\d{5}-\d{5}\b")
READ_FIRST = re.compile(r"\bd\.?pdf|draft|\btsd|technical support|application|permit|\bf\b|final", re.I)
# File names at IDEM: 50636d.pdf (draft), 50515f.pdf (final), 50xxxp.pdf (proposed), 50515hc.pdf (the application),
# the rest is mailing, billing and signature noise (DOC...pdf is a certified mail list).
MAIN_NAME = re.compile(r"(^|[-_ ])\d{4,6}[fdp]\.pdf$", re.I)
APP_NAME = re.compile(r"(^|[-_ ])\d{4,6}(-?hc(-\d+)?|completeddocs|fcompdocs?|prepndocs|)\.pdf$|\d{4,6}hc", re.I)
SKIP_NAME = re.compile(r"affidavit|\bpn\b|notice|cover|transmittal|signature|^doc\d|fsig|ret\.pdf|fmail|mail\.pdf|"
                       r"smc|uspsconfirm|bill|invoice|^go|gn\.pdf|gov\.pdf|stampedmc|extension", re.I)
SWEEP_DC = re.compile(r"data ?cent|datacent|hyperscal|cryptocurrenc|bitcoin|blockchain|digital mining|"
                      r"\bcolocation\b|server (farm|hall)", re.I)
SWEEP_GEN = re.compile(r"(emergency|standby|backup|prime)\s+(diesel\s+|natural gas\s+)?(engine|generator)s?|"
                       r"generator sets?|gensets?|combustion turbines?|electric generat", re.I)
SWEEP_MW = re.compile(r"\b\d[\d,.]*\s*(MW|megawatts?)\b", re.I)
MAX_PDF = 60_000_000


def log(msg):
    print(f"[harvest-in] {msg}", file=sys.stderr, flush=True)


def words(text):
    t = NAME_NOISE.sub(" ", re.sub(r"\(.*?\)", " ", str(text or "")))
    return {w.lower() for w in re.split(r"[^A-Za-z]+", t) if len(w) >= 4}


def iso(s):
    """'2026-10-07T00:00:00', '2026-10-07 13:52:03' or '10/07/2026 12:00 AM' to 2026-10-07, or ''."""
    s = str(s or "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        return m.group(1)
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")[:60] or "x"


def sid_short(s):
    """18-165-00001 and 165-00001 both give 165-00001."""
    return re.sub(r"^18-", "", str(s or "").strip())


def pdf_url(did, name):
    return VFC_FILE.format(did=did, name=name)


# ---------------------------------------------------------------- facilities ---

def new_fac(key, name, source):
    return {"key": key, "name": name, "source": source, "company": "", "county": "", "city": "", "address": "",
            "ai": None, "sid": "", "codes": [], "activities": [], "permits": [], "found_by": [], "docs": [],
            "hint": "", "links": []}


def fac_text(f):
    return " | ".join(x for x in (f["company"], f["name"], f["county"], f.get("hint", "")) if x).lower()


def is_power(f):
    """A power or data center look: a power-like name not on the drop list."""
    if POWER_DROP.search(f["name"]):
        return False
    return bool(POWER_NAME.search(f"{f['company']} {f['name']} {f.get('hint', '')}"))


def read_sources(xlsx_bytes):
    """{source id: facility} from the permitted sources workbook (header names may carry spaces)."""
    df = pd.read_excel(io.BytesIO(xlsx_bytes), header=0)
    df.columns = [str(c).strip().lower() for c in df.columns]
    col = {c: next((x for x in df.columns if c in x), None)
           for c in ("county", "source id", "company", "permit id", "permit level", "issued", "sic", "address",
                     "city", "operating")}
    facs = {}
    for _, r in df.iterrows():
        sid = sid_short(r.get(col["source id"]))
        if not re.match(r"\d{3}-\d{5}", sid):
            continue
        f = facs.setdefault(sid, new_fac(f"sid-{sid}", clean_ws(r.get(col["company"])), "IDEM permitted sources"))
        f["sid"] = sid
        f["county"] = f["county"] or clean_ws(r.get(col["county"]))
        f["city"] = f["city"] or clean_ws(r.get(col["city"]))
        f["address"] = f["address"] or clean_ws(r.get(col["address"]))
        sic = clean_ws(str(r.get(col["sic"]) or ""))
        if sic and sic not in f["codes"]:
            f["codes"].append(re.sub(r"\.0$", "", sic))
        f["permits"].append({"number": clean_ws(str(r.get(col["permit id"]) or "")),
                             "type": clean_ws(r.get(col["permit level"])), "status": clean_ws(r.get(col["operating"])) or "listed",
                             "step": "issued " + iso(r.get(col["issued"])) if iso(r.get(col["issued"])) else "",
                             "comment_ends": ""})
    return facs


def doc_row(r):
    """One VFC search hit (a dict of metadata fields) as a document dict."""
    ptype = r.get("xPermitType") or r.get("xIDEMDocumentType") or ""
    fname = r.get("dOriginalName") or ""
    num = r.get("xPermitNum") or ""
    return {"number": r.get("dDocName") or "", "did": r.get("dID") or "",
            "name": clean_ws(f"{ptype} permit {num} {fname}"), "type": f"{ptype} {fname}",
            "date": iso(r.get("xDocumentDate")), "url": pdf_url(r.get("dID"), r.get("dDocName")),
            "activity": clean_ws(f"{num} {ptype}"), "key": r.get("dDocName") or "", "permit": num, "ptype": ptype,
            "sid": r.get("xSourceID") or "", "county": r.get("xCounty") or "", "ai": r.get("xAIID") or "",
            "size": int(re.sub(r"\D", "", str(r.get("VaultFileSize") or "")) or 0), "file_name": fname}


def vfc_facilities(rows, facs):
    """Fold VFC permit rows into the facility dict by source id (new ones get a placeholder name)."""
    for r in rows:
        d = doc_row(r)
        sid = sid_short(d["sid"])
        if not sid:
            continue
        f = facs.get(sid)
        if f is None:
            f = facs[sid] = new_fac(f"sid-{sid}", f"IDEM source {sid} (name not on the permitted sources list)", "VFC")
            f["sid"] = sid
        f["county"] = f["county"] or d["county"]
        f["ai"] = f["ai"] or (int(d["ai"]) if str(d["ai"]).isdigit() else None)
        f.setdefault("vfc_docs", []).append(d)
    for f in facs.values():
        docs = f.get("vfc_docs") or []
        by_permit = {}
        for d in docs:
            by_permit.setdefault(d["permit"] or "no number", []).append(d)
        acts = []
        for num, ds in by_permit.items():
            ds.sort(key=lambda d: d["date"], reverse=True)
            kinds = {d["ptype"] for d in ds}
            acts.append({"status": "issued" if "Final" in kinds else "pending", "activity": num,
                         "type": "/".join(sorted(kinds)), "milestone": ds[0]["ptype"],
                         "milestone_date": ds[0]["date"], "issued": ds[0]["date"] if "Final" in kinds else "",
                         "documents": len(ds), "key": num})
        acts.sort(key=lambda a: a["milestone_date"], reverse=True)
        f["activities"] = acts
    return facs


def parse_notices(text):
    """The IDEM public notices page: one dict per air notice row {facility, county, kind, url, dates,
    comment, permit, manager}."""
    out, county = [], ""
    for tr in re.findall(r"<tr\b.*?</tr>", text or "", re.S):
        th = re.search(r'<th class="section"[^>]*>(.*?)</th>', tr, re.S)
        if th:
            county = clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", th.group(1))))
            continue
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 5:
            continue
        kind = clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", tds[1])))
        if not re.search(r"\bair\b", kind, re.I):
            continue
        href = re.search(r'href="([^"]+)"', tds[1])
        info = clean_ws(html.unescape(re.sub(r"<br\s*/?>", " ", tds[4])))
        info = clean_ws(re.sub(r"<[^>]+>", " ", info))
        permit = re.search(r"Permit Number:\s*([0-9A-Z-]+)", info)
        pm = re.search(r"Project Manager:\s*(.+)$", info)
        out.append({"facility": clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", tds[0]))), "county": county,
                    "kind": kind, "url": urllib.parse.urljoin(IDEM, href.group(1)) if href else "",
                    "dates": clean_ws(re.sub(r"<[^>]+>", " ", tds[2])),
                    "comment": clean_ws(re.sub(r"<[^>]+>", " ", tds[3])), "permit": permit.group(1) if permit else "",
                    "manager": pm.group(1).strip() if pm else ""})
    return out


def notice_facilities(notices):
    facs = {}
    for n in notices:
        key = "notice-" + slug(n["facility"])
        f = facs.setdefault(key, new_fac(key, n["facility"], "IDEM public notices"))
        f["county"] = f["county"] or n["county"]
        f["permits"].append({"number": n["permit"], "type": "air permit", "status": "at public comment",
                             "step": n["kind"], "comment_ends": n["dates"].split("-")[-1].strip()})
        f["links"].append({"kind": n["kind"], "url": n["url"], "number": n["permit"]})
        if n["permit"]:
            m = re.match(r"(\d{3})-(\d{5})", n["permit"])
            f["found_by"].append(f"a public notice for permit {n['permit']} (comment {n['dates']})")
    return facs


def match(plant, facs):
    """[(facility, how)]: hand-checked source ids and names, else the plant's distinctive name words plus
    its county."""
    out = []
    if plant.get("placeholder"):
        return out
    k = KNOWN.get(plant["id"])
    for f in facs:
        t = f"{f['company']} {f['name']}".lower()
        if CONTRACTOR.search(f["name"]) and not (k and f["sid"] in k.get("sid", [])):
            continue
        if f["source"] != "IDEM public notices":
            if k and f["sid"] in k.get("sid", []):
                out.append((f, "checked by hand"))
                continue
            if k and f["sid"] in k.get("check", []):
                out.append((f, "a related source id, check it is this plant"))
                continue
        if k:
            if any(re.search(p, t) for p in k.get("names", [])) and (
                    not plant["county"] or not f["county"] or plant["county"].lower() == f["county"].lower()):
                out.append((f, "matched by a hand-checked name, check it is this plant"))
        elif plant["name_words"] and plant["name_words"] <= words(f["name"]) and is_power(f) \
                and (not plant["county"] or not f["county"] or plant["county"].lower() == f["county"].lower()):
            out.append((f, "matched by name and county, check it is this plant"))
    seen, uniq = set(), []
    for f, how in out:
        if f["key"] not in seen:
            seen.add(f["key"])
            uniq.append((f, how))
    return uniq


# ---------------------------------------------------------------- the VFC ---

class Vfc:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA})
        self.calls, self.errors = 0, []
        self.started = False

    def _do(self, url, **kw):
        if not self.started:
            self.started = True
            try:
                self.s.get(VFC_HOME, timeout=60)
            except requests.RequestException:
                pass
        err = ""
        for attempt in range(3):
            self.calls += 1
            try:
                r = self.s.get(url, timeout=kw.pop("timeout", 300) if attempt == 0 else 300, **kw)
                if r.status_code == 200:
                    return r
                err = str(r.status_code)
            except requests.RequestException as e:
                err = "000 " + str(e)[:100]
            time.sleep(2 * (attempt + 1))
        self.errors.append(f"{url[:160]}: {err}")
        report_failure(url, err.split()[0], "VFC call failed three times")
        return None

    def search(self, query, count=1000, start=1, sort="xDocumentDate"):
        """(total, rows) for one page of a VFC search; rows are dicts of the metadata fields."""
        params = {"IdcService": "GET_SEARCH_RESULTS", "IsJson": "1", "SearchQueryFormat": "UNIVERSAL",
                  "QueryText": query, "ResultCount": count, "StartRow": start, "EndRow": start + count - 1,
                  "SortField": sort, "SortOrder": "Desc"}
        r = self._do(VFC + "?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote))
        if r is None:
            return 0, []
        try:
            data = r.json()
            rs = data["ResultSets"]["SearchResults"]
        except (ValueError, KeyError, TypeError):
            self.errors.append(f"search not JSON: {query[:100]}")
            return 0, []
        names = [x["name"] for x in rs.get("fields", [])]
        rows = [dict(zip(names, row)) for row in rs.get("rows", [])]
        total = int(data.get("LocalData", {}).get("TotalRows") or len(rows))
        return total, rows

    def search_all(self, query, limit=20000):
        total, rows = self.search(query)
        while len(rows) < min(total, limit):
            _, more = self.search(query, start=len(rows) + 1)
            if not more:
                break
            rows += more
        return rows

    def permits(self, sid, since=None):
        q = f"(xProgram <matches> `OAQ`) <AND> (xIDEMDocumentType <matches> `Permit`) <AND> (xSourceID <matches> `{sid}`)"
        if since:
            q += f" <AND> (xDocumentDate >= `{since}`)"
        return self.search_all(q, limit=2000)

    def permits_since(self, since):
        """Every Permit document from `since` (m/d/yyyy) to today. The search engine stops at 10,000 hits
        a query, so the pull runs one month at a time."""
        import datetime as dt
        m, d, y = (int(x) for x in since.split("/"))
        start, end, rows = dt.date(y, m, d), dt.date.today() + dt.timedelta(days=1), []
        while start < end:
            nxt = (start.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
            q = ("(xProgram <matches> `OAQ`) <AND> (xIDEMDocumentType <matches> `Permit`) <AND> "
                 f"(xDocumentDate >= `{start.month}/{start.day}/{start.year}`) <AND> "
                 f"(xDocumentDate < `{nxt.month}/{nxt.day}/{nxt.year}`)")
            rows += self.search_all(q, limit=9990)
            start = nxt
        return rows

    def download(self, url, path):
        r = self._do(url, timeout=300, stream=True)
        if r is None:
            return "not downloaded"
        size = int(r.headers.get("Content-Length") or 0)
        if size > MAX_PDF:
            r.close()
            return f"not downloaded (file is {size // 1_000_000} MB)"
        body = r.content
        if body[:5] != b"%PDF-":
            report_failure(url, "200", "not a PDF")
            return "not a PDF"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        log_download(path, url, "harvest_permits: plain request")
        return "downloaded"


def pdf_text(path, pages=None):
    cmd = ["pdftotext", "-layout"] + (["-l", str(pages)] if pages else []) + [str(path), "-"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_path(out_dir, f, d):
    folder = f["sid"] or slug(f["key"])
    return out_dir / "docs" / folder / f"{d['date'] or 'nodate'}_{slug(d['type'])[:40]}_{slug(d['number'])[:12]}.pdf"


def read_doc(vfc, out_dir, f, d, pages=None, ocr=True, keep_pdf=True):
    """Download one document (kept on disk, reused next run), extract its text and keep facts."""
    path = doc_path(out_dir, f, d)
    txt_path = path.with_suffix(".txt")
    if txt_path.exists() and pages is None:
        text, state = txt_path.read_text(encoding="utf-8"), "saved (from an earlier run)"
        d["file"] = str((path if path.exists() else txt_path).relative_to(REPO))
    else:
        state = "saved (from an earlier run)" if path.exists() else vfc.download(d["url"], path)
        text = pdf_text(path, pages) if path.exists() else ""
        if path.exists() and len(text.strip()) < 200 and ocr:
            page = get(d["url"], timeout=600)
            if page.status == "200" and page.text.strip():
                text, state = page.text, state + ", text read by OCR"
        d["file"] = str(path.relative_to(REPO)) if path.exists() else ""
        if path.exists() and pages is None:
            txt_path.write_text(text, encoding="utf-8")
            log_download(txt_path, d["url"], "harvest_permits: text of the downloaded document")
        if path.exists() and not keep_pdf:
            path.unlink()
            d["file"] = ""
    d["state"] = state if text.strip() or not d["file"] else state + ", no text layer"
    d["facts"] = doc_facts(text) if text.strip() else {}
    return text


def doc_facts(text):
    latlon = [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3]
    return {
        "ids": sorted({re.sub(r"\s+", " ", x).upper() for x in PERMIT_NO.findall(text)})[:6],
        "facility": pick(text, FACILITY_LINE, 6),
        "project": pick(text, PROJECT, 6),
        "equipment": pick(text, EQUIPMENT, 10),
        "makers": pick(text, MAKER, 8),
        "sizes": pick(text, SIZE, 10),
        "location": pick(text, LOCATION, 8),
        "coords": latlon,
    }


def rank_docs(docs):
    """Open (application, draft, proposed) permits first, then newest; affidavits and notices last."""
    def key(d):
        name = d.get("file_name") or d.get("type") or ""
        tier = 0 if MAIN_NAME.search(name) else 1 if APP_NAME.search(name) and not SKIP_NAME.search(name) \
            else 3 if SKIP_NAME.search(name) else 2
        return (tier, "".join(chr(255 - ord(c)) for c in d["date"]), -d.get("size", 0))
    return sorted(docs, key=key)


def sweep_keep(text):
    """A generator fleet or data center in a document read only by the sweep."""
    if SWEEP_DC.search(text):
        return "names a data center"
    if SWEEP_GEN.search(text) and (SWEEP_MW.search(text) or len(SWEEP_GEN.findall(text)) >= 8):
        return "lists generators or turbines"
    return ""


def hint_of(text):
    return " ".join(pick(text, FACILITY_LINE, 4))[:400]


def name_from_text(text):
    """A source name from a permit's first pages ('Source Name: X' or 'Company Name: X'), or ''."""
    m = re.search(r"(?:Source|Company|Applicant|Permittee)(?: Name)?:\s*([A-Z0-9][^\n]{3,80}?)(?:\s{3,}|\n)", text or "")
    return clean_ws(m.group(1)) if m else ""


# ---------------------------------------------------------------- reporting ---

def fac_block(f, how=None):
    where = ", ".join(x for x in (f["city"], f"{f['county']} County" if f["county"] else "") if x)
    L = [f"- {f['name']} ({where or 'place not shown'}; {f['source']}"
         + (f", source id 18-{f['sid']}" if f["sid"] else "") + (f", agency interest {f['ai']}" if f["ai"] else "") + ")"]
    if f.get("address"):
        L.append(f"    - address on the permitted sources list: {f['address']}")
    if f["company"]:
        L.append(f"    - also listed as: {f['company']}")
    if f.get("hint"):
        L.append(f"    - the document text names: {f['hint']}")
    for a in f["activities"][:25]:
        L.append(f"    - {a['status']} permit {a['activity']}, {a['type']}: {a['milestone']}"
                 + (f" {a['milestone_date']}" if a["milestone_date"] else "")
                 + (f", {a['documents']} documents online" if a["documents"] else ", no documents online"))
    if len(f["activities"]) > 25:
        L.append(f"    - {len(f['activities']) - 25} older permits not listed (search the Virtual File Cabinet by source id)")
    for p in f["permits"][:12]:
        L.append(f"    - permit on the sources list: {p['number'] or 'number not shown'}, {p['type']}, {p['status']}"
                 + (f", {p['step']}" if p["step"] else "") + (f", comments end {p['comment_ends']}" if p["comment_ends"] else ""))
    for x in f["links"]:
        L.append(f"    - page: {x['kind']}: {x['url']}")
    if f["found_by"]:
        L.append(f"    - found by: {'; '.join(f['found_by'])}")
    for d in f["docs"]:
        L.append(f"    - document ({d.get('state', 'not read')}, {d['date'] or 'date not shown'}): {d['name']}"
                 + (f" ({d['activity']})" if d.get("activity") else "") + f": {d['url']}")
        fa = d.get("facts") or {}
        for key, label in (("ids", "permit numbers"), ("facility", "facility"), ("project", "project"),
                           ("equipment", "equipment"), ("makers", "maker or model"), ("sizes", "size"),
                           ("location", "site address or location"), ("coords", "coordinates")):
            for line in fa.get(key, []):
                L.append(f"        - {label}: {line}")
    if how:
        L.insert(0, f"Matched: {how}.")
    return L


def write_index(path, plant, matched):
    L = [f"# Indiana air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: IDEM's Virtual File Cabinet (" + RECORDS + ", the record itself at " + VFC + "), the IDEM "
         "permitted sources list (" + SOURCES_XLSX + ") and the IDEM public notices page (" + NOTICES_URL + "). "
         "A document address (ecm.idem.in.gov/cs/idcplg?IdcService=GET_FILE&dID=...) is citable as it stands; "
         "fetch.py and url_verifier.py read it. The PDFs and their text are saved under work/permits/docs/.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(plant['statuses'])}. City in GEM: {plant['city'] or 'blank'}. "
         f"County in GEM: {plant['county'] or 'blank'}.", ""]
    if not matched:
        L += ["No permit facility matched this plant. That does not mean it has no permits: it may be filed under "
              "the owner, a contractor or another site name. Check _unmatched.md and _sweep.md in this folder, and "
              "search the Virtual File Cabinet (Program OAQ) by county and by the owner's name in the permit text.", ""]
    elif not any(f["docs"] for f, _ in matched):
        L += ["The matched facilities have no documents read. The Virtual File Cabinet holds air permits back to "
              f"the 1990s; anything it lacks needs a public records request to IDEM ({RECORDS}).", ""]
    for f, how in matched:
        L += fac_block(f, how) + [""]
    path.write_text("\n".join(L), encoding="utf-8")


def slim(f):
    """A facility as facilities.json and index.json keep it: no full document text."""
    return {"key": f["key"], "name": f["name"], "source": f["source"], "company": f["company"],
            "county": f["county"], "city": f["city"], "address": f.get("address", ""), "codes": f["codes"],
            "hint": f.get("hint", ""), "ai": f["ai"], "sid": f["sid"], "found_by": f["found_by"],
            "activities": f["activities"][:40], "links": f["links"],
            "permits": f["permits"][:12] + [{"number": a["activity"], "type": a["type"], "status": a["status"],
                                             "step": a["milestone"], "comment_ends": ""} for a in f["activities"][:10]],
            "docs": [{k: d[k] for k in ("number", "name", "type", "date", "url", "state", "file", "facts", "how", "activity")
                      if k in d} for d in f["docs"]]}


# ----------------------------------------------------------------- plants ---

def load_plants(args=None, csv_path=None):
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "Indiana"]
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
                       "statuses": sorted(set(rows["Status"].astype(str))),
                       "placeholder": bool(PLACEHOLDER.search(str(r["Plant name"]))),
                       "name_words": words(r["Plant name"])})
    return plants


def fetch_bytes(url):
    r = requests.get(url, headers={"User-Agent": CHROME_UA}, timeout=300)
    if r.status_code != 200:
        report_failure(url, r.status_code, "permitted sources list")
        return b""
    return r.content


# ------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", required=True, help="batch folder name, e.g. us-in")
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant); "
                    "reads only their facilities' documents and skips the sweep")
    ap.add_argument("--match-only", action="store_true", help="list matches only, no document reads")
    ap.add_argument("--no-sweep", action="store_true", help="skip the sweep of non-power names")
    ap.add_argument("--since", default="1/1/2025", help="oldest VFC permit document the statewide pull reads")
    ap.add_argument("--docs-per-facility", type=int, default=10)
    ap.add_argument("--sweep-read", type=int, default=200, help="read the first pages of this many sources")
    ap.add_argument("--sweep-from", default="2025-07-01", help="oldest open permit the sweep reads")
    ap.add_argument("--pages", type=int, default=4, help="pages read from a document read only by the sweep")
    args = ap.parse_args()

    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    hv_dir.mkdir(parents=True, exist_ok=True)
    plants = load_plants(args)
    stamp = time.strftime("%Y-%m-%d")

    vfc = Vfc()
    xlsx = fetch_bytes(SOURCES_XLSX)
    facs = read_sources(xlsx) if xlsx else {}
    if xlsx:
        sp = out_dir / "permitted_sources.xlsx"
        sp.write_bytes(xlsx)
        log_download(sp, SOURCES_XLSX, "harvest_permits: plain request")
    log(f"permitted sources list: {len(facs)} sources")

    since_iso = iso(args.since)
    recent = vfc.permits_since(args.since)
    (out_dir / "vfc").mkdir(exist_ok=True)
    (out_dir / "vfc" / f"{stamp}.json").write_text(json.dumps(
        {"read": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": args.since, "rows": len(recent),
         "docs": [doc_row(r) for r in recent]}), encoding="utf-8")
    log(f"VFC: {len(recent)} permit documents since {args.since}")
    vfc_facilities(recent, facs)

    page = get(NOTICES_URL)
    notices = parse_notices(page.text) if page.status == "200" else []
    if page.status != "200":
        report_failure(NOTICES_URL, page.status, "IDEM public notices page")
    facs.update(notice_facilities(notices))
    log(f"public notices: {len(notices)} air notices")

    matches = {p["id"]: match(p, list(facs.values())) for p in plants}
    matched_keys = {f["key"] for ms in matches.values() for f, _ in ms}
    power = [f for f in facs.values() if f["key"] in matched_keys or (is_power(f) and f.get("vfc_docs"))
             or (is_power(f) and f["source"] == "IDEM public notices")]

    if args.match_only:
        for p in plants:
            for f, how in matches[p["id"]] or [(new_fac("", "no match", ""), "")]:
                print(f"{p['id']}\t{p['name']}\t{f['name']}\t{f['key']}\t{f['county']}\t{how}")
        for f in power:
            if f["key"] not in matched_keys:
                print(f"UNMATCHED\t\t{f['name']}\t{f['key']}\t{f['city']}\t{f['county']}")
        return

    # all-years permit lists of the matched sources
    for f in facs.values():
        if f["key"] in matched_keys and f["sid"]:
            full = vfc.permits(f["sid"])
            f["vfc_docs"] = []
            vfc_facilities(full, {f["sid"]: f})

    # the sweep: open permits at non-power or unknown names
    sweep_log = []
    if not args.no_sweep and not args.plants:
        cands = []
        for f in facs.values():
            if f["key"] in matched_keys or not f.get("vfc_docs"):
                continue
            unknown = f["name"].startswith("IDEM source ")
            if is_power(f) and not unknown:
                continue
            opens = [d for d in f["vfc_docs"] if d["ptype"] in OPEN_TYPES and d["date"] >= args.sweep_from
                     and d["size"] > 60_000 and not SKIP_NAME.search(d["file_name"])]
            if opens:
                cands.append((max(d["date"] for d in opens), unknown, f, rank_docs(opens)[0]))
        cands.sort(key=lambda c: (not c[1], "".join(chr(255 - ord(x)) for x in c[0])))
        for n, (_, unknown, f, d) in enumerate(cands[:args.sweep_read], 1):
            text = read_doc(vfc, out_dir, f, d, pages=args.pages, ocr=False, keep_pdf=False)
            why = sweep_keep(text)
            nm = name_from_text(text) if unknown else ""
            if nm:
                f["name"] = nm
            sweep_log.append({"facility": f["name"], "sid": f["sid"], "activity": d["activity"],
                              "document": d["name"], "url": d["url"], "kept": why})
            if why:
                f["hint"] = hint_of(text)
                f["found_by"].append(f"the sweep read {d['name']} and it {why}")
                f["docs"].append({**d, "how": "sweep"})
                power.append(f)
            if n % 25 == 0:
                log(f"  sweep read {n} sources")
        log(f"sweep: {len(cands)} candidate sources, {len(sweep_log)} read, {sum(1 for s in sweep_log if s['kept'])} kept")

    unmatched = [f for f in power if f["key"] not in matched_keys]
    log(f"{len(facs)} facilities: {len(power)} power-like, {len(matched_keys)} matched, {len(unmatched)} unmatched")

    todo = [f for f in power if f["key"] in matched_keys] if args.plants else power
    for k, f in enumerate(todo, 1):
        have = {d["key"] for d in f["docs"]}
        for d in rank_docs(f.get("vfc_docs") or []):
            if d["key"] not in have:
                have.add(d["key"])
                f["docs"].append({**d, "how": "VFC"})
        f["docs"] = rank_docs(f["docs"])
        for n, d in enumerate(f["docs"]):
            if n >= args.docs_per_facility:
                d["state"] = "not read (cap)"
            elif "facts" not in d or d.get("how") == "sweep":
                read_doc(vfc, out_dir, f, d)
        log(f"({k}/{len(todo)}) {f['name']}: {min(len(f['docs']), args.docs_per_facility)} of {len(f['docs'])} documents read")

    with (out_dir / "harvest_log.jsonl").open("a", encoding="utf-8") as logf:
        for p in plants:
            write_index(out_dir / f"{p['id']}.md", p, matches[p["id"]])
            logf.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "plant": p["id"], "name": p["name"],
                                   "facilities": [{"name": f["name"], "key": f["key"], "how": how,
                                                   "docs": {d["name"]: d.get("state", "not read") for d in f["docs"]}}
                                                  for f, how in matches[p["id"]]]}) + "\n")

    L = ["# Indiana facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or "
         "another site, or not a power plant at all. Check engines or turbines of 50 MW or more in total "
         "(generating capacity only). Entries found by the sweep were read because their documents name a data "
         "center or list generators.", ""]
    for f in sorted(unmatched, key=lambda f: f["name"].lower()):
        L += fac_block(f) + [""]
    if not unmatched:
        L.append("None this run.")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# Sweep of open permits at names that do not look like power sites ({len(sweep_log)} read)", "",
         f"The newest application, draft and proposed permit documents since {args.sweep_from}, one document each "
         f"(first {args.pages} pages). Kept ones moved to _unmatched.md.", ""]
    L += [f"- {'KEPT, ' + s['kept'] + ': ' if s['kept'] else ''}{s['facility']} (source id {s['sid']}), "
          f"{s['activity']}, {s['document']}: {s['url']}" for s in sweep_log]
    (out_dir / "_sweep.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
             "vfc": {"permit_documents_since": args.since, "rows": len(recent)},
             "sources_list": len(xlsx and facs), "notices": len(notices),
             "plants": {p["id"]: {"name": p["name"], "facilities": [{"key": f["key"], "name": f["name"], "how": how}
                                                                    for f, how in matches[p["id"]]]} for p in plants},
             "unmatched": [f["key"] for f in unmatched],
             "facilities": {f["key"]: slim(f) for f in power},
             "vfc_errors": vfc.errors}
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv_dir / "facilities.json").write_text(json.dumps({
        "harvested": index["harvested"], "matches": index["plants"],
        "unmatched": [slim(f) for f in unmatched],
        "matched": [slim(f) for f in power if f["key"] in matched_keys]}, indent=1), encoding="utf-8")

    S = [f"# Indiana air permit harvest, {stamp}", "",
         f"Permitted sources list: {len(facs)} sources. VFC permit documents since {args.since}: {len(recent)}. Public "
         f"notices (air): {len(notices)}. Power-like: {len(power)}. Matched to GEM plants: {len(matched_keys)}. "
         f"Unmatched: {len(unmatched)}. Sweep: {len(sweep_log)} read, {sum(1 for s in sweep_log if s['kept'])} kept.", "",
         f"VFC calls: {vfc.calls}.", ""]
    if vfc.errors:
        S += ["VFC calls that failed after three tries (retry before concluding anything):", ""]
        S += [f"- {e}" for e in vfc.errors[:40]] + [""]
    S += ["## Matches per GEM plant", ""]
    for p in plants:
        ms = matches[p["id"]]
        S.append(f"- {p['name']} ({p['id']}): " + ("; ".join(f"{f['name']} ({f['key']}, {how})" for f, how in ms)
                                                   if ms else "no facility matched"))
    S += ["", "## Unmatched power-like facilities", ""]
    S += [f"- {f['name']} ({f['city'] or '?'}, {f['county'] or '?'} County; {f['source']})"
          for f in sorted(unmatched, key=lambda f: f["name"].lower())]
    (hv_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    log("done")


if __name__ == "__main__":
    main()
