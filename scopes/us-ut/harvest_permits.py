"""
Harvest Utah air permits before a research sweep.

Utah's Division of Air Quality (DAQ) keeps one public permit register at https://daqpermitting.utah.gov
(a Spring app, probed 2026-11-24 and 2026-12-01). Every tab is a table filled by one POST, so a script reads it
like a person would:

  1. GET the tab (AOsIssuedAll, AOsOutForCmt, NOI_Pub_H, OPS_Issued, OPS_OutForCmt, OPS_OutForEPA) with a cookie jar.
  2. Read the hidden `_csrf` value and the hidden `reportType` from the page.
  3. POST /ajax_report_data with reportType, startDate, endDate and _csrf and the header
     X-Requested-With: XMLHttpRequest. startDate and endDate are the page's own literal text including the
     double quotes ("07/01/1900"); an empty or unquoted date on a dated tab returns HTTP 500. The answer is
     {"data": [rows]}. The issued approval order tab held 931 rows (1.2 MB) on 2026-12-01.
  4. Each row has the issue date, site name with "(Site ID: nnnnn)", owner, address, county and `pdfInfo` with
     DocViewer?IntDocID=nnn links (the order, the project file, sometimes the compliance evaluation). A DocViewer
     link downloads the PDF with the same cookie jar (text layer, no sign-in). They are citable as they stand.

The register is the complete record for Utah: approval orders since July 2008, orders out for public comment,
notices of intent (a project the company has filed, before any order exists), operating permits and their
comment periods. The EPA RBLC and the county records are read elsewhere (coverage.json).

Output in scopes/us-ut/work/permits/ (what the sweep agents read): <GEM location id>.md and .json, _leads.md,
_owners.md, _unmatched.md (power-like names with no GEM match; data_center_fleets.py reads it), _notices.md,
_out_for_comment.md, _register_summary.md, index.json and the raw tab answers under raw/. Documents are saved
under docs/<site id>/ with a .txt copy. batches/us-ut/harvest/facilities.json (what build_state_brief.py --harvest
and data_center_fleets.py read) and harvest_summary.md.

    python scopes/us-ut/harvest_permits.py --batch batches/us-ut                 # everything
    python scopes/us-ut/harvest_permits.py --only L100001063347 --limit 3        # one plant, 3 documents
    python scopes/us-ut/harvest_permits.py --dry-run                             # tabs and matches, no documents
    python scopes/us-ut/harvest_permits.py --offline                             # saved sample answers (tests)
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

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, REPO, SIZE, clean_ws, harvest_out, log_download, norm_county, pick,  # noqa: E402
                         report_failure)

HOST = "https://daqpermitting.utah.gov"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
SCOPE = "us-ut"
# tab path, what a row means
TABS = [
    ("AOsIssuedAll", "approval order issued"),
    ("AOsOutForCmt", "approval order out for public comment"),
    ("NOI_Pub_H", "notice of intent received"),
    ("OPS_Issued", "operating permit issued"),
    ("OPS_OutForCmt", "operating permit out for public comment"),
    ("OPS_OutForEPA", "operating permit out for EPA review"),
]
NOI_START = '"01/01/2020"'

# Hand-checked site IDs and name patterns per GEM plant (plan, Known leads). A plant with no entry is matched by
# name words and county.
KNOWN = [
    {"plant": r"joule", "reg": ["16281", "16290", "16291", "16292", "16293", "16294"], "names": [r"joule"]},
    {"plant": r"mosida", "reg": ["16253"], "names": [r"mosida", r"quicksilver"]},
    {"plant": r"novva", "reg": ["16066"], "names": [r"novva"]},
    {"plant": r"gadsby", "reg": ["10355"], "names": [r"gadsby"]},
    {"plant": r"intermountain", "reg": ["10327"], "names": [r"intermountain (power|generat)", r"\bipa\b"]},
    {"plant": r"lake side", "reg": ["13031"], "names": [r"lake side", r"lakeside"]},
    {"plant": r"nebo", "reg": ["12825"], "names": [r"\bnebo\b"]},
    {"plant": r"currant creek", "reg": [], "names": [r"currant creek"]},
    {"plant": r"millard county peaking", "reg": [], "names": [r"millard county peak", r"(uamps|utah assoc).*(millard|fillmore|veyo)"]},
    {"plant": r"creekstone", "reg": [], "names": [r"creekstone", r"gigasite"]},
    {"plant": r"stratos", "reg": [], "names": [r"stratos", r"westgen", r"hansel valley"]},
    {"plant": r"red butte", "reg": [], "names": [r"red butte", r"brightnight"]},
    {"plant": r"fairfield", "reg": [], "names": [r"fairfield", r"enyo"]},
    {"plant": r"eagle mountain", "reg": [], "names": [r"will-?power", r"eagle mountain (power|generat)"]},
    {"plant": r"hunter", "reg": [], "names": [r"hunter (power|generat|plant)"]},
    {"plant": r"huntington", "reg": [], "names": [r"huntington (power|generat|plant)"]},
    {"plant": r"bonanza", "reg": [], "names": [r"bonanza (power|generat|plant)", r"deseret generation"]},
    {"plant": r"carbon power", "reg": [], "names": [r"carbon (power|generat|plant)"]},
    {"plant": r"sunnyside", "reg": [], "names": [r"sunnyside cogen", r"colmac"]},
    {"plant": r"utah smelter", "reg": [], "names": [r"kennecott.*(power|utah smelter)", r"utah smelter"]},
    {"plant": r"sevier", "reg": [], "names": [r"nevco", r"sevier (power|plant)"]},
    {"plant": r"green river", "reg": [], "names": [r"green river (power|plant|generat)"]},
]
# Leads from the plan: projects GEM lacks. reg lists the site IDs the plan found.
LEADS = [
    {"key": "west-valley", "name": "West Valley Generation Project (Utah Municipal Power Agency, 217 MW, EIA 55622)", "reg": ["12495"],
     "names": [r"west valley (generation|power)"]},
    {"key": "millcreek", "name": "Millcreek Power Generation (St George, 80 MW, EIA 56253)", "reg": [], "names": [r"millcreek power", r"st\.? george.*(power|energy)"]},
    {"key": "granite-fortress", "name": "Granite Fortress data center (Juab)", "reg": [], "names": [r"granite fortress"]},
    {"key": "nydig", "name": "NYDIG Duchesne data center power station", "reg": [], "names": [r"nydig"]},
    {"key": "running-foxes", "name": "Running Foxes Grand Central (Grand County)", "reg": [], "names": [r"running foxes", r"grand central"]},
    {"key": "qts", "name": "QTS Eagle Mountain data center", "reg": [], "names": [r"\bqts\b"]},
    {"key": "stadion", "name": "Stadion Eagle Mountain data center", "reg": [], "names": [r"stadion"]},
    {"key": "aligned", "name": "Aligned West Jordan data center", "reg": [], "names": [r"aligned"]},
    {"key": "databank", "name": "DataBank Bluffdale", "reg": [], "names": [r"databank"]},
    {"key": "nsa", "name": "NSA Utah Data Center (Bluffdale)", "reg": [], "names": [r"\bnsa\b", r"national security agency", r"utah data center"]},
    {"key": "atlas", "name": "Atlas Energy Solutions power plants (many sites, check county and size)", "reg": [], "names": [r"atlas energy"]},
    {"key": "veyo", "name": "UAMPS Veyo waste heat recovery (order 2026-10-22)", "reg": [], "names": [r"veyo waste", r"waste heat", r"\buamps\b", r"utah assoc\w* municipal"]},
    {"key": "ipp-renewed", "name": "Intermountain Power Project renewed gas units 3 and 4", "reg": ["10327"], "names": [r"intermountain (power|generat)"]},
    {"key": "pacificorp-cc", "name": "PacifiCorp combined cycle plans (Sierra Club CC2 525 and CC5 199 rows)", "reg": [], "names": [r"pacificorp", r"rocky mountain power"]},
]
OWNER_ALIASES = [
    (r"pacificorp|rocky mountain power", r"pacificorp|rocky mountain power", True),
    (r"utah associated municipal|uamps", r"utah associated municipal|uamps|utah municipal power", False),
    (r"intermountain power", r"intermountain", False),
    (r"deseret generation", r"deseret", False),
    (r"kennecott", r"kennecott", False),
    (r"provo", r"provo", False),
]
GENERIC = {"power", "station", "plant", "energy", "generating", "generation", "utah", "county", "data", "center", "project"}
POWER_NAME = re.compile(
    r"power|generat|energy|data ?cent|datacent|micro ?grid|turbine|engine|electric|cogen|peaking|hyperscal|bitcoin|crypto|"
    r"computing|compute|fuel cell|\bqts\b|aligned|novva|databank|stadion|nydig|joule|mosida|quicksilver|gigasite|stratos|"
    r"uamps|deseret|pacificorp|intermountain|creekstone|brightnight|westgen|will-?power|enyo", re.I)
POWER_DROP = re.compile(
    r"paper|ethanol|dairy|poultry|quarry|sand\b|gravel|asphalt|landfill|school|hospital|compressor station|plating|brewery|"
    r"hotel|church|clinic|nursing|bakery|packaging|plastics|meat|lumber|sawmill|crushing|concrete|printing|mill\b|"
    r"university|college|prison|correctional|cement|lime\b|steel|chemical|refiner|oil & gas|gas plant|gas processing|"
    r"material|panels|cabinet|casket|mulch|well pad|tank battery|pipeline", re.I)
SWEEP_DC = re.compile(r"data ?cent|datacent|hyperscal|cryptocurrenc|bitcoin|colocation|microgrid|power plant|generating", re.I)
SITE_ID = re.compile(r"\(Site ID:\s*(\d+)\)", re.I)
EQUIPMENT = re.compile(r"turbine|engine|rice\b|generat|boiler|combined cycle|simple cycle|peaking|diesel|reciprocating|genset|"
                       r"fuel cell|emergency|\bMW\b", re.I)
MAKER = re.compile(r"model\b|caterpillar|cat g|wartsila|w[äa]rtsil[äa]|jenbacher|general electric|\bGE\b|siemens|solar turbines|"
                   r"mitsubishi|cummins|rolls[- ]royce|mtu\b|kohler|generac|waukesha|pratt|ansaldo|baker hughes|hitachi|bloom|"
                   r"titan \d|taurus|mars \d|lm ?\d{4}|g3520|g3516|tm2500|7ea|7fa|7ha|6b\b", re.I)
PROJECT = re.compile(r"proposes|propose to|will consist|project (is|will|consists)|construction of|to construct|new (natural gas|electric|power|generat)|"
                     r"install(ation)? of|modification|approval order|re:", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
LOCATION = re.compile(r"latitude|longitude|\bUTM\b|located (at|in|on|near|approximately)|physical address|site address|county,? utah", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|limited to).{0,160}", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)\s*(ekW|kWe|kW|MWe|MW|hp)\b", re.I | re.S)
# Utah orders usually give engines as "sixty-nine (69) 3,392 hp natural gas-fired engines": the count comes first
# and the size second. The size is a mechanical rating; the electrical figure comes from the project file.
UNITS_HP = re.compile(r"\((\d{1,3})\)\s+([\d,]+(?:\.\d+)?)\s*(hp|kW|ekW|MW)\s+([A-Za-z\- ]{3,80}?(?:engines?|turbines?|generators?|boilers?|chillers?))", re.I)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|sixteen|twenty)\s+"
                   r"(?:[A-Za-z\-]+\s+){0,3}(engines?|turbines?|generators?|gensets?|units?)\b", re.I)
DAQE = re.compile(r"\bDAQE-[A-Z]{2}\d+-\d{2}\b")


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", str(text).lower()) if len(w) > 2} - GENERIC


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:60] or "x"


# ------------------------------------------------------------------ parsing ---

def parse_report(text):
    """The rows of an /ajax_report_data answer, [] when it is not the expected JSON."""
    try:
        d = json.loads(text)
    except (TypeError, ValueError):
        return []
    rows = d.get("data") if isinstance(d, dict) else d
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def hidden(page, name):
    """The value of a hidden input by id or name, HTML-unescaped (the date inputs carry &quot;)."""
    for pat in (rf'id="{name}"[^>]*value="([^"]*)"', rf'name="{name}"[^>]*value="([^"]*)"',
                rf'value="([^"]*)"[^>]*(?:id|name)="{name}"'):
        m = re.search(pat, page)
        if m:
            return html.unescape(m.group(1))
    return ""


def split_name(raw):
    """('Joule Capital Partners, LLC- Site #1 Data Center(Site ID: 16281)') -> (name, '16281')."""
    m = SITE_ID.search(raw or "")
    name = clean_ws(SITE_ID.sub("", raw or ""))
    return name, (m.group(1) if m else "")


def pdf_links(pdf_info):
    """[(label, IntDocID, absolute url)] from a row's pdfInfo anchors."""
    out = []
    for m in re.finditer(r"href='([^']*IntDocID=(\d+)[^']*)'[^>]*>([^<]*)<", pdf_info or ""):
        href = html.unescape(m.group(1))
        out.append((clean_ws(m.group(3)), m.group(2), href if href.startswith("http") else f"{HOST}/{href.lstrip('/')}"))
    return out


