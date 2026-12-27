"""
Harvest United Kingdom permit and consent records for every GEM plant in the UK before a research sweep.

Seven public sources, each scripted (none is a form a person has to click):

  1. Environment Agency public register, installations for England (environment.data.gov.uk/public-register).
     The WHOLE register comes as one zip from /public-register/downloads/industrial-installations (about 5,200
     permits). Every row whose activity is combustion is kept: "Combustion; Any Fuel =>50MW" (section 1.1 A(1)),
     "Medium Combustion Plant collectively =>50MW", "MCP", "Medium Combustion Plant and Specified Generator",
     "Specified Generator" and the MCP rows tied to other activities. Standalone medium combustion plant and
     specified generator permits sit in this same register, so data center backup fleets show up here.
  2. GOV.UK publications of the Environment Agency. Every permit decision (permit, decision document) and every
     application advertisement is published on GOV.UK with its PDFs on assets.publishing.service.gov.uk. The
     open search API (www.gov.uk/api/search.json) finds them by permit number, and the content API
     (www.gov.uk/api/content/...) lists the PDFs. A sweep of application advertisements and draft decisions
     for power and data center wording is the notice feed (applications not yet on the register).
  3. Planning Inspectorate, national infrastructure projects. The whole project list is one CSV
     (national-infrastructure-consenting.planninginspectorate.gov.uk/api/applications-download), with stage,
     dates and coordinates. Every EN01 generating station with gas, oil, peaking or carbon capture wording is kept.
  4. Scottish Government Energy Consents Unit (energyconsents.scot). An ASP.NET portal: the simple search is a
     form post carrying the page's view state (the www host redirects to the bare host, and the bare host's
     certificate chain is incomplete, so reads go with verification off). Each Scottish GEM plant and a list of
     power words are searched; each case page (ApplicationDetails.aspx?cr=ECU...) is a plain GET.
  5. SEPA public register (Scotland). The search page calls an open JSON API
     (webservices.sepa.org.uk/web.SEPA.PublicRegister.api.live/api/authorisations); every Industrial
     Activities authorisation is pulled in pages and matched by holder, address and grid reference.
  6. Natural Resources Wales public register (publicregister.naturalresources.wales). A document search by GET
     (/Search/Results?searchTerm=...&pageNumber=n); each Welsh GEM plant and a list of power words are searched,
     and Regulated Industry documents are kept with their download links.
  7. Northern Ireland Environment Agency public registers (public-registers.daera-ni.gov.uk). Tried once
     through fetch.py's whole ladder; on 2026-12-21 the host did not answer from outside the UK, so the
     failure is logged for access_audit.py and Northern Ireland plants are covered by the other sources.

For every GEM plant in the UK the script matches records by name, owner and place (distance from the GEM
point to the register's grid reference) and writes scopes/united-kingdom/work/permits/<plant_id>.md.

Output (scopes/united-kingdom/work/permits/, never committed):
  <plant_id>.md                  one index per GEM plant: each permit or consent with its link, date, holder,
                                 activity, documents, and the line "searched, nothing found" per source
  _ea_combustion.md / .json      every combustion permit on the England register, with the GEM plant it matches
  _unmatched.md / .json          power-like and data center permit holders and consents that match no GEM plant
  _county.md                     permits that match a GEM plant (same list format as _unmatched.md)
  _combustion_other.md           other combustion installations of 50 MW thermal input or more that match no GEM
                                 plant (refineries, chemical works, hospitals): leads for captive power plants
  _nsip_generating.md            Planning Inspectorate generating stations with gas, oil or carbon capture wording
  _ecu_cases.md / _sepa.md / _nrw.md / _notices.md   the other sources' lists
  harvest_log.jsonl, harvest_summary.md, raw/ (the downloaded register files)
batches/united-kingdom/harvest/facilities.json   data center and power candidates with their permit documents,
                                 the input scripts/data_center_fleets.py reads first (matched and unmatched)

Usage (from scripts/):
    python ../scopes/united-kingdom/harvest_permits.py --scope united-kingdom
    python ../scopes/united-kingdom/harvest_permits.py --scope united-kingdom --plants L100000100001,L100000100002
    python ../scopes/united-kingdom/harvest_permits.py --scope united-kingdom --redo           # rewrite every plant index
    python ../scopes/united-kingdom/harvest_permits.py --scope united-kingdom --refresh        # download the registers again
    python ../scopes/united-kingdom/harvest_permits.py --scope united-kingdom --match-only     # registers and matching, no GOV.UK documents

Every download is recorded with harvest_lib.log_download. Pages and API replies go through fetch.py (cache,
impersonation, Wayback), except the two form posts (Energy Consents Unit) and the SEPA JSON pages, which use
requests and report a failed read with harvest_lib.report_failure. Nothing here stages a record: the files are
reading material, and the usual verification still applies.
"""
import argparse
import datetime as dt
import html
import io
import json
import math
import re
import sys
import time
import unicodedata
import zipfile
from pathlib import Path
from urllib.parse import quote, quote_plus

import pandas as pd
import requests
import urllib3

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import download  # noqa: E402
from harvest_lib import CSV, REPO, get, harvest_out, log_download, report_failure  # noqa: E402

urllib3.disable_warnings()

COUNTRY = "United Kingdom"
TAG = "united-kingdom"
EA_BULK = "https://environment.data.gov.uk/public-register/downloads/industrial-installations"
EA_REG = "https://environment.data.gov.uk/public-register/industrial-installations/registration/"
GOVUK_SEARCH = "https://www.gov.uk/api/search.json"
GOVUK_CONTENT = "https://www.gov.uk/api/content"
PINS_CSV = "https://national-infrastructure-consenting.planninginspectorate.gov.uk/api/applications-download"
PINS_PROJECT = "https://national-infrastructure-consenting.planninginspectorate.gov.uk/projects/"
ECU = "https://energyconsents.scot"
SEPA_API = "https://webservices.sepa.org.uk/web.SEPA.PublicRegister.api.live/api/authorisations"
NRW = "https://publicregister.naturalresources.wales"
NIEA = "https://public-registers.daera-ni.gov.uk/"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

GAP = {"www.gov.uk": 0.25, "energyconsents.scot": 1.0, "publicregister.naturalresources.wales": 1.0,
       "webservices.sepa.org.uk": 0.5}
_last = {}
START = time.time()

COMBUSTION_RX = re.compile(r"combustion|\bMCP\b|specified generator|1\.1 A\(1\)", re.I)
BIG_COMBUSTION_RX = re.compile(r"=>\s*50MW|1\.1 A\(1\) a\)", re.I)
DC_RX = re.compile(
    r"data ?cent(?:er|re)s?|datacent|data services|digital realty|\bdigital\b|\bcloud\b|colocation|hyperscale|"
    r"amazon|microsoft|google|equinix|virtus|cyrusone|ark data|kao data|iron mountain|vantage data|vdc lhr|"
    r"global switch|telehouse|\bntt\b|yondr|ramsgate lux|pure dc|centersquare|nscale|colt data|colt technology|"
    r"interxion|sof-11|docklands dc|cyxtera|lhr1 data|pulsant|nlighten|\bgtr\b|global technical realty|"
    r"stellanor|volta data|redhill data|enfield dc|green mountain dc|civo|kyndryl|serverfarm|cloudhq|"
    r"global infrastructure uk|sf lhr|harlow operations|pdcg|lumen technologies|telef[oó]nica tech|"
    r"vodafone limited|virgin media limited|ada infrastructure|latos|segro data|princeton digital|digital edge|"
    r"\bqts\b|blackstone|apto|sungard|ascenty|stack emea|stack infrastructure|crusoe|coreweave|"
    r"\boracle\b|\bmeta\b|bt data|british telecommunications|sky uk", re.I)
