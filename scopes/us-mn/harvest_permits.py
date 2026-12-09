"""
Harvest Minnesota air permits before a research sweep (scope us-mn).

One agency, the Minnesota Pollution Control Agency (MPCA), issues every air permit in the state. Its records sit in four
places. What was found on 2026-12-09:

  1. What's in My Neighborhood (WIMN), https://webapp.pca.state.mn.us/wimn. The site is an Angular app over a public JSON
     service at https://services.pca.state.mn.us/api/v1/wimn/. Every call is behind a Radware bot check that curl and curl_cffi
     do not pass but a real Chrome does (see mn_browser.py, which also saves the permit PDFs, because Chrome's own PDF viewer
     keeps the bytes of a PDF). Calls used:
       sites?nameSearchString=<words>&activityTypeCode=AQ     one row per site (siteId, name, owner, city, county, point)
       sites?cityName=<city>&activityTypeCode=AQ              every air quality site in a city
       sites/activities?siteId=<id>                           the site's programs; AQ rows carry the permit number (activityId) and SIC
       sites/permit-actions?siteId=<id>                       every permit action with its date and type
       sites/documents?siteId=<id>                            every document, with documentId, date, title and type
       sites/documents/document?documentId=<id>               the file itself (permits, technical support documents)
  2. MPCA public notices, https://comment.pca.state.mn.us/projects (EngagementHQ, plain requests work). One page per draft
     permit with the public notice, the draft permit and the technical support document as files. Air permit pages end in
     "-air-permit".
  3. Environmental Quality Board environmental review projects,
     https://web-api.pca.state.mn.us/eqb-submittal/projects/search/<count>?title=<words>&pub-date-from=<date> (plain JSON; the
     number in the path is how many rows to return). Environmental assessment worksheets (EAW), alternative urban areawide
     reviews (AUAR) and impact statements, which a large data center or a gas plant goes through before the MPCA issues a permit.
  4. EPA ECHO air facilities (SIC 4911, 4931, 7374) as a cross-check, with plain requests.

Not read: the MPCA permit application tracker (a Tableau dashboard at data.pca.state.mn.us/views/Permitapplicationtracker; its
csv export returns only a count) and the "Air permit applications received" dashboard; see coverage.json for the human wall.

Steps:
  1. Search WIMN by name for every GEM plant and owner, by city for the data center cities and by data center words statewide.
  2. For each air quality site that looks like a power or data center site, read its activities, actions and documents.
  3. Match sites to GEM plants by name, download the newest permit documents and read them for engine, turbine and boiler sizes.
  4. Read the public notice list and the EQB database; list ECHO facilities that match nothing.
  5. Write scopes/us-mn/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and, in batches/us-mn/harvest/,
     facilities.json (the shape data_center_fleets.py reads: unmatched and matched lists with name, codes, city, county,
     permits and docs) and harvest_summary.md.

Smoke run (a few plants, no statewide sweep):
    python scopes/us-mn/harvest_permits.py --plants L100000103997,L100000402287 --no-statewide --docs 2
A full run is about 400 service calls (a few minutes) plus the document downloads.

Nothing here is cited; the addresses it prints are addresses a note may cite. A permit document address from WIMN
(documents/document?documentId=...) only opens in a browser that has passed the bot check, so the sweep cites the permit by
number and date and quotes the page; a human can open it from WIMN.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import quote, urlencode

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE))
from harvest_lib import CSV, REPO, SIZE, clean_ws, harvest_out, log_download, norm_county, report_failure  # noqa: E402
from mn_browser import Browser  # noqa: E402

SCOPE = "us-mn"
API = "https://services.pca.state.mn.us/api/v1/wimn/"
NOTICES = "https://comment.pca.state.mn.us"
EQB = "https://web-api.pca.state.mn.us/eqb-submittal/projects/search/"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# GEM plant id -> (WIMN name searches, regex that ties a WIMN site name or owner to the plant)
PLANTS = {
    "L100001047926": (["amazon data", "amazon web services"], r"amazon"),
    "L100000103997": (["black dog"], r"black dog"),
    "L100000402137": (["blue lake"], r"blue lake"),
    "L100000103998": (["boswell"], r"boswell"),
    "L100000401987": (["cambridge"], r"cambridge.{0,30}(station|peaking|generat|power)|great river.{0,40}cambridge"),
    "L100000402020": (["cannon falls"], r"cannon falls (energy|power|generat)"),
    "L100000407483": (["cascade creek", "rochester public utilities"], r"cascade creek|rochester public utilities"),
    "L100000401988": (["elk river"], r"elk river.{0,30}(station|peaking|power|generat|energy)|great river.{0,40}elk river"),
    "L100000402093": (["faribault energy", "minnesota municipal power"], r"faribault energy"),
    "L100000408058": (["pine bend", "flint hills"], r"flint hills resources.{0,20}pine bend|pine bend (refin|plant)"),
    "L100001047815": (["glencoe"], r"glencoe (light|power|electric|municipal)"),
    "L100000104685": (["high bridge"], r"high bridge"),
    "L100000402006": (["hutchinson utilities", "hutchinson plant"], r"hutchinson (utilities|plant|power)"),
    "L100001047793": (["inver hills"], r"inver hills"),
    "L100000401675": (["cottage grove", "lsp"], r"cottage grove (cogen|power|energy)|\blsp\b.{0,20}(cottage|cogen|power|energy)"),
    "L100000401989": (["lakefield"], r"lakefield (junction|generat|power)"),
    "L100001047834": (["lyon county generating", "lyon county"], r"lyon county (generat|power|combustion)"),
    "L100000402287": (["mankato energy"], r"mankato energy"),
    "L100001064650": (["minnesota power"], r"(?!)"),
    "L100001047810": (["minnesota river"], r"minnesota river (power|station|generat|plant)"),
    "L100000401990": (["pleasant valley"], r"pleasant valley.{0,30}(station|peaking|generat|power)"),
    "L100000104694": (["riverside"], r"riverside.{0,30}(generat|plant|power|station|repower)|xcel.{0,40}riverside"),
    "L100001047842": (["rochester public utilities", "silver lake"], r"rochester public utilities|silver lake (plant|generat)"),
    "L100001047812": (["shakopee energy"], r"shakopee energy"),
    "L100000402182": (["solway"], r"solway"),
    "L100000409229": (["bonifacius"], r"bonifacius"),
    "L100001047844": (["steele energy", "austin energy station", "southern minnesota municipal"], r"steele energy|austin energy station|owatonna (energy|public utilit|generat|power)"),
    "L100000104006": (["laskin"], r"laskin"),
    "L100001047833": (["westside energy", "rochester public utilities"], r"westside energy"),
    "L100000407865": (["lyon county generating"], r"(?!)"),
}
# Owners searched by name whether or not a plant needs them: power sites of these companies that match no GEM plant are leads.
OWNER_TERMS = ["xcel energy", "northern states power", "great river energy", "otter tail power", "minnesota power", "allete",
               "southern minnesota municipal", "minnesota municipal power", "missouri river energy", "dairyland power",
               "hibbing public utilities", "virginia public utilities", "marshall municipal", "willmar municipal",
               "austin utilities", "owatonna public utilities", "shakopee public utilities", "invenergy", "ethanol power"]
# Data center words and developers searched statewide (name search, air quality sites only).
DC_TERMS = ["data center", "datacenter", "data centre", "hyperscale", "colocation", "tract", "meta platforms", "amazon", "google",
            "microsoft", "qts", "scannell", "oppidan", "geronimo", "archer", "cyrusone", "aligned", "compass datacenters",
            "vantage", "stack infrastructure", "equinix", "switch", "prime data", "digital realty", "applied digital", "crusoe"]
# Cities with a GEM plant or a known data center lead: every air quality site there is read.
CITIES = ["Farmington", "Rosemount", "Hermantown", "Pine Island", "Monticello", "Becker", "North Mankato", "Mankato", "Cannon Falls", "Hampton",
          "Elk River", "Faribault", "Northfield", "Lakeville", "Big Lake", "Rochester", "Owatonna", "Shakopee", "Burnsville", "Dexter",
          "Trimont", "Solway", "Hutchinson", "Cambridge", "Cottage Grove", "Marshall", "Willmar", "Austin", "Hibbing", "Duluth",
          "Cohasset", "Aurora", "Albert Lea", "Ramsey", "Rush City", "Chisago City", "Lindstrom", "Cloquet", "Mountain Iron"]
POWER_SIC = re.compile(r"^(49(11|22|24|31|61)|3511|7374|4953|2911)")
POWER_CLASS = re.compile(r"electric power|fossil fuel electric|natural gas distribution|steam|data processing|web hosting|"
                         r"cogeneration|petroleum refin", re.I)
POWER_NAME = re.compile(r"generat|power (plant|station)|energy (center|park|station|facility)|peaking|cogeneration|combined cycle|"
                        r"\bturbine|electric (plant|station|utilit)|municipal (power|utilit)|public utilit|light and power|"
                        r"data ?cent|datacent|hyperscale|campus|colocation", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|hyperscale|colocation|\b(tract|qts|scannell|oppidan|geronimo|cyrusone|"
                     r"compass|vantage|equinix|aligned|crusoe|stack)\b|amazon|google|microsoft|meta platforms", re.I)
AIR_DOC = re.compile(r"AQ|air|permit|technical support|\bTSD\b|statement of basis|fact sheet|public notice|application", re.I)


def log(msg):
    print(f"[harvest-mn-permits] {msg}", file=sys.stderr, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def date10(s):
    return str(s or "")[:10]


# ----------------------------------------------------------------- network ---

class Net:
    """WIMN calls through a real Chrome (cached on disk), plain requests for the rest. `responder(url)` replaces the
    network in tests: it returns an object (JSON), a string (page) or None."""

    def __init__(self, cache_dir: Path | None = None, responder=None, refresh=False):
        self.cache = cache_dir
        self.responder = responder
        self.refresh = refresh
        self.browser = None
        self.s = requests.Session()
        self.s.headers.update(UA)
        if cache_dir:
            cache_dir.mkdir(parents=True, exist_ok=True)

    def close(self):
        if self.browser:
            self.browser.close()
            self.browser = None

    def wimn(self, path, **params):
        """JSON of one WIMN service call ({} when it did not answer after three tries)."""
        url = API + path + "?" + urlencode({**params, "format": "json"})
        if self.responder:
            return self.responder(url) or {}
        cf = self.cache / (slug(path + "_" + "_".join(f"{k}-{v}" for k, v in sorted(params.items()))) + ".json") if self.cache else None
        if cf and cf.exists() and not self.refresh:
            return json.loads(cf.read_text(encoding="utf-8"))
        if self.browser is None:
            self.browser = Browser(wait=60, max_requests=25)
        for i in range(3):
            status, mime, text = self.browser.get(url)
            if status == "200" and "json" in mime:
                try:
                    j = json.loads(text)
                except ValueError:
                    j = None
                if j is not None:
                    if cf:
                        cf.write_text(text, encoding="utf-8")
                    return j
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "WIMN call not answered after three tries through Chrome")
        return {}

    def get_json(self, url, params=None):
        if self.responder:
            return self.responder(url + ("?" + urlencode(params) if params else "")) or {}
        for i in range(3):
            try:
                r = self.s.get(url, params=params, timeout=(20, 90))
                if r.status_code == 204:   # the Environmental Quality Board service answers 204, no body, when nothing matches
                    return []
                if r.status_code == 200:
                    return r.json()
            except (requests.RequestException, ValueError):
                pass
            time.sleep(2 * (i + 1))
        report_failure(url, "000", "JSON call failed three times")
        return {}

    def get_text(self, url):
        if self.responder:
            r = self.responder(url)
            return r if isinstance(r, str) else None
        for i in range(3):
            try:
                r = self.s.get(url, timeout=(20, 90))
                if r.status_code == 200:
                    return r.text
            except requests.RequestException:
                pass
            time.sleep(2 * (i + 1))
        report_failure(url, "000", "page failed three times")
        return None

    def download(self, url, dest: Path, via_browser: bool) -> Path | None:
        if self.responder:
            return None
        if dest.exists() and dest.stat().st_size > 0:
            return dest
        if via_browser:
            if self.browser is None:
                self.browser = Browser(wait=60, max_requests=25)
            got = self.browser.download(url, dest, timeout=120)
            if got:
                log_download(dest, url, "harvest_permits: MPCA WIMN document through Chrome")
            else:
                report_failure(url, "000", "WIMN document did not download through Chrome")
            return got
        # a public notice file address opens a viewer page; the file itself is that address plus /download (a redirect to a signed link)
        get_url = url + "/download" if "comment.pca.state.mn.us" in url and not url.endswith("/download") else url
        for i in range(3):
            try:
                r = self.s.get(get_url, timeout=(20, 120))
                if r.status_code == 200 and r.content and not r.content.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html")):
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(r.content)
                    log_download(dest, url, "harvest_permits: public notice document")
                    return dest
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "document download failed three times")
        return None


# ----------------------------------------------------------------- parsers ---

def parse_sites(j):
    """WIMN site rows with nulls (the service writes the string "null") turned to ''."""
    out = []
    for r in (j or {}).get("data") or []:
        row = {k: ("" if str(v) == "null" else v) for k, v in r.items()}
        out.append({"site_id": str(row.get("siteId") or ""), "name": clean_ws(row.get("siteName")), "owner": clean_ws(row.get("ownerName")),
                    "city": clean_ws(row.get("cityName")).title(), "county": clean_ws(row.get("countyName")),
                    "address": clean_ws(" ".join(x for x in (row.get("addressLine1"), row.get("addressLine2")) if x)),
                    "lat": row.get("lat"), "lon": row.get("long"), "active": row.get("activeSite") == "Y",
                    "classification": clean_ws(row.get("industrialClassification"))})
    return [s for s in out if s["site_id"]]


def parse_activities(j):
    """The air quality activity of a site: the permit id (activityId) and SIC, plus every other program's name."""
    air, other = None, []
    for r in (j or {}).get("data") or []:
        if r.get("activityTypeCode") == "AQ":
            air = {"permit_id": str(r.get("activityId") or ""), "sic": str(r.get("primarySicCode") or ""),
                   "sic_name": clean_ws(r.get("primarySicName")), "active": r.get("active") == "Y",
                   "name": clean_ws(r.get("activityName"))}
        else:
            other.append(clean_ws(r.get("activityTypeName")))
    return air, sorted(set(other))


