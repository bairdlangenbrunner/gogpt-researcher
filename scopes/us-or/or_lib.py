"""
Shared parts of the Oregon harvesters (scope us-or): harvest_permits.py, harvest_psc.py and harvest_local.py import this one file.

What it holds (all probed 2026-12-10, none needs a person's login):

  Your DEQ Online public records (YDO). Oregon DEQ keeps its air permit record, its permit documents and its public notices in
  "Your DEQ Online", an Angular app at https://ydo.oregon.gov/pub/pub-rcd/ (the same app answers at
  ordeq-edms-public.govonlinesaas.com). The app calls a JSON service at https://ordeq-edms-service.govonlinesaas.com. The page's own
  script signs in as the portal's built-in public inquiry user (POST /Anon/Authentication/LoginUserAPI, the user name and password
  are written in the app's public script and are not a person's credentials) and gets a token that lasts a day. With the token:
    POST /Anon/PublicInquiry/GetPermitByCriteria        {"condition": {"filter": <text>, "sort", "size", "page"}, ...}  permits
    POST /Anon/PublicInquiry/GetSubmissionByCriteria    {"condition": {...}, "publicNoticeOnly": true}                  applications and notices
    GET  /Anon/PublicInquiry/GetPermitSubmissionIssuances/<product>/<permit rid>   the issued permit documents
    GET  /Anon/PublicInquiry/GetSubmission/<product>/<submittal rid>               a submittal's public attachments
    GET  /Storage/GetAttachmentBytes/<schema>/<attachment rid>/?token=<token>      the PDF itself
  Air records are product "air-nei" (schema AirNEI). The filter matches a facility's name, address and permit number.
  DEQ's older air permit site (deqonline.deq.state.or.us/aq/aqpermitsonline, documents before November 2024) is a plain GET form.

Nothing here is cited. A page address a note may cite is the DEQ page or the permit PDF as DEQ serves it; the token address
the harvester saves is only for reading the file within a day (data_center_fleets.py reads it, and it stays valid for a day).
"""
from __future__ import annotations

import csv
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, SIZE, clean_ws, log_download, pick, report_failure  # noqa: E402

SCOPE = "us-or"
STATE = "Oregon"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
SERVICE = "https://ordeq-edms-service.govonlinesaas.com"
PUBLIC_APP = "https://ordeq-edms-public.govonlinesaas.com"
LOGIN = {"uid": "PublicInquiry", "password": "FF7320E8DB8CB5CDA1742572A48", "isPublic": True}
LEGACY = "https://deqonline.deq.state.or.us/aq/aqpermitsonline/"
ECHO = "https://echodata.epa.gov/echo/"

# Permit types kept from YDO (air records only; asbestos, gasoline dispensing and vapor recovery are noise here).
AIR_TYPES = re.compile(r"standard acdp|simple acdp|construction acdp|notice of construction|title v|\bTV\b|electric power|"
                       r"basic acdp|short-term|general - (engine|generator|electric)|acdp general - (engine|electric|generator)", re.I)
NOISE_TYPES = re.compile(r"asbestos|gasoline|vapor recovery|dispens|crematori|grain|dry clean|paint|chrom|boat|"
                         r"sand|gravel|asphalt|rock crush", re.I)
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|biogas|renewable|utilit|light|diesel|portland general|"
                        r"pacificorp|pacific power|avista|idaho power|hermiston|carty|coyote springs|port westward|beaver|"
                        r"klamath|wind chaser|perennial|compressor|lng|nw natural|northwest natural|gas transmission", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|vadata|amazon|aws\b|google|meta platforms|facebook|apple|microsoft|\bqts\b|stack infra|"
                     r"aligned|digital realty|equinix|vantage|flexential|switch\b|cyrusone|compass|princeton digital|prineville data|"
                     r"clop |colocation|hyperscale|compute|cloud|server|crypto|bitcoin|blockchain|\bsi por|stream data|"
                     r"edged|tract\b|nautilus|cologix|ntt\b|iron mountain|pdx\d", re.I)