def clean_text(s):
    return clean_ws(re.sub(r"<[^>]+>", " ", html.unescape(s or "")))


def row_date(r):
    for k in ("aoIssuedDate", "opIssuedDate", "completedDate", "aoOutForPublicCommentStartDate", "opOutForPublicCommentStartDate",
              "opOutForEPACommentStartDate"):
        if r.get(k):
            return r[k]
    return ""


def new_fac(key, name, source):
    return {"key": key, "name": name, "source": source, "company": "", "county": "", "city": "", "address": "", "reg": "", "codes": [],
            "found_by": [], "permits": [], "docs": [], "hint": "", "links": [], "collection": "", "applications": [],
            "lat": None, "lon": None, "activities": [], "dc_row": False}


def fac_from_row(r, tab, meaning):
    """One register row as a facility with one permit step."""
    name, sid = split_name(r.get("masterAiName"))
    f = new_fac(sid or slug(name), name, "DAQ permit register")
    f.update(reg=sid, company=clean_ws(r.get("masterOrgName")), county=clean_ws(r.get("county")),
             city=clean_ws(str(r.get("physicalAddressMunicipality") or "").rstrip(", ")),
             address=clean_ws(", ".join(x for x in (clean_text(r.get(k)) for k in
                              ("physicalAddressLine1", "physicalAddressLine2", "physicalAddressLine3")) if x)),
             hint=clean_text(r.get("comments"))[:400])
    f["dc_row"] = bool(re.search(r"data ?cent|datacent", name, re.I))
    date = row_date(r)
    links = pdf_links(r.get("pdfInfo"))
    f["permits"].append({"number": "", "type": meaning, "status": meaning, "step": date,
                         "comment_ends": r.get("aoOutForPublicCommentEndDate") or r.get("opOutForPublicCommentEndDate") or ""})
    for label, doc_id, url in links:
        f["docs"].append({"number": doc_id, "name": label or "document", "type": label, "date": date, "url": url})
    f["links"].append({"kind": f"DAQ register tab {tab}", "number": "", "url": f"{HOST}/{tab}"})
    f["activities"].append(f"{date or 'date not shown'}: {meaning}")
    return f