def parse_actions(j):
    """Air permit actions, newest first: date, type, effective dates."""
    rows = []
    for r in (j or {}).get("data") or []:
        if r.get("activityTypeCode") not in ("AQ", None, ""):
            continue
        rows.append({"date": date10(r.get("actionDate")), "type": clean_ws(r.get("actionTypeName")),
                     "start": date10(r.get("effectiveStartDate")), "end": date10(r.get("effectiveEndDate"))})
    return sorted(rows, key=lambda x: x["date"], reverse=True)


def parse_documents(j):
    out = []
    for r in (j or {}).get("data") or []:
        size = re.search(r"\d+", str(r.get("documentFileSize") or ""))
        out.append({"id": str(r.get("documentId") or ""), "date": date10(r.get("documentDate")),
                    "title": clean_ws(r.get("documentTitle")), "type": clean_ws(r.get("documentType")),
                    "mime": clean_ws(r.get("documentMimeType")), "bytes": int(size.group()) if size else 0})
    return [d for d in out if d["id"]]


def doc_url(doc_id):
    return f"{API}sites/documents/document?documentId={doc_id}"


def permit_number(title):
    """'03700003-103-AQPERMIT.PDF' -> '03700003-103'."""
    m = re.search(r"\b(\d{8}-\d{3})\b", title or "")
    return m.group(1) if m else ""


