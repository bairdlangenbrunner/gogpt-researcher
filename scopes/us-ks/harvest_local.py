"""
Harvest Kansas county and city agendas, minutes and packets before a sweep.

Kansas counties and cities approve rezonings, conditional use permits, industrial revenue bonds, tax abatements and
development agreements for power and data center sites, and an agenda often names a developer, a megawatt figure or a
generator fleet long before an air permit exists. There is no state-wide system: each body runs its own site, so this
reads the bodies around the GEM plants and the data center leads (probed 2026-12-10). Nothing needs a sign-in. It reads
every posted agenda, packet and minutes file since --since (default 2024-01-01) and keeps the sentences that name a plant,
a lead or a power or data center project.

Routes (reused from scopes/us-az/harvest_local.py, the Arizona reader):

  agendacenter  CivicPlus AgendaCenter sites: a GET of /AgendaCenter/Search/ over the date range lists every file, and a
                quoted-phrase search per lead adds hits. Cowley County, Pottawatomie County (Jeffrey), Ellis County
                (Goodman), the cities of Osawatomie, Hays and De Soto answered with dated rows on 2026-12-10.
  linkpage      An index page whose links are agenda, packet and minutes PDFs (the City of Edgerton's council documents page
                on WordPress, where the Edgerton data center sits). The date comes from the link text or the file name.

Bodies whose records are not posted in a form a script can walk are listed for a person with the plants in the county and
what to ask for (NOT_POSTED); the reason for each says what was tried. Scanned documents are read by OCR (pdftoppm then
tesseract, through fetch.py). Documents are saved under scopes/us-ks/work/local/<body>/ (not committed) and logged with
log_download.

Output, in batches/us-ks/harvest/: local_records.json and local_records.md (the contract build_state_brief.py --harvest
reads: bodies, records with named plants and leads, by_plant, not_posted).

Usage (from the repo root):
    python scopes/us-ks/harvest_local.py                              # every body since 2024
    python scopes/us-ks/harvest_local.py --only cowley,edgerton --limit 5 --batch /tmp/x
    python scopes/us-ks/harvest_local.py --dry-run                    # list documents, read nothing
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
from harvest_lib import REPO, CSV, clean, get, log_download, norm_county, report_failure, sentences, tag_batch  # noqa: E402

from paths import load_scope_module, scope_work  # noqa: E402

_az = load_scope_module("us-az", "harvest_local")
Net, doc, kind_of, text_of, read = _az.Net, _az.doc, _az.kind_of, _az.text_of, _az.read

OUT = REPO / "batches" / "us-ks" / "harvest"
DOC_EXT = re.compile(r"\.(pdf|docx?)(\?|$)", re.I)


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Kansas"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": norm_county(county) if isinstance(county, str) else "", "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


def _ac(slug, name, county, host, **kw):
    return {"id": slug, "name": name, "county": county, "reader": "agendacenter", "site": f"https://{host}", **kw}


BOARDS = r"commission|council|board|planning|zoning|adjustment|special meeting|work ?session|study session|joint"
BODIES = [
    _ac("cowley", "Cowley County Commission and Planning and Zoning", "Cowley", "www.cowleycountyks.gov", boards=BOARDS),
    _ac("pottawatomie", "Pottawatomie County Commission and Planning and Zoning", "Pottawatomie", "www.pottcounty.org", boards=BOARDS),
    _ac("osawatomie", "City of Osawatomie", "Miami", "www.osawatomieks.org", boards=BOARDS),
    _ac("ellis", "Ellis County Commission and Planning and Zoning", "Ellis", "www.ellisco.net", boards=BOARDS),
    _ac("hays", "City of Hays", "Ellis", "www.haysusa.com", boards=BOARDS),
    _ac("desoto", "City of De Soto", "Johnson", "www.desotoks.us", boards=BOARDS),
    {"id": "edgerton", "name": "City of Edgerton council and planning commission", "county": "Johnson", "reader": "linkpage",
     "pages": ["https://edgertonks.org/city-council-docs/"], "link": r"agenda|minutes|packet"},
]
# Bodies a script did not read. "why" says what was tried; "contact" says what a person does.
NOT_POSTED = [
    {"name": "Sumner County Commission (agendas and minutes since 2024)", "county": "Sumner",
     "why": "the county's address (sumnercountyks.com) fails its certificate check and a Chrome load did not return the page; sumnercounty.org, sumnercountyks.gov and sumner.ks.gov did not resolve (checked 2026-12-10); Chisholm Trail Energy Center (formerly Viola) is in Sumner County near Conway Springs",
     "contact": "Sumner County Clerk, Wellington, Kansas; ask for the commission and planning agendas and any industrial revenue bond or tax agreement naming Evergy, Viola or Chisholm Trail since 2024"},
    {"name": "Reno County Commission", "county": "Reno",
     "why": "renocountyks.gov answers through the browser fingerprint route, but its agendas and minutes page (/agendas-minutes-meetings) links no agenda files, only the organization chart and a roles PDF (checked 2026-12-10); McNew Generating Station and Hutchinson Energy Center are in Reno County",
     "contact": "Reno County Clerk, Hutchinson, Kansas"},
    {"name": "City of Hutchinson and South Hutchinson council", "county": "Reno",
     "why": "hutchinsonks.gov has no AgendaCenter (404) and the council agenda files were not found from the home page (checked 2026-12-10); McNew sits next to South Hutchinson",
     "contact": "Hutchinson City Clerk and South Hutchinson City Clerk"},
    {"name": "Wilson County Commission and Benedict", "county": "Wilson",
     "why": "no county site answered at wilsoncountyks.org, wilsoncountyks.gov, wilsoncountyks.com or wilsoncounty.ks.gov (checked 2026-12-10); Crooked Creek Energy Center (Benedict) is in Wilson County",
     "contact": "Wilson County Clerk, Fredonia, Kansas"},
    {"name": "City of Winfield council and Cowley County planning", "county": "Cowley",
     "why": "winfieldks.org has no AgendaCenter (404) and posts its agendas as files a script did not find; the county's AgendaCenter is read (Cowley County); Walnut Energy Center (Kansas Power Pool) is in Winfield (checked 2026-12-10)",
     "contact": "Winfield City Clerk"},
    {"name": "Unified Government of Wyandotte County and Kansas City, Kansas", "county": "Wyandotte",
     "why": "wycokck.org answers through the browser fingerprint route but its commission agendas are on a separate meeting portal that was not found (checked 2026-12-10); Nearman Creek, Quindaro and Kaw (Board of Public Utilities) are in Wyandotte County, and the Quindaro diesel request in the SPP queue is there",
     "contact": "Unified Government County Clerk, Kansas City, Kansas"},
    {"name": "City of Lawrence commission and Douglas County Commission", "county": "Douglas",
     "why": "lawrenceks.gov answers through the browser fingerprint route and links lawrenceks.civicweb.net, a CivicWeb portal that was not read; dgcoks.gov has no AgendaCenter rows (checked 2026-12-10); Lawrence Energy Center is in Douglas County",
     "contact": "Lawrence City Clerk and Douglas County Clerk"},
    {"name": "Finney County Commission and City of Garden City", "county": "Finney",
     "why": "finneycountyks.gov and garden-city.org have an AgendaCenter address that returns no dated files for 2026 (checked 2026-12-10); Sherlock Generation Project, Garden City power station and the Holcomb combustion turbine request are in Finney County",
     "contact": "Finney County Clerk and Garden City Clerk"},
    {"name": "Johnson County Board of County Commissioners, Olathe and Gardner", "county": "Johnson",
     "why": "jocogov.org has no AgendaCenter (404), the Legistar addresses for Olathe and Sedgwick County answer with an error body to the open API (checked 2026-12-10), and gardnerkansas.gov has no dated files; West Gardner power station is in Johnson County, and Edgerton and De Soto data center campuses are read separately",
     "contact": "Johnson County Clerk, Olathe, Kansas, and Gardner City Clerk"},
    {"name": "Sedgwick County Commission and City of Wichita council", "county": "Sedgwick",
     "why": "sedgwickcounty.org has no AgendaCenter (404) and wichita.gov answers through the browser fingerprint route without a dated agenda list (checked 2026-12-10); Gordon Evans Energy Center is in Sedgwick County",
     "contact": "Sedgwick County Clerk and Wichita City Clerk"},
    {"name": "Lyon County Commission and City of Emporia", "county": "Lyon",
     "why": "lyoncountyks.gov and emporiaks.gov have an AgendaCenter address that returns no dated files for 2026 (checked 2026-12-10); Emporia Energy Center is in Lyon County",
     "contact": "Lyon County Clerk and Emporia City Clerk"},
    {"name": "McPherson County and City of McPherson", "county": "McPherson",
     "why": "mcphersoncountyks.us has an AgendaCenter address with no dated files for 2026 and the city's addresses did not resolve (checked 2026-12-10); McPherson 2 and 3 and the McPherson gas request in the SPP queue are there",
     "contact": "McPherson County Clerk and McPherson City Clerk"},
    {"name": "Labette County Commission and Parsons", "county": "Labette",
     "why": "labettecounty.com has no AgendaCenter files (checked 2026-12-10); the 969 MW Labette County gas request (SPP GEN-2024-129) is a lead there",
     "contact": "Labette County Clerk, Oswego, Kansas"},
    {"name": "Remaining cities and counties with a plant or an SPP gas request", "county": "",
     "why": "Chanute, Coffeyville, Riverton, Dodge City, Liberal, Seward County, Washington County (Clifton), Clay County, Great Bend, Garden City, Ulysses and Topeka were tried on 2026-12-10 and gave either no AgendaCenter rows, a 403 to a plain request, or no address; none is listed individually",
     "contact": "the county or city clerk of the place; the plants are in the plant list of the local records report"},
]
LEADS = {
    "Edgerton data center": r"edgerton data|196th (st|street)|edgerton.{0,40}(data cent|generator)", "Chisholm Trail": r"chisholm trail|viola (generating|energy|power)",
    "McNew": r"mc ?new (generating|energy|power|station)", "Crooked Creek": r"crooked creek|buchanan bluffs", "Sherlock": r"sherlock",
    "Holcomb": r"holcomb", "Clifton turbines": r"clifton.{0,60}(turbine|titan)|titan ?350", "Quindaro diesel": r"quindaro.{0,60}(diesel|engine|generator)",
    "Flint Hills Digital": r"flint hills digital", "Beale Infrastructure": r"beale infrastructure", "Labette gas": r"labette.{0,60}(gas|power plant|generat)",
    "Evergy generation": r"evergy.{0,80}(natural gas|generat|combined cycle)",
}
LEAD_TERMS = ["Edgerton Data Center", "data center", "Evergy", "Chisholm Trail", "McNew", "Sherlock", "Sunflower", "generator", "turbine",
              "natural gas", "power plant", "industrial revenue bond"]
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|combined[- ]cycle|"
                    r"combustion turbine|simple[- ]cycle|peaker|peaking|aeroderivative|backup generators?|generator fleet|microgrid|"
                    r"megawatts?|\bMW\b|natural gas[- ]fired|gas[- ]fired|energy campus|battery (energy )?storage|substation|"
                    r"large load|power generation", re.I)
CONTEXT = re.compile(r"rezon|zoning|special use|conditional use|variance|development agreement|tax (abatement|incentive|exemption)|"
                     r"industrial revenue bond|\bIRB\b|payment in lieu|PILOT|site plan|planned unit development|annex|utility agreement|power purchase|"
                     r"air quality|memorandum of understanding|\bMOU\b", re.I)


def log(msg):
    print(f"[harvest-ks-local] {msg}", file=sys.stderr, flush=True)


def date_of(s):
    """First meeting date in link text or a file name, as YYYY-MM-DD, or ''. Handles 'February 18th, 2025', '1.08.2026',
    '11.30.26', '26-1-13' and the forms of the Arizona reader."""
    s = urllib.parse.unquote(str(s or ""))
    s = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", s)

    def ok(y, m, d):
        try:
            return dt.date(y, m, d).isoformat()
        except ValueError:
            return ""
    got = _az.date_of(s)
    if got:
        return got
    m = re.search(r"(?<!\d)(\d{1,2})[._-](\d{1,2})[._-](20[2-3]\d)(?!\d)", s)          # 01.08.2026
    if m:
        return ok(int(m.group(3)), int(m.group(1)), int(m.group(2)))
    m = re.search(r"(?<!\d)(\d{1,2})[._-](\d{1,2})[._-](2[3-9])(?!\d)", s)              # 11.30.26
    if m:
        return ok(2000 + int(m.group(3)), int(m.group(1)), int(m.group(2)))
    m = re.search(r"(?<!\d)(2[3-9])[._-](\d{1,2})[._-](\d{1,2})(?!\d)", s)              # 26-1-13
    if m:
        return ok(2000 + int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return ""


def parse_linkpage(page, base, body):
    """Document links of an index page: [{body, url, title, date, kind, item}]. Only links that match the body's `link`
    pattern in the address or the link text, and only agenda, minutes and packet files, are kept."""
    out, seen = [], set()
    keep = re.compile(body.get("link", r"agenda|minutes|packet"), re.I)
    for href, label in re.findall(r"<a\s[^>]*?href=[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = html.unescape(href).strip()
        text = text_of(label)
        url = urllib.parse.urljoin(base, href.replace(" ", "%20"))
        if not DOC_EXT.search(url.split("?")[0]) or url in seen:
            continue
        name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        if not keep.search(f"{url} {text}") or re.search(r"calendar|holiday|rules for|fee schedule|precinct", name, re.I):
            continue
        seen.add(url)
        out.append(doc(body, url, text or name, date_of(text) or date_of(name)))
    return out


def list_linkpage(net, body, since, until=None):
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
    return docs


def list_agendacenter(net, body, since, until):
    return _az.list_agendacenter(net, body, since, until, terms=LEAD_TERMS)


LISTERS = {"linkpage": list_linkpage, "agendacenter": list_agendacenter}


def plant_patterns(plants):
    """Name patterns per GEM plant: the plant name with the common plant words dropped ('Walnut Energy Center power station' becomes 'walnut')."""
    drop = r"\b(power|station|plant|plants|generating|generation|facility|energy|center|data|centers|ks|kansas|the|of|county|campus|project|units?|cc|ct|irp|\d+)\b"
    pats = {}
    for p in plants:
        n = re.sub(r"\s+", " ", re.sub(drop, " ", re.sub(r"[()/-]", " ", p["name"]), flags=re.I)).strip()
        pats[p["id"]] = [rf"\b{re.escape(n)}\b"] if len(n) >= 5 and not re.search(r"\bIRP\b", p["name"]) else []
    return pats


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
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant[pid].append(i)
    by_county = {}
    for p in plants:
        by_county.setdefault(norm_county(p["county"]), []).append(p["id"])
    no_minutes = [{**n, "plants": by_county.get(norm_county(n["county"]), [])} for n in NOT_POSTED]
    data = {"generated": today, "since": since, "bodies": bodies, "records": records, "by_plant": by_plant, "not_posted": no_minutes}
    (out_dir / "local_records.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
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

    L = [f"# Kansas local county and city records ({today})", "",
         f"Agendas, packets and minutes posted since {since} by the bodies around the GEM plants and the leads, searched for plant and developer names "
         "and for power and data center words. A record is a lead: open the document at its address and cite it there. Copies are in "
         "scopes/us-ks/work/local/ and are not committed.", "", "## Bodies read", ""]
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
        L.append(f"- {n['name']} ({n['county'] or 'several counties'}): {n['why']}. Who to ask: {n.get('contact', 'the clerk')}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def merge_previous(path, bodies, records):
    path = Path(path)
    if not path.exists():
        return bodies, records
    old = json.loads(path.read_text(encoding="utf-8"))
    new_ids = {b["id"] for b in bodies}
    merged = {b["id"]: b for b in [b for b in old.get("bodies", []) if b["id"] not in new_ids] + bodies}
    order = {b["id"]: i for i, b in enumerate(BODIES)}
    return (sorted(merged.values(), key=lambda b: order.get(b["id"], len(order))), [r for r in old.get("records", []) if r["body"] not in new_ids] + records)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", default=str(OUT), help="output directory (default batches/us-ks/harvest)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=200)
    ap.add_argument("--dry-run", dest="dry", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    tag_batch("us-ks")
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(norm_county(p["county"]), []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-ks") / "local"
    net = Net()
    until = dt.date.today().isoformat()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = LISTERS[b["reader"]](net, b, a.since, until)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b.get("site") or b["pages"][0]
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
