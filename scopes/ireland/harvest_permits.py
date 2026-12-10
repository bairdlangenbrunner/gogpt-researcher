"""
Harvest Irish permit and planning records for every GEM plant in Ireland before a research sweep.

Three public sources, each scripted (none is a form a person has to click):

  1. EPA licence register (LEAP, leap.epa.ie). The page is a JavaScript app over an open JSON
     service, https://data.epa.ie/leap/api/v1 (found in the app's script file). The script pulls
     the WHOLE "Energy" sector list (every Industrial Emissions, IPC and IPPC licence for
     combustion plants over 50 MW thermal: power stations, peakers and data center generator
     fleets), reads each licence's site address and its document list, and matches the licences
     to GEM plants by plant name, site address and owner. It also searches the register by each
     plant's name words, to catch a licence filed under another sector.
  2. An Coimisiun Pleanala (pleanala.ie). The case search is a plain GET,
     /en-ie/cases?address=...&description=...&parties=... (one hit redirects to the case page).
     Each plant is searched by townland and name words in the address and the description, and
     by owner in the parties. A national sweep of power wording is saved once.
  3. The national planning application map (Department of Housing, ArcGIS service
     IrishPlanningApplications, layer 0). Queried for applications within 1.5 km of each plant
     that mention power plant wording, and by townland, name and applicant. A national sweep of
     strong wording is saved once.

Output (scopes/ireland/work/permits/, never committed):
  <plant_id>.md                       one index per GEM plant: each record with link, date, applicant,
                                      what it is and its document links; key licence decisions and
                                      Pleanala orders are read and their output lines quoted
  _epa_energy_licences.md / .json     EVERY Energy-sector licence, with the GEM plant it matches
  _unmatched.md                       Energy licences matching no GEM plant (data centers, peakers)
  _county.md                          Energy licences that match a GEM plant (same list format)
  _pleanala_power_cases.md / .json    national sweep of Pleanala cases with power wording
  _planning_power_applications.md/.json  national sweep of planning applications with power wording
  harvest_log.jsonl, harvest_summary.md

_unmatched.md and _county.md use the line format scripts/data_center_fleets.py already reads
("- Name (town, county; licence number): link link ..."), so
`python data_center_fleets.py --country Ireland` runs on this output.

Usage (from scripts/):
    python ../scopes/ireland/harvest_permits.py --scope ireland
    python ../scopes/ireland/harvest_permits.py --scope ireland --plants L100000102837,L100000400322
    python ../scopes/ireland/harvest_permits.py --scope ireland --redo --fresh    # rebuild everything, nothing from the fetch cache
    python ../scopes/ireland/harvest_permits.py --scope ireland --refresh-epa     # re-pull only the licence list
    python ../scopes/ireland/harvest_permits.py --scope ireland --search-only     # match report, writes no plant index

Reruns are cheap: a plant whose index exists is skipped unless --redo, and the Energy licence
list and the two national sweeps are reused when their files exist. Every request goes through
fetch.py (cache, impersonation, Wayback) and is spaced out. Nothing here stages a record: the
files are reading material, and the usual verification still applies.
"""
import argparse
import json
import math
import os
import re
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote, urlencode

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, clean, get, harvest_out, pick, wayback_url  # noqa: E402

EPA = "https://data.epa.ie/leap/api/v1"
PLEANALA = "https://www.pleanala.ie"
ARCGIS = ("https://services.arcgis.com/NzlPQPKn5QF9v2US/arcgis/rest/services/"
          "IrishPlanningApplications/FeatureServer/0/query")
COUNTRY = "Ireland"

GAP = {"data.epa.ie": 0.4, "leap.epa.ie": 1.0, "www.pleanala.ie": 1.2, "services.arcgis.com": 1.0}
_last = {}

# Words that name no place: dropped from a plant name before it is used as a search or match word.
NOISE = {"power", "station", "plant", "energy", "data", "centre", "center", "centres", "flexgen", "flex",
         "peaker", "peaking", "generating", "limited", "ltd", "ireland", "irish", "generation", "thermal",
         "group", "company", "holdings", "services", "the", "and", "of", "chp", "cogeneration", "gas",
         "turbine", "engine", "combined", "cycle", "project", "plc", "business", "park", "industrial",
         "estate", "dublin", "cork", "galway", "kerry", "clare", "mayo", "meath", "kildare", "offaly",
         "wicklow", "louth", "wexford", "westmeath", "longford", "roscommon", "tipperary", "limerick",
         "great", "north", "south", "east", "west", "new", "old", "county", "campus", "powerplant"}
OWNER_NOISE = NOISE | {"developments", "operations", "electricity", "supply", "board", "inc", "corp", "llc",
                       "international", "holdings", "investments"}
ALIAS = {"electricity supply board": "esb", "bord gais": "bord gais", "bord gais energy": "bord gais"}
DC_WORDS = re.compile(r"data|digital|\bdc\b|amazon|microsoft|google|equinix|echelon|edgeconnex|vantage|"
                      r"cyrusone|digital realty|crag|k2 strategic|runways|sdc-en|pure dc|stack|ark ", re.I)
POWER_RX = re.compile(r"power|generat|turbine|\bgas\b|energy|electric|peak|ocgt|ccgt|data ?cent|battery|"
                      r"\bchp\b|combined|engine|flexgen|\blng\b|substation|\bgrid\b|standby|emergency", re.I)
# strong wording for the national sweeps
SWEEP_PHRASES = ["gas turbine", "power station", "generating station", "peaking", "open cycle",
                 "combined cycle", "gas fired", "gas-fired", "OCGT", "CCGT", "gas engine", "power plant",
                 "emergency generator", "standby generator", "back-up generator", "backup generator",
                 "energy centre", "data centre", "data center", "LNG", "flexgen", "flexible generation",
                 "electricity generation", "temporary emergency generation"]