def air_permit_docs(docs, limit):
    """The newest air permit files (final permits, technical support documents, notices), at most `limit`, a document of
    a single permit number counted once. Solid waste, tank and cleanup files are left out."""
    keep = []
    for d in sorted(docs, key=lambda x: x["date"], reverse=True):
        t = f"{d['title']} {d['type']}"
        if re.search(r"SW-\d|LS#|closure|remedial|petroleum|tank|stormwater|feedlot", t, re.I):
            continue
        if re.search(r"AQPERMIT|AQ ?permit|final permit|technical support|\bTSD\b|statement of basis|fact sheet|public notice|air", t, re.I) \
                and d["date"] >= "1998":
            keep.append(d)
    return keep[:limit]


def parse_notice_list(html):
    """(slug, title) of every project on the public notice page; air permit projects end in -air-permit."""
    out, seen = [], set()
    for href, inner in re.findall(r'<a [^>]*href="(/[a-z0-9][a-z0-9-]*)"[^>]*>(.*?)</a>', html or "", re.S):
        title = clean_ws(re.sub(r"<[^>]+>", " ", inner)).replace("&amp;amp;", "&").replace("&amp;", "&")
        if href in seen or not title or href in ("/projects", "/terms", "/privacy", "/moderation", "/accessibility", "/technical_support", "/cookie_policy"):
            continue
        seen.add(href)
        out.append({"slug": href.strip("/"), "title": title, "url": NOTICES + href,
                    "air": href.endswith("-air-permit") or "air permit" in title.lower()})
    return out


