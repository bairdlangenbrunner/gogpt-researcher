"""
Harvest Pennsylvania county, township and city records before a sweep.

Pennsylvania has no state siting board for power plants, so the siting record is local: the county commissioners and planning
commission, and the township or borough supervisors, planning commission and zoning hearing board where the site sits
(rezonings, conditional and special use, land development plans, development and tax agreements). A township agenda often names a
developer, a megawatt figure or a generator fleet long before an air permit exists. There is no statewide system: each body runs
its own site, so this reads the bodies in the counties of the in-development GEM plants and the leads (probed 2026-12-10).
Nothing needs a sign-in. It reads every posted agenda, packet and minutes file since --since (default 2025-01-01) and keeps the
sentences that name a plant, a lead or a power or data center project.

Routes:

  agendacenter  A CivicPlus Agenda Center (Luzerne, Lancaster and Westmoreland counties). The center's own search is called
                with a date range (and, for a large center, with quoted terms), the same reader as Arizona.
  legistar      A Legistar calendar page (Allegheny County Council, Lackawanna County Commissioners): each calendar row has a date and
                the agenda and minutes links (View.ashx). The Legistar web API refuses this machine (403), so the HTML page is read.
  linkpage      An index page whose links are agenda and minutes PDFs (Beaver County commissioners, Indiana County commissioners,
                Falls Township). The date comes from the link text or the file name.

Bodies whose records are not posted in a form a script can walk are listed for a person, with the plants in the county and what to
ask for (NOT_POSTED). Scanned documents are read by OCR (pdftoppm then tesseract, through fetch.py). Documents are saved under
scopes/us-pa/work/local/<body>/ (not committed) and logged with log_download.

Output, in batches/us-pa/harvest/: local_records.json and local_records.md (same contract as Arizona and West Virginia).

Usage (from the repo root):
    python scopes/us-pa/harvest_local.py                              # every body since 2025
    python scopes/us-pa/harvest_local.py --only beaver,indiana --limit 5 --batch /tmp/x
    python scopes/us-pa/harvest_local.py --dry-run                    # list documents, read nothing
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
from harvest_lib import REPO, CSV, clean, clean_ws, get, log_download, norm_county, report_failure, sentences, tag_batch  # noqa: E402

from paths import load_scope_module, scope_work  # noqa: E402

_az = load_scope_module("us-az", "harvest_local")
Net, doc, kind_of, text_of, plant_patterns, read = _az.Net, _az.doc, _az.kind_of, _az.text_of, _az.plant_patterns, _az.read

OUT = REPO / "batches" / "us-pa" / "harvest"
DOC_EXT = re.compile(r"\.(pdf|docx?)(\?|$)", re.I)


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Pennsylvania"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": norm_county(county) if isinstance(county, str) else "", "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants



AGENDA_WORDS = r"agenda|minutes|packet|meeting|special|work ?session|public hearing|supervisors|commissioners"
CITY_TERMS = ["data center", "generating station", "power plant", "natural gas", "turbine", "microgrid", "megawatt", "power station",
              "Homer City", "Susquehanna", "Talen", "Amazon", "Keystone Connect", "TECfusions", "Project Boson", "Zediker", "Aliquippa",
              "Gouldsboro", "Dickson City", "Archbald", "Springdale", "Shippingport", "Hummingbird", "Wyalusing", "Fort Cherry"]
BODIES = [
    {"id": "indiana", "name": "Indiana County Commissioners", "county": "Indiana", "reader": "linkpage",
     "pages": ["https://www.indianacountypa.gov/departments/commissioners/meetings-and-more/"], "link": r"minutes|agenda"},
    {"id": "beaver", "name": "Beaver County Commissioners", "county": "Beaver", "reader": "linkpage",
     "pages": ["https://www.beavercountypa.gov/departments/board-of-commissioners/agendas",
               "https://www.beavercountypa.gov/departments/board-of-commissioners/minutes-and-resolutions"], "link": r"agenda|minutes"},
    {"id": "luzerne", "name": "Luzerne County (all boards in the Agenda Center)", "county": "Luzerne", "reader": "agendacenter",
     "site": "https://www.luzernecounty.org", "terms_only": True},
    {"id": "lancaster", "name": "Lancaster County (all boards in the Agenda Center)", "county": "Lancaster", "reader": "agendacenter",
     "site": "https://www.co.lancaster.pa.us", "terms_only": True},
    {"id": "westmoreland", "name": "Westmoreland County (all boards in the Agenda Center)", "county": "Westmoreland", "reader": "agendacenter",
     "site": "https://www.westmorelandcountypa.gov", "terms_only": True},
    {"id": "lackawanna", "name": "Lackawanna County Commissioners and boards (Legistar)", "county": "Lackawanna", "reader": "legistar",
     "site": "https://lackawanna.legistar.com"},
    {"id": "allegheny", "name": "Allegheny County Council and committees (Legistar)", "county": "Allegheny", "reader": "legistar",
     "site": "https://alleghenycounty.legistar.com"},
    {"id": "falls-township", "name": "Falls Township Board of Supervisors (Bucks County)", "county": "Bucks", "reader": "linkpage",
     "pages": ["https://www.fallstwp.com/government/meetings/"], "link": r"agenda|minutes"},
]
# Bodies a script did not read. "why" says what was tried; "contact" says what a person does.
NOT_POSTED = [
    {"name": "Washington County Commissioners and Planning Commission", "county": "Washington",
     "why": "minutes and agendas sit in a Laserfiche WebLink repository (meetings.washingtoncopa.gov/WebLink) whose folders load by script; the county's own AgendaCenter address answers 500 (checked 2026-12-10); Zediker Station Data Center and the Robinson Township Fort Cherry site are in Washington County",
     "contact": "Washington County Commissioners' clerk, Washington, Pennsylvania"},
    {"name": "Greene County Commissioners and Planning Commission", "county": "Greene",
     "why": "co.greene.pa.us lists the boards but posts no agenda or minutes files a script found (checked 2026-12-10); Project Hummingbird and the Hill Top plant are in Greene County",
     "contact": "Greene County Commissioners' chief clerk, Waynesburg, Pennsylvania"},
    {"name": "Bradford County Commissioners", "county": "Bradford",
     "why": "bradfordcountypa.org links an Agenda Center but the address answers 404 for a script (checked 2026-12-10); Wyalusing Energy Center and the Panda Liberty plant are in Bradford County",
     "contact": "Bradford County Commissioners' office, Towanda, Pennsylvania"},
    {"name": "York County Commissioners and the Brunner Island area townships", "county": "York",
     "why": "the county Agenda Center answers but lists no files for a script (checked 2026-12-10); Brunner Island and the York plants are in York County",
     "contact": "York County Commissioners' clerk, York, Pennsylvania"},
    {"name": "Township supervisors, planning commissions and zoning hearing boards (Salem, Upper Burrell, Archbald, Dickson City, Gouldsboro, Midland, Aliquippa, Shippingport and others)", "county": "Various",
     "why": "each township and borough runs its own small site or none; several did not connect (Upper Burrell, Shippingport, Archbald, Wyalusing townships on 2026-12-10). The county bodies above are read, and the township agendas that name a lead are found through the county packets, news and the DEP notices",
     "contact": "the township or borough secretary named in the Pennsylvania Bulletin notice or in the county planning commission referral for the site"},
]
LEADS = {
    "Homer City": r"homer city|south bend (energy|township)", "Susquehanna and Amazon": r"susquehanna|amazon|talen|salem township", "Springdale": r"springdale",
    "Shippingport": r"shippingport|bruce mansfield|beaver valley", "Keystone Connect": r"keystone connect|tecfusions|upper burrell",
    "Zediker": r"zediker|cnx", "Aliquippa and Midland": r"aliquippa|five 9s|midland (data|campus)", "Project Boson": r"project boson|essential energy",
    "Gouldsboro": r"gouldsboro|1778 rich", "Dickson City": r"dickson city (power|energy)", "Lackawanna energy": r"lackawanna energy",
    "Wyalusing": r"wyalusing (energy|township)", "Hummingbird": r"hummingbird", "Fort Cherry": r"fort cherry",
    "Falls Township data center": r"falls township.{0,40}(data|amazon)|amazon.{0,40}falls", "Microgrid": r"microgrid"}
LEAD_TERMS = CITY_TERMS
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|combined[- ]cycle|"
                    r"combustion turbine|simple[- ]cycle|peaker|peaking|aeroderivative|backup generators?|generator fleet|microgrid|"
                    r"megawatts?|\bMW\b|natural gas[- ]fired|gas[- ]fired|energy campus|substation|"
                    r"large load|power generation", re.I)
CONTEXT = re.compile(r"rezon|zoning|special use|conditional use|variance|development agreement|tax (abatement|incentive|increment)|"
                     r"payment in lieu|PILOT|site plan|planned unit development|annex|utility agreement|power purchase|air quality|"
                     r"memorandum of understanding|\\bMOU\\b|certified microgrid", re.I)


# Plant names whose one distinctive word is also a county, city or common word in agendas; the pattern needs a second word.
PATTERN_OVERRIDES = {
    "Allegheny Energy power station": [r"springdale (power|generating|energy|data|plant|station)", r"allegheny energy supply"],
    "Lackawanna energy center": [r"lackawanna energy"], "Lancaster Data Center power station 1": [r"lancaster data (center|campus)"],
    "Warren Generating power station": [r"warren generating"], "Richmond Generating Station": [r"richmond (generating|power)"],
    "Fayette energy facility": [r"fayette energy"], "Midland Data Center power station": [r"midland (data|campus)"],
    "Bethlehem power plant": [r"bethlehem (power|energy|generating)"], "New Castle Plant": [r"new castle (plant|generating|power)"],
    "Montour Steam Station": [r"montour (steam|station|power|generating|data)"], "Armstrong Gas power station": [r"armstrong (gas|power|station)", r"south bend (energy|township)"],
    "York I Energy Center": [r"york (i|1) energy"], "York II Energy Center": [r"york (ii|2) energy"], "York Generation Company power station": [r"york generation"],
    "Hazleton power station": [r"hazleton (power|generat|energy)"], "Croydon CT Generating Station": [r"croydon (ct|generating|station|power)"],
    "Robinson Power Company station": [r"robinson power"], "Hummel power station": [r"hummel (station|power|generating)"],
    "Ironwood power station": [r"ironwood (power|energy|station|generating)"], "Hill Top energy center": [r"hill top energy"],
    "Renovo energy center": [r"renovo energy"], "Portland (PA) power station": [r"portland (power|generating|station)"],
}


def pa_patterns(plants):
    pats = _az.plant_patterns(plants)
    for p in plants:
        if p["name"] in PATTERN_OVERRIDES:
            pats[p["id"]] = PATTERN_OVERRIDES[p["name"]]
    return pats


def log(msg):
    print(f"[harvest-pa-local] {msg}", file=sys.stderr, flush=True)


def date_of(s):
    """First meeting date in link text or a file name, as YYYY-MM-DD, or ''. Handles 'February 18th, 2025', '26-1-13',
    '11.30.26' and the forms of the Arizona reader."""
    s = urllib.parse.unquote(str(s or ""))
    s = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", s)
    s = re.sub(r"([A-Za-z])[-_](\d{1,2})[-_](20\d\d)", r"\1 \2 \3", s)                 # October-28-2026

    def ok(y, m, d):
        try:
            return dt.date(y, m, d).isoformat()
        except ValueError:
            return ""
    got = _az.date_of(s)
    if got:
        return got
    m = re.search(r"(?<!\d)(\d{1,2})[._-](\d{1,2})[._-]([12]\d)(?!\d)", s)          # 11.30.26 and 8-15-16
    if m and int(m.group(1)) <= 12 and int(m.group(2)) <= 31:
        got = ok(2000 + int(m.group(3)), int(m.group(1)), int(m.group(2)))
        if got:
            return got
    m = re.search(r"(?<!\d)(2[3-9])[._-](\d{1,2})[._-](\d{1,2})(?!\d)", s)           # 26-1-13
    if m:
        return ok(2000 + int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r"(?<!\d)(2[3-9])(\d{2})(\d{2})(?!\d)", s)                         # 260218
    if m:
        return ok(2000 + int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r"(?<!\d)(\d{2})(\d{2})(2[3-9])(?!\d)", s)                         # 102226 is MMDDYY
    if m:
        return ok(2000 + int(m.group(3)), int(m.group(1)), int(m.group(2)))
    return ""


def parse_linkpage(page, base, body):
    """Document links of an index page: [{body, url, title, date, kind, item}]. Only links that match the body's `link`
    pattern in the address or the link text, and only agenda, minutes and packet files, are kept."""
    out, seen = [], set()
    keep = re.compile(body.get("link", AGENDA_WORDS), re.I)
    for href, label in re.findall(r"<a\s[^>]*?href=[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = html.unescape(href).strip()
        text = text_of(label)
        url = urllib.parse.urljoin(base, href.replace(" ", "%20"))
        if not DOC_EXT.search(url.split("?")[0]) or url in seen:
            continue
        name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        if not keep.search(f"{url} {text}") or re.search(r"holiday|rules for|schedule\.pdf|schedule[_-]|precinct|fee|legal[- ]aid|homestead", name, re.I):
            continue
        seen.add(url)
        out.append(doc(body, url, text or name, date_of(text) or date_of(name)))
    return out


def list_linkpage(net, body, since):
    docs = []
    for page_url in body["pages"]:
        text = net.page(page_url)
        if text is None:
            return None if not docs else docs
        for d in parse_linkpage(text, page_url, body):
            if d["date"] and d["date"] < since:
                continue
            if d["url"] not in [x["url"] for x in docs]:
                docs.append(d)
    undated = [d for d in docs if not d["date"]]
    if len(undated) > 25:      # a page of old files with no date in the name: read the first 25 (the page lists newest first)
        keep = {d["url"] for d in undated[:25]}
        docs = [d for d in docs if d["date"] or d["url"] in keep]
    return docs


def parse_legistar(page, base, body):
    """Calendar rows of a Legistar page: [{body, url, title, date, kind}] for each agenda and minutes link (View.ashx)."""
    docs = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page or "", re.S):
        if "View.ashx" not in row:
            continue
        cells = [text_of(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        m = re.search(r"(\d{1,2})/(\d{1,2})/(20\d\d)", " ".join(cells[:3]))
        date = f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""
        name = cells[0] if cells else body["name"]
        for href, label in re.findall(r"<a\s[^>]*?href=[\"'](View\.ashx\?[^\"']+)[\"'][^>]*>(.*?)</a>", row, re.S | re.I):
            href = html.unescape(href)
            if "M=IC" in href:
                continue
            kind = "minutes" if "M=M" in href else "packet" if "M=PA" in href else "agenda"
            docs.append(doc(body, urllib.parse.urljoin(base, href), f"{name} {kind} {date}", date, kind))
    return docs


def list_legistar(net, body, since, until=None):
    """The calendar page lists the current year by default; the year drop-down is a form post, so a run reads the current page and,
    when --since is earlier, the pages the site reaches by its own year links (not scripted: see the body's note)."""
    page_url = body["site"] + "/Calendar.aspx"
    text = net.page(page_url)
    if text is None:
        return None
    return [d for d in parse_legistar(text, page_url, body) if not d["date"] or d["date"] >= since]


def list_agendacenter(net, body, since, until=None):
    until = until or dt.date.today().isoformat()
    terms = CITY_TERMS if body.get("terms_only") else CITY_TERMS[:8]
    return _az.list_agendacenter(net, body, since, until, terms=terms, terms_only=bool(body.get("terms_only")))


LISTERS = {"linkpage": list_linkpage, "legistar": list_legistar, "agendacenter": list_agendacenter}


def findings(text, pats, county_plants):
    """Plants and leads a document names, and the sentences about power or data center projects."""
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
    data = {"generated": today, "since": since, "bodies": bodies, "records": records, "by_plant": by_plant, "not_posted": no_minutes}
    (out_dir / "local_records.json").write_text(json.dumps(data, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r["context"]:
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        L += [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]
        return L

    L = [f"# Pennsylvania local county records ({today})", "",
         f"Agendas, packets and minutes posted since {since} by the county bodies around the GEM plants and the leads, searched for plant and "
         "developer names and for power and data center words. A record is a lead: open the document at its address and cite it there. "
         "Copies are in scopes/us-pa/work/local/ and are not committed.", "", "## Bodies read", ""]
    for b in bodies:
        L.append(f"- {b['name']} ({b['county']} County, {b['reader']}): {b['state']}")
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
    L += ["", "## Bodies a script did not read (a person opens them)", ""]
    for n in no_minutes:
        L.append(f"- {n['name']} ({n['county']}): {n['why']}. Who to ask: {n.get('contact', 'the clerk')}."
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
    return (sorted(merged.values(), key=lambda b: order.get(b["id"], len(order))),
            [r for r in old.get("records", []) if r["body"] not in new_ids] + records)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2025-01-01")
    ap.add_argument("--only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", default=str(OUT), help="output directory (default batches/us-pa/harvest)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=200)
    ap.add_argument("--dry-run", dest="dry", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    tag_batch("us-pa")
    plants = load_plants()
    pats = pa_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-pa") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = LISTERS[b["reader"]](net, b, a.since)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = (b.get("pages") or [b.get("site", "") + "/Calendar.aspx"])[0]
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs if not a.limit else docs[:a.limit]
        n_read = n_ocr = 0
        for d in ([] if a.dry else todo):
            if d.get("inline_text"):
                text, state = d.pop("inline_text"), "page text"
            else:
                text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
            d["state"] = state
            n_read += bool(text.strip())
            n_ocr += "OCR" in state
            if text.strip():
                d.update(findings(text, pats, county_plants.get(norm_county(b["county"]), [])))
                if d["sentences"]:
                    records.append(d)
            time.sleep(0.2)
        for d in docs:
            d.pop("inline_text", None)
        info.update(listed=len(docs), read=n_read, ocr=n_ocr,
                    state=(f"{len(docs)} documents listed since {a.since}"
                           + ("" if a.dry else f", {n_read} read" + (f" ({n_ocr} by OCR)" if n_ocr else ""))
                           + (f", newest {len(todo)} only" if a.limit and len(docs) > len(todo) else "")
                           + ("; no dated documents found on the index, check the address" if not docs else "")))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}; {sum(1 for r in records if r['body'] == b['id'])} with findings")
    out = Path(a.batch)
    if "/" not in a.batch and not out.exists():
        out = REPO / "batches" / a.batch / "harvest"
    if wanted:
        bodies, records = merge_previous(out / "local_records.json", bodies, records)
    write_outputs(out, plants, bodies, records, a.since, dt.date.today().isoformat())
    log(f"{len(records)} records with findings; outputs in {out}")


if __name__ == "__main__":
    main()