def fac_text(f):
    return " | ".join(x for x in (f["name"], f["company"], f["county"], f.get("hint", "")) if x).lower()


def is_power(f):
    if f.get("dc_row"):
        return True
    if POWER_DROP.search(f["name"]) and not SWEEP_DC.search(f["name"]):
        return False
    return bool(POWER_NAME.search(f"{f['name']} {f['company']} {f.get('hint', '')[:200]}"))


def merge_into(facs, f):
    """Add a facility or fold it into the one with the same site ID (a site has several orders and steps)."""
    g = facs.get(f["key"])
    if g is None and not f["reg"]:
        # a tab row with no site ID folds into a site with the same name
        g = next((x for x in facs.values() if x["name"].strip().lower() == f["name"].strip().lower()), None)
    elif g is None:
        # a site ID arriving after a name-keyed row: take over that row
        old = next((k for k, x in facs.items() if not x["reg"] and x["name"].strip().lower() == f["name"].strip().lower()), None)
        if old:
            f2 = facs.pop(old)
            f2["key"], f2["reg"] = f["key"], f["reg"]
            facs[f["key"]] = f2
            g = f2
    if g is None:
        facs[f["key"]] = f
        return f
    for k in ("county", "city", "address", "company", "hint"):
        g[k] = g[k] or f[k]
    g["dc_row"] = g["dc_row"] or f["dc_row"]
    g["permits"] += [p for p in f["permits"] if p not in g["permits"]]
    g["docs"] += [d for d in f["docs"] if d["url"] not in {x["url"] for x in g["docs"]}]
    g["links"] += [x for x in f["links"] if x not in g["links"]]
    g["activities"] += [a for a in f["activities"] if a not in g["activities"]]
    return g