def parse_notice_page(html, url=""):
    """Files and key dates of one public notice project page."""
    docs = []
    for href, inner in re.findall(r'<a [^>]*href="(https://comment\.pca\.state\.mn\.us/\d+/widgets/\d+/documents/\d+)"[^>]*>(.*?)</a>', html or "", re.S):
        docs.append({"name": clean_ws(re.sub(r"<[^>]+>", " ", inner)), "url": href, "date": ""})
    text = clean_ws(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", html or "", flags=re.S))
    m = re.search(r"We invite you to comment on (.{20,400}?)\.\s", text)
    what = m.group(1) if m else ""
    dates = re.findall(r"(Public Comment Period (?:Begins|Ends))[^0-9A-Za-z]{0,40}([A-Z][a-z]+ \d{1,2}, \d{4})", text)
    return {"what": what, "docs": docs, "dates": [f"{a}: {b}" for a, b in dates]}


def parse_eqb(rows):
    out = []
    for r in rows if isinstance(rows, list) else []:
        d = r.get("projectDetails") or {}
        e = r.get("eawDocument") or {}
        loc = r.get("location") or {}
        out.append({"title": clean_ws(r.get("projectTitle")), "service": clean_ws(r.get("service")),
                    "ai_id": r.get("aiId"), "si_id": r.get("siId"),
                    "url": f"https://webapp.pca.state.mn.us/eqb-search/project-detail/{r.get('aiId')}?siId={r.get('siId')}",
                    "summary": clean_ws(d.get("projectSummary") or e.get("summaryDescription"))[:700],
                    "published": date10(r.get("monitorPubDate")), "comment_end": date10(r.get("commentPeriodEndDate")),
                    "decision": date10(e.get("dateOfDecision")), "location": clean_ws(json.dumps(loc)) if loc else ""})
    return out


# ----------------------------------------------------------------- matching ---

def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Minnesota":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"],
                                     "county": norm_county(r["Local area (taluk, county)"]).title(),
                                     "statuses": set(), "owners": set()})
            p["statuses"].add(r["Status"])
            p["owners"].add(r["Owner(s)"])
    return list(out.values())