NOISE_NAME = re.compile(r"lumber|mill\b|timber|forest|plywood|veneer|asphalt|concrete|gravel|rock|aggregate|quarry|dairy|cheese|potato|"
                        r"onion|grain|seed|ethanol|hospital|school|university|college|church|brew|winery|hot mix|batch plant|"
                        r"crematory|cemetery|stores?, inc|safeway|fred meyer|gasoline|chevron|shell\b|arco|fuel", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|"
                       r"megawatt|\bMW\b|\bkWe?\b|kilowatt|MMBtu|horsepower|\bhp\b", re.I)

# Cities where data center campuses and the power plants of the export sit (DEQ's July 2026 list: Hillsboro 16 campuses, The Dalles 3,
# Boardman, Hermiston and Umatilla 16, Bend and Prineville 4). The harvester sweeps each city name through the permit filter.
SWEEP_CITIES = ["Hillsboro", "The Dalles", "Boardman", "Hermiston", "Umatilla", "Prineville", "Bend", "Redmond", "Madras", "Clatskanie",
                "Klamath Falls", "Forest Grove", "Beaverton", "Cornelius", "Troutdale", "Gresham", "Wasco", "Arlington", "Condon",
                "Dallesport", "Irrigon", "Stanfield", "Echo", "Pendleton", "Lebanon", "Eugene", "Medford", "Salem", "Albany"]
CITY_COUNTY = {"hillsboro": "Washington", "forest grove": "Washington", "beaverton": "Washington", "cornelius": "Washington",
               "the dalles": "Wasco", "dallesport": "Klickitat", "boardman": "Morrow", "irrigon": "Morrow", "hermiston": "Umatilla",
               "umatilla": "Umatilla", "stanfield": "Umatilla", "echo": "Umatilla", "pendleton": "Umatilla", "prineville": "Crook",
               "bend": "Deschutes", "redmond": "Deschutes", "madras": "Jefferson", "clatskanie": "Columbia", "klamath falls": "Klamath",
               "arlington": "Gilliam", "condon": "Gilliam", "troutdale": "Multnomah", "gresham": "Multnomah", "wasco": "Sherman",
               "lebanon": "Linn", "eugene": "Lane", "medford": "Jackson", "salem": "Marion", "albany": "Linn"}

# GEM plant -> a name pattern, DEQ source numbers when known (checked on the harvest, never guessed), search terms and the owner pattern.
PLANTS = {
    "L100000402205": {"name": "Beaver power station", "rx": r"beaver (generat|power|plant)|pge beaver", "ids": [],
                      "terms": ["Beaver Generating", "Portland General Electric Beaver"], "owner": r"portland general", "cities": ["clatskanie"]},
    "L100000402206": {"name": "Carty generating station", "rx": r"carty", "ids": [], "terms": ["Carty Generating"],
                      "owner": r"portland general", "cities": ["boardman"]},
    "L100000402207": {"name": "Coyote Springs power station", "rx": r"coyote springs", "ids": [], "terms": ["Coyote Springs"],
                      "owner": r"portland general|avista", "cities": ["boardman"]},
    "L100000401734": {"name": "Coyote Springs II power station", "rx": r"coyote springs (2|ii)|avista.*coyote", "ids": [],
                      "terms": ["Coyote Springs 2", "Avista Coyote Springs"], "owner": r"avista", "cities": ["boardman"]},
    "L100000401672": {"name": "Hermiston generating plant", "rx": r"hermiston generating", "ids": [],
                      "terms": ["Hermiston Generating"], "owner": r"pacificorp|pacific power", "cities": ["hermiston"]},
    "L100000402003": {"name": "Hermiston power project", "rx": r"hermiston power( project| partnership| llc)?\b", "ids": [],
                      "terms": ["Hermiston Power Partnership", "Hermiston Power LLC"], "owner": r"hermiston power", "cities": ["hermiston"]},
    "L100000401679": {"name": "Klamath cogeneration plant", "rx": r"klamath cogen|klamath energy|avangrid.*klamath|klamath falls cogen", "ids": [],
                      "terms": ["Klamath Cogeneration", "Klamath Falls Cogeneration", "Klamath Energy"], "owner": r"avangrid", "cities": ["klamath falls"]},
    "L100000402423": {"name": "Perennial Wind Chaser Station", "rx": r"wind chaser|perennial[- ]wind", "ids": [],
                      "terms": ["Wind Chaser", "Perennial Wind Chaser"], "owner": r"perennial", "cities": ["umatilla", "hermiston"]},
    "L100000409261": {"name": "Port Westward Unit 2 power station", "rx": r"port westward (unit )?(2|ii)|pge port westward 2", "ids": [],
                      "terms": ["Port Westward Unit 2"], "owner": r"portland general", "cities": ["clatskanie"]},
    "L100000402208": {"name": "Port Westward power station", "rx": r"port westward", "ids": [], "terms": ["Port Westward"],
                      "owner": r"portland general", "cities": ["clatskanie"]},
}
OWNER_TERMS = ["Portland General Electric", "PacifiCorp", "Pacific Power", "Avista", "Idaho Power", "Avangrid", "Umatilla Electric",
               "Eugene Water", "Northwest Natural", "NW Natural", "Bonneville Power", "Port of Morrow", "Port of Umatilla"]