# ------------------------------------------------------------------ matching ---

def known_for(plant):
    n = plant["name"].lower()
    return next((k for k in KNOWN if re.search(k["plant"], n)), None)


def match(plant, facs):
    """[(facility, how)]: hand-checked site IDs and names first, then name words plus county for a plant with no entry."""
    k = known_for(plant)
    out = []
    for f in facs:
        t = fac_text(f)
        if k and f["reg"] and f["reg"] in k["reg"]:
            out.append((f, "checked by hand (site ID)"))
        elif k and any(re.search(p, t) for p in k["names"]):
            out.append((f, "matched by a hand-checked name, check it is this plant"))
        elif not k and plant["name_words"] and plant["name_words"] <= words(f["name"]) and is_power(f) \
                and (not plant["county"] or not f["county"] or norm_county(plant["county"]) == norm_county(f["county"])):
            out.append((f, "matched by name and county, check it is this plant"))
    return out


def match_lead(lead, facs):
    return [f for f in facs if (f["reg"] and f["reg"] in lead["reg"]) or any(re.search(p, fac_text(f)) for p in lead["names"])]


def owner_match(owner, f, counties):
    o = owner.lower()
    for own_re, fac_re, broad in OWNER_ALIASES:
        if re.search(own_re, o) and re.search(fac_re, f["name"].lower() + " " + f["company"].lower()):
            return not broad or not f["county"] or norm_county(f["county"]) in {norm_county(c) for c in counties}
    ow = words(owner)
    return bool(ow) and len(ow) <= 3 and ow <= words(f["name"] + " " + f["company"]) and any(len(w) >= 6 for w in ow)


