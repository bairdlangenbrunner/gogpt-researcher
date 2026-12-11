"""
Shared Tennessee Valley Authority (TVA) readers for the scopes that hold TVA plants: Tennessee (us-tn), Alabama (us-al),
Mississippi (us-ms) and Kentucky (us-ky). TVA is not regulated by any state commission, so its plant record is its own
website, not a docket system. What was found on 2026-12-10 (no login, no bot wall beyond the fetch ladder's browser
fingerprint, which tva.com needs):

  1. Environmental reviews (the National Environmental Policy Act record), one page that lists every review ever posted:
     https://www.tva.com/environment/environmental-stewardship/environmental-reviews (301 links on 2026-12-10). A review is
     /environmental-reviews/nepa-detail/<slug>: a summary, the county and state, and every document (notice of intent,
     scoping report, draft and final environmental impact statement or assessment, record of decision, board action)
     as a PDF on the TVA content delivery host. Each new combustion turbine, combined cycle or engine project has one.
  2. The integrated resource plan: https://www.tva.com/environment/final-2026-integrated-resource-plan (the Board approved
     it in August 2026; volumes 1 and 2, the executive summary and the data tables are PDF and Excel links on the page).
  3. Board meeting pages: https://www.tva.com/about-tva/our-leadership/board-of-directors and the dated pages under
     /board-of-directors-/meetings-archive/<yyyy>/<mm>/<dd>/..., each with an agenda, a presentation and a board action list.

Use from a scope harvester (put this folder on sys.path first, then `import tva_lib as tva`):
  - parse_nepa_list(html), parse_nepa_detail(html, url): the shared review shape.
  - is_generation(review): True for a new or changed generating unit, False for ash, water, wires and solar reviews.
  - review_state(review): the states named in the review's location line.
  - docket_from_review(review): the review as a docket in the shape njde_lib.write_psc_outputs and
    build_state_brief.load_harvest read (docket, utility, filed, title, status, url, filings, facts).
  - parse_board_page(html), parse_irp_page(html): agenda, presentation and plan document links.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import html as _html
import re
from urllib.parse import urljoin

TVA = "https://www.tva.com"
NEPA_LIST = TVA + "/environment/environmental-stewardship/environmental-reviews"
NEPA_DETAIL = NEPA_LIST + "/nepa-detail/"
IRP_FINAL = TVA + "/environment/final-2026-integrated-resource-plan"
IRP_DRAFT = TVA + "/environment/integrated-resource-plan"
BOARD = TVA + "/about-tva/our-leadership/board-of-directors"
BOARD_ARCHIVE = TVA + "/about-tva/our-leadership/board-of-directors-/meetings-archive"
NEWSROOM = TVA + "/newsroom"
UTILITY = "Tennessee Valley Authority"

# A review about a new, changed or retired generating unit. Ash ponds, water intakes, borrow sites, landfills and
# wires are left out; solar and battery reviews are left out too (not combustion), except a review that also names gas.
GEN_RX = re.compile(r"combustion turbine|combined[- ]cycle|aeroderivative|gas plant|gas[- ]fired|natural gas|generation site|"
                    r"generating (?:station|facility|site)|power plant|energy complex|reservation operations|fossil plant retirement|"
                    r"fossil plant units?|cogeneration|combined heat and power|reciprocating|engine|peaking|generation facility|"
                    r"retirement of|potential retirement|continued operation|power supply|megasite", re.I)
NOT_GEN_RX = re.compile(r"ash (?:impoundment|pond)|ash-impoundment|coal combustion residual|landfill|borrow|wastewater|water intake|"
                        r"decontamination|deconstruction|gypsum|bottom ash|solar|battery|bess|pumped storage|transmission|substation|"
                        r"area power|power system improvement|power improvement|economic development|grant|trail|nuclear|spent fuel|"
                        r"air pollution control|emission control|seismic|runoff|aquatic|shoreline|land use|dam\b|hydro|lease|"
                        r"road|bridge|pipeline|green power|demand response|purchase of power", re.I)
# A title that matches both lists is read when it names one of these (a plant retirement review that adds gas units).
KEEP_RX = re.compile(r"reservation operations|combustion turbine|combined cycle|aeroderivative|gas plant|generation site|"
                     r"energy complex|continued operation|fossil plant retirement|new caledonia|megasite power supply", re.I)

STATES = {"Tennessee": "TN", "Alabama": "AL", "Mississippi": "MS", "Kentucky": "KY", "Georgia": "GA", "North Carolina": "NC",
          "Virginia": "VA"}
LOC_RX = re.compile(r"((?:[A-Z][A-Za-z.' -]+? (?:County|Counties|Parish)(?:, | and )?)+),? ?(" + "|".join(STATES) + r")\b")
DOC_EXT = re.compile(r"\.(pdf|docx?|xlsx?)(?:[?#]|$)", re.I)
SKIP_DOC = re.compile(r"at-a-glance|aging coal fleet|citizen'?s guide|poster|flyer|spanish|translation|open-house|"
                      r"public-meeting-materials|faq|frequently", re.I)

KIND_ORDER = [("record of decision", 0), ("finding of no significant", 0), ("final environmental", 1), ("final eis", 1),
              ("final ea", 1), ("supplement", 2), ("board action", 3), ("final", 4), ("draft", 5), ("notice of intent", 6),
              ("scoping", 7), ("notice of availability", 8)]


def text_of(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def kind_of_doc(label):
    low = (label or "").lower()
    for k, rank in KIND_ORDER:
        if k in low:
            return k, rank
    return "other", 9


# ------------------------------------------------------------------ list ---

def parse_nepa_list(page):
    """[{slug, url, title}] for every review link on the list page, in page order, each slug once."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]*nepa-detail/[^"#?]+)[^"]*"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        slug = href.rstrip("/").rsplit("/", 1)[-1]
        title = text_of(label)
        if slug in seen or not title:
            continue
        seen.add(slug)
        out.append({"slug": slug, "url": urljoin(TVA, href), "title": title})
    return out


