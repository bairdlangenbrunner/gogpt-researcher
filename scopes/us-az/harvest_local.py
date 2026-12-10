"""
Harvest Arizona county, city and town planning, zoning, board and council records before a sweep.

Arizona data center and power sites are approved or rezoned by the county board of supervisors, planning and
zoning commission or city council where they sit (rezonings, special use permits, development agreements,
tax and utility agreements), and those records name generator fleets, turbines and peaking plants long before
an air permit exists (Project Baccara in Maricopa County is the known case). This reads every posted agenda,
packet and minutes file since --since (default 2024-01-01) for the bodies around the GEM plants and the leads,
and keeps the sentences that name a plant, a lead or a power or data center project. Nothing needs a sign-in.
Routes (probed 2026-12-01):

  agendacenter CivicPlus AgendaCenter sites (Pinal, Maricopa County, Navajo, Cochise, Gila Bend): a GET of
               /AgendaCenter/Search/ over the date range lists every file; a quoted-phrase search per lead adds
               hits. The search is an OR of words, so every file is downloaded and read, not trusted.
  legistar     Mesa (council, planning and zoning, study sessions, committees) and Pima County (Board of
               Supervisors): the open API at webapi.legistar.com/v1/<client>, agenda and minutes files plus the
               attachments of every item that looks like a power or land use item.

Scanned documents are read by OCR (pdftoppm then tesseract, through fetch.py). Documents are saved under
scopes/us-az/work/local/<body>/ (not committed). Bodies whose records are not posted, or sit behind a portal
that gave nothing to a script, are listed for a person with what to do. Nothing here stages a record.

Output, in batches/us-az/harvest/: local_records.json and local_records.md (same contract as Virginia).

Usage (from the repo root):
    python scopes/us-az/harvest_local.py                              # every body since 2024
    python scopes/us-az/harvest_local.py --only pinal,mesa --limit 5 --batch /tmp/x
    python scopes/us-az/harvest_local.py --dry-run                    # list documents, read nothing
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import REPO, CSV, clean_ws, get, log_download, norm_county, report_failure, sentences, tag_batch  # noqa: E402

from paths import scope_work  # noqa: E402

OUT = REPO / "batches" / "us-az" / "harvest"
LEGISTAR = "https://webapi.legistar.com/v1/{client}"
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Arizona"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": norm_county(county) if isinstance(county, str) else "",
                       "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


def _ac(slug, name, county, host, **kw):
    return {"id": slug, "name": name, "county": county, "reader": "agendacenter", "site": f"https://{host}", **kw}


BOARDS = r"board of supervisors|planning (and|&) zoning|planning commission|zoning|city council|town council|council|board of adjustment|special meeting|joint|work ?session|study session"
BODIES = [
    _ac("pinal", "Pinal County", "Pinal", "www.pinal.gov", boards=BOARDS + r"|board|commission"),
    _ac("maricopa-county", "Maricopa County Board of Supervisors and Planning and Zoning Commission", "Maricopa", "www.maricopa.gov",
        boards=r"board of supervisors|planning (and|&) zoning|zoning|planning commission|supervisors"),
    _ac("navajo", "Navajo County", "Navajo", "www.navajocountyaz.gov", boards=BOARDS + r"|board|commission"),
    _ac("cochise", "Cochise County", "Cochise", "www.cochise.az.gov", boards=BOARDS + r"|board|commission"),
    _ac("gila-bend", "Town of Gila Bend", "Maricopa", "www.gilabendaz.org", boards=BOARDS + r"|board|commission"),
    {"id": "mesa", "name": "City of Mesa", "county": "Maricopa", "reader": "legistar", "client": "mesa",
     "body_ids": [138, 153, 246, 193, 171, 243, 215, 251]},
    {"id": "pima-county", "name": "Pima County Board of Supervisors", "county": "Pima", "reader": "legistar", "client": "pima",
     "body_ids": [138, 286]},
]
# Bodies a script did not read. "why" says what was tried; "contact" says what a person does.
NOT_POSTED = [
    {"name": "Navajo County Board of Supervisors and Planning and Zoning Commission (meetings since 2024)", "county": "Navajo",
     "why": "the county AgendaCenter holds only archived agendas for these two bodies (the newest files are from 2024), the county's agenda and board pages link only to its YouTube channel, and no Legistar, CivicClerk or NovusAGENDA site exists for the county (checked 2026-12-02); Cholla Power Plant is in Navajo County",
     "contact": "Navajo County Clerk of the Board, www.navajocountyaz.gov/184/Board-of-Supervisors, phone 928-524-4000"},
    {"name": "Casa Grande City Council and Planning and Zoning Commission", "county": "Pinal",
     "why": "the AgendaCenter at www.casagrandeaz.gov answers but lists no files for any date range (a search from 2024 returned zero rows); the council packets sit on a separate meeting portal that was not found from the city site",
     "contact": "Casa Grande City Clerk, www.casagrandeaz.gov, listed on the city's contact page"},
    {"name": "Eloy City Council and Planning Commission", "county": "Pinal",
     "why": "the AgendaCenter at www.eloyaz.gov answers but lists no files for any date range; the city's agendas page links a Granicus site that was not read",
     "contact": "Eloy City Clerk, www.eloyaz.gov"},
    {"name": "Coolidge City Council and Planning Commission", "county": "Pinal",
     "why": "agendas sit on an IQM2 portal (coolidgecityaz.iqm2.com) that serves a page of links to a browser but no file listing to a plain request; Coolidge has the Coolidge Generating Station and the cancelled Coolidge units",
     "contact": "Coolidge City Clerk, www.coolidgeaz.com"},
    {"name": "Town of Florence Council and Planning and Zoning Commission", "county": "Pinal",
     "why": "the town site posts agendas as event pages and uploaded PDFs with no list that a script can walk by date; the AgendaCenter address answers 404",
     "contact": "Florence Town Clerk, www.florenceaz.gov"},
    {"name": "City of Buckeye City Council and Planning and Zoning Commission", "county": "Maricopa",
     "why": "agendas and minutes sit behind the Granicus site builder at /government/city-clerk/meeting-agendas-minutes; the page loads but its meeting table is filled by script and returned no file links",
     "contact": "Buckeye City Clerk, www.buckeyeaz.gov"},
    {"name": "Town of Queen Creek Council and Planning Commission", "county": "Maricopa",
     "why": "the meetings page loads through a Granicus site builder and returned no file links to a script",
     "contact": "Queen Creek Town Clerk, www.queencreekaz.gov"},
    {"name": "Mohave County Board of Supervisors", "county": "Mohave",
     "why": "the county posts agendas on an OpenGov transparency portal (mohavecountyaz.opengov.com/transparency) and the AgendaCenter address answers 404; the portal gave no file list to a script",
     "contact": "Mohave County Clerk of the Board, www.mohave.gov"},
    {"name": "Yuma County Board of Supervisors", "county": "Yuma",
     "why": "agendas are posted as a list of uploaded files under /i-want-to/meetings-minutes/board-meeting-agendas with no dated index that this run walked",
     "contact": "Yuma County Clerk of the Board, www.yumacountyaz.gov"},
    {"name": "La Paz County Board of Supervisors", "county": "La Paz",
     "why": "the county site did not connect from this machine on 2026-12-01; Eagle Eye Energy Center (La Paz County) is a lead, so the siting record at the Corporation Commission is the main source",
     "contact": "La Paz County Clerk of the Board, listed in the Arizona Association of Counties directory"},
]

LEAD_TERMS = ["Steele Energy Center", "Sunridge", "Marigold", "Eagle Eye", "Pegasus", "Mariposa Energy", "Project Baccara", "Takanock",
              "Griffin Energy", "Vermaland", "La Osa", "Saguaro", "Desert Sun", "Saddleback", "North Loop", "Sundt", "Redhawk", "Coolidge"]
GENERIC_TERMS = ["data center", "generator", "turbine", "natural gas", "power plant", "energy center", "peaker", "battery storage"]
LEADS = {
    "Steele Energy Center": r"steele energy", "Sunridge": r"sunridge", "Marigold": r"marigold energy", "Eagle Eye": r"eagle eye|eagl,? llc",
    "Pegasus": r"pegasus generation", "Mariposa": r"mariposa energy", "Project Baccara": r"baccara|takanock", "Griffin": r"griffin energy",
    "La Osa": r"la osa|vermaland", "Desert Sun": r"desert sun", "Saddleback": r"saddleback",
}
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|combined[- ]cycle|"
                    r"combustion turbine|simple[- ]cycle|peaker|peaking|aeroderivative|backup generators?|generator fleet|"
                    r"megawatts?|\bMW\b|natural gas[- ]fired|gas[- ]fired|energy center|battery (energy )?storage|substation", re.I)
CONTEXT = re.compile(r"rezon|zoning map amendment|special use|conditional use|\bSUP\b|\bCUP\b|general plan amendment|variance|"
                     r"development agreement|tax (abatement|incentive)|site plan|planned (area|unit) development|\bPAD\b|"
                     r"annex|utility agreement|power purchase|air quality", re.I)
LOCAL_KNOWN = {}   # plant id -> name patterns; filled from the plant names at run time


def log(msg):
    print(f"[harvest-az-local] {msg}", file=sys.stderr, flush=True)


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")))


def date_of(s):
    """The first meeting date in a file name, link text or path, as YYYY-MM-DD, or ''."""
    s = urllib.parse.unquote(str(s or ""))

    def ok(y, m, d):
        try:
            return dt.date(y, m, d).isoformat()
        except ValueError:
            return ""

    for rx, order in [(r"(?<!\d)(20[12]\d)[-_.](\d{1,2})[-_.](\d{1,2})(?!\d)", "ymd"),
                      (r"(?<!\d)(\d{1,2})[-_./](\d{1,2})[-_./](20[12]\d)(?!\d)", "mdy"),
                      (r"(?<!\d)(\d{2})(\d{2})(20[12]\d)(?!\d)", "mdy"),
                      (r"(?<!\d)(20[12]\d)(\d{2})(\d{2})(?!\d)", "ymd")]:
        for m in re.finditer(rx, s):
            a, b, c = (int(x) for x in m.groups())
            got = ok(a, b, c) if order == "ymd" else ok(c, a, b)
            if got:
                return got
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2}),?\s+(20[12]\d)", s, re.I)
    return ok(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))) if m else ""


def kind_of(s):
    s = s.lower()
    for k, rx in [("minutes", r"minute|action report|verbatim"), ("packet", r"packet|staff[ _-]?report|attachment"),
                  ("agenda", r"agenda|action form")]:
        if re.search(rx, s):
            return k
    return "document"


def doc(body, url, title, date, kind=None, item=""):
    return {"body": body["id"], "url": url, "title": clean_ws(title)[:200], "date": date,
            "kind": kind or (kind_of(title) if kind_of(title) != "document" else kind_of(url.rsplit("/", 1)[-1])),
            "item": clean_ws(item)[:300]}


class Net:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA, "Accept-Language": "en-US,en;q=0.9"})

    def json(self, url, params=None):
        for attempt in range(3):
            try:
                r = self.s.get(url, params=params, timeout=120)
                if r.status_code == 200:
                    return r.json()
                err = r.status_code
            except (requests.RequestException, ValueError) as e:
                err = "000"
                log(f"  {url}: {str(e)[:100]}")
            time.sleep(2 * (attempt + 1))
        report_failure(url, err, "local records listing failed three times")
        return None

    def page(self, url):
        for attempt in range(3):
            p = get(url, timeout=120)
            if p.status == "200":
                return p.text
            log(f"  {url}: {p.status}")
            time.sleep(5 * (attempt + 1))
        report_failure(url, p.status, "local records index page failed three times")
        return None


def parse_agendacenter(text, body):
    docs = []
    for row in re.split(r'<tr id="row', text or "")[1:]:
        m = re.search(r'id="_(\d{8})-(\d+)"', row)
        if not m:
            continue
        md = m.group(1)
        date = f"{md[4:]}-{md[:2]}-{md[2:4]}"
        title = re.search(r'aria-describedby="h4[^"]*"[^>]*>(.*?)</a>', row, re.S)
        title = text_of(title.group(1)) if title else ""
        seen = set()
        for href in re.findall(r'href="(/AgendaCenter/ViewFile/(?:Agenda|Minutes)/_[^"]+)"', row):
            href = html.unescape(href)
            if href in seen:
                continue
            seen.add(href)
            kind = "minutes" if "/Minutes/" in href else "packet" if "packet" in href.lower() else "agenda"
            docs.append(doc(body, body["site"] + href, f"{title} {kind}", date, kind))
    return docs


def list_agendacenter(net, body, since, until, terms=(), terms_only=False):
    """The date-range listing (every file) plus a quoted-phrase search per term; a hit is only a reason to read."""
    s, u = dt.date.fromisoformat(since), dt.date.fromisoformat(until)
    docs, seen, hits, reached = [], set(), set(), 0
    rng = f"&startDate={s:%m/%d/%Y}&endDate={u:%m/%d/%Y}&dateRange=&dateSelector="
    for term in [""] + list(terms):
        if term == "" and terms_only:
            continue
        q = urllib.parse.quote_plus(f'"{term}"') if term else ""
        text = net.page(f"{body['site']}/AgendaCenter/Search/?term={q}&CIDs=all{rng}")
        if text is None:
            if term == "":
                return None
            continue
        reached += 1
        for d in parse_agendacenter(text, body):
            if d["date"] and since <= d["date"] <= until:
                if d["url"] not in seen:
                    seen.add(d["url"])
                    docs.append(d)
                if term:
                    hits.add(d["url"])
        time.sleep(0.2)
    for d in docs:
        d["search_hit"] = d["url"] in hits
    return docs if reached else None


def list_legistar(net, body, since, until):
    """Events of the listed bodies: the agenda and minutes files, and the attachments of every power or land use item."""
    base = LEGISTAR.format(client=body["client"])
    ids = " or ".join(f"EventBodyId eq {i}" for i in body["body_ids"])
    flt = f"({ids}) and EventDate ge datetime'{since}' and EventDate le datetime'{until}'"
    events = net.json(f"{base}/Events", {"$filter": flt, "$orderby": "EventDate desc"})
    if events is None:
        return None
    docs = []
    for e in events:
        date = (e.get("EventDate") or "")[:10]
        for key, kind in [("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes")]:
            if e.get(key):
                docs.append(doc(body, e[key], f"{e.get('EventBodyName') or body['name']} {kind} {date}", date, kind))
        items = net.json(f"{base}/Events/{e['EventId']}/EventItems", {"Attachments": 1})
        for it in items or []:
            label = " ".join(str(it.get(k) or "") for k in ("EventItemTitle", "EventItemMatterName", "EventItemMatterFile"))
            names = " ".join(a.get("MatterAttachmentName") or "" for a in it.get("EventItemMatterAttachments") or [])
            if not (STRONG.search(label + " " + names) or any(re.search(p, label, re.I) for p in LEADS.values())):
                continue
            for a in it.get("EventItemMatterAttachments") or []:
                if it.get("EventItemMatterId") and a.get("MatterAttachmentId"):
                    url = f"{base}/Matters/{it['EventItemMatterId']}/Attachments/{a['MatterAttachmentId']}/File"
                elif a.get("MatterAttachmentHyperlink"):
                    url = a["MatterAttachmentHyperlink"]
                else:
                    continue
                docs.append(doc(body, url, a.get("MatterAttachmentName") or "attachment", date, "packet", item=label))
        time.sleep(0.2)
    return docs


LISTERS = {"agendacenter": list_agendacenter, "legistar": list_legistar}


def pdf_text(path, ocr=True):
    try:
        t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        t = ""
    if ocr and len(re.sub(r"\s", "", t)) < 400:
        import fetch
        try:
            o = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            o = ""
        if len(o.strip()) > len(t.strip()):
            return o, True
    return t, False


def doc_file(folder, d):
    tail = hashlib.sha1(d["url"].encode()).hexdigest()[:10]
    m = re.search(r"ViewFile/(?:Agenda|Minutes)/_(\d+-\d+)", d["url"])
    if m:
        tail = m.group(1) + ("_min" if "/Minutes/" in d["url"] else "") + ("_pkt" if "packet=true" in d["url"] else "")
    m = re.search(r"/Matters/(\d+)/Attachments/(\d+)/File", d["url"])
    if m:
        tail = f"matter{m.group(1)}_attachment{m.group(2)}"
    return folder / f"{d['date'] or 'nodate'}_{d['kind']}_{tail}.pdf"


def read(net, d, folder, ocr, max_bytes):
    """(text, state). A PDF is saved and kept; a host that refuses a plain request is read through fetch.py's ladder."""
    pdf = doc_file(folder, d)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        d["saved"] = str(txt.relative_to(REPO))
        return txt.read_text(errors="replace"), "saved (from an earlier run)"
    body, state = b"", ""
    try:
        r = net.s.get(d["url"], timeout=300)
        body = r.content if r.status_code == 200 and len(r.content) <= max_bytes else b""
        state = f"plain request {r.status_code}"
    except requests.RequestException as e:
        state = f"plain request failed: {str(e)[:60]}"
    text, used_ocr = "", False
    if body[:5] == b"%PDF-":
        folder.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(body)
        log_download(pdf, d["url"], "harvest_local: plain request")
        text, used_ocr = pdf_text(pdf, ocr)
    else:
        p = get(d["url"], timeout=600)
        if p.status == "200" and p.text.strip():
            text, state = (p.text if p.is_pdf else text_of(p.text)), f"read through fetch.py ({p.status})"
            used_ocr = "pdf_ocr" in (p.notes or [])
        else:
            report_failure(d["url"], p.status, "local record")
            return "", f"not read ({state}; fetch.py {p.status})"
    if text.strip():
        folder.mkdir(parents=True, exist_ok=True)
        txt.write_text(text)
        log_download(txt, d["url"], f"harvest_local: text of the document ({state})")
        d["saved"] = str(txt.relative_to(REPO))
    return text, state + (", OCR" if used_ocr else "") + ("" if text.strip() else ", no text")