def is_power(site, air):
    sic = (air or {}).get("sic", "")
    return bool(POWER_SIC.match(sic) or POWER_CLASS.search(site.get("classification", "")) or POWER_NAME.search(site.get("name", ""))
                or POWER_NAME.search(site.get("owner", "")))


def matches(pid, site):
    pat = PLANTS.get(pid, ([], r"(?!)"))[1]
    if not re.search(pat, f"{site['name']} {site['owner']}", re.I):
        return False
    # a name hit must also read like a generating, refining or data center site, so a paving company on the same road is not matched
    return bool(POWER_NAME.search(site["name"] + " " + site["owner"]) or POWER_CLASS.search(site.get("classification", ""))
                or re.search(r"energy|power|electric|utilit|refin|light|plant|station|amazon", site["name"] + " " + site["owner"], re.I))


# ------------------------------------------------------------------ reading ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def file_text(path):
    """Text of a downloaded permit file: a PDF, a Word file or plain text."""
    head = Path(path).read_bytes()[:8]
    if head.startswith(b"%PDF"):
        return pdf_text(path)
    if head.startswith(b"PK"):
        try:
            with zipfile.ZipFile(path) as z:
                xml = z.read("word/document.xml").decode("utf-8", "replace")
            return re.sub(r"<[^>]+>", " ", re.sub(r"</w:p>", "\n", xml))
        except (KeyError, zipfile.BadZipFile):
            return ""
    return Path(path).read_text(errors="replace")


ENGINE = re.compile(r"emergency (generator|engine)|\bEGU\b|reciprocating|diesel|combustion turbine|combined cycle|simple cycle|"
                    r"boiler|generator|engine|turbine|cooling tower", re.I)


def doc_facts(text):
    """Lines of a permit that give size and kind of equipment, and the permit's type and dates."""
    lines = [clean_ws(x) for x in re.split(r"\n+", text)]
    size = [x for x in lines if SIZE.search(x) and ENGINE.search(x) and 20 < len(x) < 300]
    kind = [x for x in lines if re.search(r"(title v|state permit|part 70|synthetic minor|capped|reissu|major amendment|"
                                         r"effective date|issue date|expiration date)", x, re.I) and 15 < len(x) < 240]
    seen, out = set(), {}
    for k, v in (("equipment_sizes", size), ("permit_type_and_dates", kind)):
        keep = []
        for x in v:
            if x not in seen:
                seen.add(x)
                keep.append(x)
            if len(keep) >= 14:
                break
        out[k] = keep
    return out


def read_docs(net, folder, docs, via_browser, limit_text=True):
    """Download and read each document; return the list with state and facts."""
    out = []
    for d in docs:
        ext = ".pdf" if "pdf" in d.get("mime", "").lower() or d.get("name", "").lower().endswith(".pdf") else ".bin"
        dest = folder / f"{slug(d.get('id') or d.get('name'))}{ext}"
        got = net.download(d["url"], dest, via_browser)
        rec = dict(d, state="not downloaded")
        if got:
            text = file_text(got)
            if text.strip():
                tf = got.with_suffix(".txt")
                tf.write_text(text, encoding="utf-8")
                log_download(tf, d["url"], "harvest_permits: text of the saved permit file")
                rec.update(state="read", facts=doc_facts(text), file=str(got.relative_to(REPO)) if REPO in got.parents else str(got))
            else:
                rec.update(state="downloaded, no text layer (scanned: read it by eye or run OCR)", file=str(got))
        out.append(rec)
    return out


# ------------------------------------------------------------------ outputs ---

def site_block(s):
    L = [f"- WIMN site {s['site_id']}: {s['name']} ({s['city'] or 'city blank'}, {s['county']} County), owner {s['owner'] or 'blank'}, "
         f"{'active' if s['active'] else 'inactive'}, {s.get('classification') or 'no industry text'}"]
    air = s.get("air")
    if air:
        L.append(f"    - Air permit id {air['permit_id']}, SIC {air['sic'] or 'blank'} {air['sic_name']}, "
                 f"{'active' if air['active'] else 'inactive'}")
    for a in (s.get("actions") or [])[:6]:
        L.append(f"    - Permit action {a['date']}: {a['type']} (effective {a['start']} to {a['end'] or 'open'})")
    for d in s.get("docs") or []:
        L.append(f"    - Document {d['id']} dated {d['date']}, {d['title']} ({d['type']}), state: {d.get('state', 'listed')}")
        for k, v in (d.get("facts") or {}).items():
            for line in v[:5]:
                L.append(f"        - {k}: {line}")
    L.append(f"    - Record page: https://webapp.pca.state.mn.us/wimn/site/{s['site_id']}")
    return L


