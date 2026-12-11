"""
Harvest Texas local records before a sweep: school district value limitation and tax abatement lists, then county commissioners
court agendas.

Texas has no state-wide zoning or land use system, so power and data center projects show up in local records first:

  comptroller  The Texas Comptroller's state-wide lists of school district tax agreements, one list for the old Chapter 313
               value limitation program (https://comptroller.texas.gov/economy/development/prop-tax/ch313/agreement-docs.php,
               about 690 applications since 2002, applicant, school district, application date, first tax year, phase) and one
               for its replacement, the Jobs, Energy, Technology and Innovation Act (JETI, .../jeti/current-agreements.php,
               J-numbers with the applicant, district, project type, investment and jobs). A gas plant, data center campus or
               power project applying for a school tax limit appears here a year or more before it appears anywhere else.
               Each row whose applicant or project type names a power or data center project, a GEM plant or a lead becomes a
               record. Details pages (agreement-docs-details.php?id=, application-details.php?id=) are linked, not read.
  civicplus    A county or city site on the CivicPlus platform: /AgendaCenter lists every agenda and minutes file by meeting
               date (ViewFile/Agenda/_MMDDYYYY-<id>). Ector County and Taylor County.
  linkpage     An index page whose links are the agenda and minutes PDFs or pages (the same reader as West Virginia's).

Chapter 312 abatements are granted by each county and city and are not in any state list; they are read from the commissioners
court and city council agendas below. Counties whose records are not posted in a form a script can walk are listed for a person
or a browser step, with the plants in the county and what was tried (NOT_POSTED). Scanned documents are read by OCR. Documents
are saved under scopes/us-tx/work/local/<body>/ (not committed) and logged with log_download.

Output, in batches/us-tx/harvest/: local_records.json and local_records.md (same contract as Arizona, Virginia and West Virginia).

Usage (from the repo root):
    python scopes/us-tx/harvest_local.py                              # every body since 2024
    python scopes/us-tx/harvest_local.py --only comptroller-313,ector --limit 5 --batch /tmp/x
    python scopes/us-tx/harvest_local.py --dry-run                    # list documents, read nothing
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import REPO, CSV, clean, clean_ws, norm_county, report_failure, sentences, tag_batch  # noqa: E402

from paths import load_scope_module, scope_work  # noqa: E402

_az = load_scope_module("us-az", "harvest_local")
Net, doc, kind_of, text_of, plant_patterns, read = _az.Net, _az.doc, _az.kind_of, _az.text_of, _az.plant_patterns, _az.read

SCOPE = "us-tx"
OUT = REPO / "batches" / SCOPE / "harvest"
DOC_EXT = re.compile(r"\.(pdf|docx?)(\?|$)", re.I)
COMPTROLLER = "https://comptroller.texas.gov"
CH313 = COMPTROLLER + "/economy/development/prop-tax/ch313/agreement-docs.php"
JETI = COMPTROLLER + "/economy/development/prop-tax/jeti/current-agreements.php"
JETI_APPS = COMPTROLLER + "/economy/development/prop-tax/jeti/applications.php"


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Texas"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        county = re.sub(r"(?i)\s*county$", "", county).strip() if isinstance(county, str) else ""
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": "" if county.lower() in ("nan", "none") else norm_county(county), "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


BODIES = [
    {"id": "comptroller-313", "name": "Texas Comptroller Chapter 313 school district agreements", "county": "", "reader": "comptroller", "list": "ch313",
     "pages": [CH313]},
    {"id": "comptroller-jeti", "name": "Texas Comptroller JETI school district agreements", "county": "", "reader": "comptroller", "list": "jeti", "pages": [JETI]},
    {"id": "ector", "name": "Ector County Commissioners Court", "county": "Ector", "reader": "civicplus",
     "pages": ["https://www.ectorcountytx.gov/AgendaCenter"], "base": "https://www.ectorcountytx.gov"},
    {"id": "taylor", "name": "Taylor County Commissioners Court", "county": "Taylor", "reader": "civicplus",
     "pages": ["https://www.taylorcounty.texas.gov/AgendaCenter"], "base": "https://www.taylorcounty.texas.gov"},
    {"id": "cameron", "name": "Cameron County Commissioners Court", "county": "Cameron", "reader": "linkpage",
     "pages": ["https://www.cameroncountytx.gov/commissioners-court-agendas/"], "link": r"agenda|minutes"},
]
# Bodies a script did not read. "why" says what was tried; "contact" says what a person (or a Chrome step) does.
NOT_POSTED = [
    {"name": "Pecos County Commissioners Court", "county": "Pecos", "why": "co.pecos.tx.us posts each meeting's agenda as a web page (commissioners-court-regular-session-agenda-MMDDYYYY), not a PDF, so the agenda-file reader finds nothing (checked 2026-12-10); Pecos County holds Comanche Creek and other plants", "contact": "Pecos County Clerk, Fort Stockton, Texas; or a page reader on the agenda posts"},
    {"name": "Ward County Commissioners Court", "county": "Ward", "why": "www.co.ward.tx.us answers but posts no agenda or minutes files a script found (checked 2026-12-10); CPV Basin Ranch Energy Center and Permian Power are in Ward County", "contact": "Ward County Clerk, Monahans, Texas"},
    {"name": "Reeves County Commissioners Court", "county": "Reeves", "why": "www.reevescounty.org answers 403 to a plain request (checked 2026-12-10); Pecos Power Plant, Kodiak AGR1 and other Pecos-area plants are in Reeves County", "contact": "Reeves County Clerk, Pecos, Texas; or open the site in Chrome"},
    {"name": "Shackelford, Jack, Hood, Brazoria, Harrison, Bell, Angelina and Hale county sites", "county": "Shackelford", "why": "the addresses tried on 2026-12-10 (shackelfordcountytx.com, co.jack.tx.us, hoodcounty.com, co.brazoria.tx.us, co.harrison.tx.us, co.bell.tx.us, co.angelina.tx.us, co.hale.tx.us) did not connect from a script; the Shackelford County data center campuses are the main lead", "contact": "each county clerk; search a web search for the county's current agenda page and add it to BODIES"},
    {"name": "Harris, Bexar, Travis, Dallas, Tarrant, Williamson and Hays county courts", "county": "Harris", "why": "large counties publish agendas on Legistar or their own agenda systems; the Legistar web API answers Access Denied to a plain request (checked 2026-12-10)", "contact": "Chrome step (mn_browser.py pattern), or the county clerk's agenda page"},
    {"name": "Nueces County Commissioners Court", "county": "Nueces", "why": "nuecesco.com answers 403 to a plain request (checked 2026-12-10)", "contact": "Nueces County Clerk, Corpus Christi, Texas"},
    {"name": "City councils and economic development corporations (Abilene, Pecos, Odessa, Midland, Amarillo, Fort Worth, Denton, Georgetown)", "county": "", "why": "Chapter 380 and 312 agreements and data center rezonings are in city agendas; each city runs its own portal and none was probed yet", "contact": "city secretary's agenda page"},
]
LEADS = {
    "Stargate Abilene": r"stargate|crusoe|lancium|abilene (data|campus)", "Fermi America": r"fermi america|project matador|hypergrid",
    "GW Ranch": r"gw ranch|pacifico", "Project Horizon": r"poolside|project horizon", "VoltaGrid": r"voltagrid",
    "Vantage Frontier": r"vantage (data|frontier)|frontier campus", "CloudBurst": r"cloudburst", "Enchanted Rock": r"enchanted rock",
    "Fort Worth Power Core": r"fort worth power core", "Texas Energy Fund": r"texas energy fund", "Meta El Paso": r"meta platforms|el paso electric",
    "Microgrid": r"microgrid"}
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|combined[- ]cycle|combustion turbine|"
                    r"simple[- ]cycle|peaker|peaking|aeroderivative|backup generators?|generator fleet|microgrid|megawatts?|\bMW\b|"
                    r"natural gas[- ]fired|gas[- ]fired|energy (campus|center|storage)|battery|substation|large load|power generation|"
                    r"electric generat|hyperscale|compute campus", re.I)
CONTEXT = re.compile(r"chapter 312|chapter 313|chapter 380|JETI|abatement|value limitation|rezon|zoning|special use|plat|development agreement|"
                     r"tax (incentive|increment)|payment in lieu|PILOT|site plan|annex|utility agreement|power purchase|air quality|"
                     r"memorandum of understanding|\bMOU\b|economic development", re.I)
POWER_PROJECT = re.compile(r"power|energy|electric|generat|data ?cent|compute|cloud|hyperscal|turbine|cogen|\bgas\b|LNG|ammonia|hydrogen|carbon|"
                           r"peaker|refin|petrochem|battery", re.I)


def log(msg):
    print(f"[harvest-tx-local] {msg}", file=sys.stderr, flush=True)


def date_of(s):
    """Meeting date in link text, a file name or an AgendaCenter path (_MMDDYYYY-id), as YYYY-MM-DD, or ''."""
    s = urllib.parse.unquote(str(s or ""))
    s = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", s)
    m = re.search(r"_(\d{2})(\d{2})(20[12]\d)-\d+", s) or re.search(r"agenda-(\d{2})(\d{2})(20[12]\d)\b", s)
    if m:
        try:
            return dt.date(int(m.group(3)), int(m.group(1)), int(m.group(2))).isoformat()
        except ValueError:
            return ""
    return _az.date_of(s)


# ---------------------------------------------------------------- parsers ---

def parse_ch313(page):
    """Rows of the Chapter 313 agreements table as [{district, app_no, applicant, applied, first_year, phase, url}]. The district is the section
    heading the Comptroller's page groups rows under, or the first cell when the row has six cells."""
    out, district = [], ""
    for tr in re.findall(r"<tr\b.*?</tr>", page or "", re.S | re.I):
        cells = [text_of(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        link = re.search(r"href=[\"']([^\"']*agreement-docs-details\.php\?id=\d+)[\"']", tr)
        if re.search(r"<th\b", tr, re.I) and len(cells) == 1:
            district = cells[0]
            continue
        if not link or len(cells) < 5:
            continue
        if len(cells) >= 6:
            district, cells = cells[0] or district, cells[1:]
        out.append({"district": district, "app_no": cells[0], "applicant": cells[1], "applied": _mdy(cells[2]), "first_year": cells[3], "phase": cells[4],
                    "url": urllib.parse.urljoin(CH313, link.group(1))})
    return out


def parse_jeti(page):
    """Rows of the JETI current agreements table as [{app_no, applicant, district, project, investment, limit, jobs, url}]; the J-number is the row heading."""
    out = []
    for tr in re.findall(r"<tr\b.*?</tr>", page or "", re.S | re.I):
        cells = [text_of(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        if len(cells) < 7 or not re.match(r"J\d+$", cells[0]):
            continue
        out.append({"app_no": cells[0], "applicant": cells[1], "district": cells[2], "project": cells[3], "investment": cells[4], "limit": cells[5],
                    "jobs": cells[6], "url": f"{COMPTROLLER}/economy/development/prop-tax/jeti/application-details.php?id={cells[0]}"})
    return out


def _mdy(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def parse_civicplus(page, base, body):
    """Agenda and minutes files of a CivicPlus AgendaCenter page: [{body, url, title, date, kind}]."""
    out, seen = [], set()
    for href, label in re.findall(r"<a\s[^>]*?href=[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = html.unescape(href).strip()
        if not re.search(r"/AgendaCenter/ViewFile/(Agenda|Minutes)/|/DocumentCenter/View/", href, re.I):
            continue
        url = urllib.parse.urljoin(base + "/", href)
        if url in seen:
            continue
        seen.add(url)
        text = text_of(label)
        kind = "minutes" if "/Minutes/" in href else "agenda"
        out.append(doc(body, url, text or url.rsplit("/", 1)[-1], date_of(href) or date_of(text), kind=kind))
    return out


def parse_linkpage(page, base, body):
    out, seen = [], set()
    keep = re.compile(body.get("link", r"agenda|minutes"), re.I)
    for href, label in re.findall(r"<a\s[^>]*?href=[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = html.unescape(href).strip()
        text = text_of(label)
        url = urllib.parse.urljoin(base, href.replace(" ", "%20"))
        if url in seen or not DOC_EXT.search(url.split("?")[0]) or not keep.search(f"{url} {text}"):
            continue
        seen.add(url)
        out.append(doc(body, url, text or urllib.parse.unquote(url.rsplit("/", 1)[-1]), date_of(text) or date_of(url)))
    return out


# ----------------------------------------------------------------- listing ---

def list_pages(parser):
    def lister(net, body, since):
        docs = []
        for page_url in body["pages"]:
            text = net.page(page_url) if hasattr(net, "page") else None
            if text is None:
                return None if not docs else docs
            for d in parser(text, body.get("base", page_url), body):
                if d["date"] and d["date"] < since:
                    continue
                if d["url"] not in [x["url"] for x in docs]:
                    docs.append(d)
        return docs
    return lister


def comptroller_records(body, page, pats, since):
    """Records from one Comptroller list: a row that names a power or data center project, a GEM plant or a lead."""
    rows = parse_ch313(page) if body["list"] == "ch313" else parse_jeti(page)
    recs, listed = [], len(rows)
    # A one-word name such as "Bayou" or "Permian" matches half the list: a list row needs a name of eight letters or more.
    pats = {pid: [x for x in rx if len(x) >= 12] for pid, rx in pats.items()}
    floor = "2019-01-01" if body["list"] == "ch313" else since
    for r in rows:
        text = " ".join([r.get("applicant", ""), r.get("project", ""), r.get("district", "")])
        named = [pid for pid, rx in pats.items() if any(re.search(x, text, re.I) for x in rx)]
        leads = [k for k, rx in LEADS.items() if re.search(rx, text, re.I)]
        if not (named or leads or POWER_PROJECT.search(text)) or (re.search(r"solar|wind|photovoltaic|hydro", text, re.I) and not (named or leads)):
            continue
        if body["list"] == "ch313":
            sent = (f"Chapter 313 application {r['app_no']}: {r['applicant']}, {r['district']} school district, applied {r['applied'] or 'date not shown'}, "
                    f"first full tax year {r['first_year']}, phase {r['phase']}.")
            date, title = r["applied"], f"Chapter 313 application {r['app_no']}, {r['applicant']}"
        else:
            sent = (f"JETI application {r['app_no']}: {r['applicant']}, {r['district']}, project type {r['project']}, proposed investment {r['investment']}, "
                    f"limitation {r['limit']}, minimum jobs {r['jobs']}.")
            date, title = "", f"JETI application {r['app_no']}, {r['applicant']}"
        if date and date < floor and not leads:
            continue
        d = doc(body, r["url"], title, date, kind="tax agreement")
        d.update(named=sorted(named), leads=sorted(leads), nearby=[], context=["tax agreement (school district limitation)"], sentences=[sent], state=f"list row; details page not read")
        recs.append(d)
    return recs, listed


def findings(text, pats, county_plants):
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 15 or len(s) > 600:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for lead, rx in LEADS.items():
            if re.search(rx, s, re.I):
                leads.add(lead)
                hit = True
        if (hit or STRONG.search(s)) and s not in keep:
            keep.append(s)
    nearby = sorted(set(county_plants) - named) if keep else []
    return {"named": sorted(named), "leads": sorted(leads), "nearby": nearby,
            "context": sorted({m.group(0).lower() for s in keep for m in CONTEXT.finditer(s)})[:8], "sentences": keep[:12]}


def write_outputs(out_dir, plants, bodies, records, since, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant[pid].append(i)
    by_county = {}
    for p in plants:
        by_county.setdefault(p["county"], []).append(p["id"])
    no_minutes = [{**n, "plants": by_county.get(norm_county(n["county"]), [])} for n in NOT_POSTED]
    (out_dir / "local_records.json").write_text(json.dumps({"generated": today, "since": since, "bodies": bodies, "records": records, "by_plant": by_plant,
                                                            "not_posted": no_minutes}, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r["context"]:
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        return L + [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]

    L = [f"# Texas local records ({today})", "",
         f"The Comptroller's school district tax agreement lists, and commissioners court agendas, packets and minutes posted since {since} by the county bodies around the "
         "GEM plants and the leads, searched for plant and developer names and for power and data center words. A record is a lead: open the document at its address and cite it "
         "there. Copies are in scopes/us-tx/work/local/ and are not committed.", "", "## Bodies read", ""]
    L += [f"- {b['name']} ({b['county'] or 'state-wide'}, {b['reader']}): {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for p in plants:
        if by_plant[p["id"]]:
            L += [f"### {p['name']} ({p['id']}), {p['county'] or 'county blank'} County", ""]
            for i in by_plant[p["id"]]:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions (check whether they are a new project)", ""]
    for r in records:
        if not r["leads"] and not r["named"] and r["sentences"]:
            L += line(r)
            if r["nearby"]:
                L.append(f"  - GEM plants in the same county: {', '.join(names[x] for x in r['nearby'])}")
    L += ["", "## Bodies a script did not read (a person or a browser step opens them)", ""]
    for n in no_minutes:
        L.append(f"- {n['name']} ({n['county'] or 'various'}): {n['why']}. Who to ask: {n.get('contact', 'the clerk')}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n")


def merge_previous(path, bodies, records):
    path = Path(path)
    if not path.exists():
        return bodies, records
    old = json.loads(path.read_text())
    new_ids = {b["id"] for b in bodies}
    merged = {b["id"]: b for b in [b for b in old.get("bodies", []) if b["id"] not in new_ids] + bodies}
    order = {b["id"]: i for i, b in enumerate(BODIES)}
    return sorted(merged.values(), key=lambda b: order.get(b["id"], len(order))), [r for r in old.get("records", []) if r["body"] not in new_ids] + records


class TxNet(Net):
    """The Arizona reader's session plus page(): a page through requests, then fetch.py's ladder when a host refuses."""

    def page(self, url):
        try:
            r = self.s.get(url, timeout=90)
            if r.status_code == 200 and r.text.strip():
                return r.text
        except Exception as e:  # noqa: BLE001
            log(f"{url}: {str(e)[:80]}")
        try:
            import fetch
            p = fetch.fetch_page(url, timeout=90)
            if p.status == "200" and (p.text or "").strip():
                return p.text
        except Exception as e:  # noqa: BLE001
            log(f"{url}: {str(e)[:80]}")
        report_failure(url, "000", "local records page did not load")
        return None


LISTERS = {"civicplus": list_pages(parse_civicplus), "linkpage": list_pages(parse_linkpage)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--only")
    ap.add_argument("--batch", default=str(OUT))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-mb", type=float, default=200)
    ap.add_argument("--dry-run", dest="dry", action="store_true")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args(argv)
    tag_batch(SCOPE)
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work(SCOPE) / "local"
    net = TxNet()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b["pages"][0]
        if b["reader"] == "comptroller":
            page = net.page(b["pages"][0])
            if page is None:
                info.update(listed=0, read=0, state="the list did not load (logged for access_audit.py --retry)")
                bodies.append(info)
                continue
            recs, listed = comptroller_records(b, page, pats, a.since)
            records += recs
            info.update(listed=listed, read=listed, state=f"{listed} applications listed, {len(recs)} name a power or data center project, a plant or a lead")
            bodies.append(info)
            log(f"{b['id']}: {info['state']}")
            continue
        docs = LISTERS[b["reader"]](net, b, a.since)
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs if not a.limit else docs[:a.limit]
        n_read = n_ocr = 0
        for d in ([] if a.dry else todo):
            text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
            d["state"] = state
            n_read += bool(text.strip())
            n_ocr += "OCR" in state
            if text.strip():
                d.update(findings(text, pats, county_plants.get(norm_county(b["county"]), [])))
                if d["sentences"]:
                    records.append(d)
            time.sleep(0.2)
        info.update(listed=len(docs), read=n_read, ocr=n_ocr,
                    state=(f"{len(docs)} documents listed since {a.since}" + ("" if a.dry else f", {n_read} read" + (f" ({n_ocr} by OCR)" if n_ocr else ""))
                           + ("; no dated documents found on the index, check the address" if not docs else "")))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}")
    out = Path(a.batch)
    if "/" not in a.batch and not out.exists():
        out = REPO / "batches" / a.batch / "harvest"
    if wanted:
        bodies, records = merge_previous(out / "local_records.json", bodies, records)
    write_outputs(out, plants, bodies, records, a.since, dt.date.today().isoformat())
    log(f"{len(records)} records; outputs in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
