"""
Harvest Montana county and city planning and commission records before a sweep.

Montana counties and cities approve zoning, subdivision and special use permits, tax abatements and development
agreements for power and data center sites, and a commission agenda often names a developer, a megawatt figure or a
generator fleet long before an air permit exists. There is no state-wide system: each body runs its own site, so this reads
the bodies around the GEM plants and the leads (probed 2026-12-10). Nothing needs a sign-in. It reads every posted agenda,
packet and minutes file since --since (default 2024-01-01) and keeps the sentences that name a plant, a lead or a power or
data center project.

Routes:

  agendacenter  CivicPlus AgendaCenter sites (Butte-Silver Bow, Gallatin County, Cascade County): the date range listing plus a
                quoted phrase search per lead term, through Arizona's reader (scopes/us-az/harvest_local.py, loaded by name).
                A body marked hits_only reads only the files a lead term matched (Butte-Silver Bow posts several hundred).
  linkpage      An index page whose links are agenda and minutes files (Yellowstone County commissioners' BOCCDocs folders,
                Rosebud County's monthly minutes, Lewis and Clark County's yearly minutes pages through the fetch ladder).
  civicclerk    CivicClerk's open OData API (City of Laurel, Missoula County), through Kentucky's reader loaded by name.

Bodies whose records are not posted in a form a script can walk are listed for a person with what to ask for (NOT_POSTED).
Scanned documents are read by OCR (through fetch.py). Documents are saved under scopes/us-mt/work/local/<body>/ (not committed)
and logged with log_download.

Output, in batches/us-mt/harvest/: local_records.json and local_records.md (same contract as Arizona and West Virginia).

    python scopes/us-mt/harvest_local.py                              # every body since 2024
    python scopes/us-mt/harvest_local.py --only yellowstone --limit 5 --batch /tmp/x
    python scopes/us-mt/harvest_local.py --dry-run                    # list documents, read nothing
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
from harvest_lib import REPO, CSV, clean, clean_ws, norm_county, sentences, tag_batch  # noqa: E402

from paths import load_scope_module, scope_work  # noqa: E402

_az = load_scope_module("us-az", "harvest_local")
_ky = load_scope_module("us-ky", "harvest_local")
Net, doc, kind_of, text_of, plant_patterns, read = _az.Net, _az.doc, _az.kind_of, _az.text_of, _az.plant_patterns, _az.read

OUT = REPO / "batches" / "us-mt" / "harvest"
DOC_EXT = re.compile(r"\.(pdf|docx?)(\?|$)", re.I)


def _s(v):
    return v if isinstance(v, str) else ""


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Montana"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": _s(r.get("City")),
                       "county": norm_county(_s(r.get("Local area (taluk, county)"))), "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


AGENDA_WORDS = r"agenda|minutes|packet|meeting|special|work ?session|public hearing"
LEAD_TERMS = ["data center", "Quantica", "NorthWestern", "natural gas", "generating station", "Basin Creek", "Atlas Power", "Crusoe", "NYDIG",
              "Laurel Generating", "backup generator"]
BODIES = [
    {"id": "butte-silver-bow", "name": "Butte-Silver Bow Council of Commissioners and boards", "county": "Silver Bow", "reader": "agendacenter",
     "site": "https://www.bsbmt.gov", "hits_only": True, "pages": ["https://www.bsbmt.gov/AgendaCenter"]},
    {"id": "gallatin", "name": "Gallatin County Commission", "county": "Gallatin", "reader": "agendacenter",
     "site": "https://www.gallatinmt.gov", "pages": ["https://www.gallatinmt.gov/AgendaCenter"]},
    {"id": "cascade", "name": "Cascade County Commission", "county": "Cascade", "reader": "agendacenter",
     "site": "https://www.cascadecountymt.gov", "pages": ["https://www.cascadecountymt.gov/AgendaCenter"]},
    {"id": "yellowstone", "name": "Yellowstone County Board of County Commissioners", "county": "Yellowstone", "reader": "linkpage",
     "pages": ["https://www.yellowstonecountymt.gov/Commissioners/BOCC_Agenda.asp", "https://www.yellowstonecountymt.gov/Commissioners/BOCC_Discussion.asp",
               "https://www.yellowstonecountymt.gov/Commissioners/BOCC_SpecialAgenda.asp"], "link": r"BOCCDocs|agenda|minutes"},
    {"id": "rosebud", "name": "Rosebud County Commissioners (monthly minutes)", "county": "Rosebud", "reader": "linkpage",
     "pages": ["https://rosebudcountymt.gov/departments/county-commissioners/"], "link": r"wp-content/uploads/20\d\d/\d\d/.*(20\d\d)|minutes|agenda"},
    {"id": "lewis-and-clark", "name": "Lewis and Clark County Commission (minutes)", "county": "Lewis and Clark", "reader": "linkpage",
     "pages": [f"https://www.lccountymt.gov/Government/Commission/Minutes/{y}-Minutes" for y in (2026, 2025, 2024)],
     "link": r"bocc-minutes|commission-bocc"},
    {"id": "laurel", "name": "City of Laurel Council, workshops and Planning Board", "county": "Yellowstone", "reader": "civicclerk",
     "api": "https://laurelmt.api.civicclerk.com/v1", "pages": ["https://laurelmt.portal.civicclerk.com/"],
     "title_filter": r"council|workshop|planning|zoning|adjustment|committee of the whole|public hearing"},
    {"id": "missoula", "name": "Missoula County Commissioners and Planning Board", "county": "Missoula", "reader": "civicclerk",
     "api": "https://missoulacomt.api.civicclerk.com/v1", "pages": ["https://missoulacomt.portal.civicclerk.com/"],
     "title_filter": r"commissioner|planning|zoning|public hearing|administrative meeting|board of county|land use|development"},
]
# Bodies a script did not read. "why" says what was tried; "contact" says what a person does.
NOT_POSTED = [
    {"name": "City of Billings council and the Yellowstone County planning board", "county": "Yellowstone",
     "why": "billingsmt.gov runs CivicPlus but its AgendaCenter answers no files (0 rows for 2024 to 2026) and billingsmt.legistar.com answers 'Invalid parameters!' (checked 2026-12-10); Yellowstone Energy and the Par Montana refinery power plant are in Billings, and the Quantica Big Sky Campus near Broadview is in Yellowstone County planning jurisdiction",
     "contact": "Billings city clerk and Yellowstone County Planning, Billings, Montana; ask for agendas, packets and minutes since 2025 naming Quantica, Broadview, Big Sky Campus or a data center"},
    {"name": "Big Horn County Commission", "county": "Big Horn",
     "why": "bighorncountymt.gov lists meetings as calendar entries with no agenda files, and its AgendaCenter holds none (checked 2026-12-10)",
     "contact": "Big Horn County clerk and recorder, Hardin, Montana"},
    {"name": "Lewis and Clark County commission agendas and planning board, and the City of Helena", "county": "Lewis and Clark",
     "why": "lccountymt.gov answers 403 to plain curl but opens through the fetch ladder (read here for minutes); its agendas are Outlook calendar entries and its planning board has no files a script reads; helenamt.gov was not read",
     "contact": "Lewis and Clark County clerk and Helena city clerk, Helena, Montana"},
    {"name": "Richland County Commission", "county": "Richland",
     "why": "the county site did not connect at richlandcountymt.gov or www.richlandcountymt.gov (checked 2026-12-10); NYDIG's field gas engine data center permits (MAQP 5357) are in Richland County",
     "contact": "Richland County clerk, Sidney, Montana"},
    {"name": "Golden Valley, Musselshell and Wheatland counties (Broadview area, Roundup, Harlowton)", "county": "Golden Valley",
     "why": "no county site with agendas was found; the Quantica campus may sit across a county line and a Broadview area water and sewer district is named in DEQ's well notice",
     "contact": "the county clerks of Yellowstone, Golden Valley and Musselshell counties"},
    {"name": "City of Great Falls commission", "county": "Cascade",
     "why": "greatfallsmt.gov was not probed beyond its home page (200); Great Falls is the largest city in Cascade County and NorthWestern's Great Falls area projects are possible",
     "contact": "Great Falls city clerk, Great Falls, Montana"},
]
LEADS = {
    "Quantica Big Sky Campus": r"quantica|big sky campus|broadview", "Laurel Generating Station": r"laurel generating|yellowstone county generating",
    "Basin Creek": r"basin creek", "Crusoe": r"crusoe", "NYDIG": r"nydig", "Colstrip": r"colstrip",
    "Dave Gates": r"dave gates|mill creek", "Yellowstone Energy": r"yellowstone energy|yellowstone power plant",
    "NorthWestern peaking": r"northwestern energy.{0,80}(peak|generat|gas)", "Data center": r"data ?cent(er|re)s?|hyperscal"}
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|combined[- ]cycle|"
                    r"combustion turbine|simple[- ]cycle|peaker|peaking|aeroderivative|backup generators?|generator fleet|microgrid|"
                    r"megawatts?|\bMW\b|natural gas[- ]fired|gas[- ]fired|field gas|energy campus|battery (energy )?storage|substation|"
                    r"large load|power generation|crypto|bitcoin", re.I)
CONTEXT = re.compile(r"rezon|zoning|special use|conditional use|variance|development agreement|tax (abatement|incentive|increment)|"
                     r"payment in lieu|site plan|planned unit development|annex|subdivision|utility agreement|power purchase|air quality|"
                     r"memorandum of understanding|\bMOU\b|major facility siting|county water|well", re.I)


def log(msg):
    print(f"[harvest-mt-local] {msg}", file=sys.stderr, flush=True)


def date_of(s):
    """Meeting date in a link text or file name: the Arizona forms plus Lewis and Clark's '1-6-26.pdf'."""
    got = _az.date_of(s)
    if got:
        return got
    m = re.search(r"(?<!\d)(\d{1,2})-(\d{1,2})-(2[3-9])(?!\d)", urllib.parse.unquote(str(s or "")))
    try:
        return dt.date(2000 + int(m.group(3)), int(m.group(1)), int(m.group(2))).isoformat() if m else ""
    except ValueError:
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
        isdoc = DOC_EXT.search(url.split("?")[0]) or re.search(r"/DocumentCenter/(Home/)?View/\d+", url)
        if not isdoc or url in seen:
            continue
        name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        if not keep.search(f"{url} {text}") or re.search(r"holiday|rules for|complaint|compliment|\bform\b|fee schedule|precinct|annexation map", f"{name} {text}", re.I):
            continue
        seen.add(url)
        d = doc(body, url, text or name, date_of(text) or date_of(name) or date_of(url))
        if not d["date"]:
            m = re.search(r"/BOCCDocs/(\d{4})/\w+/(\d{4})(\d{2})(\d{2})", url)    # Yellowstone: /BOCCDocs/2026/BOCCREG/20261208_1635/Agenda.pdf
            if m:
                d["date"] = f"{m.group(2)}-{m.group(3)}-{m.group(4)}"
        out.append(d)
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
    return docs


