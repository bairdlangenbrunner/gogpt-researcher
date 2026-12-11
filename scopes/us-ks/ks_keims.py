"""
The KEIMS Data Explorer reader for Kansas air permits (used by scopes/us-ks/harvest_permits.py).

KEIMS (Kansas Environmental Information Management System, keims.kdhe.ks.gov/nsuite/) is the same Windsor
nSuite platform as Michigan's MiEnviro. In October the Explorer's services answered 400 "Value cannot be
null (uriString)" and the harvest wrote the site search off as needing a login. On 2026-12-10 the same calls
work with no login once each request carries the map page Referer
(https://keims.kdhe.ks.gov/nsuite/nsite/default/map/results). Without the Referer the server answers the
same 400, which looks like a block and is not. What the Explorer gives, all anonymous:

  POST /nsuite/nsite/ss/explorersites    sites by name, by SIC or NAICS code, by permit program, inside a map box
                                         (clusters list their sites, or are split into quarters until they do)
  GET  /nsuite/nsite/ss/api/nsite-explorer/default-mode/profiles/<path>   with queryParams {"filter":[{"id":<site id>}]}
         1-profile/0-site-details, 1-profile/1-sic-and-naics, 2-environmental-interests/1-permits (permit number,
         category, type, status, dates), 2-environmental-interests/2-submissions (applications), 1-profile/2-active-
         public-notices, 4-documents/1-documents (every document of the site with its address)
  GET  /nsuite/ncore/downloadpdf/<id>    the document as a PDF (a Word file is served as a PDF)

Filters are {"attributeName": "SIC Codes" | "NAICS Codes" | "Permit Program" | "Permit Category" | "Site Type",
"attributeValue": ...}. "Permit Program" = "Air" keeps air sites. Kansas names differ from Michigan's
("NAICS Codes", not "1K_Industry NAICS Codes").

Every download is logged with harvest_lib.log_download. Permit PDFs name agency and company staff, so the
PDFs and their text stay under scopes/us-ks/work/ (never committed).
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import REPO, SIZE, lines_of, log_download, pick, report_failure  # noqa: E402

BASE = "https://keims.kdhe.ks.gov/nsuite"
NSITE = f"{BASE}/nsite"
NCORE = f"{BASE}/ncore"
PROFILES = f"{NSITE}/ss/api/nsite-explorer/default-mode/profiles"
REFERER = f"{NSITE}/default/map/results"
KS_BOX = (36.9, 40.1, -102.2, -94.5)   # lat min, lat max, lon min, lon max
AIR = {"attributeName": "Permit Program", "attributeValue": "Air"}
POWER_SICS = ["4911", "4931", "4932", "4939", "4961", "7374"]
POWER_NAICS = ["221111", "221112", "221113", "221114", "221115", "221116", "221117", "221118", "221121", "221122", "221330", "518210"]
# Words searched by name among air sites: power words, the owners and the data center words.
TERMS = ["power station", "power plant", "generating", "generation", "energy center", "electric", "evergy", "westar",
         "sunflower", "midwest energy", "kansas power pool", "kepco", "empire district", "liberty", "board of public utilities",
         "data center", "datacenter", "compute", "digital", "cloud", "turbine", "peaking", "cogeneration", "kansas gas service"]
KEEP_DOC = re.compile(r"permit|application|statement of basis|technical|summary|evaluation|fact sheet|PN\b|public notice|"
                      r"engineering|review|PSD|determination|narrative|notification|emission", re.I)
LOW_DOC = re.compile(r"inspection|stack test|performance test|compliance report|invoice|fee|certified mail|receipt|"
                     r"letter of|annual emission inventory|AEI|DMR", re.I)
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|\bgen\b|boiler|duct burner|hrsg|combined cycle|peaking|"
                       r"diesel|reciprocating|genset", re.I)
MAKER = re.compile(r"manufactur|model\b|caterpillar|cat g|wartsila|w[äa]rtsil[äa]|jenbacher|general electric|\bGE\b|siemens|"
                   r"solar turbines|mitsubishi|cummins|rolls[- ]royce|mtu\b|kohler|generac|waukesha|pratt|ansaldo|hitachi|"
                   r"titan \d|taurus|mars \d|lm ?\d{4}|7ea|7fa|6b\b", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|section \d+|township|located (at|in|on|near|approximately)|"
                      r"physical address|site address|facility address|street address|county,? kansas|ks 6\d{4}|kansas 6\d{4}", re.I)
LATLON = re.compile(r"\b(3[6-9]\.\d{3,})\s*[,;/ ]\s*-?\s*(9[4-9]\.\d{3,}|10[0-2]\.\d{3,})\b")


def log(msg):
    print(f"[keims-ks] {msg}", file=sys.stderr, flush=True)


def iso(s):
    return (s or "")[:10]


def parse_wkt(wkt):
    """'POINT(-97.67 37.33)' -> (37.33, -97.67), or (None, None)."""
    m = re.match(r"\s*POINT\s*\(\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*\)", wkt or "", re.I)
    return (float(m.group(2)), float(m.group(1))) if m else (None, None)


def cluster_rows(x):
    """Sites of one explorersites row: a single site, or every site a cluster lists. A cluster too large to list
    its sites gives {} (the caller splits the map box)."""
    if x.get("clusterCount"):
        try:
            return {c["siteId"]: {"site_id": c["siteId"], "site_name": c["siteName"]} for c in json.loads(x.get("clusterSites") or "[]")}
        except ValueError:
            return {}
    if x.get("siteId"):
        lat, lon = parse_wkt(x.get("geographyWKT"))
        return {x["siteId"]: {"site_id": x["siteId"], "site_name": x.get("siteName") or "", "address": x.get("siteAddress") or "",
                              "city": x.get("city") or "", "zip": x.get("zip") or "", "lat": lat, "lon": lon}}
    return {}


class Keims:
    """The KEIMS Explorer services. Every call carries the map page Referer."""

    def __init__(self, session=None):
        self.s = session or requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA, "Referer": REFERER, "Accept": "application/json, text/plain, */*"})
        self.calls = 0

    def _req(self, method, url, retries=4, **kw):
        last = ""
        for i in range(retries):
            try:
                self.calls += 1
                r = self.s.request(method, url, timeout=180, **kw)
                if r.status_code == 200:
                    return r.json()
                last = f"HTTP {r.status_code} {r.text[:120]}"
            except (requests.RequestException, ValueError) as e:
                last = str(e)[:160]
            time.sleep(3 * (i + 1))
        log(f"{url.split('?')[0]}: {last}")
        report_failure(url.split("?")[0], "000", f"KEIMS Explorer call failed four times ({last[:80]})")
        return None

    def search(self, term="", filters=None, box=KS_BOX):
        body = {"insertUpdateList": [{
            "displayHeight": 900, "displayWidth": 1400, "filterValuesJson": filters or None, "isIncludeUnmappable": True,
            "latitudeMin": str(box[0]), "latitudeMax": str(box[1]), "longitudeMin": str(box[2]), "longitudeMax": str(box[3]),
            "modeId": "default", "searchTerm": term, "responseContentType": "application/json", "filterString": ""}]}
        return self._req("POST", f"{NSITE}/ss/explorersites", json=body) or {}

    def sites(self, term="", filters=None, box=KS_BOX, depth=0):
        """{site id: row}. A cluster too large to list its sites is searched again in four smaller boxes."""
        d = self.search(term, filters, box)
        out, split = {}, False
        for x in d.get("insertUpdateList") or []:
            out.update(cluster_rows(x))
            if x.get("clusterCount") and not x.get("clusterSites"):
                split = True
        if split and depth < 8:
            a, b, c, e = box
            m, n = (a + b) / 2, (c + e) / 2
            for bx in ((a, m, c, n), (a, m, n, e), (m, b, c, n), (m, b, n, e)):
                out.update(self.sites(term, filters, bx, depth + 1))
        return out

    def profile(self, path, site_id):
        d = self._req("GET", f"{PROFILES}/{path}", params={
            "queryParams": json.dumps({"filter": [{"id": str(site_id)}]}), "responseContentType": "application/json",
            "includeMetadataInResponse": "false", "loadChildren": "true"})
        return (d or {}).get("queryResults") or []

    def notices(self):
        """Air public notices open now, each with its documents (the older notice-list route)."""
        d = self._req("GET", f"{NCORE}/ss/publicnoticeslist", params={
            "queryParams": json.dumps({"filter": [{"programAreaId": "AIR"}]}), "includeMetadataInResponse": "false"})
        return None if d is None else (d.get("queryResults") if isinstance(d, dict) else d) or []


def list_sites(kx, extra_terms=()):
    """Every candidate air site: {site id: {site_id, site_name, address, ..., sources}}.
    Power and data center codes, then name searches among air sites."""
    found = {}

    def add(src, rows):
        for sid, r in rows.items():
            f = found.setdefault(sid, {**r, "sources": set()})
            for k, v in r.items():
                if v not in (None, "") and not f.get(k):
                    f[k] = v
            f["sources"].add(src)

    for code in POWER_SICS:
        rows = kx.sites("", [AIR, {"attributeName": "SIC Codes", "attributeValue": code}])
        log(f"air sites with SIC {code}: {len(rows)}")
        add(f"SIC {code}", rows)
    for code in POWER_NAICS:
        rows = kx.sites("", [AIR, {"attributeName": "NAICS Codes", "attributeValue": code}])
        log(f"air sites with NAICS {code}: {len(rows)}")
        add(f"NAICS {code}", rows)
    for term in list(TERMS) + sorted({t for t in extra_terms if t not in TERMS}):
        add(f"name search '{term}'", kx.sites(term, [AIR]))
    out = {}
    for sid, f in found.items():
        f["sources"] = sorted(f["sources"])
        out[sid] = f
    log(f"{len(out)} candidate air sites")
    return out


def read_site(kx, f):
    """Fill one site from its profile: address, county, codes, permits, applications, notices and documents."""
    det = kx.profile("1-profile/0-site-details", f["site_id"])
    if det:
        f["county"] = det[0].get("siteCnty") or ""
        f["full_address"] = det[0].get("siteAddr") or ""
        f["site_type"] = det[0].get("siteSiteTypes") or ""
    codes = kx.profile("1-profile/1-sic-and-naics", f["site_id"])
    f["codes"] = sorted({" ".join(str(v) for k, v in c.items() if v)[:140] for c in codes})
    f["permits"] = [{"number": p.get("prmtPrmtNum") or "", "category": p.get("prmtRefPrmtCatgDescr") or "",
                     "type": p.get("prmtPrmtTypeDescr") or "", "status": p.get("prmtRefPrmtStatDescr") or "",
                     "effective": iso(p.get("prmtEfctvDate")), "expires": iso(p.get("prmtExprDate")), "terminated": iso(p.get("prmtTermDate"))}
                    for p in kx.profile("2-environmental-interests/1-permits", f["site_id"])]
    f["applications"] = [{"form": s.get("submFormName") or "", "kind": s.get("submRefFormTypeDescr") or "", "ref": s.get("submSubmRefNum") or "",
                          "received": iso(s.get("submRcvdDate")), "type": s.get("submFormName") or "", "number": s.get("submSubmRefNum") or "", "about": re.sub(r"\s+", " ", s.get("submDescr") or "")[:300]}
                         for s in kx.profile("2-environmental-interests/2-submissions", f["site_id"])]
    f["site_notices"] = [{"url": n.get("publicNotifPnurl") or "", "start": iso(n.get("publicNotifStartDate")), "end": iso(n.get("publicNotifEndDate")),
                          "coverage": n.get("publicNotifRefPublicNotifCovrg") or ""} for n in kx.profile("1-profile/2-active-public-notices", f["site_id"])]
    f["docs"] = [{"name": d.get("docMgmtDocName") or "", "url": d.get("docMgmtDocurl") or "", "category": d.get("docMgmtCategory") or "",
                  "status": d.get("docMgmtRefDocStatTypeDescr") or "", "date": iso(d.get("docMgmtDocRvcdCreatedDate")),
                  "program": d.get("docMgmtSourceprogramarea") or ""}
                 for d in kx.profile("4-documents/1-documents", f["site_id"]) if d.get("docMgmtDocurl")]
    return f


def is_air(f):
    """A site that holds an air permit or application, or an air document."""
    return (any(p["category"].lower().startswith("air") for p in f.get("permits", []))
            or any(a["form"].upper().startswith(("BOA", "AIR")) for a in f.get("applications", []))
            or any(d.get("program", "").lower() == "air" for d in f.get("docs", [])))


def pick_docs(docs, cap=8, since="2022-01-01"):
    """The documents worth reading, newest first: permits, applications, statements of basis and fact sheets;
    inspection and test reports and zips last."""
    def rank(d):
        text = f"{d['name']} {d['category']}"
        return (bool(LOW_DOC.search(text)), d["url"].find("/downloadfile/") >= 0, not KEEP_DOC.search(text), "".join(chr(255 - ord(c)) for c in (d["date"] or "")))
    ok = [d for d in docs if (d["date"] or "9") >= since]
    return sorted(ok, key=rank)[:cap]


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s or "").strip("_")[:60] or "doc"


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    latlon = [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3]
    return {"ids": pick(text, re.compile(r"permit (no|number|#)|tracking|source id|CSP\d|CSD\d|OP\d{6}|application (no|number)", re.I), 4),
            "equipment": pick(text, EQUIPMENT, 10), "makers": pick(text, MAKER, 8), "sizes": pick(text, SIZE, 10),
            "location": pick(text, LOCATION, 8), "coords": latlon}


def download_docs(kx, f, folder, cap=8, since="2022-01-01"):
    """Download a site's best documents, save the PDF and its text under `folder`, log both, keep the facts."""
    folder = Path(folder) / f["site_id"][-8:].lstrip("-")
    folder.mkdir(parents=True, exist_ok=True)
    for d in pick_docs(f.get("docs", []), cap, since):
        pdf = folder / f"{d['date'] or 'nodate'}_{slug(d['name'])}.pdf"
        if not (pdf.exists() and pdf.stat().st_size > 500):
            try:
                r = kx.s.get(d["url"], timeout=300)
            except requests.RequestException as e:
                d["state"] = f"not saved: {str(e)[:60]}"
                continue
            if r.status_code != 200 or r.content[:5] != b"%PDF-":
                d["state"] = f"not saved (HTTP {r.status_code}, not a PDF); open the address by hand"
                report_failure(d["url"], r.status_code, "KEIMS document did not download as a PDF")
                continue
            pdf.write_bytes(r.content)
            log_download(pdf, d["url"], "harvest_permits: KEIMS document")
        txt = pdf.with_suffix(".txt")
        if not txt.exists():
            t = pdf_text(pdf)
            if t.strip():
                txt.write_text(t, encoding="utf-8")
                log_download(txt, d["url"], "harvest_permits: text of the KEIMS document")
        text = txt.read_text(encoding="utf-8", errors="replace") if txt.exists() else ""
        d["saved"] = str(pdf.relative_to(REPO)) if pdf.is_relative_to(REPO) else str(pdf)
        d["state"] = "saved" if text.strip() else "saved, no text layer"
        d["facts"] = {k: v for k, v in doc_facts(text).items() if v} if text.strip() else {}
    return f


def slim(f):
    """The facilities.json form read by build_state_brief.py and data_center_fleets.py."""
    keep = ("site_id", "site_name", "address", "full_address", "city", "county", "zip", "lat", "lon", "codes", "permits", "applications",
            "site_notices", "docs", "sources", "site_type", "found_by")
    out = {k: f.get(k) for k in keep}
    # data_center_fleets.py adds every application's number to the permit list, so only air forms go in `applications`
    out["all_submissions"] = f.get("applications") or []
    out["applications"] = [a for a in f.get("applications") or [] if a["form"].upper().startswith(("BOA", "AIR"))]
    out["name"] = re.sub(r"\s*\(Air\)\s*$", "", (f.get("site_name") or "").strip())
    out["ai"] = f.get("site_id")
    return out