DC_TERMS = ["Amazon Data Services", "Vadata", "Google LLC", "Meta Platforms", "Facebook", "Apple Operations", "Microsoft", "QTS",
            "Stack Infrastructure", "Aligned Data", "Digital Realty", "Equinix", "Vantage Data", "Flexential", "Switch Ltd", "CyrusOne",
            "Prineville Data Center", "Data Center", "Compass Datacenters", "Edged", "Tract", "Cologix", "Principal Financial"]


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def iso(s):
    """'2026-03-31T00:00:00' or '3/31/2026' -> '2026-03-31'."""
    s = str(s or "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        return m.group(1)
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def county_of(address):
    m = re.search(r"\(([A-Za-z .'-]+) County\)", address or "")
    return m.group(1).strip() if m else ""


def city_of(address):
    """'79386 Olson Rd, Boardman, OR 97818 (Morrow County)' -> 'Boardman'."""
    m = re.search(r",\s*([A-Za-z .'-]+?),?\s+(?:OR|Oregon|WA)\b", address or "")
    return m.group(1).strip().title() if m else ""


# ------------------------------------------------------------------- YDO ---
class Ydo:
    """A session on DEQ's public records service. Every call retries three times and reports a give-up to fetch.py's log."""

    def __init__(self, session=None):
        self.s = session or requests.Session()
        self.s.headers.update({**UA, "Origin": PUBLIC_APP, "Content-Type": "application/json"})
        self.token = ""

    def login(self):
        try:
            r = self.s.post(SERVICE + "/Anon/Authentication/LoginUserAPI", data=json.dumps(LOGIN), timeout=60)
            self.token = r.json()["data"]["token"]
            self.s.headers["Authorization"] = "Bearer " + self.token
        except (requests.RequestException, KeyError, ValueError, TypeError) as e:
            report_failure(SERVICE + "/Anon/Authentication/LoginUserAPI", "000", f"YDO public sign-in failed: {type(e).__name__}")
        return bool(self.token)

    def call(self, method, path, body=None, tries=3):
        if not self.token and not self.login():
            return None
        last = ""
        for i in range(tries):
            try:
                r = self.s.request(method, SERVICE + path, data=json.dumps(body) if body is not None else None, timeout=120)
                if r.status_code == 401 and i == 0:
                    self.token = ""
                    self.s.headers.pop("Authorization", None)
                    if self.login():
                        continue
                if r.status_code == 200:
                    j = r.json()
                    if j.get("ok"):
                        return j.get("data")
                    last = f"service answered not ok: {str(j.get('msg'))[:80]}"
                else:
                    last = f"status {r.status_code}"
            except (requests.RequestException, ValueError) as e:  # noqa: BLE001
                last = type(e).__name__
            time.sleep(3 * (i + 1))
        report_failure(SERVICE + path, "000", f"YDO call failed three times: {last}")
        return None

    def search_permits(self, text, max_pages=12, size=200, product="air-nei"):
        """Every permit record whose facility name, address or number holds `text` (air records only when product is set)."""
        out, page, total = [], 1, None
        while page <= max_pages:
            body = {"condition": {"sort": "IssuedDate DESC", "size": size, "page": page, "filter": text},
                    "radius": {"distant": 0}, "pmtEffDate": {"showRange": False}, "pmtExpDate": {"showRange": False},
                    "pmtIssuedDate": {"showRange": False}, "envInterest": [], "pmtTypes": [], "pmtStatus": []}
            d = self.call("POST", "/Anon/PublicInquiry/GetPermitByCriteria", body)
            if not d:
                break
            total = d.get("total", 0)
            out += parse_permits(d.get("list"), product)
            if page * size >= total:
                break
            page += 1
        return out

    def search_notices(self, text="", max_pages=6, size=200):
        """Submittals out for public comment (every program); the caller keeps the air ones."""
        out, page = [], 1
        while page <= max_pages:
            body = {"condition": {"sort": "SubDate DESC", "size": size, "page": page, "filter": text},
                    "publicNoticeOnly": True, "radius": {"distant": 0}}
            d = self.call("POST", "/Anon/PublicInquiry/GetSubmissionByCriteria", body)
            if not d:
                break
            out += parse_notices(d.get("list"))
            if page * size >= d.get("total", 0):
                break
            page += 1
        return out

    def issuances(self, product, permit_rid):
        return parse_attachments(self.call("GET", f"/Anon/PublicInquiry/GetPermitSubmissionIssuances/{product}/{permit_rid}"))

    def submittal(self, product, sub_rid):
        d = self.call("GET", f"/Anon/PublicInquiry/GetSubmission/{product}/{sub_rid}") or {}
        atts = [a for a in (d.get("subWorkTaskAttachments") or []) + (d.get("subAttachments") or []) if a.get("publicInd", "Y") == "Y"]
        return parse_attachments(atts)

    def file_url(self, schema, rid):
        """The address that serves one attachment's bytes for the day this session's token lasts."""
        return f"{SERVICE}/Storage/GetAttachmentBytes/{schema}/{rid}/?token={self.token}"


def parse_permits(rows, product="air-nei"):
    out = []
    for r in rows or []:
        if product and r.get("product") != product:
            continue
        addr = r.get("facLocAddress") or ""
        out.append({"rid": r.get("permitRid"), "product": r.get("product"), "number": clean_ws(r.get("permitNumber")),
                    "type": clean_ws(r.get("permitTypeName")), "status": clean_ws(r.get("permitStatusName")),
                    "name": clean_ws(r.get("facilityName")), "address": clean_ws(addr), "county": county_of(addr), "city": city_of(addr),
                    "issued": iso(r.get("issuedDate")), "effective": iso(r.get("effectiveDate")), "expiration": iso(r.get("expiredDate")),
                    "facility_rid": r.get("facilityRid"),
                    "review": f"{PUBLIC_APP}/pub/pub-rcd/permits/review/{r.get('productRid')}/{r.get('permitRid')}"})
    return out


def parse_notices(rows):
    out = []
    for r in rows or []:
        addr = r.get("facLocAddress") or ""
        out.append({"rid": r.get("subRid"), "product": r.get("product"), "program": clean_ws(r.get("program")),
                    "business": clean_ws(r.get("facilityName")), "application": clean_ws(r.get("applicationName")),
                    "location": clean_ws(addr), "county": county_of(addr), "date": iso(r.get("subDate")),
                    "comment_start": iso(r.get("publicCommentStartDate")), "deadline": iso(r.get("publicCommentEndDate")),
                    "status": clean_ws(r.get("subStatusName")), "description": clean_ws(r.get("applicationName")), "links": []})
    return out


def parse_attachments(rows):
    out = []
    for a in rows or []:
        if (a.get("fileType") or "").lower() not in ("application/pdf", "") and not str(a.get("fileName", "")).lower().endswith(".pdf"):
            continue
        out.append({"rid": a.get("rid"), "schema": a.get("schemaName") or "AirNEI", "name": clean_ws(a.get("name") or a.get("fileName")),
                    "filename": a.get("fileName") or "", "size": a.get("fileSize"), "date": iso(a.get("issueDate") or a.get("createdDate"))})
    return out


KEEP_DOC = re.compile(r"permit|review report|statement|application|fact sheet|notice of (construction|intent)|public notice", re.I)
SKIP_DOC = re.compile(r"cover letter|transmittal|invoice|receipt|comment response|certified mail|e-?mail", re.I)


def pick_attachments(atts, limit):
    """The issued permit first, then a review report or application, then a public notice; letters and receipts are skipped."""
    def rank(a):
        n = a["name"]
        if SKIP_DOC.search(n):
            return 9
        if re.search(r"permit\b", n, re.I) and not re.search(r"application", n, re.I):
            return 0
        if re.search(r"review report|statement of basis", n, re.I):
            return 1
        if re.search(r"application", n, re.I):
            return 2
        return 3 if KEEP_DOC.search(n) else 8
    seen, out = set(), []
    for a in sorted(atts, key=rank):
        if rank(a) < 8 and a["rid"] not in seen:
            seen.add(a["rid"])
            out.append(a)
    return out[:limit]


# ------------------------------------------------------------- documents ---
def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)}