def plant_patterns(plants):
    """Name patterns per GEM plant: the plant name with the common plant words dropped ('Redhawk Power Plant' becomes 'redhawk')."""
    drop = r"\b(power|station|plant|plants|generating|generation|facility|energy|center|data|centers|az|the|of|county|cogeneration|campus|combustion|turbine|units?|cc|ct|\d+)\b"
    pats = {}
    for p in plants:
        n = re.sub(r"\s+", " ", re.sub(drop, " ", re.sub(r"[()/-]", " ", p["name"]), flags=re.I)).strip()
        pats[p["id"]] = [rf"\b{re.escape(n)}\b"] if len(n) >= 4 else []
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
            "context": sorted({m.group(0).lower() for s in keep for m in CONTEXT.finditer(s)})[:8],
            "sentences": keep[:12]}


def write_outputs(out_dir, plants, bodies, records, since, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant[pid].append(i)
    by_county = {}
    for p in plants:
        by_county.setdefault(p["county"], []).append(p["id"])
    no_minutes = [{**n, "plants": by_county.get(n["county"], [])} for n in NOT_POSTED]
    data = {"generated": today, "since": since, "bodies": bodies, "records": records, "by_plant": by_plant, "not_posted": no_minutes}
    (out_dir / "local_records.json").write_text(json.dumps(data, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r.get("item"):
            L.append(f"  - Agenda item: {r['item'][:200]}")
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r["context"]:
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        L += [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]
        return L

    L = [f"# Arizona local planning and commission records ({today})", "",
         f"Agendas, packets, staff reports and minutes posted since {since} by the bodies around the GEM plants and the leads, "
         "searched for plant and developer names and for power and data center words. A record is a lead: open the document at "
         "its address and cite it there. Copies are in scopes/us-az/work/local/ and are not committed.", "", "## Bodies read", ""]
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
    """Keep every body from an earlier run except the ones just re-run, so a partial --only run never wipes the rest."""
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
    ap.add_argument("--batch", default=str(OUT), help="output directory (default batches/us-az/harvest)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=200)
    ap.add_argument("--dry-run", dest="dry", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true")
    ap.add_argument("--all-boards", action="store_true", help="ignore each body's `boards` filter")
    ap.add_argument("--terms-only", action="store_true", help="AgendaCenter: read only the files the term searches hit")
    a = ap.parse_args()
    tag_batch("us-az")
    until = dt.date.today().isoformat()
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-az") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        if b["reader"] == "agendacenter":
            docs = list_agendacenter(net, b, a.since, until, terms=LEAD_TERMS + GENERIC_TERMS, terms_only=a.terms_only)
        else:
            docs = list_legistar(net, b, a.since, until)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b.get("site") or LEGISTAR.format(client=b["client"])
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        if b.get("boards") and not a.all_boards:
            keep = re.compile(b["boards"], re.I)
            total = len(docs)
            docs = [d for d in docs if keep.search(f"{d['title']} {d.get('item', '')}")]
            log(f"{b['id']}: boards filter kept {len(docs)} of {total} documents")
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs if not a.limit else docs[:a.limit]
        n_read = n_ocr = 0
        for d in ([] if a.dry else todo):
            text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
            d["state"] = state
            n_read += bool(text.strip())
            n_ocr += "OCR" in state
            if text.strip():
                d.update(findings(text, pats, county_plants.get(b["county"], [])))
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
    write_outputs(out, plants, bodies, records, a.since, until)
    log(f"{len(records)} records with findings; outputs in {out}")


if __name__ == "__main__":
    main()