POWER_RX = re.compile(
    r"power|energy|generat|electric|peaking|peaker|flexible|flexgen|\breserve\b|\bgrid\b|turbine|\bccgt\b|\bocgt\b|"
    r"\bchp\b|cogen|\bstor\b|balancing|standby|gas engine|\bsse\b|\brwe\b|"
    r"uniper|drax|centrica|statkraft|\beph\b|\bvpi\b|intergen|conrad|ukpr|arlington|"
    r"\bedf\b|engie|scottishpower|iberdrola|vattenfall|\besb\b|calon|sembcorp|kiwi power|"
    r"limejump|zenobe|field energy|clarke energy|aggreko|statera|fortum|equans|vital energi|"
    r"\be\.on\b|eon uk|npower|innogy|triton power|seabank|marchwood|saltend|keadby|damhead|staythorpe",
    re.I)
# holders that are power-like by name but burn waste, biogas or farm fuel, or run water works: not gas or oil leads
NOT_POWER_RX = re.compile(r"waste|recycl|viridor|biffa|suez|incinerat|\bwater\b|anaerobic|biogas|biomass|"
                          r"\bfarm|poultry|landfill|\befw\b|energy from waste|energy recovery|wood", re.I)
GAS_WORDS = re.compile(r"\bgas\b|ccgt|ocgt|combined cycle|open cycle|peaking|peaker|reciprocating|gas engine|"
                       r"gas[- ]fired|carbon capture|\bccus?\b|hydrogen|flexible generation|thermal generating|"
                       r"\bdiesel\b|\boil\b|standby generat|emergency generat|backup generat|back-up generat|"
                       r"gas turbine|energy centre|power station", re.I)
SWEEP_TERMS = ["data centre", "power station", "gas engine", "generating station", "gas fired",
               "energy centre", "standby generator", "peaking", "flexible generation", "combined cycle",
               "open cycle", "gas turbine", "carbon capture", "back-up generator", "emergency generator"]
NOISE = {"power", "station", "plant", "energy", "data", "centre", "center", "generating", "limited", "ltd",
         "united", "kingdom", "generation", "thermal", "group", "company", "holdings", "services", "the", "and",
         "chp", "cogeneration", "gas", "turbine", "engine", "combined", "cycle", "project", "plc", "business",
         "park", "industrial", "estate", "great", "north", "south", "east", "west", "new", "old", "county",
         "campus", "unit", "units", "phase", "site", "works", "facility", "ccgt", "ocgt", "peaking", "plant",
         "flexible", "reserve", "storage", "battery", "electricity", "electric", "street", "road", "lane",
         "england", "scotland", "wales", "northern", "ireland", "london", "manchester", "birmingham", "upon",
         "with", "from", "near", "land", "former", "carbon", "capture", "low", "power", "hydrogen", "uk"}
OWNER_NOISE = NOISE | {"developments", "operations", "supply", "board", "inc", "corp", "llc", "international",
                       "investments", "global", "europe", "european", "trading", "solutions", "systems", "partners",
                       "infrastructure", "capital", "assets", "fund", "management", "british", "national"}