DOC_RANK = [re.compile(r"final decision|final determination|^licen[cs]e", re.I),
            re.compile(r"proposed decision|proposed determination", re.I),
            re.compile(r"decision|determination", re.I),
            re.compile(r"inspector", re.I),
            re.compile(r"LCP|large combustion|plant information|emission point|combustion", re.I),
            re.compile(r"application|eiar|environmental impact|technical amendment|review|non-technical", re.I)]
CAP_RX = re.compile(r"\d[\d,.]*\s*(MWth|MWe|MW|MWt|MW\(th\)|kWe|kW|MVA|megawatt)", re.I)

START = time.time()


def log(msg):
    print(f"[harvest] {msg}", file=sys.stderr, flush=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", s.lower())).strip()


def polite(url):
    host = re.sub(r"^https?://([^/]+).*$", r"\1", url)
    gap = GAP.get(host, 0.5)
    wait = gap - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()


def fetch(url, timeout=120):
    polite(url)
    return get(url, timeout=timeout)


def jget(url):
    """JSON from a service through fetch.py. Returns (data or None, note)."""
    page = fetch(url)
    if page.status != "200":
        return None, f"HTTP {page.status}"
    try:
        return json.loads(page.text), ""
    except ValueError:
        return None, "reply is not JSON"


def iso(s):
    return str(s or "")[:10]


def km(lat1, lon1, lat2, lon2):
    p = math.pi / 180
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(a))


# ------------------------------------------------------------------ plants

def tokens_of(text, noise=NOISE):
    out = []
    for w in norm(text).split():
        if len(w) >= 4 and w not in noise and not w.isdigit() and w not in out:
            out.append(w)
    return out


def load_plants(wanted=None):
    df = pd.read_csv(CSV, low_memory=False)
    df = df[df["Country/Area"].astype(str).str.strip().str.lower() == COUNTRY.lower()]
    plants = []
    for pid, g in df.groupby("GEM location ID", sort=False):
        r = g.iloc[0]
        if wanted and pid not in wanted:
            continue
        names = [r["Plant name"]]
        for col in ("Other Name(s)", "Plant Name in Local Language / Script"):
            if isinstance(r.get(col), str):
                names += [x.strip() for x in re.split(r"[,;]", r[col]) if x.strip()]
        city = r.get("City") if isinstance(r.get("City"), str) else ""
        city = re.sub(r"\(.*?\)", " ", city)
        owners = " ; ".join(str(x) for x in (r.get("Owner(s)"), r.get("Operator(s)")) if isinstance(x, str))
        owner_tokens = []
        for part in re.split(r"[;\[\]]", re.sub(r"\[[^\]]*\]", "", owners)):
            n = norm(part)
            for k, v in ALIAS.items():
                if k in n:
                    owner_tokens.append(v)
            owner_tokens += [t for t in tokens_of(n, OWNER_NOISE) if t not in owner_tokens]
        phrases = []
        for n in names + [city]:
            p = " ".join(w for w in norm(re.sub(r"(?i)power station|power plant|data cent(?:er|re)|power station", " ", n)).split()
                         if w not in ("power", "station", "plant", "flexgen", "the"))
            if len(p) >= 5 and p not in phrases and any(w not in NOISE for w in p.split()):
                phrases.append(p)
        place = []
        for n in names + [city]:
            for t in tokens_of(n):
                if t not in place:
                    place.append(t)
        plants.append({"id": pid, "name": r["Plant name"], "city": city.strip(),
                       "county": (str(r["Local area (taluk, county)"]).strip() if isinstance(r.get("Local area (taluk, county)"), str) else ""),
                       "region": str(r.get("Region") or "") if isinstance(r.get("Region"), str) else "",
                       "owners": re.sub(r"\s*\[[^\]]*\]", "", owners.split(" ; ")[0]) if owners else "",
                       "owner_tokens": owner_tokens, "place": place, "phrases": phrases,
                       "other_names": [n for n in names[1:]],
                       "lat": r.get("Latitude"), "lon": r.get("Longitude"),
                       "statuses": sorted(set(g["Status"].astype(str)))})
    return plants


# ------------------------------------------------------------------ EPA (LEAP)

def epa_list(params):
    """Every row of a licence list query, paged until the stated count is reached."""
    rows, page_no = [], 1
    while page_no < 40:
        data, note = jget(f"{EPA}/Licence/licencesearchlistfilters?" + urlencode({**params, "page": page_no, "per_page": 500}))
        if data is None:
            return rows, False, note
        rows += data.get("list") or []
        if len(rows) >= data.get("count", 0) or not data.get("list"):
            return rows, True, ""
        page_no += 1
    return rows, False, "too many pages"


def doc_rank(d):
    cls = f"{d.get('classification', '')} {d.get('filename', '')}"
    for i, rx in enumerate(DOC_RANK):
        if rx.search(cls):
            return i
    return 9