# ------------------------------------------------------------------ network ---

class Net:
    """The register through one cookie-jar session. Offline, answers come from the fixture folder."""

    def __init__(self, out_dir, offline=None):
        self.offline = Path(offline) if offline else None
        self.raw = out_dir / "raw"
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.calls, self.errors = 0, []

    def tab(self, tab):
        """(rows, how) for one tab. GET for the cookie, _csrf and reportType, then the POST; three tries."""
        if self.offline:
            p = self.offline / f"{tab}.json"
            return (parse_report(p.read_text()) if p.exists() else []), "saved sample"
        url = f"{HOST}/{tab}"
        for attempt in range(3):
            try:
                self.calls += 1
                g = self.s.get(url, timeout=90)
                csrf, rtype = hidden(g.text, "_csrf"), hidden(g.text, "reportType")
                start, end = hidden(g.text, "startDate"), hidden(g.text, "endDate")
                if tab == "NOI_Pub_H":
                    start, end = NOI_START, f'"{dt.date.today():%m/%d/%Y}"'
                if g.status_code != 200 or not csrf or not rtype:
                    raise RuntimeError(f"GET {g.status_code}, csrf {'yes' if csrf else 'no'}, reportType {rtype or 'none'}")
                self.calls += 1
                p = self.s.post(f"{HOST}/ajax_report_data", data={"reportType": rtype, "startDate": start, "endDate": end, "_csrf": csrf},
                                headers={"X-Requested-With": "XMLHttpRequest", "Referer": url}, timeout=180)
                rows = parse_report(p.text)
                if p.status_code != 200:
                    raise RuntimeError(f"POST {p.status_code} (startDate {start!r})")
                self.raw.mkdir(parents=True, exist_ok=True)
                (self.raw / f"{tab}.json").write_text(p.text, encoding="utf-8")
                log_download(self.raw / f"{tab}.json", url, f"harvest_permits: POST /ajax_report_data {rtype}")
                return rows, f"POST /ajax_report_data reportType {rtype}, {len(rows)} rows"
            except (requests.RequestException, RuntimeError) as e:
                time.sleep(5 * (attempt + 1))
                err = str(e)
        self.errors.append(f"{tab}: {err}")
        report_failure(url, "error", err)
        return [], f"FAILED: {err}"

    def doc(self, url):
        """Response bytes for a DocViewer link, None when it is not a PDF."""
        if self.offline:
            return None
        try:
            self.calls += 1
            r = self.s.get(url, timeout=180)
        except requests.RequestException as e:
            self.errors.append(f"{url}: {e}")
            return None
        if r.status_code == 200 and r.content[:5] == b"%PDF-":
            return r.content
        self.errors.append(f"{url}: HTTP {r.status_code}, not a PDF")
        report_failure(url, r.status_code, "DocViewer did not return a PDF")
        return None


# ---------------------------------------------------------------- documents ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=180).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def unit_facts(text):
    """Engine and turbine groups with a per-unit electrical size, and the total."""
    flat = re.sub(r"\s+", " ", text)
    out = []
    for m in UNITS.finditer(flat):
        n, desc, size, unit = int(m.group(1)), clean_ws(m.group(2)), m.group(3).replace(",", ""), m.group(4).lower()
        try:
            v = float(size)
        except ValueError:
            continue
        if unit == "hp":
            continue
        mw = n * v / 1000 if unit in ("ekw", "kwe", "kw") else n * v
        line = f"{n} units, {desc[:110]}, {m.group(3)} {m.group(4)} each: about {mw:,.1f} MW in total"
        if line not in out:
            out.append(line)
    for m in UNITS_HP.finditer(flat):
        n, size, unit, desc = int(m.group(1)), m.group(2).replace(",", ""), m.group(3).lower(), clean_ws(m.group(4))
        try:
            v = float(size)
        except ValueError:
            continue
        if unit == "hp":
            line = (f"{n} units, {desc}, {m.group(2)} hp each: {n * v:,.0f} hp in total, about {n * v * 0.7457 / 1000:,.1f} MW of shaft power "
                    f"(a mechanical rating; the electrical figure is in the project file or the maker's sheet)")
        else:
            mw = n * v / 1000 if unit in ("ekw", "kw") else n * v
            line = f"{n} units, {desc}, {m.group(2)} {m.group(3)} each: about {mw:,.1f} MW in total"
        if line not in out:
            out.append(line)
    return out[:8]