def log(msg):
    print(f"[harvest {int(time.time() - START)}s] {msg}", file=sys.stderr, flush=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", s.lower())).strip()


def tokens_of(text, noise=NOISE):
    out = []
    for w in norm(text).split():
        if len(w) >= 4 and w not in noise and not w.isdigit() and w not in out:
            out.append(w)
    return out


def plain(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def polite(url):
    host = re.sub(r"^https?://([^/]+).*$", r"\1", url)
    wait = GAP.get(host, 0.3) - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()


def fetch(url, timeout=120):
    polite(url)
    return get(url, timeout=timeout)


def jget(url):
    page = fetch(url)
    if page.status != "200":
        return None, f"HTTP {page.status}"
    try:
        return json.loads(page.text), ""
    except ValueError:
        return None, "reply is not JSON"


def km(lat1, lon1, lat2, lon2):
    p = math.pi / 180
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(a))


def fnum(x):
    try:
        v = float(x)
        return v if not math.isnan(v) else None
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------- British National Grid to latitude and longitude

def osgb_to_wgs84(E, N):
    """Ordnance Survey National Grid easting and northing (OSGB36) to WGS84 latitude and longitude.
    The Ordnance Survey's published transverse Mercator inverse plus a seven-parameter Helmert shift:
    good to about 5 metres, plenty for matching a permit to a plant."""
    a, b = 6377563.396, 6356256.909
    F0, lat0, lon0 = 0.9996012717, math.radians(49), math.radians(-2)
    N0, E0 = -100000, 400000
    e2 = 1 - (b * b) / (a * a)
    n = (a - b) / (a + b)
    lat, M = lat0, 0
    while True:
        lat = (N - N0 - M) / (a * F0) + lat
        Ma = (1 + n + 1.25 * n ** 2 + 1.25 * n ** 3) * (lat - lat0)
        Mb = (3 * n + 3 * n ** 2 + 2.625 * n ** 3) * math.sin(lat - lat0) * math.cos(lat + lat0)
        Mc = (1.875 * n ** 2 + 1.875 * n ** 3) * math.sin(2 * (lat - lat0)) * math.cos(2 * (lat + lat0))
        Md = (35 / 24) * n ** 3 * math.sin(3 * (lat - lat0)) * math.cos(3 * (lat + lat0))
        M = b * F0 * (Ma - Mb + Mc - Md)
        if abs(N - N0 - M) < 0.00001:
            break
    sl, cl, tl = math.sin(lat), math.cos(lat), math.tan(lat)
    nu = a * F0 / math.sqrt(1 - e2 * sl * sl)
    rho = a * F0 * (1 - e2) / (1 - e2 * sl * sl) ** 1.5
    eta2 = nu / rho - 1
    VII = tl / (2 * rho * nu)
    VIII = tl / (24 * rho * nu ** 3) * (5 + 3 * tl ** 2 + eta2 - 9 * tl ** 2 * eta2)
    IX = tl / (720 * rho * nu ** 5) * (61 + 90 * tl ** 2 + 45 * tl ** 4)
    X = 1 / (cl * nu)
    XI = 1 / (cl * 6 * nu ** 3) * (nu / rho + 2 * tl ** 2)
    XII = 1 / (cl * 120 * nu ** 5) * (5 + 28 * tl ** 2 + 24 * tl ** 4)
    XIIA = 1 / (cl * 5040 * nu ** 7) * (61 + 662 * tl ** 2 + 1320 * tl ** 4 + 720 * tl ** 6)
    dE = E - E0
    phi = lat - VII * dE ** 2 + VIII * dE ** 4 - IX * dE ** 6
    lam = lon0 + X * dE - XI * dE ** 3 + XII * dE ** 5 - XIIA * dE ** 7
    # OSGB36 to WGS84 cartesian Helmert shift
    sp, cp, sla, cla = math.sin(phi), math.cos(phi), math.sin(lam), math.cos(lam)
    nu1 = a / math.sqrt(1 - e2 * sp * sp)
    x1, y1, z1 = nu1 * cp * cla, nu1 * cp * sla, (1 - e2) * nu1 * sp
    s = 20.4894e-6
    tx, ty, tz = 446.448, -125.157, 542.060
    rx, ry, rz = [math.radians(v / 3600) for v in (0.1502, 0.2470, 0.8421)]
    x2 = tx + (1 + s) * x1 - rz * y1 + ry * z1
    y2 = ty + rz * x1 + (1 + s) * y1 - rx * z1
    z2 = tz - ry * x1 + rx * y1 + (1 + s) * z1
    a2, b2 = 6378137.000, 6356752.3142
    e22 = 1 - (b2 * b2) / (a2 * a2)
    p = math.sqrt(x2 * x2 + y2 * y2)
    lat2 = math.atan2(z2, p * (1 - e22))
    for _ in range(10):
        nu2 = a2 / math.sqrt(1 - e22 * math.sin(lat2) ** 2)
        lat2 = math.atan2(z2 + e22 * nu2 * math.sin(lat2), p)
    return round(math.degrees(lat2), 6), round(math.degrees(math.atan2(y2, x2)), 6)


def ngr_to_en(ngr):
    """'NJ 36800 64100' or 'SU9585781041' to (easting, northing), or None."""
    s = re.sub(r"\s+", "", str(ngr or "")).upper()
    m = re.match(r"^([A-HJ-Z]{2})(\d+)$", s)
    if not m or len(m.group(2)) % 2:
        return None
    l1, l2 = (ord(c) - ord("A") for c in m.group(1))
    l1 -= l1 > 7
    l2 -= l2 > 7
    e100 = ((l1 - 2) % 5) * 5 + (l2 % 5)
    n100 = (19 - (l1 // 5) * 5) - (l2 // 5)
    digits = m.group(2)
    h = len(digits) // 2
    e = int(digits[:h].ljust(5, "0"))
    n = int(digits[h:].ljust(5, "0"))
    return e100 * 100000 + e, n100 * 100000 + n


# ------------------------------------------------------------------ GEM plants

def nation_of(row):
    s = " ".join(str(row.get(c) or "") for c in ("State/Province", "Major area (prefecture, district)", "Subregion"))
    for n in ("Northern Ireland", "Scotland", "Wales", "England"):
        if n.lower() in s.lower():
            return n
    return "England"


def load_plants(wanted=None):
    df = pd.read_csv(CSV, low_memory=False, dtype=str).fillna("")
    df = df[df["Country/Area"].str.strip() == COUNTRY]
    plants = []
    for pid, g in df.groupby("GEM location ID", sort=False):
        if wanted and pid not in wanted:
            continue
        r = g.iloc[0]
        names = [r["Plant name"]] + [x.strip() for x in re.split(r"[,;]", r["Other Name(s)"]) if x.strip()]
        city = re.sub(r"\(.*?\)", " ", r["City"]).strip()
        owners = " ; ".join(x for x in (r["Owner(s)"], r["Operator(s)"], r["Parent(s)"]) if x)
        owner_tokens = []
        for part in re.split(r"[;\[\]]", re.sub(r"\[[^\]]*\]", "", owners)):
            owner_tokens += [t for t in tokens_of(part, OWNER_NOISE) if t not in owner_tokens]
        place = []
        for n in names + [city]:
            for t in tokens_of(n):
                if t not in place:
                    place.append(t)
        units = [f"{u['Unit name']} ({u['Capacity (MW)']} MW, {u['Status']}, {u['Fuel'][:40]})" for _, u in g.iterrows()]
        plants.append({
            "id": pid, "name": r["Plant name"], "city": city, "county": r["Local area (taluk, county)"],
            "nation": nation_of(r), "owners": re.sub(r"\s*\[[^\]]*\]", "", owners),
            "owner_tokens": owner_tokens, "place": place, "other_names": names[1:],
            "lat": fnum(r["Latitude"]), "lon": fnum(r["Longitude"]), "accuracy": r["Location accuracy"],
            "statuses": sorted(set(g["Status"])), "units": units,
            "dc": bool(re.search(r"data cent", r["Captive industry type"] + " " + r["Plant name"], re.I)),
        })
    return plants


def match_score(plant, holder, address, lat, lon, power_like):
    """(score, reason) for a register record against a GEM plant; 0 when no match."""
    d = km(plant["lat"], plant["lon"], lat, lon) if None not in (plant["lat"], plant["lon"], lat, lon) else None
    text = norm(f"{holder} {address}")
    words = set(text.split())
    place_hit = [t for t in plant["place"] if t in words]
    owner_hit = [t for t in plant["owner_tokens"] if t in words]
    holder_words = set(norm(holder).split())
    in_holder = [t for t in place_hit if t in holder_words]
    owner_in_holder = [t for t in plant["owner_tokens"] if t in holder_words]
    if d is not None and d <= 0.8 and power_like:
        return 3 + (1 if in_holder or owner_in_holder else 0), f"same site ({d:.2f} km from the GEM point)"
    far = f", {d:.1f} km from the GEM point" if d is not None else ", no distance (a point is missing)"
    if in_holder and (d is None or d <= 8):
        return 2 + (1 if owner_hit else 0), f"plant or place name word in the holder or project name ({', '.join(in_holder)}){far}"
    if place_hit and power_like and d is not None and d <= 3:
        return 2 + (1 if owner_hit else 0), f"place word in the address ({', '.join(place_hit)}) of a power-like permit{far}"
    if owner_hit and d is not None and d <= 3 and power_like:
        return 2, f"owner word ({', '.join(owner_hit)}), {d:.1f} km from the GEM point"
    if d is not None and d <= 2 and power_like:
        return 1, f"nearby combustion permit ({d:.1f} km from the GEM point; check it is the same site)"
    return 0, ""


# ------------------------------------------------------------- 1. Environment Agency register

def ea_register(out, refresh):
    raw = out / "raw"
    raw.mkdir(exist_ok=True)
    zpath = raw / "ea_industrial_installations.zip"
    cpath = raw / "ea_industrial_installations.csv"
    if refresh or not cpath.exists():
        log("downloading the whole Environment Agency installations register")
        try:
            download(EA_BULK, zpath, timeout=300, min_bytes=100000)
            log_download(zpath, EA_BULK, "united-kingdom harvest_permits: EA bulk register zip")
            with zipfile.ZipFile(zpath) as z:
                name = [n for n in z.namelist() if n.endswith(".csv")][0]
                cpath.write_bytes(z.read(name))
            log_download(cpath, EA_BULK, "united-kingdom harvest_permits: EA register CSV unpacked from the zip")
        except Exception as exc:  # noqa: BLE001
            report_failure(EA_BULK, "error", str(exc)[:200])
            log(f"EA bulk download failed ({exc}); trying the API CSV")
            api = "https://environment.data.gov.uk/public-register/industrial-installations/registration.csv?_limit=10000"
            download(api, cpath, timeout=300, min_bytes=100000)
            log_download(cpath, api, "united-kingdom harvest_permits: EA register API CSV")
    df = pd.read_csv(cpath, dtype=str).fillna("")
    rows = []
    for _, r in df.iterrows():
        act = r["Activity Type Description"]
        if not COMBUSTION_RX.search(act):
            continue
        e, n = fnum(r["Easting"]), fnum(r["Northing"])
        lat, lon = osgb_to_wgs84(e, n) if e and n else (None, None)
        name, addr = r["Name"], r["Site Address"]
        is_dc = bool(DC_RX.search(f"{name} {addr}"))
        rows.append({
            "source": "ea", "permit": r["Permission Number"], "holder": name, "activity": act,
            "address": addr, "postcode": r["Site Postcode"], "authority": r["Local Authority"],
            "date": r["Permission Date"], "doc_url": r["Document URL"], "lat": lat, "lon": lon,
            "register_url": EA_REG + r["Permission Number"].replace("/", "-"),
            "big": bool(BIG_COMBUSTION_RX.search(act)), "dc": is_dc,
            "power": is_dc or ((bool(POWER_RX.search(name)) or bool(re.search(r"power station|generating station|energy centre", addr, re.I)))
                              and not NOT_POWER_RX.search(f"{name} {addr}")),
            "kind": classify_activity(act),
        })
    log(f"EA register: {len(df)} installations, {len(rows)} with a combustion activity")
    return rows, len(df)


def classify_activity(act):
    a = act.lower()
    kinds = []
    if "any fuel =>50mw" in a:
        kinds.append("combustion 50 MW thermal input or more (section 1.1)")
    if "collectively =>50mw" in a:
        kinds.append("medium combustion plants together 50 MW thermal or more")
    if "specified generator" in a:
        kinds.append("specified generator")
    if re.search(r"\bmcp\b|medium combustion", a) and "collectively" not in a:
        kinds.append("medium combustion plant (1 to 50 MW thermal each)")
    return "; ".join(kinds) or "combustion"


# ------------------------------------------------------------- 2. GOV.UK publications

def govuk_docs(permit, cache):
    """Publications for one permit number: [{title, url, date, attachments:[{title,url}]}]."""
    if permit in cache:
        return cache[permit]
    q = permit.split("/")[-1]
    url = f"{GOVUK_SEARCH}?q={quote_plus(q)}&count=20&fields=title,link,public_timestamp"
    data, note = jget(url)
    pubs = []
    if data is None:
        report_failure(url, "error", f"GOV.UK search: {note}")
    else:
        for res in data.get("results", []):
            title = res.get("title", "")
            if q.lower() not in title.lower().replace("/", ""):
                if q.lower() not in res.get("link", "").lower():
                    continue
            link = res.get("link", "")
            pub = {"title": title, "url": "https://www.gov.uk" + link, "date": str(res.get("public_timestamp", ""))[:10],
                   "attachments": []}
            cdata, cnote = jget(GOVUK_CONTENT + link)
            if cdata:
                for att in (cdata.get("details", {}) or {}).get("attachments", []) or []:
                    if att.get("url"):
                        pub["attachments"].append({"title": att.get("title", ""), "url": ("https://www.gov.uk" + att["url"]) if att["url"].startswith("/") else att["url"]})
            pubs.append(pub)
    pubs.sort(key=lambda p: p["date"], reverse=True)
    cache[permit] = pubs
    return pubs


def govuk_notice_sweep():
    """Environment Agency permit application advertisements and draft decisions with power or data center
    wording, newest first. Applications not yet on the register show up here first."""
    found = {}
    queries = ["environmental permit application advertisement " + t for t in
               ("data centre", "generators", "power", "energy centre", "gas engines", "combustion", "standby generators")]
    queries += ["environmental permit draft decision " + t for t in ("data centre", "power", "combustion")]
    queries += ["environmental permit issued data centre", "environmental permit issued power station",
                "environmental permit issued combustion", "environmental permit issued generators"]
    for q in queries:
        for start in (0, 100):
            url = (f"{GOVUK_SEARCH}?q={quote_plus(q)}&count=100&start={start}"
                   f"&filter_organisations=environment-agency&fields=title,link,public_timestamp")
            data, note = jget(url)
            if data is None:
                report_failure(url, "error", f"GOV.UK notice sweep: {note}")
                break
            for res in data.get("results", []):
                t = res.get("title", "")
                if "environmental permit" not in t.lower():
                    continue
                if not (DC_RX.search(t) or POWER_RX.search(t) or re.search(r"generat|combustion", t, re.I)):
                    continue
                link = res.get("link", "")
                m = re.search(r"EPR/?\s?([A-Z]{2}\d{4}[A-Z]{2})", t.replace("–", "-"), re.I)
                found[link] = {"title": t, "url": "https://www.gov.uk" + link,
                               "date": str(res.get("public_timestamp", ""))[:10],
                               "permit": ("EPR/" + m.group(1).upper()) if m else "",
                               "kind": ("application" if "application" in t.lower() else
                                        "draft decision" if "draft" in t.lower() else
                                        "variation" if "variation" in t.lower() else "decision"),
                               "dc": bool(DC_RX.search(t))}
            if len(data.get("results", [])) < 100:
                break
    return sorted(found.values(), key=lambda x: x["date"], reverse=True)


# ------------------------------------------------------------- 3. Planning Inspectorate

def pins_projects(out, refresh):
    path = out / "raw" / "pins_applications.csv"
    if refresh or not path.exists():
        try:
            download(PINS_CSV, path, timeout=180, min_bytes=10000)
            log_download(path, PINS_CSV, "united-kingdom harvest_permits: Planning Inspectorate project list")
        except Exception as exc:  # noqa: BLE001
            report_failure(PINS_CSV, "error", str(exc)[:200])
            log(f"Planning Inspectorate CSV failed: {exc}")
            return [], 0
    df = pd.read_csv(path, dtype=str).fillna("")
    rows = []
    for _, r in df.iterrows():
        if not r["Application type"].startswith("EN01"):
            continue
        text = f"{r['Project name']} {r['Description']}"
        if not re.search(r"\bgas\b|ccgt|ocgt|combined cycle|open cycle|peaking|reciprocating|gas[- ]fired|"
                         r"\bdiesel\b|\boil\b|gas turbine|flexible generation|thermal generating", text, re.I):
            continue
        lat = lon = None
        m = re.search(r"(-?\d+\.\d+),\s*(-?\d+\.\d+)", r["GPS co-ordinates"])
        if m:
            lon, lat = float(m.group(1)), float(m.group(2))
        dates = {k: r[k] for k in ("Date of application", "Date application accepted", "Date of decision", "Date withdrawn")
                 if r.get(k)}
        rows.append({"source": "pins", "ref": r["Project reference"], "name": r["Project name"],
                     "holder": r["Applicant name"], "stage": r["Stage"], "location": r["Location"],
                     "description": r["Description"], "region": r["Region"], "dates": dates,
                     "anticipated": r["Anticipated submission period"], "lat": lat, "lon": lon,
                     "url": PINS_PROJECT + r["Project reference"]})
    log(f"Planning Inspectorate: {len(df)} projects, {len(rows)} generating stations with gas, oil or capture wording")
    return rows, len(df)


# ------------------------------------------------------------- 4. Scottish Energy Consents Unit

class EcuPortal:
    def __init__(self):
        self.s = requests.Session()
        self.s.verify = False  # the bare host's certificate chain is incomplete
        self.s.headers["User-Agent"] = UA
        self.ok = True

    @staticmethod
    def _form(t, extra):
        d = {}
        for m in re.finditer(r"<input([^>]*)>", t):
            a = m.group(1)
            n, v, ty = (re.search(rx, a) for rx in (r'name="([^"]+)"', r'value="([^"]*)"', r'type="([^"]+)"'))
            if not n or (ty and ty.group(1) in ("submit", "image", "checkbox", "radio")):
                continue
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
        for m in re.finditer(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', t, re.S):
            sel = re.search(r'<option selected="selected" value="([^"]*)"', m.group(2))
            d[m.group(1)] = sel.group(1) if sel else ""
        d.update(extra)
        return d

    def _rows(self, t):
        out = []
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
            ref = re.search(r'btnCaseReferenceView" value="(ECU\d+)"', tr)
            if not ref:
                continue
            cells = [plain(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            cells = [c for c in cells if c]
            out.append({"ref": ref.group(1), "cells": cells})
        return out

    def search(self, name):
        url = ECU + "/ApplicationSearch.aspx?T=1"
        try:
            polite(url)
            t = self.s.get(url, timeout=90).text
            d = self._form(t, {"ctl00$ContentPlaceHolder1$txtCaseRef": name,
                               "ctl00$ContentPlaceHolder1$SearchSimple": "Go"})
            polite(url)
            r = self.s.post(url, data=d, timeout=120)
            return self._rows(r.text)
        except requests.RequestException as exc:
            report_failure(url, "error", f"ECU search {name}: {exc}"[:200])
            self.ok = False
            return None

    def recent(self, which):
        url = ECU + "/ApplicationSearch.aspx"
        btn = "cmdSearchRecentDecisions" if which == "decided" else "cmdSearchRecentOpenedCases"
        sel = "ddlLastDecidedCasesDays" if which == "decided" else "ddlLastOpenedCasesDays"
        try:
            polite(url)
            t = self.s.get(url, timeout=90).text
            d = self._form(t, {f"ctl00$ContentPlaceHolder1${sel}": "90", f"ctl00$ContentPlaceHolder1${btn}": "Go"})
            polite(url)
            return self._rows(self.s.post(url, data=d, timeout=120).text)
        except requests.RequestException as exc:
            report_failure(url, "error", f"ECU recent {which}: {exc}"[:200])
            return []

    def case(self, ref):
        url = f"{ECU}/ApplicationDetails.aspx?cr={ref}"
        try:
            polite(url)
            t = plain(self.s.get(url, timeout=90).text)
        except requests.RequestException as exc:
            report_failure(url, "error", f"ECU case: {exc}"[:200])
            return {"url": url, "text": ""}
        i = t.find("Project Name")
        body = t[i:] if i >= 0 else t
        body = body.split("Support pages")[0]
        return {"url": url, "text": body[:2500]}


def ecu_harvest(plants, out):
    portal = EcuPortal()
    cases = {}

    def add(rows, why):
        for row in rows or []:
            c = cases.setdefault(row["ref"], {"ref": row["ref"], "cells": row["cells"], "found_by": []})
            if why not in c["found_by"]:
                c["found_by"].append(why)

    for term in SWEEP_TERMS + ["power", "gas", "energy centre", "data", "CHP", "Peterhead", "Grangemouth"]:
        add(portal.search(term), f"sweep '{term}'")
        if not portal.ok:
            break
    add(portal.recent("decided"), "decided in the last 90 days")
    add(portal.recent("opened"), "opened in the last 90 days")
    scot = [p for p in plants if p["nation"] == "Scotland"]
    plant_hits = {}
    for p in scot:
        hits = []
        for term in ([p["name"]] + p["place"][:3])[:4]:
            rows = portal.search(term)
            add(rows, f"plant '{term}'")
            for row in rows or []:
                txt = " ".join(row["cells"])
                if re.search(r"wind|solar|hydro|battery|bess|storage|overhead|cable|substation|pumped|pipeline|"
                             r"network reinforcement", txt, re.I):
                    continue
                if row["ref"] not in hits:
                    hits.append(row["ref"])
        plant_hits[p["id"]] = hits
    # read the case page of every thermal or gas-looking case
    for ref, c in cases.items():
        txt = " ".join(c["cells"])
        keep = (GAS_WORDS.search(txt) or re.search(r"thermal|power station|generating|chp|energy from waste|"
                                                    r"data", txt, re.I)) \
            and not re.search(r"\bwind farm\b|\bsolar\b|battery energy storage|\bbess\b|overhead power line|hydro", txt, re.I)
        if keep or any(ref in h for h in plant_hits.values()):
            c["detail"] = portal.case(ref)
            c["gas_like"] = bool(GAS_WORDS.search(txt + " " + c["detail"]["text"][:1500]))
    (out / "raw").mkdir(exist_ok=True)
    p = out / "raw" / "ecu_cases.json"
    p.write_text(json.dumps({"cases": cases, "plant_hits": plant_hits}, indent=1))
    log(f"Energy Consents Unit: {len(cases)} cases seen, {sum(1 for c in cases.values() if c.get('detail'))} case pages read")
    return cases, plant_hits, portal.ok


# ------------------------------------------------------------- 5. SEPA register

def sepa_register(out, refresh):
    path = out / "raw" / "sepa_industrial.json"
    if path.exists() and not refresh:
        return json.loads(path.read_text()), True
    rows, page, total, ok = [], 1, None, True
    s = requests.Session()
    s.headers["User-Agent"] = UA
    while True:
        url = (f"{SEPA_API}?pageSize=1000&pageNumber={page}&regulatoryArea=Industrial%20Activities"
               f"&orderColumn=authorisation_no&orderDir=asc")
        try:
            polite(url)
            r = s.get(url, timeout=180)
            r.raise_for_status()
            j = r.json()
        except (requests.RequestException, ValueError) as exc:
            report_failure(url, "error", f"SEPA API: {exc}"[:200])
            ok = False
            break
        total = j.get("totalRecords", 0)
        rows += j.get("data") or []
        if not j.get("data") or len(rows) >= total:
            break
        page += 1
    for r in rows:
        en = ngr_to_en(r.get("representativeNGR"))
        r["lat"], r["lon"] = osgb_to_wgs84(*en) if en else (None, None)
    path.write_text(json.dumps(rows))
    log_download(path, SEPA_API + "?regulatoryArea=Industrial%20Activities",
                 "united-kingdom harvest_permits: SEPA Industrial Activities authorisations (JSON API, all pages)")
    log(f"SEPA: {len(rows)} Industrial Activities authorisations (register says {total})")
    return rows, ok


# ------------------------------------------------------------- 6. Natural Resources Wales register

def nrw_search(term, pages=2):
    out = []
    for n in range(1, pages + 1):
        url = f"{NRW}/Search/Results?searchTerm={quote(term)}&pageNumber={n}"
        page = fetch(url)
        if page.status != "200":
            report_failure(url, page.status, "NRW search")
            break
        t = page.text
        blocks = re.split(r'(?=href="/Search/Download\?RecordId=)', t)
        for b in blocks[1:]:
            rid = re.match(r'href="/Search/Download\?RecordId=(\d+)"', b)
            txt = plain("<a " + b[:6000])
            def fld(label):
                m = re.search(label + r":\s*(.+?)(?= Facility address:| Customer name:| Addressee:| Welsh Local Authority:|"
                                      r" License/Activity Type:| Sort by| Application Date:|$)", txt)
                return m.group(1).strip() if m else ""
            out.append({"record": rid.group(1), "url": f"{NRW}/Search/Download?RecordId={rid.group(1)}",
                        "site": fld("Site name"), "address": fld("Facility address"), "customer": fld("Customer name"),
                        "type": fld("License/Activity Type"), "text": txt[:300]})
        if "pageNumber=" + str(n + 1) not in t:
            break
    # titles sit before the Download link; keep unique records
    seen, uniq = set(), []
    for r in out:
        if r["record"] not in seen:
            seen.add(r["record"])
            uniq.append(r)
    return uniq


def nrw_harvest(plants, out):
    wales = [p for p in plants if p["nation"] == "Wales"]
    plant_hits, sweep = {}, {}
    for p in wales:
        hits = []
        for term in [p["name"]] + p["place"][:2]:
            for r in nrw_search(term, pages=1):
                if "regulated industry" in (r["type"] + r["text"]).lower():
                    if r["record"] not in [h["record"] for h in hits]:
                        r["found_by"] = term
                        hits.append(r)
        plant_hits[p["id"]] = hits[:25]
    for term in ("data centre", "gas engine", "standby generator", "power station", "combustion plant"):
        for r in nrw_search(term, pages=2):
            if "regulated industry" in (r["type"] + r["text"]).lower():
                sweep.setdefault(r["site"] or r["customer"], []).append(r)
    (out / "raw" / "nrw.json").write_text(json.dumps({"plants": plant_hits, "sweep": sweep}, indent=1))
    log(f"NRW: {len(wales)} Welsh plants searched, {len(sweep)} sites from the power and data center sweep")
    return plant_hits, sweep


# ------------------------------------------------------------- 7. Northern Ireland

def niea_try():
    page = fetch(NIEA, timeout=60)
    if page.status != "200":
        report_failure(NIEA, page.status, "NIEA public registers did not answer")
        return False, page.status
    return True, page.status


# ------------------------------------------------------------- writing

def ea_line(r, plant=None):
    town = r["authority"]
    tail = f" GEM match: {plant['name']} ({plant['id']})." if plant else ""
    docs = " ".join([r["register_url"]] + ([r["doc_url"]] if r["doc_url"] else [])
                    + [a["url"] for pub in r.get("pubs", [])[:4] for a in pub["attachments"][:3]])
    return (f"- {r['holder']} ({town}, {r['postcode']}; {r['permit']}): {docs}\n"
            f"  Activity: {r['activity'][:220]}. Permit date {r['date']}. Address: {r['address'][:160]}."
            f" Point {r['lat']}, {r['lon']}.{tail}")


def write_plant(out, p, recs, searched):
    lines = [f"# {p['name']} ({p['id']})", "",
             f"Nation: {p['nation']}. Place: {p['city']}, {p['county']}. GEM point {p['lat']}, {p['lon']} ({p['accuracy']}).",
             f"Owners and operators in GEM: {p['owners'] or 'none'}.",
             "Units: " + "; ".join(p["units"]), "",
             "This index lists permit and consent records the harvester tied to the plant, best match first. "
             "A match by name or distance is a lead: open the record and confirm it is this plant before using it. "
             "Thermal input figures (MWth) are not electrical capacity.", ""]
    for src, title in (("ea", "Environment Agency permits (England)"), ("pins", "Planning Inspectorate national infrastructure projects"),
                       ("ecu", "Energy Consents Unit cases (Scotland)"), ("sepa", "SEPA authorisations (Scotland)"),
                       ("nrw", "Natural Resources Wales register documents"), ("notice", "Environment Agency notices on GOV.UK")):
        items = recs.get(src, [])
        lines.append(f"## {title}")
        if src not in searched:
            lines += ["Not searched for this plant (the source covers another nation).", ""]
            continue
        if not items:
            lines += [f"Searched on {dt.date.today()}: no record matched this plant. {searched[src]}", ""]
            continue
        for it in items:
            lines.append(it)
        lines.append("")
    path = out / f"{p['id']}.md"
    path.write_text("\n".join(lines))


def pins_line(r):
    dates = ", ".join(f"{k.lower()} {v}" for k, v in r["dates"].items())
    return (f"- {r['name']} ({r['location'][:80]}; {r['ref']}): {r['url']}\n"
            f"  Applicant {r['holder']}. Stage: {r['stage']}. {dates}. {r['description'][:300]}")


def ecu_line(c):
    d = c.get("detail") or {}
    return (f"- {' / '.join(c['cells'][:4])} ({c['ref']}): {d.get('url', ECU + '/ApplicationDetails.aspx?cr=' + c['ref'])}\n"
            f"  Found by {', '.join(c['found_by'][:3])}. {d.get('text', '')[:600]}")


def sepa_line(r):
    return (f"- {r.get('authorisationHolder')} ({r.get('authorisationDescription', '')[:90]}; {r.get('authorisationNo')}): "
            f"https://search-the-register.sepa.org.uk/Find-Authorisations\n"
            f"  {r.get('authorisationLevel')}, {r.get('authorisationStatus')} {r.get('statusDate')}. Grid reference "
            f"{r.get('representativeNGR')}, point {r.get('lat')}, {r.get('lon')}. Documents online: {r.get('documents')}.")


def nrw_line(r):
    return (f"- {r['site'] or r['customer']} ({r['address'][:80]}; record {r['record']}): {r['url']}\n"
            f"  {r['type']}. Found by '{r.get('found_by', '')}'. {r['text'][:220]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", default=TAG)
    ap.add_argument("--plants", default="")
    ap.add_argument("--redo", action="store_true", help="rewrite every plant index")
    ap.add_argument("--refresh", action="store_true", help="download the registers again")
    ap.add_argument("--match-only", action="store_true", help="no GOV.UK document lookups and no case pages")
    args = ap.parse_args()
    out = harvest_out(args.scope)
    (out / "raw").mkdir(exist_ok=True)
    logf = (out / "harvest_log.jsonl").open("a")
    wanted = set(x for x in args.plants.split(",") if x) or None
    plants = load_plants(wanted)
    log(f"{len(plants)} GEM plants in the {COUNTRY}")

    ea_rows, ea_total = ea_register(out, args.refresh)
    pins_rows, pins_total = pins_projects(out, args.refresh)
    sepa_rows, sepa_ok = sepa_register(out, args.refresh)
    niea_ok, niea_status = niea_try()

    # ---- match the England register and the national projects list to GEM plants
    plant_recs = {p["id"]: {"ea": [], "pins": [], "ecu": [], "sepa": [], "nrw": [], "notice": []} for p in plants}
    ea_match = {}
    for r in ea_rows:
        best = None
        for p in plants:
            sc, why = match_score(p, r["holder"], r["address"], r["lat"], r["lon"], r["power"] or r["big"])
            if sc and (best is None or sc > best[0]):
                best = (sc, why, p)
        if best and best[0] >= 2:
            ea_match[r["permit"]] = best
    pins_match = {}
    for r in pins_rows:
        best = None
        for p in plants:
            sc, why = match_score(p, r["name"] + " " + r["holder"], r["location"], r["lat"], r["lon"], True)
            if sc and (best is None or sc > best[0]):
                best = (sc, why, p)
        if best and best[0] >= 2:
            pins_match[r["ref"]] = best
    sepa_match = {}
    for r in sepa_rows:
        holder, addr = r.get("authorisationHolder") or "", r.get("authorisationDescription") or ""
        power = bool((POWER_RX.search(holder) and not NOT_POWER_RX.search(f"{holder} {addr}")) or DC_RX.search(holder))
        best = None
        for p in plants:
            if p["nation"] != "Scotland":
                continue
            sc, why = match_score(p, holder, addr, r.get("lat"), r.get("lon"), power)
            if sc and (best is None or sc > best[0]):
                best = (sc, why, p)
        if best and best[0] >= 2:
            sepa_match[r["authorisationNo"]] = best

    # ---- GOV.UK documents for every matched, power-like or data center permit
    focus = [r for r in ea_rows if r["permit"] in ea_match or r["dc"] or r["power"]]
    cache_path = out / "raw" / "govuk_docs.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() and not args.refresh else {}
    if not args.match_only:
        log(f"GOV.UK publications for {len(focus)} permits (matched, power-like or data center)")
        for i, r in enumerate(focus):
            r["pubs"] = govuk_docs(r["permit"], cache)
            if i % 50 == 49:
                cache_path.write_text(json.dumps(cache))
                log(f"  {i + 1} of {len(focus)}")
        cache_path.write_text(json.dumps(cache))
        log_download(cache_path, GOVUK_SEARCH, "united-kingdom harvest_permits: GOV.UK publications per permit (search and content API)")
    else:
        for r in focus:
            r["pubs"] = cache.get(r["permit"], [])
    for pubs in cache.values():
        for pub in pubs:
            for a in pub["attachments"]:
                if a["url"].startswith("/"):
                    a["url"] = "https://www.gov.uk" + a["url"]
    notices = [] if args.match_only else govuk_notice_sweep()
    ea_by_permit = {r["permit"]: r for r in ea_rows}

    # ---- Scotland and Wales portals
    if args.match_only and (out / "raw" / "ecu_cases.json").exists():
        j = json.loads((out / "raw" / "ecu_cases.json").read_text())
        ecu_cases, ecu_plant_hits, ecu_ok = j["cases"], j["plant_hits"], True
    else:
        ecu_cases, ecu_plant_hits, ecu_ok = ecu_harvest(plants, out)
    if args.match_only and (out / "raw" / "nrw.json").exists():
        j = json.loads((out / "raw" / "nrw.json").read_text())
        nrw_hits, nrw_sweep = j["plants"], j["sweep"]
    else:
        nrw_hits, nrw_sweep = nrw_harvest(plants, out)

    # ---- per-plant records
    for permit, (sc, why, p) in sorted(ea_match.items(), key=lambda kv: -kv[1][0]):
        plant_recs[p["id"]]["ea"].append(ea_line(ea_by_permit[permit]) + f"\n  Why matched: {why}."
                                         + "".join(f"\n  GOV.UK {pub['date']}: {pub['title']} {pub['url']}"
                                                   + "".join(f"\n    {a['title']}: {a['url']}" for a in pub["attachments"][:6])
                                                   for pub in ea_by_permit[permit].get("pubs", [])[:6]))
    for ref, (sc, why, p) in pins_match.items():
        r = next(x for x in pins_rows if x["ref"] == ref)
        plant_recs[p["id"]]["pins"].append(pins_line(r) + f"\n  Why matched: {why}.")
    for pid, refs in ecu_plant_hits.items():
        if pid in plant_recs:
            for ref in refs:
                if ref in ecu_cases:
                    plant_recs[pid]["ecu"].append(ecu_line(ecu_cases[ref]))
    for no, (sc, why, p) in sepa_match.items():
        r = next(x for x in sepa_rows if x["authorisationNo"] == no)
        plant_recs[p["id"]]["sepa"].append(sepa_line(r) + f"\n  Why matched: {why}.")
    for pid, hits in nrw_hits.items():
        if pid in plant_recs:
            plant_recs[pid]["nrw"] = [nrw_line(h) for h in hits]
    for n in notices:
        if n["permit"] and n["permit"] in ea_match:
            plant_recs[ea_match[n["permit"]][2]["id"]]["notice"].append(f"- {n['date']} {n['title']}: {n['url']}")

    written = 0
    for p in plants:
        searched = {"ea": f"Whole register ({ea_total} installations) matched by name, owner and distance.",
                    "pins": f"Whole project list ({pins_total} projects).",
                    "notice": "GOV.UK sweep of permit applications and decisions with power or data center wording."}
        if p["nation"] == "Scotland":
            searched["ecu"] = "Simple search by plant name and place words." + ("" if ecu_ok else " The portal failed part way.")
            searched["sepa"] = f"Whole Industrial Activities register ({len(sepa_rows)} authorisations)."
            searched.pop("notice", None)
        if p["nation"] == "Wales":
            searched["nrw"] = "Document search by plant name and place words."
            searched.pop("notice", None)
        if p["nation"] == "Northern Ireland":
            searched.pop("notice", None)
        if (out / f"{p['id']}.md").exists() and not args.redo and not wanted:
            pass
        write_plant(out, p, plant_recs[p["id"]], searched)
        written += 1

    # ---- national lists
    matched_ids = {p for p in ea_match}
    unmatched_ea = [r for r in ea_rows if r["permit"] not in matched_ids and (r["dc"] or r["power"])]
    other_big = [r for r in ea_rows if r["permit"] not in matched_ids and not (r["dc"] or r["power"]) and r["big"]]
    unmatched_pins = [r for r in pins_rows if r["ref"] not in pins_match]
    sepa_power = [r for r in sepa_rows if r["authorisationNo"] not in sepa_match
                  and ((POWER_RX.search(r.get("authorisationHolder") or "") and not NOT_POWER_RX.search((r.get("authorisationHolder") or "") + " " + (r.get("authorisationDescription") or ""))) or DC_RX.search(r.get("authorisationHolder") or ""))]
    ecu_gas = [c for c in ecu_cases.values() if c.get("gas_like")]
    matched_ecu = {ref for refs in ecu_plant_hits.values() for ref in refs}
    unmatched_ecu = [c for c in ecu_gas if c["ref"] not in matched_ecu]
    new_notices = [n for n in notices if not n["permit"] or n["permit"] not in ea_by_permit]

    def list_file(fn, title, intro, lines):
        (out / fn).write_text(f"# {title}\n\n{intro}\n\n" + "\n".join(lines) + "\n")

    list_file("_unmatched.md", "Power-like and data center permits and consents that match no GEM plant",
              f"Harvested {dt.date.today()}. Environment Agency combustion permits whose holder or site looks like a "
              "power plant, a gas engine or turbine site, or a data center; Planning Inspectorate generating stations "
              "with gas wording; Energy Consents Unit gas cases; SEPA power-like authorisations; Natural Resources "
              "Wales sweep hits; and Environment Agency notices for permits not yet on the register. Each one needs an "
              "answer: an add, a match to a GEM plant the matcher missed, or a reason it is out of scope. Thermal "
              "input (MWth) is not electrical capacity.",
              ["## Environment Agency permits (England)"]
              + [ea_line(r) + "".join(f"\n  GOV.UK {pub['date']}: {pub['title']} {pub['url']}" for pub in r.get("pubs", [])[:3])
                 for r in sorted(unmatched_ea, key=lambda r: (not r["dc"], r["holder"]))]
              + ["", "## Planning Inspectorate generating stations"] + [pins_line(r) for r in unmatched_pins]
              + ["", "## Energy Consents Unit cases (Scotland)"] + [ecu_line(c) for c in unmatched_ecu]
              + ["", "## SEPA authorisations (Scotland)"] + [sepa_line(r) for r in sepa_power]
              + ["", "## Natural Resources Wales register, power and data center sweep"]
              + [nrw_line(v[0]) for v in nrw_sweep.values()]
              + ["", "## Environment Agency notices on GOV.UK for permits not yet on the register"]
              + [f"- {n['title']} ({n['date']}; {n['permit'] or 'no permit number'}): {n['url']}" for n in new_notices])
    (out / "_unmatched.json").write_text(json.dumps({
        "generated": dt.datetime.now().isoformat(timespec="seconds"),
        "ea": unmatched_ea, "pins": unmatched_pins, "ecu": unmatched_ecu, "sepa": sepa_power,
        "nrw": nrw_sweep, "notices": new_notices}, indent=1, default=str))
    list_file("_county.md", "Permits that match a GEM plant",
              "Same list format as _unmatched.md, so data_center_fleets.py reads the generator fleets of GEM data center plants too.",
              [ea_line(ea_by_permit[k], v[2]) for k, v in ea_match.items()])
    list_file("_combustion_other.md", "Other combustion installations of 50 MW thermal input or more with no GEM match",
              "Refineries, chemical works, paper mills, hospitals and the like. Any of them may run a captive gas "
              "turbine or engine plant of 20 MW electrical or more, which GOGPT tracks. Check the larger ones.",
              [ea_line(r) for r in sorted(other_big, key=lambda r: r["holder"])])
    list_file("_nsip_generating.md", "Planning Inspectorate generating stations with gas, oil or carbon capture wording",
              f"From the whole project list ({pins_total} projects).",
              [pins_line(r) + (f"\n  GEM match: {pins_match[r['ref']][2]['name']} ({pins_match[r['ref']][2]['id']}), "
                               f"{pins_match[r['ref']][1]}." if r["ref"] in pins_match else "\n  No GEM match.")
               for r in pins_rows])
    list_file("_ecu_cases.md", "Energy Consents Unit cases read", "Every case the sweeps and plant searches returned whose page was read.",
              [ecu_line(c) for c in ecu_cases.values() if c.get("detail")])
    list_file("_sepa.md", "SEPA Industrial Activities authorisations that match a GEM plant or look power-like",
              f"From all {len(sepa_rows)} Industrial Activities authorisations.",
              [sepa_line(r) + (f"\n  GEM match: {sepa_match[r['authorisationNo']][2]['name']}." if r["authorisationNo"] in sepa_match else "")
               for r in sepa_rows if r["authorisationNo"] in sepa_match or r in sepa_power])
    list_file("_nrw.md", "Natural Resources Wales register, plant searches and sweep", "",
              [f"### {pid}\n" + "\n".join(nrw_line(h) for h in hits) for pid, hits in nrw_hits.items()]
              + ["### Sweep"] + [nrw_line(v[0]) for v in nrw_sweep.values()])
    list_file("_notices.md", "Environment Agency permit applications and decisions on GOV.UK with power or data center wording",
              "Newest first. A notice whose permit is not on the register yet is an application in progress.",
              [f"- {n['date']} [{n['kind']}] {n['title']}: {n['url']}" for n in notices])
    (out / "_ea_combustion.json").write_text(json.dumps(ea_rows, indent=1, default=str))
    list_file("_ea_combustion.md", "Every combustion permit on the Environment Agency register",
              f"{len(ea_rows)} of {ea_total} installations.",
              [ea_line(r, ea_match[r["permit"]][2] if r["permit"] in ea_match else None) for r in ea_rows])

    # ---- data_center_fleets.py input
    def fac(r, matched):
        docs = []
        for pub in r.get("pubs", []):
            for a in pub["attachments"]:
                if re.search(r"decision|permit|application|non-technical|supporting|variation", a["title"], re.I):
                    docs.append({"name": a["title"], "url": a["url"], "date": pub["date"]})
        if r["doc_url"] and r["doc_url"].startswith("https://www.gov.uk"):
            docs.append({"name": "GOV.UK publication page", "url": r["doc_url"], "date": r["date"]})
        codes = [r["activity"]] + (["Data Processing, Web Hosting (the harvester named a data center operator)"] if r["dc"] else [])
        return {"name": r["holder"].title() if r["holder"].isupper() else r["holder"], "full_address": r["address"],
                "city": r["authority"], "ai": r["permit"], "codes": codes,
                "permits": [{"number": r["permit"]}], "docs": docs[:8], "lat": r["lat"], "lon": r["lon"],
                "gem_plant_id": ea_match[r["permit"]][2]["id"] if matched else ""}
    fac_out = REPO / "batches" / args.scope / "harvest"
    fac_out.mkdir(parents=True, exist_ok=True)
    facilities = {"scope": args.scope, "generated": dt.datetime.now().isoformat(timespec="seconds"),
                  "source": "Environment Agency installations register and GOV.UK permit publications",
                  "matched": [fac(r, True) for r in ea_rows if r["permit"] in ea_match and (r["dc"] or r["power"])],
                  "unmatched": [fac(r, False) for r in unmatched_ea]}
    (fac_out / "facilities.json").write_text(json.dumps(facilities, indent=1, default=str))

    dc_sites = [r for r in ea_rows if r["dc"]]
    summary = [f"# United Kingdom permit harvest, {dt.date.today()}", "",
               f"- GEM plants: {len(plants)}; plant indexes written: {written}.",
               f"- Environment Agency register: {ea_total} installations, {len(ea_rows)} with combustion; "
               f"{len(ea_match)} tied to {len({v[2]['id'] for v in ea_match.values()})} GEM plants; "
               f"{len(unmatched_ea)} power-like or data center permits with no GEM match "
               f"({sum(1 for r in unmatched_ea if r['dc'])} data centers); {len(other_big)} other large combustion installations.",
               f"- Data center combustion permits on the register: {len(dc_sites)}.",
               f"- GOV.UK publications looked up for {len(focus)} permits; notice sweep found {len(notices)} "
               f"({len(new_notices)} for permits not yet on the register).",
               f"- Planning Inspectorate: {pins_total} projects, {len(pins_rows)} gas-type generating stations, "
               f"{len(pins_match)} tied to GEM plants, {len(unmatched_pins)} not.",
               f"- Energy Consents Unit: {len(ecu_cases)} cases seen, {len(ecu_gas)} gas-like, {len(unmatched_ecu)} with no GEM match."
               + ("" if ecu_ok else " The portal failed part way; rerun."),
               f"- SEPA: {len(sepa_rows)} Industrial Activities authorisations, {len(sepa_match)} tied to GEM plants, "
               f"{len(sepa_power)} power-like with no match." + ("" if sepa_ok else " The API failed part way; rerun."),
               f"- Natural Resources Wales: {sum(len(v) for v in nrw_hits.values())} documents tied to Welsh plants; "
               f"{len(nrw_sweep)} sites from the sweep.",
               f"- Northern Ireland Environment Agency registers: {'reached' if niea_ok else 'no answer (HTTP ' + str(niea_status) + ')'}; "
               "logged for access_audit.py. Northern Ireland plants rest on the other sources, DAERA's register by hand, "
               "and the council and Department for Infrastructure planning portals."]
    (out / "harvest_summary.md").write_text("\n".join(summary) + "\n")
    logf.write(json.dumps({"at": dt.datetime.now().isoformat(timespec="seconds"), "summary": summary}) + "\n")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