def build_epa(out_dir, refresh):
    path = out_dir / "_epa_energy_licences.json"
    if path.exists() and not refresh:
        return json.loads(path.read_text(encoding="utf-8"))
    rows, ok, note = epa_list({"sector_filter": "Energy"})
    log(f"EPA Energy list: {len(rows)} licence records ({'complete' if ok else note})")
    versions = []
    for n, r in enumerate(rows, 1):
        lid = r["licenceid"]
        full, _ = jget(f"{EPA}/Licence/fulllbyid?licence_id={lid}")
        full = full or {}
        docs, page_no, dok = [], 1, True
        while page_no < 10:
            d, dn = jget(f"{EPA}/Document/listbylicenceidfullfiltered?licence_id={lid}&page={page_no}&per_page=200")
            if d is None:
                dok = False
                break
            docs += d.get("list") or []
            if len(docs) >= d.get("count", 0) or not d.get("list"):
                break
            page_no += 1
        docs.sort(key=lambda x: (x.get("documentdate") or ""), reverse=True)
        addr = ", ".join(str(full.get(k)) for k in ("siteaddress1", "siteaddress2", "siteaddress3", "sitecity") if full.get(k))
        versions.append({
            "licenceid": lid, "number": r["authorisationnumber"], "profile": r["authorisationnumber"].split("-")[0],
            "name": r["authorisationname"], "organisation": r["organisation"], "type": r["authorisationtype"],
            "issued": iso(r["finalauthorisationissueddate"]), "county": r["county"], "status": r["status"],
            "sitename": full.get("sitename") or "", "site_address": addr or full.get("sitecomputedaddress") or "",
            "application_date": iso(full.get("authappdate")), "latest_decision_type": full.get("latestdecisiontype") or "",
            "latest_decision_link": full.get("latestdecisionlink") or "", "nace": full.get("sitenace") or "",
            "eiar_received": iso(full.get("eiareceiveddate")),
            "page": f"https://leap.epa.ie/licence-profile/{full.get('licenceprofileid') or ''}" if full.get("licenceprofileid") else "",
            "docs_complete": dok, "docs": [{"file": d.get("filename"), "url": d.get("url"), "date": iso(d.get("documentdate")),
                                            "classification": d.get("classification"), "sub": d.get("subclassification"),
                                            "by": d.get("createdby")} for d in docs]})
        if n % 20 == 0:
            log(f"  EPA licence details {n}/{len(rows)}")
    data = {"fetched": time.strftime("%Y-%m-%d %H:%M"), "source": f"{EPA}/Licence/licencesearchlistfilters?sector_filter=Energy",
            "list_complete": ok, "count": len(rows), "versions": versions}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return data


def profiles_of(epa):
    """Group licence versions by licence number stem (P1170), newest version first."""
    prof = {}
    for v in epa["versions"]:
        prof.setdefault(v["profile"], []).append(v)
    for vs in prof.values():
        vs.sort(key=lambda v: v["number"], reverse=True)
    return prof


GENERIC_OWNERS = {"esb", "sse", "bord gais", "energia", "viridian"}


def match_licences(plants, prof):
    """licence stem -> [(plant, score, why)]. Score 3+ is a match, 1 or 2 a possible match.
    A word of the plant's name in the licensee's name or site name scores 3 (the whole name 4);
    in the site address only 1 (2 for the whole name), because data centers share business parks.
    An owner word in the licensee's name scores 2 unless it is a utility name shared by many plants."""
    result = {p: [] for p in prof}
    for stem, vs in prof.items():
        name_text = norm(" ".join(f"{v['name']} {v['organisation']} {v['sitename']}" for v in vs))
        addr_text = norm(" ".join(v["site_address"] for v in vs))
        for pl in plants:
            score, why = 0, []
            for ph in pl["phrases"]:
                if re.search(rf"\b{re.escape(ph)}\b", name_text):
                    score += 4
                    why.append(f"name '{ph}' in the licensee or site name")
                    break
                if re.search(rf"\b{re.escape(ph)}\b", addr_text):
                    score += 2
                    why.append(f"name '{ph}' in the site address")
                    break
            hit_name = hit_addr = 0
            for t in pl["place"]:
                if t in pl["owner_tokens"]:
                    continue
                if re.search(rf"\b{re.escape(t)}\b", name_text):
                    hit_name += 1
                    why.append(f"word '{t}' in the licensee or site name")
                elif re.search(rf"\b{re.escape(t)}\b", addr_text):
                    hit_addr += 1
                    why.append(f"word '{t}' in the site address")
            if not any(w.startswith("name '") for w in why[:1]):
                score += (3 if hit_name else 0) + (1 if hit_addr else 0)
            else:
                score += 0
            owner_hit = [t for t in pl["owner_tokens"] if re.search(rf"\b{re.escape(t)}\b", name_text)]
            if owner_hit and owner_hit[0] not in GENERIC_OWNERS and score:
                score += 2
                why.append(f"owner '{owner_hit[0]}'")
            elif owner_hit and owner_hit[0] not in GENERIC_OWNERS:
                score += 2
                why.append(f"owner '{owner_hit[0]}' only")
            if score:
                result[stem].append((pl, score, "; ".join(why)))
    return result


def key_docs(v, limit=12):
    docs = [d for d in v["docs"] if doc_rank(d) < 9]
    docs.sort(key=lambda d: (doc_rank(d), d["date"] or ""), reverse=False)
    # newest first inside a rank
    by = sorted(docs, key=lambda d: (doc_rank(d), -int((d["date"] or "0000-00-00").replace("-", "") or 0)))
    return by[:limit]


def read_doc(url, chars=3000):
    """(status, first text, output lines). Whole fetch ladder, then a saved copy."""
    page = fetch(url, timeout=300)
    note = ""
    if page.status != "200" or not page.text.strip():
        snap = wayback_url(url)
        if snap:
            page = fetch(snap, timeout=300)
            note = f"saved copy {snap}"
    if page.status != "200" or not page.text.strip():
        return page.status, "", [], note
    text = page.text
    caps = pick(text, CAP_RX, 8, lo=15, hi=300)
    return "200", re.sub(r"\s+", " ", text[:chars]), caps, note


# ------------------------------------------------------------------ Pleanala

CARD = re.compile(r'<a href="/en-ie/case/(\d+)"[^>]*class="card-item.*?</a>', re.S)