def doc_facts(text):
    flat = re.sub(r"\s+", " ", text)
    return {"orders": sorted(set(DAQE.findall(text)))[:4], "project": pick(text, PROJECT, 6), "equipment": pick(text, EQUIPMENT, 10),
            "counts": [m.group(0) for m in COUNT.finditer(text)][:8], "units_total": unit_facts(text), "makers": pick(text, MAKER, 8),
            "sizes": pick(text, SIZE, 10), "fuel": pick(text, FUEL, 5), "limits": [clean_ws(m.group(0)) for m in LIMIT.finditer(flat)][:6],
            "location": pick(text, LOCATION, 6)}


def read_doc(net, out_dir, f, d):
    """Download one DocViewer PDF (kept on disk, reused next run), extract the text, keep the facts."""
    path = out_dir / "docs" / f["key"] / f"{slug(d['name'])}_{d['number']}.pdf"
    if path.exists():
        state = "saved (from an earlier run)"
    else:
        data = net.doc(d["url"])
        state = "downloaded" if data else "not downloaded"
        if data:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            log_download(path, d["url"], "harvest_permits: DocViewer")
    d["file"] = str(path.relative_to(REPO)) if path.exists() else ""
    text = pdf_text(path) if path.exists() else ""
    if text:
        path.with_suffix(".txt").write_text(text, encoding="utf-8")
        log_download(path.with_suffix(".txt"), d["url"], "harvest_permits: text copy")
    d["state"] = state if text.strip() or not d["file"] else state + ", no text layer (a scan; open the link)"
    d["facts"] = doc_facts(text) if text.strip() else {}


def rank_docs(docs):
    """Approval orders first, project files next, newest first."""
    return sorted(docs, key=lambda d: (not re.search(r"order|permit", d["name"], re.I), "".join(chr(255 - ord(c)) for c in (d.get("date") or "0"))))


# ------------------------------------------------------------------ outputs ---

def fac_block(f, how=None):
    where = ", ".join(x for x in (f["city"], f"{f['county']} County" if f["county"] else "") if x)
    L = [f"- {f['name']} ({where or 'place not shown'}; {f['source']}" + (f", site ID {f['reg']}" if f["reg"] else "") + ")"]
    if f["company"]:
        L.append(f"    - owner on the register: {f['company']}")
    if f["address"]:
        L.append(f"    - address: {f['address']}")
    if f.get("hint"):
        L.append(f"    - the record says: {f['hint'][:300]}")
    for p in f["permits"]:
        L.append(f"    - {p['type']}, {p['step'] or 'date not shown'}" + (f", comments end {p['comment_ends']}" if p["comment_ends"] else ""))
    for x in f["links"]:
        L.append(f"    - page: {x['kind']}: {x['url']}")
    for d in f["docs"]:
        L.append(f"    - document ({d.get('state', 'not read')}, {d['date'] or 'date not shown'}): {d['name']}: {d['url']}")
        fa = d.get("facts") or {}
        for key, label in (("orders", "order number"), ("project", "project"), ("equipment", "equipment"), ("counts", "count"),
                           ("units_total", "units and total"), ("makers", "maker or model"), ("sizes", "size"), ("fuel", "fuel"),
                           ("limits", "limit"), ("location", "site address or location")):
            for line in fa.get(key, []):
                L.append(f"        - {label}: {line}")
    if how:
        L.insert(0, f"Matched: {how}.")
    return L


def write_index(path, plant, matched, extra):
    L = [f"# Utah air permit files for {plant['name']} ({plant['id']})", "",
         "Source: the Division of Air Quality permit register at daqpermitting.utah.gov (approval orders, orders and operating permits out "
         "for comment, notices of intent). A DocViewer address needs no sign-in and is citable as it stands. The documents and their text are "
         "saved under work/permits/docs/.", "", f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(plant['statuses'])}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not matched:
        L += ["No register site matched this plant. That does not mean it has no permit: it may be filed under the owner, a contractor or "
              "another site name, or it may be a project with no filing yet. Check _unmatched.md, _owners.md and _leads.md in this folder, "
              "and search the register by the owner's name. Orders before July 2008 are not online.", ""]
    elif not any(f["docs"] for f, _ in matched):
        L += ["The matched sites have no documents online.", ""]
    for f, how in matched:
        L += fac_block(f, how) + [""]
    for e in extra:
        L += [e, ""]
    path.write_text("\n".join(L), encoding="utf-8")


def slim(f):
    return {"key": f["key"], "name": f["name"], "source": f["source"], "company": f["company"], "county": f["county"], "city": f["city"],
            "address": f["address"], "codes": f["codes"], "hint": f.get("hint", ""), "reg": f["reg"], "srn": f["reg"], "ai": f["reg"],
            "lat": f["lat"], "lon": f["lon"], "found_by": f["found_by"], "collection": f["collection"], "activities": f["activities"][:40],
            "links": f["links"], "permits": f["permits"], "applications": f["applications"], "dc_row": f["dc_row"],
            "docs": [{k: d[k] for k in ("number", "name", "type", "date", "url", "state", "file", "facts") if k in d} for d in f["docs"]]}