# ---------------------------------------------------------------- detail ---

def parse_nepa_detail(page, url=""):
    """One review: title, location line, states, summary, update date and every document link with its kind."""
    body_at = page.find("<main")
    main = page[body_at:] if body_at >= 0 else page
    t = text_of(main)
    heads = [text_of(h) for h in re.findall(r"<h[1-3][^>]*>(.*?)</h[1-3]>", main, re.S | re.I)]
    heads = [h for h in heads if h and not re.search(r"^Home\b|Environmental Stewardship|Environmental Reviews NEPA|^NEPA$", h)]
    ti = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
    title = heads[0] if heads else (text_of(ti.group(1)) if ti else "")
    loc = ""
    states = []
    for h in heads[1:3]:
        lm = LOC_RX.search(h) or re.fullmatch(r"(?:" + "|".join(STATES) + r")(?:,? (?:and )?(?:" + "|".join(STATES) + r"))*", h)
        if lm:
            loc = h
            states = [s for s in STATES if s in h]
            break
    if not states:  # a location with only a state, or several (Tennessee, Alabama and Mississippi)
        head = t[len(title):len(title) + 300]
        lm = LOC_RX.search(head)
        if lm:
            loc = f"{lm.group(1).strip(' ,')}, {lm.group(2)}"
        states = [s for s in STATES if re.search(r"\b" + s + r"\b", head)][:2]
    up = re.search(r"Updated ([A-Z][a-z]+ \d{1,2}, 20\d\d)", t)
    when = up.group(1) if up else ""
    if not when:
        mm = re.search(r"\b((?:January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d) ?[–-]", t[:900])
        when = mm.group(1) if mm else ""
    docs, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page, re.S | re.I):
        href = _html.unescape(href)
        lab = text_of(label)
        if not DOC_EXT.search(href) and "azureedge" not in href:
            continue
        if SKIP_DOC.search(href + " " + lab) or href in seen or not lab:
            continue
        seen.add(href)
        kind, rank = kind_of_doc(lab)
        docs.append({"label": lab[:160], "url": urljoin(TVA, href), "kind": kind, "rank": rank})
    at = t.find(loc) if loc else t.find(title)
    summary = t[at + len(loc or title):][:1800] if at >= 0 else t[:1800]
    status = review_status(t, docs)
    return {"slug": url.rstrip("/").rsplit("/", 1)[-1] if url else "", "url": url, "title": title, "location": loc,
            "states": states, "updated": when, "summary": summary, "documents": docs, "status": status,
            "megawatts": sorted({x.strip() for x in re.findall(r"\b\d[\d,]*(?:\.\d+)? ?(?:megawatts?|MW)\b", t[:3000], re.I)})[:6]}


