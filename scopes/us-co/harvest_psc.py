"""
Harvest Colorado Public Utilities Commission (PUC) proceedings before a research sweep (scope us-co).

The commission's E-Filings system, https://www.dora.state.co.us/pls/efi/, is a plain server-rendered Oracle site that needs no
login for reading. What was found on 2026-12-10:

  1. Proceedings list. GET EFI_SEARCH_UI.getProceedingResults with p_proceeding (a number or prefix such as 24A), p_industry
     (leave it empty: the ELECTRIC filter missed the 2021 resource plan, 21A-0141E, so electric proceedings are picked by the E in the number), p_after and p_before (MM/DD/YYYY), p_session_id empty, p_cache any text, p_sort START_DATE and
     p_direction DESC returns a small table: proceeding name, open date, number, status. A number search works on its own
     (24A-0442E). A title-only search returned nothing on 2026-12-10, so the list is built from date windows and read by title here.
  2. Proceeding page. GET EFI.Show_Docket?p_session_id=&p_docket_id=<number> lists every filing as a row: title (a link to
     EFI.Show_Filing?p_fil=G_<id>, or to EFI_Search_UI.Show_Decision?p_dec=<id> for a Commission decision), submitted date and time,
     document type, filing party and confidentiality. The page for a big docket is about 2 MB.
  3. Filing page. GET EFI.Show_Filing?p_fil=G_<id> lists the filing's documents as links efi.show_document?p_dms_document_id=<n>.
     That address returns the filed file (PDF, Word or Excel). Confidential filings are listed but not opened.
  4. Proceeding numbers read like 24A-0442E: two digits for the year, a type (A application, AL advice letter, I investigation,
     M miscellaneous, R rulemaking, CP complaint), a number and a letter for the industry (E electric, G gas, EG both).

Steps:
  1. List electric proceedings opened since --since in monthly windows, plus the seeds (SEEDS below).
  2. Keep the ones whose title says generation, resource plan, solicitation, siting or large load (GEN_STYLE), or that a seed names.
  3. For each kept proceeding read the filing list, choose the filings that carry the plan (applications, testimony, decisions,
     exhibits, attachments) and download up to --docs of them, extract text and keep the lines that give size, maker, county and year.
  4. Match every proceeding to the scope's GEM plants and write batches/us-co/harvest/psc_dockets.json (the shared list shape
     build_state_brief.py reads: dockets with facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-co/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts
under scopes/us-co/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, docket_cache, log_download, merge_facts,  # noqa: E402
                         report_failure, sentences)

SCOPE = "us-co"
BASE = "https://www.dora.state.co.us/pls/efi/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# Proceedings known on 2026-12-10, read whether or not a window lists them.
SEEDS = {
    "24A-0442E": "Public Service Company of Colorado (Xcel Energy) 2024 Just Transition Solicitation, opened 2024-10-15, still active; the competitive solicitation "
                 "for new resources that follows the Comanche, Craig and Hayden retirements",
    "21A-0141E": "Public Service Company of Colorado 2021 Electric Resource Plan and Clean Energy Plan (the plan Xcel's coal retirements and the Fort St. Vrain, "
                 "Pawnee and Comanche decisions come from)",
    "25A-0321E": "Public Service Company certificate of public convenience and necessity for the 400 MW Fort St. Vrain 7 and 8 project (opened 2025-07-28; GEM has units 7 and 8 at 182 MW each, construction)",
    "24A-0140E": "Public Service Company certificate for the Rocky Mountain project and the Arroyo 2 project (opened 2024-03-25; read the filing for what each is)",
    "26A-0333E": "Black Hills Colorado Electric 2026 Electric Resource Plan and Clean Energy Plan (opened 2026-09-11)",
    "22A-0230E": "Black Hills Colorado Electric Electric Resource Plan, Clean Energy Plan and Renewable Energy Standard (opened 2022-05-27; the Pueblo Airport and Pueblo area gas decisions)",
    "23A-0548E": "Tri-State Generation and Transmission certificate of public convenience and necessity (opened 2023-11-03; read the filing for the project)",
    "22A-0085E": "Tri-State certificate for the Big Sandy and Badger projects (opened 2022-02-18)",
    "25A-0266E": "Tri-State application tied to its Southwest Power Pool and Western Interconnection move (opened 2025-06-16)",
    "22A-0515E": "Public Service Company retirement of coal generation (opened 2022-11-16; Comanche, Craig and Hayden dates)",
    "22A-0408E": "Public Service Company certificate for the Comanche 1 decommissioning (opened 2022-09-22)",
    "22A-0563E": "Public Service Company certificate of public convenience and necessity (opened 2022-12-20; read the filing)",
    "23A-0494E": "Public Service Company certificate of public convenience and necessity (opened 2023-10-04; read the filing)",
    "24A-0341E": "Public Service Company certificate of public convenience and necessity (opened 2024-08-09; read the filing)",
    "25A-0354E": "Public Service Company siting permit for Elbert County (opened 2025-08-26; read the filing, it may be a transmission line or a plant)",
    "25A-0355E": "Public Service Company siting permit for El Paso County (opened 2025-08-26; read the filing, it may be a transmission line or a plant)",
    "25A-0367E": "Public Service Company certificate of public convenience and necessity (opened 2025-09-02; read the filing)",
    "25A-0373E": "Public Service Company certificate of public convenience and necessity (opened 2025-09-11; read the filing)",
    "25A-0409E": "Public Service Company certificate of public convenience and necessity (opened 2025-09-26; read the filing)",
    "26A-0243E": "Public Service Company certificate of public convenience and necessity (opened 2026-06-23; read the filing)",
    "25A-0044EG": "Public Service Company Mountain Energy Project (opened 2025-01-16; read the filing)",
    "23A-0046E": "Public Service Company power purchase agreement application (opened 2023-01-26)",
}
GEN_STYLE = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaker|peaking|resource plan|\bERP\b|\bCEP\b|clean energy plan|"
                       r"just transition|\bJTS\b|solicitation|resource acquisition|\bRFP\b|certificate of public convenience|\bCPCN\b|"
                       r"data cent|natural gas|gas[- ]fired|self[- ]generation|large load|megawatt|\bMW\b|retire|repower|conversion|"
                       r"power purchase|\bPPA\b|\bIRP\b|all[- ]source|dispatchable|firm capacity|comanche|craig|hayden|pawnee|rawhide|williams creek|"
                       r"fort st\.? vrain|fort lupton|\bpueblo\b.*(plant|station)|tri-state|platte river|black hills", re.I)
SKIP_TITLE = re.compile(r"tariff|interest rate|rate case|\bAL \d+|advice letter|fuel cost|billing|net metering|community solar|energy assistance|"
                        r"low[- ]income|demand[- ]side|\bDSM\b|vehicle|transportation electrification|wildfire mitigation plan|gas infrastructure|"
                        r"phase i{1,2} rate|green tariff", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission|convert", re.I)
KEEP_DOC = re.compile(r"application|testimony|decision|exhibit|attachment|plan|report|stipulation|settlement|notice of|compliance|response|petition|brief", re.I)
SKIP_DOC = re.compile(r"entry of appearance|certificate of service|withdrawal|non-disclosure|intervention|motion to intervene|"
                      r"notice of (withdrawal|appearance)|communication log|request for extension", re.I)
MATCH_BLOB_MIN = 6


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


def us_date(s):
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    if m:
        return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", s or "")
    if m:
        mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].index(m.group(1)) + 1
        return f"{m.group(3)}-{mon:02d}-{int(m.group(2)):02d}"
    return ""


def cell(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


# --------------------------------------------------------------- network ---

def fetch(url, params=None, tries=3, timeout=180):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200:
                try:
                    r.content.decode("utf-8")
                    r.encoding = "utf-8"       # the pages say ISO-8859-1 but carry UTF-8 dashes and quotes
                except UnicodeDecodeError:
                    pass
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(4 * (i + 1))
    report_failure(url, "000", f"GET failed three times: {last}")
    return None


def proceeding_url(number):
    return f"{BASE}EFI.Show_Docket?p_session_id=&p_docket_id={number}"


def document_url(doc_id):
    return f"{BASE}efi.show_document?p_dms_document_id={doc_id}&p_session_id="


# --------------------------------------------------------------- parsers ---

def parse_proceeding_list(page):
    """Rows of getProceedingResults: name, open date (ISO), number and status. The table has four cells per row."""
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page or "", flags=re.S)
    cells = [cell(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", t, flags=re.S)]
    cells = [c for c in cells if c]
    out = []
    for i in range(0, len(cells) - 3):
        name, opened, number, status = cells[i:i + 4]
        if re.fullmatch(r"\d\d[A-Z]{1,3}-\d{4}[A-Z]{1,2}", number) and us_date(opened):
            out.append({"docket": number, "title": name, "opened": us_date(opened), "status": status})
    seen, uniq = set(), []
    for r in out:
        if r["docket"] not in seen:
            seen.add(r["docket"])
            uniq.append(r)
    return uniq


def parse_docket_page(page, number):
    """The proceeding page: name, open date, status and the filing rows (title, link kind and id, submitted, types, party)."""
    t = page or ""
    name = cell(re.search(r"Proceeding Name:\s*</td>\s*<td[^>]*>(.*?)</td>", t, re.S).group(1)) if re.search(r"Proceeding Name:\s*</td>\s*<td[^>]*>(.*?)</td>", t, re.S) else ""
    if not name:
        m = re.search(r"Proceeding Name:.*?<td[^>]*>(.*?)</td>", t, re.S)
        name = cell(m.group(1)) if m else ""
    opened = re.search(r"Open Date:.*?<td[^>]*>(.*?)</td>", t, re.S)
    status = re.search(r"Status:.*?<td[^>]*>(.*?)</td>", t, re.S)
    filings = []
    for m in re.finditer(r'<tr>\s*<td class="clsTableText"[^>]*><a href="\s*([^"]+)"[^>]*>(.*?)</a></td>\s*'
                         r'<td class="clsTableText"[^>]*>(.*?)</td>\s*<td class="clsTableText"[^>]*>(.*?)</td>\s*'
                         r'<td class="clsTableText"[^>]*>(.*?)</td>\s*<td class="clsTableText"[^>]*>(.*?)</td>', t, re.S):
        href = m.group(1).strip()
        fid = re.search(r"p_fil=([A-Z_0-9]+)", href)
        did = re.search(r"p_dec=(\d+)", href)
        if not (fid or did):
            continue
        filings.append({"title": cell(m.group(2)), "kind": "filing" if fid else "decision", "id": (fid or did).group(1),
                        "submitted": us_date(cell(m.group(3))), "doctype": cell(m.group(4)), "party": cell(m.group(5)),
                        "confidential": not cell(m.group(6)).lower().startswith("non"),
                        "url": (f"{BASE}EFI.Show_Filing?p_fil={fid.group(1)}&p_session_id=" if fid else f"{BASE}EFI_Search_UI.Show_Decision?p_dec={did.group(1)}&p_session_id=")})
    return {"docket": number, "title": cell(name), "opened": us_date(cell(opened.group(1))) if opened else "",
            "status": cell(status.group(1)) if status else "", "filings": filings}


def parse_filing_documents(page):
    """The documents of one filing page: [{id, name, url}] from the efi.show_document links (confidential rows have none)."""
    out = []
    for m in re.finditer(r'href="(?:[^"]*/)?efi\.show_document\?p_dms_document_id=(\d+)[^"]*"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        out.append({"id": m.group(1), "name": cell(m.group(2)), "url": document_url(m.group(1))})
    return out


# ----------------------------------------------------------------- reads ---

def month_windows(since, until):
    d = dt.date.fromisoformat(since).replace(day=1)
    while d <= until:
        nxt = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        yield d, min(nxt - dt.timedelta(days=1), until)
        d = nxt


def is_electric_number(number):
    """Proceeding numbers end in the industry letters: E electric, EG both, SE and FE electric subtypes."""
    return bool(re.search(r"\d(E|EG|GE|SE|FE)$", number or ""))


def list_since(since, until, industries=("",)):
    rows, failed = [], []
    for d0, d1 in month_windows(since, until):
        for ind in industries:
            r = fetch(BASE + "EFI_SEARCH_UI.getProceedingResults",
                      {"p_session_id": "", "p_proceeding": "", "p_title": "", "p_industry": ind, "p_docket_status": "",
                       "p_after": d0.strftime("%m/%d/%Y"), "p_before": d1.strftime("%m/%d/%Y"), "p_cache": f"{d0:%Y%m}{ind[:3] or 'all'}",
                       "p_sort": "START_DATE", "p_direction": "DESC"})
            if r is None:
                failed.append(f"{d0}..{d1} {ind}")
            elif "ORA-" in r.text:
                failed.append(f"{d0}..{d1} {ind}: {cell(r.text)[:80]}")
            else:
                rows += [x for x in parse_proceeding_list(r.text) if is_electric_number(x["docket"])]
    uniq = {}
    for r in rows:
        uniq.setdefault(r["docket"], r)
    return list(uniq.values()), failed


def scan_numbers(year, kinds=("A",), top=700, workers=6):
    """The date listing misses some proceedings (the 2021 resource plan, 21A-0141E, never appeared in any window), and a prefix
    search returns nothing, so this asks for every number of a year one at a time: 24A-0001E to 24A-<top>E. Returns the rows found."""
    import concurrent.futures as cf

    def one(args):
        kind, n = args
        number = f"{year % 100:02d}{kind}-{n:04d}E"
        r = fetch(BASE + "EFI_SEARCH_UI.getProceedingResults",
                  {"p_session_id": "", "p_proceeding": number, "p_title": "", "p_industry": "", "p_docket_status": "", "p_after": "", "p_before": "",
                   "p_cache": f"n{number}", "p_sort": "START_DATE", "p_direction": "DESC"}, tries=2, timeout=90)
        return parse_proceeding_list(r.text) if r else []
    todo = [(k, n) for k in kinds for n in range(1, top + 1)]
    out = []
    with cf.ThreadPoolExecutor(workers) as ex:
        for rows in ex.map(one, todo):
            out += rows
    return out


def pdf_text_pages(path, first=None):
    cmd = ["pdftotext", "-layout"] + (["-l", str(first)] if first else []) + [str(path), "-"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def ocr_pages(path, pages=3):
    out = []
    tmp = Path(path).with_suffix(".ocr")
    tmp.mkdir(exist_ok=True)
    try:
        subprocess.run(["pdftoppm", "-r", "130", "-f", "1", "-l", str(pages), "-png", str(path), str(tmp / "p")], capture_output=True, timeout=300)
        for png in sorted(tmp.glob("p*.png")):
            out.append(subprocess.run(["tesseract", str(png), "-", "-l", "eng"], capture_output=True, text=True, timeout=300).stdout)
            png.unlink()
    except (subprocess.SubprocessError, OSError):
        pass
    try:
        tmp.rmdir()
    except OSError:
        pass
    return "\n".join(out)


def docx_text(path):
    try:
        import zipfile
        with zipfile.ZipFile(path) as z:
            return re.sub(r"<[^>]+>", " ", z.read("word/document.xml").decode("utf-8", "replace"))
    except Exception:  # noqa: BLE001
        return ""


def save_document(doc, folder, max_mb=80):
    """Download one filed document into the cache (reused on a later run) and write its text. Returns (text, state)."""
    base = slug(f"{doc['id']}_{doc['name']}")
    txt = folder / (base + ".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    path = folder / (base + ".bin")
    if not path.exists():
        r = fetch(doc["url"], tries=3, timeout=300)
        if r is None:
            return "", "not read (download failed)"
        if len(r.content) > max_mb * 1_000_000:
            return "", "not read (over the size cap)"
        path.write_bytes(r.content)
        log_download(path, doc["url"], "harvest_psc: Colorado PUC filed document")
    head = path.read_bytes()[:4]
    if head == b"%PDF":
        text, state = pdf_text_pages(path, 60), "read"
        if len(text.strip()) < 200:
            text = ocr_pages(path, 4)
            state = "read by OCR (first four pages only)" if text.strip() else "saved, no text"
    elif head[:2] == b"PK":
        text, state = docx_text(path), "read"
        if not text.strip():
            state = "saved, no text (spreadsheet or archive; open it by hand)"
    else:
        text, state = "", "saved, not a type this harvester reads"
    txt.write_text(text, encoding="utf-8")
    log_download(txt, doc["url"], "harvest_psc: text of the saved document")
    return text, state


def pick_lines(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
        "retirement": pick_lines(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, colorado|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def read_proceeding(rec, cache, docs_limit):
    """Read one proceeding: the page, then the filings that matter (documents of up to docs_limit filings)."""
    folder = cache / slug(rec["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    page = fetch(proceeding_url(rec["docket"]), timeout=300)
    if page is None:
        return rec
    info = parse_docket_page(page.text, rec["docket"])
    rec = {**rec, **{k: v for k, v in info.items() if v}}
    chosen = [f for f in info["filings"] if not f["confidential"] and f["kind"] in ("filing", "decision")
              and KEEP_DOC.search(f["title"] + " " + f["doctype"]) and not SKIP_DOC.search(f["title"] + " " + f["doctype"])]
    chosen.sort(key=lambda f: (0 if re.search(r"application|decision", f["title"] + f["doctype"], re.I) else 1, f["submitted"]))
    out = []
    for f in chosen[:docs_limit]:
        docs = []
        if f["kind"] == "filing":
            pg = fetch(f["url"], timeout=180)
            docs = parse_filing_documents(pg.text) if pg else []
        for d in docs[:3]:
            text, state = save_document(d, folder)
            out.append({"doctype": f["doctype"], "title": f["title"], "filed": f["submitted"], "party": f["party"], "url": d["url"], "filing_page": f["url"],
                        "state": state, "text_file": slug(f"{d['id']}_{d['name']}") + ".txt", "facts": doc_facts(text) if text.strip() else {}})
        if f["kind"] == "decision":
            out.append({"doctype": "Decision", "title": f["title"], "filed": f["submitted"], "party": f["party"], "url": f["url"], "filing_page": f["url"],
                        "state": "listed", "text_file": "", "facts": {}})
    rec["filings"] = out
    rec["filing_count"] = len(info["filings"])
    rec["listed_filings"] = [{k: f[k] for k in ("title", "submitted", "doctype", "party", "url")} for f in info["filings"][:60]]
    return rec


# ------------------------------------------------------- matching, facts ---

# Words of a docket title, filer or filing text that tie a docket to a GEM plant, by GEM location ID.
PLANT_PATTERNS = {
    "L100000103804": [r"arapahoe (station|generating|power|plant)", r"swg arapahoe"],
    "L100000103806": [r"cherokee (station|generating|power|plant|unit)"],
    "L100000103810": [r"martin drake", r"drake (power|plant|unit|station)"],
    "L100000103812": [r"pawnee"],
    "L100000103813": [r"rawhide"],
    "L100000103815": [r"valmont"],
    "L100000401524": [r"brush (generation|power|station|plant)", r"biv generation", r"heorot power", r"altagas blythe"],
    "L100000401529": [r"pueblo airport", r"black hills colorado (ipp|electric).{0,40}(gas|peak|turbine)"],
    "L100000401783": [r"front range (power|energy|plant|generating)"],
    "L100000402025": [r"spindle hill"],
    "L100000402076": [r"manchief"],
    "L100000402222": [r"blue spruce"],
    "L100000402224": [r"fort lupton (power|station|generating|plant|units?)"],
    "L100000402225": [r"f(or)?t\.? st\.? vrain|\bfsv\b"],
    "L100000402226": [r"rocky mountain (energy|power|generating) (center|station|plant)"],
    "L100000402328": [r"knutson"],
    "L100000402329": [r"shafer|thermo cogeneration"],
    "L100000402330": [r"limon (generating|station|power|plant)"],
    "L100000402479": [r"rifle (generating|station|power|plant)"],
    "L100000407696": [r"coyote clean|southern ute.{0,40}(power|gas|plant|8 rivers)|8 rivers"],
    "L100000409242": [r"burlington (power|station|generating|plant|co)"],
    "L100000409262": [r"plains end ii"],
    "L100000409263": [r"plains end (power|station|plant|generating)"],
    "L100001025813": [r"mountain peak"],
    "L100001047680": [r"moffat (power|station|energy|generating|plant)"],
    "L100001048228": [r"canyon peak"],
    "L100001048229": [r"williams creek"],
    "L100001080899": [r"fort lupton 2|fort lupton ii|fort lupton (new|peaker|combustion)"],
    "L100001080902": [r"alamosa (power|station|generating|plant|peaker|combustion)"],
    "L100001080903": [r"just transition solicitation|\bJTS\b|2024 (electric resource|erp)|clean energy plan"],
    "L100001088558": [r"qts aurora|quality technology services"],
}
GEN_ONLY = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaker|data cent|self[- ]generation|resource plan|integrated resource|solicitation", re.I)


def load_plants(csv_path=None):
    plants, seen = [], set()
    with open(csv_path or CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Colorado" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "owners": (r.get("Owner(s)") or "").lower(),
                           "county": r.get("Local area (taluk, county)") or ""})
    return plants


def saved_text(folder, filing):
    t = folder / filing.get("text_file", "")
    return t.read_text(encoding="utf-8", errors="replace") if filing.get("text_file") and t.exists() else ""


def from_saved(saved):
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def docket_record(rec, cache):
    """A proceeding in the shared shape: docket, utility, filed, title, url plus facts from the saved filing texts."""
    d = dict(rec)
    d.setdefault("utility", d.get("company", ""))
    d["filed"] = d.get("filed") or d.get("opened", "")
    d["url"] = d.get("url") or proceeding_url(d["docket"])
    folder = cache / slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f)
        if text.strip():
            f["facts"] = doc_facts(text)
            f["state"] = f.get("state", "read")
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    return d


def is_key(d):
    t = d.get("title") or ""
    if d["docket"] in SEEDS:
        return True
    if SKIP_TITLE.search(t) and not GEN_ONLY.search(t):
        return False
    if WIRES.search(t) and not GEN_ONLY.search(t):
        return False
    return bool(GEN_STYLE.search(t))


def match_docket(plant, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", ""), " ".join(f.get("title", "") for f in d.get("filings") or [])]).lower()
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the proceeding title or a filing title"
    if others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
    return f"named {n} times in the filings read, check the proceeding is about this plant" if n >= MATCH_BLOB_MIN else None


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants)
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(hv, since, dockets, plants, stamp, harvested=None, failed=()):
    by_plant, matched = match_all(plants, dockets)
    for d in dockets:
        d["key"] = is_key(d)
    unmatched = [d["docket"] for d in dockets if d.get("key") and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "failed_windows": list(failed), "dockets": slim, "by_plant": by_plant,
                                                    "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# Colorado Public Utilities Commission proceedings, {stamp}", "",
         f"Electric proceedings opened since {since} whose title says generation, plan, solicitation, siting or large load, plus seeds: {len(dockets)}. "
         "Addresses below (dora.state.co.us/pls/efi/...) are citable as they stand.", "",
         "## Proceedings matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation proceedings that match no GEM plant", ""]
    L += [f"- {k}: {(by_id[k].get('title') or 'title not read')[:260]} ({by_id[k].get('url', '')})" for k in unmatched] or ["None."]
    L += ["", "## Windows that failed", ""] + ([f"- {w}" for w in failed] or ["None."]) + ["", "## All proceedings read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        L += [f"### {r['docket']}", f"- Title: {r.get('title') or 'not read'}",
              f"- Status {r.get('status', '')}, opened {r.get('opened', '')}; {r.get('filing_count', 0)} filings listed"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r["matched"]]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        for f in r.get("filings", []):
            if f.get("url"):
                L.append(f"- Filing {f['doctype']} on {f['filed']} ({f.get('state', 'listed')}): {f['url']} {f.get('title', '')[:80]}")
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="list proceedings opened on or after this date")
    ap.add_argument("--until", default=dt.date.today().isoformat())
    ap.add_argument("--docs", type=int, default=6, help="filings read per generation proceeding")
    ap.add_argument("--max-read", type=int, default=40, help="proceedings whose filings are read")
    ap.add_argument("--dockets", help="comma-separated proceeding numbers to read as well")
    ap.add_argument("--scan", help="comma-separated years whose application numbers (YYA-0001E up to --scan-top) are asked for one by one, to catch proceedings the date list misses")
    ap.add_argument("--scan-top", type=int, default=700)
    ap.add_argument("--no-docs", action="store_true", help="proceeding lists only, no document downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = load_plants()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"),
                                            saved.get("harvested"), saved.get("failed_windows") or [])
        log(f"{sum(1 for v in by_plant.values() if v)} plants with proceedings; {len(unmatched)} unmatched generation proceedings")
        return

    rows, failed = list_since(args.since, dt.date.fromisoformat(args.until))
    for y in [x.strip() for x in (args.scan or "").split(",") if x.strip()]:
        got = scan_numbers(int(y), top=args.scan_top)
        have = {r["docket"] for r in rows}
        rows += [r for r in got if r["docket"] not in have]
        log(f"scan {y}: {len(got)} numbers answered, {len([r for r in got if r['docket'] not in have])} new")
    log(f"{len(rows)} electric proceedings listed; {len(failed)} failed windows")
    seeds = dict(SEEDS)
    for d in [x.strip() for x in (args.dockets or "").split(",") if x.strip()]:
        seeds.setdefault(d, "named on the command line")
    cands = {r["docket"]: r for r in rows if is_key({"docket": r["docket"], "title": r["title"]}) or r["docket"] in seeds}
    for k in seeds:
        cands.setdefault(k, {"docket": k, "title": "", "opened": "", "status": ""})
    out = []
    for n, (k, r) in enumerate(sorted(cands.items(), key=lambda kv: kv[1].get("opened", ""), reverse=True)):
        rec = {**r, "seed": seeds.get(k, "")}
        if not args.no_docs and (n < args.max_read or k in seeds):
            rec = read_proceeding(rec, cache, args.docs)
        out.append(docket_record(rec, cache))
        log(f"{k}: {(out[-1].get('title') or 'title not read')[:90]}")
    by_plant, unmatched = write_outputs(hv, args.since, out, plants, time.strftime("%Y-%m-%d"), failed=failed)
    log(f"{sum(1 for v in by_plant.values() if v)} plants with proceedings; {len(unmatched)} unmatched generation proceedings")
    log("done")


if __name__ == "__main__":
    main()