def load_plants(args=None, csv_path=None):
    """Utah plants in the scoped export plus the unfiltered export's coal and biomass sides."""
    frames = []
    for p in (csv_path or CSV, Path(CSV).parent / "gem_export_gogpt.csv"):
        if p and Path(p).exists():
            frames.append(pd.read_csv(p, low_memory=False, encoding="utf-8-sig"))
        if csv_path:
            break
    plants, seen = [], set()
    wanted = set(args.only.split(",")) if args is not None and getattr(args, "only", None) else None
    for df in frames:
        df = df[df["State/Province"] == "Utah"]
        for pid, rows in df.groupby("GEM location ID", sort=False):
            if pid in seen or (wanted is not None and pid not in wanted):
                continue
            seen.add(pid)
            r = rows.iloc[0]
            county = r.get("Local area (taluk, county)")
            owners = []
            for o in rows.get("Owner(s)", pd.Series(dtype=str)).dropna().astype(str):
                for part in o.split(";"):
                    nm = clean_ws(re.sub(r"\[.*?\]", "", part))
                    if nm and nm != "unknown" and nm not in owners:
                        owners.append(nm)
            plants.append({"id": pid, "name": r["Plant name"], "city": r.get("City") if isinstance(r.get("City"), str) else "",
                           "county": norm_county(county).title() if isinstance(county, str) else "",
                           "statuses": sorted(set(rows["Status"].astype(str))), "name_words": words(r["Plant name"]), "owners": owners})
    return plants