def review_status(text, docs):
    kinds = {d["kind"] for d in docs}
    if "record of decision" in kinds or "finding of no significant" in kinds:
        base = "decided (record of decision posted)"
    elif {"final environmental", "final eis", "final ea", "final"} & kinds:
        base = "final document posted, decision pending"
    elif "draft" in kinds:
        base = "draft posted, comment stage"
    elif "scoping" in kinds or "notice of intent" in kinds:
        base = "scoping"
    else:
        base = "documents not classified"
    if "supplement" in kinds:
        base += "; supplement posted"
    return base


SUMMARY_GEN_RX = re.compile(r"combustion turbine|combined[- ]cycle|aeroderivative|gas[- ]fired|natural gas[- ]fired|gas plant|"
                            r"reciprocating engine|simple[- ]cycle", re.I)


def is_generation(review):
    """A review about a new, changed or retired generating unit (read it); False for ash, water, wires, solar and plain land reviews."""
    title = review.get("title", "")
    if KEEP_RX.search(title):
        return True
    if NOT_GEN_RX.search(title):
        return False
    return bool(GEN_RX.search(title) or SUMMARY_GEN_RX.search((review.get("summary") or "")[:600]))


def review_state(review):
    """Two-letter codes of the states a review names ([] when the location line is missing)."""
    return [STATES[s] for s in review.get("states", []) if s in STATES]


def best_documents(review, limit=4):
    """The documents to read first: record of decision, final, supplement, board action, then draft."""
    docs = sorted(review.get("documents") or [], key=lambda d: (d["rank"], d["label"]))
    keep = [d for d in docs if d["rank"] < 9 and not re.search(r"appendi|figure|survey|memo|report$", d["label"], re.I)]
    return (keep or docs)[:limit]


def docket_from_review(review):
    """The review in the docket shape njde_lib.write_psc_outputs and build_state_brief.load_harvest read."""
    when = review.get("updated") or ""
    iso = ""
    m = re.match(r"([A-Z][a-z]+) (?:(\d{1,2}), )?(20\d\d)", when)
    if m:
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                  "November", "December"]
        iso = f"{m.group(3)}-{months.index(m.group(1)) + 1:02d}-{int(m.group(2) or 1):02d}"
    return {"docket": review["slug"], "case_id": review["slug"], "utility": UTILITY, "filed": iso,
            "title": review["title"] + (f" ({review['location']})" if review.get("location") else ""),
            "status": review.get("status", ""), "url": review["url"], "terms": [], "seed": "",
            "filings": [{"description": d["label"], "date": "", "url": d["url"], "kind": d["kind"]} for d in review["documents"]]}


# ------------------------------------------------------- board and plan ---