def parse_cards(html_text):
    out = []
    for m in CARD.finditer(html_text):
        block = m.group(0)

        def field(label):
            x = re.search(rf"<em>{label}:?</em>\s*(.*?)</span>", block, re.S)
            return clean(x.group(1)) if x else ""
        meta = re.search(r'<span class="meta">(.*?)</span>', block, re.S)
        title = re.search(r'<span class="title">(.*?)</span>', block, re.S)
        parties = [clean(x) for x in re.findall(r"<li>(.*?)</li>", block, re.S)]
        out.append({"case": m.group(1), "type": clean(meta.group(1)) if meta else "",
                    "title": clean(title.group(1)) if title else "", "status": field("Status"),
                    "description": field("Description"), "lodged": field("Date lodged"), "parties": parties,
                    "url": f"{PLEANALA}/en-ie/case/{m.group(1)}"})
    return out


def parse_case(text, case):
    """Details of one case page."""
    t = clean(text[text.find("<main"):] if "<main" in text else text)
    t = t.split("Legend Live Case")[0]

    def between(a, b):
        x = re.search(rf"{a}\s+(.*?)\s+(?:{b})", t)
        return x.group(1).strip() if x else ""
    d = {"case": case, "url": f"{PLEANALA}/en-ie/case/{case}",
         "reference": between("Case reference:", "Planning Authority Case Reference:|Description"),
         "pa_ref": between("Planning Authority Case Reference:", "[A-Z][a-z]+ County|Description"),
         "description": between("Description", "Case type"), "type": between("Case type", "Decision|EIAR"),
         "decision": between("Decision", "Date signed|EIAR"), "signed": between("Date signed", "EIAR"),
         "address": between(r"Planning Authority Case Reference:\s*\S+", "Description")}
    hist = re.search(r"History\s+(.*?)\s+Documents", t)
    d["history"] = hist.group(1).strip() if hist else ""
    par = re.search(r"Parties\s+(.*?)\s+History", t)
    d["parties"] = par.group(1).strip() if par else ""
    d["docs"] = []
    for m in re.finditer(r'href="(/anbordpleanala/media/[^"]+)"[^>]*>(.*?)</a>', text, re.S):
        d["docs"].append({"url": PLEANALA + m.group(1), "label": clean(m.group(2))})
    return d


def pl_search(params):
    """Cards for one case-search query; one hit redirects to its case page."""
    url = f"{PLEANALA}/en-ie/cases?" + urlencode(params)
    page = fetch(url)
    if page.status != "200":
        return None, f"HTTP {page.status}"
    m = re.search(r"/en-ie/case/(\d+)", page.final_url or "")
    if m:
        d = parse_case(page.text, m.group(1))
        return [{"case": d["case"], "type": d["type"], "title": d["address"], "status": d["decision"],
                 "description": d["description"], "lodged": "", "parties": [d["parties"]], "url": d["url"]}], ""
    return parse_cards(page.text), ""


# ------------------------------------------------------------------ planning applications (ArcGIS)

FIELDS = ("PlanningAuthority,ApplicationNumber,DevelopmentDescription,DevelopmentAddress,ApplicationStatus,"
          "ApplicationType,ApplicantForename,ApplicantSurname,Decision,ReceivedDate,DecisionDate,GrantDate,"
          "AppealRefNumber,AppealDecision,LinkAppDetails")
KW = ["POWER", "GENERAT", "TURBINE", " GAS ", "ENERGY", "PEAK", "ENGINE", "DATA CENT", "DATA CENTER", "ELECTRICITY",
      "SUBSTATION", "STANDBY", "EMERGENCY", "BATTERY", "CHP", "BOILER", "FLEX"]


def like(field, words):
    return "(" + " OR ".join(f"UPPER({field}) LIKE '%{w.upper().replace(chr(39), chr(39) * 2)}%'" for w in words) + ")"


def arc_query(where, geom=None, limit=300):
    rows, offset = [], 0
    while len(rows) < limit:
        q = {"where": where, "outFields": FIELDS, "returnGeometry": "true", "outSR": 4326, "f": "json",
             "orderByFields": "ReceivedDate DESC", "resultOffset": offset, "resultRecordCount": 500}
        if geom:
            q.update({"geometry": f"{geom[1]},{geom[0]}", "geometryType": "esriGeometryPoint", "inSR": 4326,
                      "distance": geom[2], "units": "esriSRUnit_Meter", "spatialRel": "esriSpatialRelIntersects"})
        data, note = jget(ARCGIS + "?" + urlencode(q))
        if data is None or data.get("error"):
            return rows, False, note or str(data.get("error"))
        feats = data.get("features") or []
        for f in feats:
            a = f["attributes"]
            g = f.get("geometry") or {}
            rows.append({**a, "lat": g.get("y"), "lon": g.get("x")})
        if not data.get("exceededTransferLimit") or not feats:
            return rows, True, ""
        offset += len(feats)
    return rows[:limit], True, "limit reached"


def arc_union(conds, extra="", limit=300, keep=None):
    """One query per condition (the service times out on a long OR over the whole country), unioned.
    `extra` is ANDed to each; `keep` filters rows in Python."""
    out, seen, ok_all, notes = [], set(), True, []
    for c in conds:
        where = f"({c})" + (f" AND ({extra})" if extra else "")
        rows, ok, note = arc_query(where, limit=limit)
        if not ok:
            ok_all = False
            notes.append(f"{c[:70]}: {note}")
        for a in rows:
            k = (a["PlanningAuthority"], a["ApplicationNumber"])
            if k not in seen and (keep is None or keep(a)):
                seen.add(k)
                a["found_by"] = c
                out.append(a)
    return out, ok_all, "; ".join(notes)