def save_pdf(ydo, att, path, route):
    """Download one attachment into the cache (reused on a later run). Returns (state, text)."""
    if not path.exists():
        url = ydo.file_url(att["schema"], att["rid"])
        for i in range(3):
            try:
                r = requests.get(url, headers=UA, timeout=240)
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    path.write_bytes(r.content)
                    log_download(path, f"{SERVICE}/Storage/GetAttachmentBytes/{att['schema']}/{att['rid']}/", route)
                    break
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        else:
            report_failure(f"{SERVICE}/Storage/GetAttachmentBytes/{att['schema']}/{att['rid']}/", "000", "attachment did not download three times")
            return "not read", ""
    text = pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, f"{SERVICE}/Storage/GetAttachmentBytes/{att['schema']}/{att['rid']}/", route + " (text of the saved PDF)")
    return ("read" if text.strip() else "saved, no text layer"), text


# ---------------------------------------------------------------- plants ---
def load_plants(wanted=None, csv_path=None):
    out = {}
    with open(csv_path or CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != STATE:
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"],
                                     "owners": (r["Owner(s)"] or "").lower(), "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def is_power(f):
    blob = f["name"]
    if DC_NAME.search(blob):
        return True
    if NOISE_NAME.search(blob):
        return False
    return bool(POWER_NAME.search(blob))


def plant_of(f):
    """The GEM plant a permit record belongs to: hand-checked numbers first, then the name pattern. A bare owner match never decides."""
    for pid, p in PLANTS.items():
        if f.get("number") and f["number"] in p["ids"]:
            return pid
    hits = [pid for pid, p in PLANTS.items() if re.search(p["rx"], f["name"], re.I)]
    # the most specific (longest) pattern wins: "Port Westward Unit 2" over "Port Westward"
    hits.sort(key=lambda pid: len(PLANTS[pid]["rx"]), reverse=True)
    return hits[0] if hits else ""


def loose_plants(f):
    """Plants whose owner pattern matches the record's name and whose city is the record's city. Several plants can share the same owner
    and city (Carty and Coyote Springs at Boardman), so the caller lists the record under each and says the match is loose."""
    city = (f.get("city") or "").lower()
    return [pid for pid, p in PLANTS.items() if city in p.get("cities", []) and re.search(p["owner"], f["name"], re.I)]


def air_candidate(f):
    """A permit record worth reading: power-like or data center name, or a Standard or Simple ACDP or Title V in a sweep city."""
    if NOISE_TYPES.search(f["type"]):
        return False
    if is_power(f):
        return True
    if NOISE_NAME.search(f["name"]):
        return False
    return bool(re.search(r"standard acdp|simple acdp|title v|\bTV\b", f["type"], re.I) and f["city"].lower() in CITY_COUNTY)


def fac_line(f):
    return (f"- Permit record{' (' + f['how'] + ')' if f.get('how') else ''}: {f['name']}, number {f['number']}, {f['type']}, {f['status']}, issued {f['issued'] or 'date not shown'}"
            + (f", expires {f['expiration']}" if f["expiration"] else "") + (f", {f['address']}" if f["address"] else "")
            + f". DEQ record: {f['review']}")


def contract_facility(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky, Idaho and South Dakota write; data_center_fleets.py and build_state_brief.py read it)."""
    return {"key": f"permit-{f['number']}-{f['rid']}", "name": f["name"], "source": "Oregon DEQ Your DEQ Online", "company": "",
            "county": f["county"], "city": f["city"], "address": f["address"], "codes": ["Oregon DEQ", f["type"]],
            "afid": f["number"], "permits": [{"number": f["number"], "type": f["type"], "status": f["status"] or f["effective"]}],
            "docs": [{"name": d["name"], "url": d["url"], "date": f["issued"]} for d in docs if d["state"] in ("read", "listed")],
            "activities": []}