def write_index(path, plant, sites, notices, eqb):
    L = [f"# Minnesota air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the MPCA What's in My Neighborhood service (every air permit, action and document), the MPCA public notice "
         "list, and the Environmental Quality Board project database. A WIMN document opens only in a browser that has passed the "
         "agency's bot check; cite the permit by number and date and quote its page. Public notice files open anywhere.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not sites and not notices and not eqb:
        L += ["Nothing matched this plant by name in WIMN, the public notice list or the Environmental Quality Board database. That does not "
              "mean it has no permit. Search WIMN by the owner and by the city, and check the facilities in _unmatched.md. If a permit is "
              "still missing, say so in the note and name the MPCA air permit contact as the person who can send it.", ""]
    for s in sites:
        L += site_block(s)
    for n in notices:
        L.append(f"- Public notice: {n['title']} at {n['url']}. {n.get('what', '')} " + "; ".join(n.get("dates") or []))
        for d in n.get("docs") or []:
            L.append(f"    - File {d['name']}: {d['url']} ({d.get('state', 'listed')})")
    for e in eqb:
        L.append(f"- Environmental review: {e['title']} ({e['service']}), published {e['published'] or 'date blank'}, comments end "
                 f"{e['comment_end'] or 'blank'}, {e['url']}. {e['summary'][:300]}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_facility(site, plant_ids=None, notices=()):
    """The shared facilities.json shape that data_center_fleets.py reads."""
    air = site.get("air") or {}
    permits = []
    for pn in ([air.get("permit_id")] if air.get("permit_id") else []) + [permit_number(d["title"]) for d in site.get("docs") or []]:
        if pn and pn not in [p["number"] for p in permits]:
            permits.append({"number": pn, "type": "Air", "status": "active" if air.get("active") else "inactive"})
    docs = [{"name": d["title"], "url": doc_url(d["id"]), "date": d["date"]} for d in site.get("docs") or []]
    for n in notices:
        docs += [{"name": d["name"], "url": d["url"], "date": ""} for d in n.get("docs") or []]
    codes = [c for c in (air.get("sic"), site.get("classification")) if c]
    apps = [{"number": "", "type": "public notice draft permit", "received": ""} for _ in notices]
    return {"key": f"wimn-{site['site_id']}", "name": site["name"], "source": "MPCA WIMN", "company": site.get("owner", ""),
            "county": site.get("county", ""), "city": site.get("city", ""), "address": site.get("address", ""), "codes": codes,
            "site_id": site["site_id"], "permits": permits, "docs": docs, "applications": apps, "activities": [],
            "plant_ids": list(plant_ids or [])}


def air_notice_matches(pid, notice):
    pat = PLANTS.get(pid, ([], r"(?!)"))[1]
    return bool(re.search(pat, notice["title"], re.I))


# --------------------------------------------------------------------- main ---

def gather_sites(net, plants, statewide, log=log):
    """Candidate sites: id -> site dict with `found_by`. Every site is an air quality site (activityTypeCode=AQ)."""
    pool = {}

    def add(rows, how):
        for s in rows:
            e = pool.setdefault(s["site_id"], dict(s, found_by=[]))
            if how not in e["found_by"]:
                e["found_by"].append(how)

    for p in plants:
        for term in PLANTS.get(p["id"], ([], ""))[0]:
            add(parse_sites(net.wimn("sites", nameSearchString=term, activityTypeCode="AQ")), f"name {term}")
        log(f"searched {p['name']}")
    if statewide:
        for term in OWNER_TERMS:
            add(parse_sites(net.wimn("sites", nameSearchString=term, activityTypeCode="AQ")), f"owner {term}")
        for term in DC_TERMS:
            add(parse_sites(net.wimn("sites", nameSearchString=term, activityTypeCode="AQ")), f"data center word {term}")
        for city in CITIES:
            add(parse_sites(net.wimn("sites", cityName=city, activityTypeCode="AQ")), f"city {city}")
        log(f"statewide searches done: {len(pool)} candidate sites")
    return pool


def read_site(net, s, docs_n, folder, no_docs):
    """Activities, actions and the newest permit documents of one site."""
    air, other = parse_activities(net.wimn("sites/activities", siteId=s["site_id"]))
    s["air"] = air
    s["other_programs"] = other
    s["actions"] = parse_actions(net.wimn("sites/permit-actions", siteId=s["site_id"])) if air else []
    docs = parse_documents(net.wimn("sites/documents", siteId=s["site_id"])) if air else []
    s["all_docs"] = len(docs)
    pick = air_permit_docs(docs, docs_n)
    s["docs"] = [dict(d, url=doc_url(d["id"])) for d in pick]
    if pick and not no_docs:
        s["docs"] = read_docs(net, folder, s["docs"], via_browser=True)
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--docs", type=int, default=3, help="permit documents read per matched site (newest first)")
    ap.add_argument("--no-statewide", action="store_true", help="skip the owner, data center word and city sweeps and ECHO")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no document downloads")
    ap.add_argument("--refresh", action="store_true", help="ignore the cached WIMN answers")
    ap.add_argument("--max-unmatched", type=int, default=60, help="unmatched power-like sites whose activities and documents are read")
    args = ap.parse_args()

    out_dir = harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    stamp = time.strftime("%Y-%m-%d")
    net = Net(cache_dir=out_dir / "api", refresh=args.refresh)
    try:
        run(net, plants, args, out_dir, hv, stamp)
    finally:
        net.close()


def run(net, plants, args, out_dir, hv, stamp):
    statewide = not args.no_statewide
    pool = gather_sites(net, plants, statewide)
    # which sites belong to a plant
    plant_sites = {p["id"]: [s for s in pool.values() if matches(p["id"], s)] for p in plants}
    matched_ids = {s["site_id"] for ss in plant_sites.values() for s in ss}
    # read the matched sites, and the unmatched candidates that look like power or data center sites
    read = {}
    for sid in matched_ids:
        s = pool[sid]
        read_site(net, s, args.docs, out_dir / "docs" / slug(sid), args.no_docs)
        read[sid] = s
        log(f"read matched site {s['name']} ({sid}): {len(s['docs'])} documents")
    unmatched = []
    if statewide:
        cand = [s for s in pool.values() if s["site_id"] not in matched_ids and (POWER_NAME.search(s["name"] + " " + s["owner"])
                                                                             or POWER_CLASS.search(s["classification"]))]
        cand.sort(key=lambda s: (not DC_NAME.search(s["name"]), s["name"].lower()))
        for s in cand[: args.max_unmatched]:
            read_site(net, s, 2, out_dir / "docs" / slug(s["site_id"]), args.no_docs)
            if s.get("air") and is_power(s, s["air"]):
                unmatched.append(s)
                read[s["site_id"]] = s
        log(f"unmatched power-like air sites read: {len(unmatched)} of {len(cand)} candidates")
    # public notices and environmental review
    notice_list = parse_notice_list(net.get_text(NOTICES + "/projects") or "")
    notices = []
    for n in notice_list:
        if n["air"] and (POWER_NAME.search(n["title"]) or DC_NAME.search(n["title"]) or any(air_notice_matches(p["id"], n) for p in plants)):
            n.update(parse_notice_page(net.get_text(n["url"]) or "", n["url"]))
            notices.append(n)
    if notices and not args.no_docs:
        for n in notices:
            n["docs"] = read_docs(net, out_dir / "docs" / "notices" / slug(n["slug"]), [dict(d, id=Path(d["url"]).name) for d in n["docs"][:3]],
                                  via_browser=False)
    eqb = []
    seen_eqb = set()
    for term in ["data center", "datacenter", "generat", "power plant", "natural gas", "energy center", "peaking", "turbine", "hyperscale",
                 "AUAR", "cogeneration", "battery"] if statewide else []:
        rows = parse_eqb(net.get_json(EQB + "200", params={"title": term, "pub-date-from": "2023-01-01"}))
        for e in rows:
            if e["si_id"] not in seen_eqb:
                seen_eqb.add(e["si_id"])
                eqb.append(e)
    for p in plants:
        pat = PLANTS.get(p["id"], ([], r"(?!)"))[1]
        for term in PLANTS.get(p["id"], ([], ""))[0][:1]:
            for e in parse_eqb(net.get_json(EQB + "50", params={"title": term, "pub-date-from": "2020-01-01"})):
                if e["si_id"] not in seen_eqb and re.search(pat, e["title"], re.I):
                    seen_eqb.add(e["si_id"])
                    eqb.append(e)
    # ECHO cross-check
    echo = read_echo(net) if statewide else []
    known_names = {clean_ws(s["name"]).lower() for s in read.values()}
    echo_unmatched = [r for r in echo if clean_ws(r.get("AIRName")).lower() not in known_names]

    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "plants": {}}
    matched_out = []
    for p in plants:
        ss = [read[s["site_id"]] for s in plant_sites[p["id"]] if s["site_id"] in read]
        ns = [n for n in notices if air_notice_matches(p["id"], n)]
        es = [e for e in eqb if re.search(PLANTS.get(p["id"], ([], r"(?!)"))[1], e["title"], re.I)]
        write_index(out_dir / f"{p['id']}.md", p, ss, ns, es)
        index["plants"][p["id"]] = {"name": p["name"], "sites": [s["site_id"] for s in ss], "notices": [n["slug"] for n in ns],
                                    "eqb": [e["si_id"] for e in es],
                                    "docs": [{"id": d["id"], "state": d.get("state"), "title": d["title"]} for s in ss for d in s["docs"]]}
        for s in ss:
            matched_out.append(contract_facility(s, [p["id"]], ns))
    unmatched_out = [contract_facility(s, [], [n for n in notices if re.search(re.escape(s["name"].split()[0]), n["title"], re.I)]) for s in unmatched]
    for r in echo_unmatched:
        unmatched_out.append({"key": f"echo-{r.get('SourceID')}", "name": clean_ws(r.get("AIRName")), "source": "EPA ECHO", "company": "",
                              "county": clean_ws(r.get("AIRCounty")).title(), "city": clean_ws(r.get("AIRCity")).title(),
                              "address": clean_ws(r.get("AIRStreet")), "codes": [c for c in (r.get("FacSICCodes"), r.get("AIRNAICS")) if c],
                              "permits": [], "docs": [{"name": "ECHO facility report", "url": f"https://echo.epa.gov/detailed-facility-report?fid={r.get('RegistryID')}", "date": ""}],
                              "applications": [], "activities": []})
    L = ["# Minnesota facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. "
         "Check engines or turbines of 50 MW or more in total (generating capacity only).", ""]
    for s in unmatched:
        L += [f"## {s['name']} (WIMN site {s['site_id']})"] + site_block(s) + [""]
    for r in echo_unmatched:
        L.append(f"- ECHO only: {clean_ws(r.get('AIRName'))}, {clean_ws(r.get('AIRCity')).title()}, SIC {r.get('FacSICCodes')}, "
                 f"https://echo.epa.gov/detailed-facility-report?fid={r.get('RegistryID')}")
    if not unmatched and not echo_unmatched:
        L.append("None this run.")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    D = ["# Minnesota public notices for power or data center air permits, and environmental review projects", ""]
    for n in notices:
        D.append(f"- {n['title']}: {n['url']} {n.get('what', '')} " + "; ".join(n.get("dates") or []))
    D += ["", "# Air permit public notices on the list now (all)", ""] + [f"- {n['title']}: {n['url']}" for n in notice_list if n["air"]]
    D += ["", "# Environmental Quality Board projects (data center, generation and energy words, since 2023)", ""]
    D += [f"- {e['title']} ({e['service']}), published {e['published'] or 'blank'}, comments end {e['comment_end'] or 'blank'}: {e['url']}. {e['summary'][:240]}"
          for e in eqb]
    (out_dir / "_notices.md").write_text("\n".join(D) + "\n", encoding="utf-8")
    index.update(notices=len(notice_list), air_notices=sum(n["air"] for n in notice_list), eqb=len(eqb), unmatched=[s["site_id"] for s in unmatched])
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv / "facilities.json").write_text(json.dumps({
        "harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out, "matched": matched_out,
        "notices": [{k: v for k, v in n.items() if k != "docs"} for n in notices], "eqb_projects": eqb}, indent=1), encoding="utf-8")
    S = [f"# Minnesota air permit harvest, {stamp}", "",
         f"Plants: {len(plants)}. WIMN air sites found: {len(pool)}. Matched sites: {len(matched_out)}. Unmatched power-like sites read: {len(unmatched)}. "
         f"ECHO facilities with no WIMN match by name: {len(echo_unmatched)}. Public notices on the list: {len(notice_list)} "
         f"({index['air_notices']} air permits). Environmental Quality Board projects kept: {len(eqb)}.", "",
         "The permit application tracker (Tableau) is not read; see coverage.json.", "", "## Matches per GEM plant", ""]
    S += [f"- {v['name']} ({k}): {len(v['sites'])} sites, {len(v['docs'])} documents, {len(v['notices'])} notices, {len(v['eqb'])} environmental review projects"
          for k, v in index["plants"].items()]
    (hv / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    log("done")
    return index


def read_echo(net):
    """ECHO air facilities for SIC 4911, 4931 and 7374 in Minnesota (the answer is a QueryID read through get_qid pages)."""
    rows, seen = [], set()
    for sic in ("4911", "4931", "7374"):
        j = net.get_json(f"{ECHO}.get_facilities", params={"output": "JSON", "p_st": "MN", "p_sic": sic, "p_act": "Y"})
        res = (j or {}).get("Results") or {}
        fac = list(res.get("Facilities") or [])
        if res.get("QueryID") and not fac:
            for page in range(1, 20):
                jj = net.get_json(f"{ECHO}.get_qid", params={"output": "JSON", "qid": res["QueryID"], "pageno": page,
                                                              "qcolumns": "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"})
                got = ((jj or {}).get("Results") or {}).get("Facilities") or []
                fac += got
                if len(got) < 100:
                    break
        for r in fac:
            if r.get("SourceID") not in seen:
                seen.add(r.get("SourceID"))
                rows.append(r)
    return rows


if __name__ == "__main__":
    main()