def parse_board_page(page, base=BOARD):
    """Meeting archive pages and the newest agenda and presentation links on the Board page:
    {meetings: [{label, url}], files: [{label, url}]}."""
    meetings, files, seen = [], [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        href, lab = _html.unescape(href), text_of(label)
        url = urljoin(base, href)
        if url in seen:
            continue
        if "meetings-archive/" in href and re.search(r"/20\d\d/\d\d/\d\d/", href):
            seen.add(url)
            meetings.append({"label": lab[:120], "url": url, "date": "-".join(re.search(r"/(20\d\d)/(\d\d)/(\d\d)/", href).groups())})
        elif "board-of-directors/" in href and DOC_EXT.search(href) or re.search(r"board-meeting|listening-session", href):
            seen.add(url)
            files.append({"label": lab[:120], "url": url})
    meetings.sort(key=lambda m: m["date"], reverse=True)
    return {"meetings": meetings, "files": files}


def parse_board_meeting(page, base=TVA):
    """One meeting page: agenda, presentation, board actions and recap links."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        href, lab = _html.unescape(href), text_of(label)
        url = urljoin(base, href)
        if url in seen or SKIP_DOC.search(href) and "agenda" not in lab.lower():
            continue
        if DOC_EXT.search(href) or re.search(r"agenda|presentation|board action|recap|minutes|release", lab, re.I) and "meetings-archive" not in href:
            seen.add(url)
            out.append({"label": lab[:140], "url": url})
    return out


def parse_irp_page(page, base=TVA):
    """Every document link on a plan page: {label, url, kind} with kind volume 1, volume 2, summary, overview, data or other."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        href = _html.unescape(href)
        if not DOC_EXT.search(href) or "at-a-glance" in href:
            continue
        url = urljoin(base, href)
        if url in seen:
            continue
        seen.add(url)
        low = (href + " " + label).lower()
        kind = ("volume 1" if "vol-1" in low else "volume 2" if "vol-2" in low else "summary" if "summary" in low else
                "overview" if "overview" in low else "data" if ".xlsx" in low else "other")
        out.append({"label": text_of(label)[:140] or href.rsplit("/", 1)[-1].split("?")[0], "url": url, "kind": kind})
    return out


# ------------------------------------------------------------- readers ---
# The network side, shared by every scope that holds TVA plants. `get` is harvest_lib.get (the fetch ladder). Each scope's
# harvest_psc.py calls these with its own state codes and plant patterns, then njde_lib.write_psc_outputs.

import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

TITLE_SKIP = NOT_GEN_RX


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


def pdf_to_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def fetch_reviews(get, states=("TN",), seeds=(), log=lambda m: print(m, file=sys.stderr), listing=None, max_pages=400):
    """Every generation review of the given states: (reviews, errors). A review carries every document link.
    `listing` is the saved list page (tests and reruns); `seeds` are slugs read whether or not their title looks like generation."""
    page = listing
    if page is None:
        r = get(NEPA_LIST, timeout=180)
        if r.status != "200" or not r.text:
            return [], [f"review list {NEPA_LIST} not read (status {r.status})"]
        page = r.text
    items = parse_nepa_list(page)
    log(f"tva: {len(items)} reviews on the list page")
    reviews, errors = [], []
    for it in items[:max_pages]:
        title_ok = it["slug"] in seeds or KEEP_RX.search(it["title"]) or not NOT_GEN_RX.search(it["title"])
        if not title_ok:
            continue
        r = get(it["url"], timeout=120)
        if r.status != "200" or not r.text:
            errors.append(f"review page {it['url']} not read (status {r.status})")
            continue
        rev = parse_nepa_detail(r.text, it["url"])
        rev["list_title"] = it["title"]
        if it["slug"] in seeds or (is_generation(rev) and (not states or set(review_state(rev)) & set(states))):
            reviews.append(rev)
            log(f"tva: {rev['title'][:70]} ({rev['location'] or 'location not shown'}; {rev['status']})")
    return reviews, errors


def read_review_documents(review, cache, limit, log_download, get=None, download=None):
    """Download the best `limit` documents of a review into cache/<slug>/ and return filings records with state and file."""
    folder = Path(cache) / slug(review["slug"])
    folder.mkdir(parents=True, exist_ok=True)
    filings = []
    chosen = best_documents(review, limit)
    chosen_urls = {d["url"] for d in chosen}
    for d in review["documents"]:
        base = {"description": d["label"], "date": "", "url": d["url"], "kind": d["kind"], "file": "", "state": "listed"}
        if d["url"] in chosen_urls:
            name = slug(d["label"])[:70] or "doc"
            pdf, txt = folder / (name + ".pdf"), folder / (name + ".txt")
            if not txt.exists():
                ok = False
                try:
                    if download:
                        download(d["url"], pdf, timeout=600)
                        ok = pdf.exists() and pdf.read_bytes()[:4] == b"%PDF"
                except Exception:  # noqa: BLE001
                    ok = False
                if ok:
                    log_download(pdf, d["url"], "harvest_psc: TVA review document")
                    text = pdf_to_text(pdf)
                elif get:
                    pg = get(d["url"], timeout=600)
                    text = pg.text if pg.status == "200" else ""
                else:
                    text = ""
                if text.strip():
                    txt.write_text(text, encoding="utf-8")
                    log_download(txt, d["url"], "harvest_psc: text of the TVA document")
            if txt.exists():
                base.update(file=txt.name, state="read")
            else:
                base["state"] = "not downloaded"
        filings.append(base)
    return filings


def fetch_board_meetings(get, since="2025-01-01", limit=6, log=lambda m: print(m, file=sys.stderr)):
    """The newest board meeting pages since a date: [{date, label, url, files}] (agenda, presentation, minutes, board action)."""
    r = get(BOARD, timeout=180)
    if r.status != "200" or not r.text:
        return [], [f"board page {BOARD} not read (status {r.status})"]
    listing = parse_board_page(r.text)
    r2 = get(BOARD_ARCHIVE, timeout=180)
    if r2.status == "200" and r2.text:
        extra = parse_board_page(r2.text, BOARD_ARCHIVE)["meetings"]
        have = {m["url"] for m in listing["meetings"]}
        listing["meetings"] += [m for m in extra if m["url"] not in have]
        listing["meetings"].sort(key=lambda m: m["date"], reverse=True)
    out, errors = [], []
    for m in [x for x in listing["meetings"] if x["date"] >= since][:limit]:
        p = get(m["url"], timeout=120)
        if p.status != "200" or not p.text:
            errors.append(f"board meeting page {m['url']} not read (status {p.status})")
            continue
        m = dict(m, files=parse_board_meeting(p.text))
        out.append(m)
        log(f"tva: board meeting {m['date']}: {len(m['files'])} files")
    return out, errors


def board_docket(meeting, cache, log_download, get, download=None, docs=3):
    """One board meeting as a docket (agenda, presentation, minutes and board action files read when they are PDFs)."""
    d = {"docket": f"tva-board-{meeting['date']}", "case_id": meeting["date"], "utility": UTILITY, "filed": meeting["date"],
         "title": f"TVA Board of Directors meeting {meeting['date']} (agenda, presentation, minutes)", "status": "held", "url": meeting["url"],
         "terms": [], "seed": "", "filings": []}
    folder = Path(cache) / slug(d["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in meeting["files"]:
        rec = {"description": f["label"], "date": meeting["date"], "url": f["url"], "file": "", "state": "listed"}
        if DOC_EXT.search(f["url"]) and re.search(r"presentation|minutes|board action|agenda", f["label"], re.I) and n < docs:
            n += 1
            name = slug(f["label"])[:60] + ".txt"
            txt = folder / name
            if not txt.exists():
                pdf = folder / (name[:-4] + ".pdf")
                text = ""
                try:
                    if download:
                        download(f["url"], pdf, timeout=300)
                        if pdf.exists() and pdf.read_bytes()[:4] == b"%PDF":
                            log_download(pdf, f["url"], "harvest_psc: TVA board file")
                            text = pdf_to_text(pdf)
                except Exception:  # noqa: BLE001
                    text = ""
                if not text.strip():
                    pg = get(f["url"], timeout=300)
                    text = pg.text if pg.status == "200" else ""
                if text.strip():
                    txt.write_text(text, encoding="utf-8")
                    log_download(txt, f["url"], "harvest_psc: text of the TVA board file")
            if txt.exists():
                rec.update(file=name, state="read")
        d["filings"].append(rec)
    return d