def app_line(a):
    when = lambda ms: time.strftime("%Y-%m-%d", time.gmtime(ms / 1000)) if ms else ""
    applicant = " ".join(x for x in (a.get("ApplicantForename"), a.get("ApplicantSurname")) if x)
    link = a.get("LinkAppDetails") or ""
    desc = re.sub(r"\s+", " ", a.get("DevelopmentDescription") or "").strip()
    return (f"- {a['PlanningAuthority']} {a['ApplicationNumber']}, received {when(a.get('ReceivedDate'))}, "
            f"status {re.sub(chr(32) + '+', chr(32), (a.get('ApplicationStatus') or '-')).strip()}, decision {re.sub(chr(32) + '+', chr(32), (a.get('Decision') or '-')).strip()} {when(a.get('DecisionDate'))}. "
            f"Applicant: {applicant or '-'}. Site: {re.sub(chr(10), ' ', (a.get('DevelopmentAddress') or '')[:160])}. "
            f"What: {desc[:420]}" + (f" Link: {link}" if link else "")
            + (f" Appeal: {a['AppealRefNumber']} {a.get('AppealDecision') or ''}" if a.get("AppealRefNumber") else ""))


# ------------------------------------------------------------------ writers

def licence_block(vs, plant_note=""):
    v = vs[0]
    L = [f"- {v['name']} ({v['site_address'] or v['county']}; {v['number']}) {plant_note}".rstrip()]
    return L