def write_aggregates(out_dir, hv_dir, plants, leads, matches, lead_hits, owner_hits, unmatched, power, matched_keys, tabs, net, stamp):
    hv_dir.mkdir(parents=True, exist_ok=True)
    L = ["# Utah leads: projects GEM lacks or knows under another name", "",
         "Each lead is searched by name in every register tab. No hit does not mean no permit: it may be filed under a developer, a contractor "
         "or an LLC; search the owner's name and check the county planning records.", ""]
    for ld in leads:
        hits = lead_hits[ld["key"]]
        L += [f"## {ld['name']}", ""] + ([x for f in hits for x in fac_block(f)] if hits else ["No register site matched."]) + [""]
    (out_dir / "_leads.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    L = ["# Register sites filed under an owner of a GEM Utah plant", "",
         "Matched by the owner's name (PacifiCorp only where the county agrees). A site here may be a plant GEM already has under another name, "
         "a unit GEM lacks, or an unrelated site.", ""]
    for o, hits in sorted(owner_hits.items()):
        L += [f"## {o}", ""] + [x for f in hits.values() for x in fac_block(f)] + [""]
    if not owner_hits:
        L.append("None this run.")
    (out_dir / "_owners.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    L = ["# Utah register sites that look like power or data center sites but match no GEM plant or lead", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a power "
         "plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only).", ""]
    for f in sorted(unmatched, key=lambda f: f["name"].lower()):
        L += fac_block(f) + [""]
    if not unmatched:
        L.append("None this run.")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    for fn, title, tab_names in (("_notices.md", "Notices of intent received", ["NOI_Pub_H"]),
                                 ("_out_for_comment.md", "Orders and operating permits out for public comment",
                                  ["AOsOutForCmt", "OPS_OutForCmt", "OPS_OutForEPA"])):
        L = [f"# {title}, read {stamp}", ""]
        for t in tab_names:
            for r in tabs.get(t, []):
                n, sid = split_name(r.get("masterAiName"))
                flag = " (power-like or data center)" if is_power({"name": n, "company": r.get("masterOrgName") or "", "hint": r.get("comments") or "", "dc_row": False}) else ""
                L.append(f"- {n}, site ID {sid or 'none'}, {row_date(r) or 'date not shown'}, {clean_ws(r.get('county'))} County, {t}{flag}: "
                         f"{clean_text(r.get('comments'))[:240]}")
        (out_dir / fn).write_text("\n".join(L) + "\n", encoding="utf-8")
    index = {"harvested": stamp, "tab_rows": {t: len(r) for t, r in tabs.items()},
             "plants": {p["id"]: {"name": p["name"], "facilities": [{"key": f["key"], "name": f["name"], "how": how} for f, how in matches[p["id"]]]}
                        for p in plants},
             "leads": {ld["key"]: [f["key"] for f in lead_hits[ld["key"]]] for ld in leads},
             "owners": {o: list(v) for o, v in owner_hits.items()}, "unmatched": [f["key"] for f in unmatched],
             "facilities": {f["key"]: slim(f) for f in power}, "errors": net.errors}
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv_dir / "facilities.json").write_text(json.dumps({
        "harvested": stamp, "matches": index["plants"], "leads": index["leads"], "owners": index["owners"],
        "unmatched": [slim(f) for f in unmatched], "matched": [slim(f) for f in power if f["key"] in matched_keys]}, indent=1), encoding="utf-8")
    S = [f"# Utah air permit harvest, {stamp}", "", "Rows per tab: " + ", ".join(f"{t} {len(r)}" for t, r in tabs.items()) + f". Power-like sites: {len(power)}. "
         f"Matched: {len(matched_keys)}. Unmatched: {len(unmatched)}. Calls: {net.calls}.", ""]
    if net.errors:
        S += ["Calls that failed (retry before concluding anything):", ""] + [f"- {e}" for e in net.errors[:40]] + [""]
    S += ["## Matches per GEM plant", ""]
    for p in plants:
        ms = matches[p["id"]]
        S.append(f"- {p['name']} ({p['id']}): " + ("; ".join(f"{f['name']} ({f['key']}, {how})" for f, how in ms) if ms else "no site matched"))
    S += ["", "## Leads", ""]
    for ld in leads:
        S.append(f"- {ld['name']}: " + ("; ".join(f"{f['name']} ({f['key']})" for f in lead_hits[ld['key']]) or "nothing matched"))
    S += ["", "## Unmatched power-like sites", ""] + [f"- {f['name']} ({f['county'] or '?'})" for f in sorted(unmatched, key=lambda f: f["name"].lower())]
    (hv_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")


def build_facilities(tabs):
    facs = {}
    meaning = dict(TABS)
    for tab, rows in tabs.items():
        for r in rows:
            merge_into(facs, fac_from_row(r, tab, meaning[tab]))
    return facs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch", default=str(REPO / "batches" / SCOPE))
    ap.add_argument("--only", help="comma list of GEM location ids")
    ap.add_argument("--limit", type=int, help="documents to read per site (default all orders, 2 project files per matched site)")
    ap.add_argument("--dry-run", action="store_true", help="read the tabs and match, download nothing")
    ap.add_argument("--offline", metavar="DIR", help="read saved tab answers (<tab>.json) from DIR")
    args = ap.parse_args()
    out_dir = harvest_out(SCOPE)
    hv_dir = Path(args.batch) / "harvest"
    net = Net(out_dir, args.offline)
    stamp = time.strftime("%Y-%m-%d %H:%M")
    tabs = {}
    for tab, _ in TABS:
        rows, how = net.tab(tab)
        tabs[tab] = rows
        log(f"{tab}: {how}")
    facs = build_facilities(tabs)
    plants = load_plants(args)
    flist = list(facs.values())
    matches = {p["id"]: match(p, flist) for p in plants}
    lead_hits = {ld["key"]: match_lead(ld, flist) for ld in LEADS}
    matched_keys = {f["key"] for ms in matches.values() for f, _ in ms} | {f["key"] for hs in lead_hits.values() for f in hs}
    owner_hits = {}
    for p in plants:
        for o in p["owners"]:
            for f in flist:
                if f["key"] not in matched_keys and owner_match(o, f, [x["county"] for x in plants if o in x["owners"]]):
                    owner_hits.setdefault(o, {})[f["key"]] = f
    power = [f for f in flist if is_power(f) or f["key"] in matched_keys]
    unmatched = [f for f in power if f["key"] not in matched_keys]
    if not args.dry_run:
        for f in power:
            docs = rank_docs(f["docs"])
            n_order = 0
            for d in docs:
                is_order = bool(re.search(r"order|permit", d["name"], re.I))
                n_order += is_order
                if args.limit is not None and docs.index(d) >= args.limit:
                    break
                if not is_order and f["key"] not in matched_keys and not f["dc_row"]:
                    continue
                read_doc(net, out_dir, f, d)
    for p in plants:
        extra = [f"Same owner ({o}): {f['name']} ({f['county'] or 'county not shown'}), site ID {f['reg'] or 'not shown'}. See _owners.md."
                 for o, hs in owner_hits.items() if o in p["owners"] for f in hs.values()][:12]
        write_index(out_dir / f"{p['id']}.md", p, matches[p["id"]], extra)
        (out_dir / f"{p['id']}.json").write_text(json.dumps({"plant": p["name"], "facilities": [slim(f) | {"how": h} for f, h in matches[p["id"]]]},
                                                          indent=1), encoding="utf-8")
    write_aggregates(out_dir, hv_dir, plants, LEADS, matches, lead_hits, owner_hits, unmatched, power, matched_keys, tabs, net, stamp)
    log(f"done: {len(flist)} sites, {len(power)} power-like, {len(matched_keys)} matched, {len(unmatched)} unmatched, {len(net.errors)} errors")


if __name__ == "__main__":
    main()