def list_agendacenter(net, body, since):
    docs = _az.list_agendacenter(net, body, since, dt.date.today().isoformat(), terms=LEAD_TERMS)
    if docs is not None and body.get("hits_only"):
        docs = [d for d in docs if d.get("search_hit")]
    return docs


def list_civicclerk(net, body, since):
    """CivicClerk's open OData API (Laurel and Missoula County), through Kentucky's reader; the body's title_filter keeps the
    commission, council and planning meetings and drops parks, library and advisory boards."""
    docs = _ky.list_civicclerk(net, body, since, dt.date.today().isoformat())
    if docs is not None and body.get("title_filter"):
        keep = re.compile(body["title_filter"], re.I)
        docs = [d for d in docs if keep.search(d["title"])]
    return docs


LISTERS = {"linkpage": list_linkpage, "agendacenter": list_agendacenter, "civicclerk": list_civicclerk}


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

    L = [f"# Montana local county and city records ({today})", "",
         f"Agendas, packets and minutes posted since {since} by the bodies around the GEM plants and the leads, searched for plant and "
         "developer names and for power and data center words. A record is a lead: open the document at its address and cite it there. "
         "Copies are in scopes/us-mt/work/local/ and are not committed.", "", "## Bodies read", ""]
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
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", default=str(OUT), help="output directory (default batches/us-mt/harvest)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=200)
    ap.add_argument("--dry-run", dest="dry", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    tag_batch("us-mt")
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-mt") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = LISTERS[b["reader"]](net, b, a.since)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b["pages"][0]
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