def write_epa_outputs(out_dir, epa, prof, matches):
    stems = sorted(prof, key=lambda s: (prof[s][0]["name"].lower(), s))
    n_match = sum(1 for s in stems if any(x[1] >= 3 for x in matches[s]))
    n_poss = sum(1 for s in stems if matches[s] and not any(x[1] >= 3 for x in matches[s]))
    L = ["# EPA licence register: every Energy sector licence", "",
         f"Source: LEAP, the EPA licence register (https://leap.epa.ie/), through its public service {EPA}. "
         f"Pulled {epa['fetched']}. The list {'is complete' if epa['list_complete'] else 'MAY BE INCOMPLETE'}.",
         f"{epa['count']} licence records (each licence and each review is one record) for {len(stems)} licence numbers. "
         f"{n_match} licence numbers match a GEM plant, {n_poss} are possible matches (a name word or owner only in the address or licensee name), "
         f"{len(stems) - n_match - n_poss} match no GEM plant. \"Possible\" is a weak match: treat the licensee as one GEM may lack.", "",
         "Energy licences are Industrial Emissions, IPC and IPPC licences for combustion plants over 50 MW thermal, "
         "data center generator fleets included. Status Licensed is a licence in force; Applied is an application "
         "under decision; Replaced is an older version; Ceased (Never Commenced), Withdrawn and Surrendered are not operating. "
         "A GEM plant name in the last column is a match found by name, site address or owner, and needs a person's check.", "",
         "| Licence | Licensee | County | Status | Issued | Site | Documents | GEM plant |", "|---|---|---|---|---|---|---|---|"]
    for s in stems:
        vs = prof[s]
        v = vs[0]
        m = sorted(matches[s], key=lambda x: -x[1])
        mt = "; ".join(f"{p['name']} ({p['id']})" + ("" if sc >= 3 else " possible") for p, sc, _ in m[:3]) or "none"
        dc = " (data center name)" if DC_WORDS.search(v["name"]) else ""
        L.append(f"| [{v['number']}]({v['page']}) | {v['name']}{dc} | {v['county']} | {v['status']} | {v['issued']} | "
                 f"{(v['site_address'] or '')[:60]} | {len(v['docs'])} | {mt} |")
    (out_dir / "_epa_energy_licences.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    jd = dict(epa)
    jd["profiles"] = {s: {"latest": prof[s][0]["number"], "versions": [v["number"] for v in prof[s]],
                          "gem_matches": [{"plant_id": p["id"], "plant": p["name"], "score": sc, "why": why}
                                          for p, sc, why in matches[s]]} for s in stems}
    (out_dir / "_epa_energy_licences.json").write_text(json.dumps(jd, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    def list_file(name, title, intro, keep):
        T = [f"# {title}", "", intro, ""]
        for s in stems:
            if not keep(matches[s]):
                continue
            vs = prof[s]
            v = vs[0]
            town = v["site_address"] or v["county"]
            urls = []
            for d in key_docs(v, 8):
                if d["url"] and d["url"] not in urls:
                    urls.append(d["url"])
            note = ""
            if matches[s]:
                note = " GEM: " + "; ".join(p["name"] for p, _, _ in sorted(matches[s], key=lambda x: -x[1])[:2]) + "."
            T.append(f"- {v['name']} ({town}, {v['county']}; licence {v['number']}, {v['status']}, issued {v['issued'] or 'not yet'}):"
                     f" {v['page']} " + " ".join(urls) + note)
            T.append("")
        (out_dir / name).write_text("\n".join(T) + "\n", encoding="utf-8")
    list_file("_unmatched.md", "Energy licences that match no GEM plant",
              "From the EPA Energy list. Each licensee below has no GEM plant by name, site address or owner. "
              "Most are data center generator fleets and peaking plants. A line ending GEM: ... is only a weak match. "
              "Links are the licence's key documents (decision, inspector's report, application).",
              lambda m: not any(x[1] >= 3 for x in m))
    list_file("_county.md", "Energy licences that match a GEM plant",
              "Same list format as _unmatched.md, so data_center_fleets.py reads the generator fleets of "
              "data centers GEM already has.", lambda m: any(x[1] >= 3 for x in m))
    return stems, n_match, n_poss


# ------------------------------------------------------------------ per plant

def plant_index(plant, prof, matches, args, state):
    path = state["out"] / f"{plant['id']}.md"
    notes, complete = [], True
    L = [f"# Irish permit and planning records for {plant['name']} ({plant['id']})", "",
         "Sources: the EPA licence register (leap.epa.ie), An Coimisiun Pleanala (pleanala.ie) and the national "
         "planning application map (Department of Housing). Every page and document read is in the fetch cache, so "
         "`python scripts/fetch.py <url> --text` and `url_verifier.py` read it at once. Nothing here is a citation until "
         "it passes the verifier.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}",
         f"GEM: {plant['city'] or '-'}, {plant['county'] or 'county not in GEM'} ({plant['region'] or '-'}); owner {plant['owners'] or '-'}; "
         f"status {', '.join(plant['statuses'])}; point {plant['lat']}, {plant['lon']}",
         f"Search words: {', '.join(plant['place'][:6]) or '-'}; owner words: {', '.join(plant['owner_tokens'][:4]) or '-'}", ""]
    counts = {"epa": 0, "other_epa": 0, "pleanala": 0, "planning": 0}

    # 1. EPA licences matched from the Energy list
    L += ["## EPA licences (Energy sector list)", ""]
    mine = [(s, sc, why) for s, ms in matches.items() for p, sc, why in ms if p["id"] == plant["id"]]
    mine.sort(key=lambda x: (-x[1], x[0]))
    if not mine:
        L += ["No Energy licence matched this plant by name, site address or owner. A plant that burns gas "
              "under 50 MW thermal needs no EPA licence.", ""]
    for stem, sc, why in mine:
        vs = prof[stem]
        v = vs[0]
        counts["epa"] += 1
        L += [f"### {v['name']}, licence {v['number']} ({'match' if sc >= 3 else 'possible match only'}: {why})", "",
              f"Register page: {v['page']}",
              f"Type: {v['type']}. Status: {v['status']}. Issued: {v['issued'] or 'not yet issued'}. Application date: "
              f"{v['application_date'] or '-'}. County: {v['county']}. Site: {v['site_address'] or '-'}",
              f"Versions: " + ", ".join(f"{x['number']} ({x['status']}, {x['issued'] or 'no issue date'})" for x in vs), ""]
        if len(mine) > 1 and sc < 2:
            L += ["Check before use: weak match (a shared word or owner), the licence may belong to another site.", ""]
        kd = key_docs(v, 12)
        if kd:
            L += [f"Documents ({len(v['docs'])} on file for this version; key ones):", ""]
            for d in kd:
                L.append(f"- {d['date'] or 'undated'} {d['classification']}: {d['file']}: {d['url']}")
            L.append("")
        if not args.no_docs and kd:
            dec = kd[0]
            status, text, caps, note = read_doc(dec["url"])
            L.append(f"Read: {dec['file']} ({dec['classification']}): " + (f"HTTP {status}" if status != "200" else "loaded") +
                     (f", {note}" if note else ""))
            if text:
                L += ["", "> First page text: " + text[:1500], ""]
            for c in caps:
                L.append(f"    - states: {c}")
            L.append("")
    # 1b. same-name search across every sector
    other = []
    for t in plant["place"][:2]:
        rows, ok, note = epa_list({"search_term": t})
        if not ok:
            complete = False
            notes.append(f"EPA name search {t!r}: {note}")
        for r in rows:
            if r["sector"] != "Energy" and re.search(r"Emissions|Pollution", r["authorisationtype"]) \
                    and r["authorisationnumber"] not in [o["authorisationnumber"] for o in other]:
                other.append(r)
    if other:
        L += ["### Industrial emissions or IPC licences in another sector that name this plant", ""]
        for r in other[:10]:
            counts["other_epa"] += 1
            L.append(f"- {r['authorisationnumber']} {r['authorisationname']} ({r['sector']}, {r['county']}, {r['status']}, "
                     f"{iso(r['finalauthorisationissueddate'])}): https://leap.epa.ie/ (search the licence number)")
        L.append("")

    # 2. Pleanala
    L += ["## An Coimisiun Pleanala cases", ""]
    seen, cases = {}, []
    queries = []
    for t in plant["place"][:3]:
        queries += [("address", t), ("description", t)]
    for ph in plant["phrases"][:2]:
        if " " in ph:
            queries.append(("description", ph))
    for t in plant["owner_tokens"][:1]:
        if t not in ("esb",):
            queries.append(("parties", t))
    for field, term in queries:
        cards, note = pl_search({field: term})
        if cards is None:
            complete = False
            notes.append(f"Pleanala {field}={term!r}: {note}")
            continue
        for c in cards:
            text = norm(f"{c['title']} {c['description']} {' '.join(c['parties'])}")
            place_hit = any(re.search(rf"\b{re.escape(t)}\b", text) for t in plant["place"])
            ok = POWER_RX.search(f"{c['title']} {c['description']} {c['type']}") and (
                field in ("address", "description") or place_hit)
            if field == "description" and not place_hit and field != "address":
                ok = ok and True
            if ok and c["case"] not in seen:
                seen[c["case"]] = c
                c["found_by"] = f"{field}={term}"
                cases.append(c)
    cases.sort(key=lambda c: c["case"], reverse=True)
    if not cases:
        L += ["No case with power plant wording matched this plant's townland, name or owner.", ""]
    read_orders = 0
    for c in cases[:12]:
        counts["pleanala"] += 1
        page = fetch(c["url"])
        d = parse_case(page.text, c["case"]) if page.status == "200" else {}
        L += [f"### Case {c['case']}: {c['type'] or d.get('type', '')} ({c['found_by']})", "", f"Case page: {c['url']}",
              f"Site: {c['title'] or d.get('address', '')}", f"Description: {c['description'] or d.get('description', '')}",
              f"Status: {c['status'] or d.get('decision', '')}. Lodged: {c['lodged'] or '-'}. Decision signed: {d.get('signed') or '-'}",
              f"Parties: {', '.join(c['parties'])[:300] or d.get('parties', '-')[:300]}"]
        if d.get("history"):
            L.append(f"History: {d['history'][:300]}")
        docs = d.get("docs") or []
        if docs:
            L += ["Documents:"] + [f"- {x['label'][:60]}: {x['url']}" for x in docs[:8]]
            order = next((x for x in docs if "/orders/" in x["url"]), None)
            if order and read_orders < 3 and not args.no_docs:
                read_orders += 1
                status, text, caps, note = read_doc(order["url"], 2500)
                L.append(f"Read the board order ({'loaded' if status == '200' else 'HTTP ' + status}):")
                if text:
                    L.append("> " + text[:1200])
                L += [f"    - states: {x}" for x in caps]
        L.append("")

    # 3. planning applications
    L += ["## Local authority planning applications (national map service)", ""]
    apps, seen_app = [], set()
    where_kw = like("DevelopmentDescription", KW)
    if plant["lat"] == plant["lat"] and plant["lat"] is not None:
        rows, ok, note = arc_query(where_kw, geom=(float(plant["lat"]), float(plant["lon"]), 1500), limit=150)
        if not ok:
            complete = False
            notes.append(f"planning map (near the point): {note}")
        for a in rows:
            a["found_by"] = "within 1.5 km"
            if (a["PlanningAuthority"], a["ApplicationNumber"]) not in seen_app:
                seen_app.add((a["PlanningAuthority"], a["ApplicationNumber"]))
                apps.append(a)
    words = plant["place"][:3] + [t for t in plant["owner_tokens"][:1] if t != "esb"]
    conds = [like("DevelopmentAddress", [w]) for w in words] + [like("DevelopmentDescription", [w]) for w in words]
    conds += [like("ApplicantSurname", [t]) for t in plant["owner_tokens"][:2] if t not in ("esb",)]
    if conds:
        def keep(a):
            text = norm(f"{a.get('DevelopmentAddress') or ''} {a.get('DevelopmentDescription') or ''} {a.get('ApplicantSurname') or ''}")
            return (bool(POWER_RX.search(f"{a.get('DevelopmentDescription') or ''} {a.get('ApplicantSurname') or ''}"))
                    and any(re.search(rf"\b{re.escape(w)}\b", text) for w in words + plant["owner_tokens"][:2]))
        rows, ok, note = arc_union(conds, limit=500, keep=keep)
        if not ok:
            complete = False
            notes.append(f"planning map (by name): {note}")
        for a in rows:
            a["found_by"] = "name, townland or applicant"
            if (a["PlanningAuthority"], a["ApplicationNumber"]) not in seen_app:
                seen_app.add((a["PlanningAuthority"], a["ApplicationNumber"]))
                apps.append(a)
    # near apps first (distance), then the rest
    for a in apps:
        a["km"] = (round(km(float(plant["lat"]), float(plant["lon"]), a["lat"], a["lon"]), 2)
                   if a.get("lat") and plant["lat"] == plant["lat"] else None)
    apps.sort(key=lambda a: (a.get("ReceivedDate") or 0), reverse=True)
    counts["planning"] = len(apps)
    if not apps:
        L += ["No application with power plant wording within 1.5 km or by the plant's townland, name or applicant.", ""]
    else:
        L += [f"{len(apps)} applications ({'newest 40 shown' if len(apps) > 40 else 'all shown'}). Wording filter: power, "
              "generator, turbine, gas, energy, peaking, engine, data centre, standby, emergency, battery, boiler.", ""]
        for a in apps[:40]:
            L.append(app_line(a) + (f" Distance: {a['km']} km." if a.get("km") is not None else "") + f" [{a['found_by']}]")
        L.append("")
    if notes or not complete:
        L += ["## Incomplete", ""] + [f"- {n}" for n in notes] + [
            "One or more searches did not finish. A missing record here does not mean the source has none.", ""]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return counts, complete, notes


# ------------------------------------------------------------------ national sweeps

def pleanala_sweep(out_dir, plants):
    path = out_dir / "_pleanala_power_cases.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    cases, notes = {}, []
    for ph in SWEEP_PHRASES:
        cards, note = pl_search({"description": ph})
        if cards is None:
            notes.append(f"{ph}: {note}")
            continue
        for c in cards:
            c.setdefault("terms", [])
            c = cases.setdefault(c["case"], c)
            c["terms"].append(ph)
        log(f"  Pleanala sweep {ph!r}: {len(cards)} cases")
    for c in cases.values():
        text = norm(f"{c['title']} {c['description']} {' '.join(c['parties'])}")
        c["gem_plants"] = [p["id"] for p in plants if any(re.search(rf"\b{re.escape(t)}\b", text) for t in p["place"])]
    data = {"fetched": time.strftime("%Y-%m-%d %H:%M"), "incomplete": notes, "cases": sorted(cases.values(), key=lambda c: c["case"], reverse=True)}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    L = ["# An Coimisiun Pleanala: cases with power wording in the description (national sweep)", "",
         f"Fetched {data['fetched']}. Search terms: {', '.join(SWEEP_PHRASES)}. {len(cases)} cases. The case search "
         "matches the description text only; a case filed under a company's own project name may not appear. "
         "GEM column: plants whose townland or name appears in the case text.", ""]
    if notes:
        L += ["Incomplete: " + "; ".join(notes), ""]
    for c in data["cases"]:
        g = ", ".join(c["gem_plants"])
        L.append(f"- {c['case']} {c['type']}: {c['title'][:110]}. {c['description'][:230]} Parties: "
                 f"{'; '.join(c['parties'])[:120]}. Lodged {c['lodged'] or '-'}. {c['status']}. {c['url']}"
                 + (f" GEM: {g}" if g else ""))
    (out_dir / "_pleanala_power_cases.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return data


def planning_sweep(out_dir, plants):
    path = out_dir / "_planning_power_applications.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    strong = ["GAS TURBINE", "POWER STATION", "GENERATING STATION", "PEAKING", "OPEN CYCLE", "COMBINED CYCLE",
              "GAS FIRED", "GAS-FIRED", "OCGT", "CCGT", "GAS ENGINE", "POWER PLANT", "FLEXGEN", "FLEXIBLE GENERATION"]
    conds = [like("DevelopmentDescription", [w]) for w in strong]
    conds += [like("DevelopmentDescription", ["DATA CENT"]) + " AND " + like("DevelopmentDescription", [g])
              for g in ("GENERATOR", "GENERATION", "POWER PLANT", "GAS", "ENERGY CENTRE")]
    conds += [like("DevelopmentDescription", ["DATA CENTER"]) + " AND " + like("DevelopmentDescription", [g])
              for g in ("GENERATOR", "GENERATION", "POWER PLANT", "GAS", "ENERGY CENTRE")]
    where = " || ".join(conds)
    rows, ok, note = arc_union(conds, limit=3000)
    rows.sort(key=lambda a: a.get("ReceivedDate") or 0, reverse=True)
    log(f"  planning sweep: {len(rows)} applications ({'complete' if ok else note})")
    for a in rows:
        a["gem_plants"] = []
        if a.get("lat") and a.get("lon"):
            for p in plants:
                if p["lat"] == p["lat"] and p["lat"] is not None and km(float(p["lat"]), float(p["lon"]), a["lat"], a["lon"]) <= 2.0:
                    a["gem_plants"].append(p["id"])
    data = {"fetched": time.strftime("%Y-%m-%d %H:%M"), "complete": ok, "note": note, "where": where, "applications": rows}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    L = ["# Planning applications with strong power plant wording (national sweep)", "",
         f"Fetched {data['fetched']} from the Department of Housing planning application service. {len(rows)} applications "
         f"({'complete' if ok else 'INCOMPLETE: ' + note}), newest first. Wording: {', '.join(w.lower() for w in strong)}, "
         "or data centre with generator, generation, power plant, gas or energy centre. GEM column: plant within 2 km.", ""]
    for a in rows:
        L.append(app_line(a) + (f" GEM within 2 km: {', '.join(a['gem_plants'])}" if a["gem_plants"] else ""))
    (out_dir / "_planning_power_applications.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return data


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scope", required=True, help="batch folder name, ireland")
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every Irish plant)")
    ap.add_argument("--all-plants", action="store_true", help="accepted for the shared CLI; every plant is always harvested")
    ap.add_argument("--redo", action="store_true", help="rebuild the plant indexes (and the lists built from the saved licence list)")
    ap.add_argument("--fresh", action="store_true", help="with --redo: ignore fetch.py's disk cache too (every page downloaded again)")
    ap.add_argument("--refresh-epa", action="store_true", help="pull the Energy licence list again")
    ap.add_argument("--search-only", action="store_true", help="refresh the licence list and print each plant's licence matches only")
    ap.add_argument("--no-docs", action="store_true", help="do not download licence or order PDFs")
    ap.add_argument("--skip-sweeps", action="store_true", help="skip the two national sweeps")
    args = ap.parse_args()

    if args.fresh:
        os.environ["GEM_FETCH_NO_CACHE"] = "1"
    out_dir = harvest_out(args.scope)
    plants_all = load_plants()
    wanted = set(args.plants.split(",")) if args.plants else None
    plants = [p for p in plants_all if not wanted or p["id"] in wanted]
    log(f"{len(plants)} Irish plants to harvest into {out_dir}")

    epa = build_epa(out_dir, args.refresh_epa)
    prof = profiles_of(epa)
    matches = match_licences(plants_all, prof)
    stems, n_match, n_poss = write_epa_outputs(out_dir, epa, prof, matches)
    log(f"EPA Energy list: {epa['count']} records, {len(stems)} licence numbers, {n_match} matched, {n_poss} possible, "
        f"{len(stems) - n_match - n_poss} unmatched")
    if args.search_only:
        for p in plants:
            hits = [f"{s}({sc})" for s, ms in matches.items() for q, sc, _ in ms if q["id"] == p["id"]]
            print(f"{p['id']}\t{p['name']}\t{' '.join(hits)}")
        return
    if not args.skip_sweeps:
        pleanala_sweep(out_dir, plants_all)
        planning_sweep(out_dir, plants_all)

    logf = (out_dir / "harvest_log.jsonl").open("a", encoding="utf-8")
    state = {"out": out_dir}
    rows = []
    for n, plant in enumerate(plants, 1):
        index = out_dir / f"{plant['id']}.md"
        if index.exists() and not args.redo:
            log(f"({n}/{len(plants)}) {plant['name']}: index exists, skipped")
            continue
        log(f"({n}/{len(plants)}) {plant['name']}")
        counts, complete, notes = plant_index(plant, prof, matches, args, state)
        log(f"    EPA {counts['epa']}, other-sector EPA {counts['other_epa']}, Pleanala {counts['pleanala']}, "
            f"planning applications {counts['planning']}{'' if complete else ' (INCOMPLETE)'}")
        rows.append((plant, counts, complete))
        logf.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "plant": plant["id"], "name": plant["name"],
                               "counts": counts, "complete": complete, "notes": notes}, ensure_ascii=False) + "\n")
        logf.flush()
    if rows:
        S = ["# Irish harvest summary", "", f"Run {time.strftime('%Y-%m-%d %H:%M')}.", "",
             "| Plant | EPA licences | Other-sector EPA | Pleanala cases | Planning applications | Complete |", "|---|---|---|---|---|---|"]
        for p, c, ok in rows:
            S.append(f"| {p['name']} ({p['id']}) | {c['epa']} | {c['other_epa']} | {c['pleanala']} | {c['planning']} | {'yes' if ok else 'NO'} |")
        (out_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    logf.close()
    log(f"done in {int(time.time() - START)} s")


if __name__ == "__main__":
    main()
