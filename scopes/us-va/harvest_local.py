"""
Harvest Virginia county, city and town planning, zoning, board and council records before a sweep.

Virginia data center and power sites are approved by the county board of supervisors, planning commission
or board of zoning appeals where they sit (rezonings, conditional and special use permits, comprehensive
plan amendments, development agreements, tax abatements, utility agreements), and those records name
generator fleets, turbines and peaking plants long before an air permit exists. This reads every posted
agenda, packet and minutes file since --since (default 2024-01-01) for the bodies around the GEM plants
and the leads, and keeps the sentences that name a plant, a lead or a power or data center project. It
also searches each land use portal by plant name, lead name and power words. Nothing needs a sign-in.
Routes (probed 2026-11-24 and 2026-11-25):

  agendacenter CivicPlus AgendaCenter sites (Cumberland, Louisa, Hanover, Caroline, Wise, Mecklenburg,
               Chesapeake, Powhatan, Goochland, Dinwiddie, Russell, King George, Charles City, Botetourt,
               Henry, Shenandoah): a GET of /AgendaCenter/Search/ over the date range (every record), plus a
               quoted-phrase search for every lead and plant name. The search is an OR of words, so every file is
               downloaded and read, not trusted.
  civicclerk   Chesterfield, Stafford, Surry and Orange: the open OData API, followed through @odata.nextLink; every Board of
               Supervisors, Planning Commission and Board of Zoning Appeals event, files by GetMeetingFileStream.
  granicus     Prince William, Fauquier, Frederick, Leesburg, Manassas and old Loudoun: ViewPublisherRSS.php for
               agendas and minutes (about 100 newest items each) plus the ViewPublisher.php table. Fauquier,
               Frederick and Leesburg sit behind Cloudflare and are read through fetch.py.
  escribe      Loudoun since July 2026: pub-loudoun.escribemeetings.com calendar API, files through fetch.py.
  boarddocs    Accomack, Culpeper County and the Town of Culpeper: the BoardDocs meetings list, each agenda, and the
               public files of every agenda item that looks like a power, zoning or land use item.
  legistar     Richmond: the open API at webapi.legistar.com/v1/richmondva.
  municode     Municode Meetings portals (Warrenton): the meetings table, 25 a page, PDF agendas, packets and minutes.
  pages        Static pages (Fluvanna, Henrico, Brunswick, Greensville, Remington, Alleghany,
               Strasburg, Pittsylvania notices): every dated document link, followed level by level.
  energov      Tyler EnerGov self-service (Loudoun LandMARC, Manassas, Accomack, Goochland, Dinwiddie, Fauquier):
               /api/energov/search/criteria then /search/search, one keyword at a time, modules All (1) and Project (11).
  accela       Accela Citizen Access (Chesterfield, Chesapeake): the ASP.NET postback, project name search.
  etrakit      Hanover eTRAKiT: the project search postback (every result page, 20 rows each, per term).

Scanned documents are read by OCR (pdftoppm then tesseract, through fetch.py). Documents are saved under
scopes/us-va/work/local/<body>/ (not committed). Bodies that post nothing are listed for a person with the
clerk's public contact. Nothing here stages a record.

Output, in batches/us-va/harvest/: local_records.json and local_records.md (same contract as Wisconsin).

Usage (from the repo root):
    python scopes/us-va/harvest_local.py                              # every body since 2024
    python scopes/us-va/harvest_local.py --only cumberland,chesterfield --limit 5 --batch /tmp/x
    python scopes/us-va/harvest_local.py --dry-run                    # list documents, read nothing
    python scopes/us-va/harvest_local.py --terms-only                 # AgendaCenter: read only the search hits
"""
import argparse
import datetime as dt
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
from fetch import CHROME_UA, OLE_MAGIC, fetch_page, is_media, office_text  # noqa: E402
from harvest_lib import REPO, clean_ws, get, log_download, report_failure, sentences, tag_batch  # noqa: E402

from paths import scope_work  # noqa: E402

OUT = REPO / "batches" / "us-va" / "harvest"
CSV = REPO / "scripts" / "gem_export_gogpt_scoped.csv"
LEGISTAR = "https://webapi.legistar.com/v1/{client}"


def norm_va_county(s):
    """'Chesterfield County', 'City of Richmond' and 'Chesapeake City' become 'Chesterfield', 'Richmond', 'Chesapeake'."""
    s = re.sub(r"^city of\s+", "", str(s or "").strip(), flags=re.I)
    return re.sub(r"\s+(county|city)$", "", s, flags=re.I).strip().title()


def load_plants(csv_path=None):
    import pandas as pd
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "Virginia"]
    plants = []
    for pid, rows in csv.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": norm_va_county(county) if isinstance(county, str) else "",
                       "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


def _ac(slug, name, county, host, **kw):
    return {"id": slug, "name": name, "county": county, "reader": "agendacenter", "site": f"https://{host}", **kw}


def _civic(slug, host, name, county):
    return {"id": slug, "name": name, "county": county, "reader": "civicclerk", "boards": BOARDS,
            "api": f"https://{host}.api.civicclerk.com/v1", "index": f"https://{host}.portal.civicclerk.com/"}


def _gran(slug, host, name, county, views, **kw):
    return {"id": slug, "name": name, "county": county, "reader": "granicus", "site": f"https://{host}.granicus.com",
            "views": views, **kw}


def _bd(slug, path, committee, name, county):
    return {"id": slug, "name": name, "county": county, "reader": "boarddocs", "site": f"https://go.boarddocs.com/va/{path}/Board.nsf",
            "committee": committee, "index": f"https://go.boarddocs.com/va/{path}/Board.nsf/Public"}


# EnerGov SearchModule values (from the portal's own script): 1 All (the keyword search over permits and plans), 2 Permit,
# 3 Plan, 11 Project. A request for 2 or 3 answers HTTP 500 unless every type, workclass and status id in its criteria is the
# string "none" (as the portal's form sends it), and even then it returns no rows for a keyword, so 1 and 11 are read.
def _eg(slug, host, path, name, county, modules=(1, 11)):
    return {"id": slug, "name": name, "county": county, "reader": "energov", "site": f"https://{host}{path}",
            "tenant": path.rstrip("/").rsplit("/", 1)[-1].lower(), "modules": list(modules), "index": f"https://{host}{path}"}


# The boards worth reading at the county bodies that list every committee (CivicClerk). --all-boards turns it off.
BOARDS = r"board of (county )?supervisors|planning commission|board of zoning appeals|\bBZA\b|zoning appeals|supervisors|joint (meeting|work)|special meeting"

BODIES = [
    _ac("cumberland", "Cumberland County", "Cumberland", "www.cumberlandcounty.virginia.gov"),
    _ac("louisa", "Louisa County", "Louisa", "www.louisacounty.gov"),
    _ac("hanover", "Hanover County", "Hanover", "www.hanovercounty.gov"),
    _ac("caroline", "Caroline County", "Caroline", "www.co.caroline.va.us"),
    _ac("wise", "Wise County", "Wise", "www.wisecounty.org"),
    _ac("mecklenburg", "Mecklenburg County", "Mecklenburg", "www.mecklenburgva.com"),
    _civic("surry", "surrycova", "Surry County", "Surry"),  # AgendaCenter frozen at May 2021; CivicClerk since (checked 2026-11-30)
    _ac("chesapeake", "City of Chesapeake", "Chesapeake", "www.cityofchesapeake.net"),
    _civic("orange", "orangecova", "Orange County", "Orange"),  # AgendaCenter frozen at May 2021; CivicClerk since (checked 2026-11-30)
    _ac("powhatan", "Powhatan County", "Powhatan", "www.powhatanva.gov"),
    _ac("goochland", "Goochland County", "Goochland", "www.goochlandva.us"),
    _ac("dinwiddie", "Dinwiddie County", "Dinwiddie", "www.dinwiddieva.us"),
    _ac("russell", "Russell County", "Russell", "www.russellcountyva.us"),
    _ac("king-george", "King George County", "King George", "www.kinggeorgecountyva.gov"),
    _ac("charles-city", "Charles City County", "Charles City", "www.charlescityva.us"),
    _ac("botetourt", "Botetourt County", "Botetourt", "www.botetourtva.gov"),
    _ac("henry", "Henry County", "Henry", "www.henrycountyva.gov"),
    _ac("shenandoah", "Shenandoah County", "Shenandoah", "www.shenandoahcountyva.us"),
    _civic("chesterfield", "chesterfieldcova", "Chesterfield County", "Chesterfield"),
    _civic("stafford", "staffordcova", "Stafford County", "Stafford"),
    _gran("prince-william", "pwcgov", "Prince William County", "Prince William", [23]),
    _gran("fauquier", "fauquier-va", "Fauquier County", "Fauquier", [4, 6]),
    _gran("frederick", "fcva", "Frederick County", "Frederick", [1, 4]),
    _gran("leesburg", "leesburgva", "Town of Leesburg", "Loudoun", [2]),
    _gran("manassas", "manassascity", "City of Manassas", "Manassas", [1]),
    _gran("loudoun-old", "loudoun", "Loudoun County (before July 2026)", "Loudoun", [92]),
    {"id": "loudoun", "name": "Loudoun County (since July 2026)", "county": "Loudoun", "reader": "escribe",
     "site": "https://pub-loudoun.escribemeetings.com", "from": "2026-07-01", "boards": BOARDS,
     "index": "https://pub-loudoun.escribemeetings.com"},
    _bd("accomack", "coa", "A9HDJ935F0C9", "Accomack County", "Accomack"),
    _bd("culpeper-county", "ccva", "A9HDKP3626D7", "Culpeper County", "Culpeper"),
    _bd("culpeper-town", "tocva", "A9HDQG36D954", "Town of Culpeper", "Culpeper"),
    {"id": "richmond", "name": "City of Richmond", "county": "Richmond", "reader": "legistar", "client": "richmondva",
     "index": "https://richmondva.legistar.com/Calendar.aspx"},
    {"id": "fluvanna", "name": "Fluvanna County", "county": "Fluvanna", "reader": "pages",
     "pages": ["https://www.fluvanna.gov/meetings"],
     "follow": [r"/(bos|bc-pc|bc-bza)/page/"]},
    {"id": "henrico", "name": "Henrico County", "county": "Henrico", "reader": "pages",
     "pages": ["https://henrico.gov/supervisors/supervisors-agenda-o-gram/"], "follow": [r"/supervisors/(supervisors-agenda-o-gram|minutes)[^?]*/?$"]},
    {"id": "brunswick", "name": "Brunswick County", "county": "Brunswick", "reader": "pages",
     "pages": ["https://www.brunswickco.com/government/board_of_supervisors/agendas___minutes"]},
    {"id": "greensville", "name": "Greensville County", "county": "Greensville", "reader": "pages",
     # The county site (Revize) keeps one Document Center list per board; the index.php pages hold none. Every list links its files
     # by a relative "Documents Center/..." address that the page's <base> tag resolves.
     "pages": [f"https://www.greensvillecountyva.gov/boards___commissions/board_of_supervisors/agendas___minutes/{b}.php"
               for b in ("board_of_supervisors", "planning_commission", "board_of_zoning_appeals", "industrial_development_authority")]},
    {"id": "remington", "name": "Town of Remington", "county": "Fauquier", "reader": "pages", "render": True,
     "pages": ["https://www.remington-va.gov/government/agendas", "https://www.remington-va.gov/government/minutes"]},
    {"id": "alleghany", "name": "Alleghany County", "county": "Alleghany", "reader": "pages",
     "pages": ["https://www.co.alleghany.va.us/board-of-supervisors/agendas/"]},
    # Warrenton's own AgendaCenter is empty; its agendas, packets and minutes sit in a Municode Meetings portal (25 meetings a page, newest first).
    {"id": "warrenton", "name": "Town of Warrenton", "county": "Fauquier", "reader": "municode",
     "site": "https://warrenton-va.municodemeetings.com", "index": "https://www.warrentonva.gov/295/Meetings-Agendas-Minutes-Recordings"},
    # Strasburg lists meetings at /meetings (upcoming) and /meetings/recent (paged, 50 a page, back to 2024); each meeting page links its
    # files as /media/<id>, dated by the page's <time> tag. The site answers a plain request through fetch.py's ladder, so no render.
    {"id": "strasburg", "name": "Town of Strasburg", "county": "Shenandoah", "reader": "pages", "link_rx": r"/media/\d+", "page_date": True,
     "pages": ["https://strasburgva.com/meetings"] + [f"https://strasburgva.com/meetings/recent?page={n}" for n in range(4)],
     "follow": [r"^/[a-z-]+/meeting/"]},
    {"id": "pittsylvania", "name": "Pittsylvania County (board notices)", "county": "Pittsylvania", "reader": "pages", "render": True,
     "pages": ["https://www.pittsylvaniacountyva.gov/603/Board-Meeting-Notices", "https://www.pittsylvaniacountyva.gov/129/Agendas-Minutes"]},
    _eg("loudoun-landmark", "loudouncountyvaeg.tylerhost.net", "/prod/selfservice", "Loudoun County LandMARC", "Loudoun"),
    _eg("manassas-land", "energovcss24.manassasva.gov", "/energov_prod/selfservice", "City of Manassas land use", "Manassas"),
    _eg("accomack-land", "accomackcountyva-energovpub.tylerhost.net", "/Apps/SelfService", "Accomack County land use", "Accomack"),
    _eg("goochland-land", "goochlandcountyva-energovweb.tylerhost.net", "/apps/selfservice", "Goochland County land use", "Goochland"),
    _eg("dinwiddie-land", "selfservice.dinwiddieva.us", "/energov_prod/selfservice", "Dinwiddie County land use", "Dinwiddie"),
    _eg("fauquier-land", "commdevpay.fauquiercounty.gov", "/Energov_Prod/SelfService", "Fauquier County land use", "Fauquier"),
    {"id": "chesterfield-land", "name": "Chesterfield County land use (Accela)", "county": "Chesterfield", "reader": "accela",
     "base": "https://aca-prod.accela.com/CHESTERFIELD", "modules": ["Planning", "Building", "Utilities", "EnvEngineering"],
     "index": "https://aca-prod.accela.com/CHESTERFIELD/Default.aspx"},
    {"id": "chesapeake-land", "name": "City of Chesapeake land use (Accela)", "county": "Chesapeake", "reader": "accela",
     "base": "https://aca-prod.accela.com/CHESAPEAKE", "modules": ["Planning", "Zoning", "Development", "Building"],
     "index": "https://aca-prod.accela.com/CHESAPEAKE/Default.aspx"},
    {"id": "hanover-land", "name": "Hanover County land use (eTRAKiT)", "county": "Hanover", "reader": "etrakit",
     "base": "https://communitydevelopment.hanovercounty.gov/eTRAKiT", "index": "https://communitydevelopment.hanovercounty.gov/eTRAKiT"},
]

# Bodies tried on 2026-11-25 whose records are not posted for a script, or sit behind a wall. Each is a
# human wall for that body alone (scopes/us-va/coverage.json, local_records). `contact` is the public
# line a person can email or call; every number is from the body's own web page.
NOT_POSTED = [
    {"name": "Prince William County land use portal (Tyler EnerGov, egcss.pwcgov.org/SelfService)", "county": "Prince William",
     "why": "the portal's criteria call works but every search call answers HTTP 500 (An error has occurred) for every module, with and without a keyword; eservice.pwcgov.org answers a Cloudflare 403 after clearance. A person runs the Digital Gateway, CloudHQ and data center searches in a browser. Board of County Supervisors agendas and minutes are read through Granicus",
     "contact": "Prince William County Planning Office, www.pwcva.gov, listed on the county's contact page"},
    {"name": "Pittsylvania County Board of Supervisors agendas and minutes", "county": "Pittsylvania",
     "why": "the AgendaCenter loads empty, the Agendas and Minutes page has no links, and the archive is a Laserfiche WebLink site (weblink.pittgov.net/WebLink) that sends every browse and search to a sign-in page; only the board meeting notices on the county site are read. Ask the clerk to the Board of Supervisors for 2024 onward minutes and the Planning Commission packets",
     "contact": "Pittsylvania County Administration, 434-432-7700, www.pittsylvaniacountyva.gov"},
    {"name": "Spotsylvania County Board of Supervisors and Planning Commission", "county": "Spotsylvania",
     "why": "the AgendaCenter holds only 2019 files, the Accela meeting portal (spotsylvaniava.iqm2.com) answers an error page, and the county's agenda pages return 404; ask the clerk to the Board for the agenda packets and the Planning Commission staff reports since 2024",
     "contact": "Spotsylvania County Board of Supervisors office, www.spotsylvania.va.us, listed on the county's contact page"},
    {"name": "Buchanan County Board of Supervisors", "county": "Buchanan",
     "why": "no county site that answers was found (buchanancounty.virginia.gov, buchanancountyva.gov and four other guesses did not connect); ask the county administrator for the board minutes and any energy or data center agreements since 2024",
     "contact": "no public contact page could be reached; ask through the Buchanan County Circuit Court clerk's office or the Virginia Association of Counties directory"},
    {"name": "City of Danville Council and Planning Commission", "county": "Danville",
     "why": "the Agendas and Minutes page (danvilleva.gov/387) lists only a request form, and the archive that loads (Archive.aspx?AMID=60) holds public notices, not council packets; Stack Danville records need the clerk",
     "contact": "Danville City Clerk, www.danvilleva.gov"},
    {"name": "Surry County Board of Supervisors", "county": "Surry",
     "why": "the AgendaCenter is live but its newest file is from 2021, so no 2024 or later agenda or minutes are posted; ask the clerk for the Dominion Gravel Neck and Surry area records since 2024",
     "contact": "Surry County Administration, www.surrycountyva.gov"},
    {"name": "Orange County Board of Supervisors", "county": "Orange",
     "why": "the AgendaCenter is live but its newest file is from 2021; ask the clerk for 2024 onward agendas and minutes",
     "contact": "Orange County Administration, www.orangecountyva.gov"},
    {"name": "Loudoun County Laserfiche archive (lfportal.loudoun.gov)", "county": "Loudoun",
     "why": "search sends a visitor to a sign-in page, so the older Board of Supervisors and Planning Commission records are read through the old Granicus site and the new eSCRIBE site only",
     "contact": "Loudoun County Clerk to the Board of Supervisors, www.loudoun.gov"},
]

# Search terms. LEAD_TERMS are quoted phrase searches on AgendaCenter and keywords on the land use portals.
GENERIC_TERMS = ["data center", "generator", "turbine", "natural gas", "power plant", "energy center", "peaker", "substation", "battery storage",
                 "Dominion", "Tenaska", "conditional use permit", "special use permit", "comprehensive plan amendment", "tax abatement", "rezoning"]
LEAD_TERMS = ["Chesterfield Energy Reliability Center", "Cumberland Energy Center", "Expedition", "Excursion", "Tallmadge", "Stack Danville",
              "Doswell", "Rappahannock", "Hyperscale", "Possum Point", "Marsh Run", "Bremo", "Gordonsville", "Remington Technology Park", "Vantage",
              "CloudHQ", "NRG", "Wise Innovation Hub", "Wolf Hills", "Clinch River", "Commonwealth Chesapeake", "Digital Dulles", "VALCO",
              "Loudoun Energy Center", "Digital Gateway", "Potomac Energy Center", "Darbytown", "Ladysmith", "Gravel Neck", "Bear Garden", "Chickahominy"]

# Projects that are not GEM plants yet (developers and sites from scopes/us-va/plan.md).
LEADS = {
    "Chesterfield Energy Reliability Center": r"chesterfield energy reliability",
    "Cumberland Energy Center": r"cumberland energy center",
    "Expedition and Excursion generating stations": r"(expedition|excursion) (generat|energy|power|station|llc)",
    "Tallmadge Power": r"tallmadge",
    "Stack Danville": r"stack.{0,40}danville|danville.{0,60}(data cent|stack infra)",
    "Doswell": r"doswell",
    "Rappahannock and Hyperscale": r"rappahannock (county )?(generat|power|energy|hyperscale)|hyperscale",
    "Bremo": r"\bbremo\b",
    "Marsh Run and Louisa": r"marsh run|louisa (generation|power|energy)",
    "Gordonsville Energy": r"gordonsville (energy|power|station|plant)",
    "Remington Technology Park": r"remington (technology park|tech park|data cent)",
    "Digital Dulles": r"digital dulles",
    "Digital Gateway": r"digital gateway|devlin tech",
    "Charles City data center": r"charles city.{0,80}data cent",
    "Goochland VALCO2": r"valco ?2?\b",
    "Loudoun Energy Center peaker": r"loudoun energy center|STPL-2001-0064",
    "Wise Innovation Hub": r"wise innovation hub|innovation hub.{0,40}wise",
    "Wolf Hills": r"wolf hills",
    "Dominion Energy generation": r"dominion energy.{0,80}(generat|gas|turbine|combustion|peaker|power station|data cent)|virginia electric (and|&) power.{0,60}(generat|gas|turbine|plant)",
    "Appalachian Power, ODEC and NOVEC": r"appalachian power.{0,60}(gas|generat|turbine|plant)|old dominion electric.{0,60}(gas|generat|turbine)|\bODEC\b|\bNOVEC\b.{0,60}(generat|gas|turbine)",
    "Tenaska": r"tenaska",
    "Data center developers": r"\b(amazon|aws|microsoft|google|meta|qts|equinix|digital realty|aligned|compass|stack infrastructure|cyrusone|vantage|cloud ?hq|nrg)\b.{0,60}data cent",
}

STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|"
                    r"combustion turbines?|gas turbines?|combined[- ]cycle|simple[- ]cycle|peaking (plant|units?)|peaker|"
                    r"natural gas[- ](fired|plant|power|generat)|\bmegawatts?\b|\b\d[\d,.]*\s?MW\b|energy center|"
                    r"reciprocating engines?|\bengines?\b.{0,40}(data cent|MW|megawatt|generat)|micro-?grids?|"
                    r"backup generat|standby generat|\bgenerat(ors?|ion)\b.{0,60}(data|MW|megawatt|fleet|plant|facility)|"
                    r"electric generation|substation.{0,40}(data|generat)|large load|"
                    r"\b(Dominion|Appalachian Power|ODEC|NOVEC|Rappahannock Electric|Tenaska|Invenergy|NRG)\b.{0,60}(generat|gas|plant|turbine|load|data)", re.I)
CONTEXT = re.compile(r"rezon|zoning map amendment|conditional use|special use|\bSUP\b|\bCUP\b|comprehensive plan amendment|variance|"
                     r"development agreement|site plan|annex|moratorium|tax abatement|performance agreement|economic development authority|"
                     r"payment in lieu|tax (incentive)|utility (service )?agreement|SCC|certificate of public convenience", re.I)
DOC_KEEP = re.compile(r"agenda|minute|packet|order|staff report|commission|planning|zoning|council|"
                      r"board|hearing|ordinance|resolution|action", re.I)
# An agenda item worth opening its files (BoardDocs).
INTEREST = re.compile(STRONG.pattern + "|" + CONTEXT.pattern + r"|data|power|energy|generat|substation|transmission|solar|battery|dominion|utility|"
                      r"special exception|zoning|land use", re.I)
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
def log(msg):
    print(f"[harvest-va-local] {msg}", file=sys.stderr, flush=True)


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
                      (r"(?<!\d)(20[12]\d)(\d{2})(\d{2})(?!\d)", "ymd"),
                      (r"(?<!\d)(\d{1,2})[-_.](\d{1,2})[-_.](\d{2})(?!\d)", "mdy2"),
                      (r"(?:^|/)(\d{2})(\d{2})(\d{2})(?=[ _-]?[A-Za-z])", "mdy2"),
                      (r"(?<!\d)(20[12]\d)(\d)(\d{2})(?=[A-Za-z])", "ymd")]:
        for m in re.finditer(rx, s):
            a, b, c = (int(x) for x in m.groups())
            got = ok(a, b, c) if order == "ymd" else ok(c, a, b) if order == "mdy" else ok(2000 + c, a, b)
            if got:
                return got
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2}),?\s+(20[12]\d)", s, re.I)
    if m:
        return ok(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2)))
    m = re.search(r"\b(20[12]\d)\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})\b", s, re.I)
    if m:   # "2025 October 6 Plan Commission" (Brillion)
        return ok(int(m.group(1)), MONTHS[m.group(2).lower()], int(m.group(3)))
    m = re.search(r"/uploads/(20[12]\d)/(\d{2})/", s)
    return ok(int(m.group(1)), int(m.group(2)), 1) if m else ""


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



# ---------------------------------------------------------------- listers ---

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

    def page(self, url, render=False):
        for attempt in range(3):
            p = fetch_page(url, timeout=120, force_render=True) if render else get(url, timeout=120)
            if p.status == "200":
                return p.text
            log(f"  {url}: {p.status}")
            time.sleep(5 * (attempt + 1))
        report_failure(url, p.status, "local records index page failed three times")
        return None


def list_legistar(net, body, since, until):
    base = LEGISTAR.format(client=body["client"])
    flt = (f"EventBodyId eq {body['body_id']} and EventDate ge datetime'{since}' "
           f"and EventDate le datetime'{until}'")
    events = net.json(f"{base}/Events", {"$filter": flt, "$orderby": "EventDate desc"})
    if events is None:
        return None
    docs = []
    for e in events:
        date = (e.get("EventDate") or "")[:10]
        for key, kind in [("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes")]:
            if e.get(key):
                docs.append(doc(body, e[key], f"{body['name']} {kind} {date}", date, kind))
        items = net.json(f"{base}/Events/{e['EventId']}/EventItems", {"Attachments": 1})
        for it in items or []:
            label = " ".join(str(it.get(k) or "") for k in ("EventItemTitle", "EventItemMatterName", "EventItemMatterFile"))
            names = " ".join(a.get("MatterAttachmentName") or "" for a in it.get("EventItemMatterAttachments") or [])
            if not (STRONG.search(label + " " + names) or any(re.search(p, label, re.I) for p in LEADS.values())):
                continue
            for a in it.get("EventItemMatterAttachments") or []:
                # The attachment's own hyperlink (louisville.legistar1.com/model/attachments/...) answers
                # 404 since 2026; the API's file endpoint serves the same PDF (checked 2026-11-05).
                if it.get("EventItemMatterId") and a.get("MatterAttachmentId"):
                    url = f"{base}/Matters/{it['EventItemMatterId']}/Attachments/{a['MatterAttachmentId']}/File"
                elif a.get("MatterAttachmentHyperlink"):
                    url = a["MatterAttachmentHyperlink"]
                else:
                    continue
                docs.append(doc(body, url, a.get("MatterAttachmentName") or "attachment", date, "packet", item=label))
        time.sleep(0.2)
    return docs


def parse_legistar_calendar(text, body, since="0000", until="9999"):
    """Meeting rows of a Legistar Calendar.aspx grid: the date cell plus the Agenda (M=A) and Minutes (M=M)
    View.ashx links."""
    docs = []
    base = f"https://{body['client']}.legistar.com/"
    for row in re.findall(r'<tr class="rg(?:Alt)?Row"[^>]*>(.*?)</tr>', text or "", re.S):
        m = re.search(r"(?<!\d)(\d{1,2})/(\d{1,2})/(20\d\d)(?!\d)", text_of(row))
        if not m:
            continue
        date = f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
        if not since <= date <= until:
            continue
        for kind, code in [("agenda", "A"), ("minutes", "M")]:
            l = re.search(r'href="(View\.ashx\?M=%s&amp;ID=\d+&amp;GUID=[0-9A-Fa-f-]+)"' % code, row)
            if l:
                docs.append(doc(body, base + html.unescape(l.group(1)), f"{body['name']} {kind} {date}", date, kind))
    return docs


def list_civicclerk(net, body, since, until):
    url = f"{body['api']}/Events"
    params = {"$filter": f"startDateTime ge {since}T00:00:00Z and startDateTime le {until}T23:59:59Z",
              "$orderby": "startDateTime desc"}
    docs = []
    while url:
        data = net.json(url, params)
        if data is None:
            return None if not docs else docs
        for e in data.get("value", []):
            date = (e.get("startDateTime") or "")[:10]
            for f in e.get("publishedFiles") or []:
                if f.get("fileId"):
                    docs.append(doc(body, f"{body['api']}/Meetings/GetMeetingFileStream(fileId={f['fileId']},plainText=false)",
                                    f"{e.get('eventName', '')} {f.get('name') or f.get('type') or ''}", date,
                                    kind_of(f.get("type") or f.get("name") or "")))
        url, params = data.get("@odata.nextLink"), None
    return docs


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


LINK_RX = re.compile(r"\.pdf($|\?)|/DocumentCenter/View/|/AgendaCenter/ViewFile/|/files/\d+/|/home/showpublisheddocument|"
                     r"showpublisheddocument|/a/uploads/|aptg\.co/|/i/(agendas|minutes)/|document[_ %20]center|/ArchiveCenter/View/", re.I)


def unescape_json_html(text):
    """A page built by script carries its HTML as escaped JSON (\\" and \\/ and \\u003c); undo that."""
    text = text.replace('\\\\"', '"').replace('\\"', '"').replace("\\/", "/")
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text)


def parse_links(text, base, body, since):
    """Every dated document link on an index page."""
    docs, seen = [], set()
    text = text or ""
    if body.get("unescape"):
        text = unescape_json_html(text)
    tag = re.search(r'<base\b[^>]*href=["\']([^"\']+)["\']', text, re.I)
    if tag:   # a page's <base> tag sets where its relative links point, as in a browser
        base = urllib.parse.urljoin(base, html.unescape(tag.group(1)).strip())
    link_rx = re.compile(LINK_RX.pattern + "|" + body["link_rx"], re.I) if body.get("link_rx") else LINK_RX
    page_date = re.search(r'<time\b[^>]*datetime="(20[12]\d-\d\d-\d\d)', text) if body.get("page_date") else None   # a meeting page dates its files
    for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.S | re.I):
        href, label = m.groups()
        href = html.unescape(href).strip()
        if not link_rx.search(href):
            continue
        url = urllib.parse.urljoin(base, href).replace(" ", "%20")
        if url in seen:
            continue
        label = text_of(label)
        path = urllib.parse.urlsplit(href).path
        row = text.rfind("<tr", 0, m.start())
        row = text_of(text[row:m.start()]) if row != -1 and text.rfind("</tr>", row, m.start()) == -1 else ""
        date = date_of(label) or date_of(path.rsplit("/", 1)[-1]) or date_of(path) or date_of(row) or (page_date.group(1) if page_date else "")
        if not date:
            y = re.search(r"(?<!\d)(20[12]\d)\s*-\s*(20[12]\d)(?!\d)", f"{label} {urllib.parse.unquote(href)}")   # a term book: dated to its end year
            y = y or re.search(r"\b(20[12]\d)\b", f"{label} {href}")
            date = f"{y.group(y.lastindex)}-01-01" if y else ""
        if not date or date < since[:4] + "-01-01" or (date < since and not date.endswith("-01-01")):
            continue
        seen.add(url)   # a file linked twice (an icon, then its "Download ..." title) is kept once, from the dated link
        docs.append(doc(body, url, label or href.rsplit("/", 1)[-1], date))
    return docs


def page_links(text, base, pattern, limit=60, since_year=0):
    """Same-site pages a body's index links to (its committee pages, year folders, next pages), for the
    `follow` setting. The pattern is tried on the path plus the query; a link whose text is only a year
    older than since_year is dropped (Racine County keeps one folder per year)."""
    out = []
    for h, label in re.findall(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text or "", re.S | re.I):
        url = urllib.parse.urljoin(base, html.unescape(h).strip()).split("#")[0]
        parts = urllib.parse.urlsplit(url)
        y = re.fullmatch(r"\s*(20[12]\d)\s*", text_of(label))
        if y and since_year and int(y.group(1)) < since_year:
            continue
        if re.search(pattern, parts.path + ("?" + parts.query if parts.query else "")) and url not in out:
            out.append(url)
    return out[:limit]


def list_pages(net, body, since, until):
    """Read each index page, then follow its links level by level. `follow` is one pattern (links on the
    index pages) or a list of patterns, one per level (Racine County: committee, then Agendas / Minutes /
    Meeting Packets, then one folder per year)."""
    docs, read, seen = [], 0, set()
    follow = body.get("follow") or []
    follow = [follow] if isinstance(follow, str) else follow
    todo = [(u, 0) for u in body["pages"]]
    done = set()
    while todo:
        url, level = todo.pop(0)
        if url in done:
            continue
        done.add(url)
        text = net.page(url, render=body.get("render", False))
        if text is None:
            continue
        read += 1
        for d in parse_links(text, url, body, since):
            if d["url"] not in seen:
                seen.add(d["url"])
                docs.append(d)
        if level < len(follow):
            todo += [(u, level + 1) for u in page_links(text, url, follow[level], since_year=int(since[:4]))]
    return docs if read else None


def parse_municode(text, body):
    """Rows of a Municode Meetings table (Drupal view): date, meeting, then Agenda, Agenda Packet and Minutes cells that
    link a PDF and an HTML copy. The PDF is the document; the HTML copy is the same text."""
    docs = []
    for row in re.split(r"<tr\b", text or "")[1:]:
        m = re.search(r'class="date-display-single"[^>]*content="(20\d\d-\d\d-\d\d)', row)
        if not m:
            continue
        title = re.search(r'views-field-title"[^>]*>(.*?)</td>', row, re.S)
        title = text_of(title.group(1)) if title else "meeting"
        for cls, kind in (("agendas", "agenda"), ("packets", "packet"), ("minutes", "minutes")):
            cell = re.search(r'views-field-field-%s"[^>]*>(.*?)</td>' % cls, row, re.S)
            for href in re.findall(r'href="([^"]+\.pdf)"', cell.group(1) if cell else ""):
                docs.append(doc(body, html.unescape(href), f"{title} {kind}", m.group(1), kind))
    return docs


def list_municode(net, body, since, until):
    docs, reached = [], 0
    for page in range(80):   # newest first, 25 meetings a page; stop once a whole page is older than since
        text = net.page(f"{body['site']}/meetings3?page={page}")
        if text is None:
            if page == 0:
                return None
            break
        reached += 1
        dates = re.findall(r'class="date-display-single"[^>]*content="(20\d\d-\d\d-\d\d)', text)
        docs += [d for d in parse_municode(text, body) if since <= d["date"] <= until]
        if not dates or max(dates) < since:
            break
        time.sleep(0.2)
    return docs if reached else None


def parse_granicus(text, body, since="0000", until="9999"):
    docs = []
    for row in re.split(r'<tr class="listingRow"', text or "")[1:]:
        name = re.search(r'headers="Name"[^>]*>(.*?)</td>', row, re.S)
        name = text_of(name.group(1)) if name else ""
        if body.get("boards") and not re.search(body["boards"], name, re.I):
            continue
        d = re.search(r'headers="Date"[^>]*>(.*?)</td>', row, re.S)
        dtext = text_of(d.group(1)).replace("\xa0", " ") if d else ""
        date = date_of(dtext)
        if not date or not since <= date <= until:
            continue
        if re.search(r"cancel", row, re.I) and not re.search(r"href=", row):
            continue
        for href, label in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', row, re.S):
            label = text_of(label)
            if not re.search(r"agenda|minutes|packet", label, re.I):
                continue
            url = urllib.parse.urljoin(body["site"] + "/", html.unescape(href))
            docs.append(doc(body, url, f"{name} {label} {date}", date, kind_of(label)))
    return docs



# ---------------------------------------------------------------- reading ---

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
    if d.get("text") is not None:     # a record read from a portal or an agenda page: named by its address
        import hashlib
        return folder / f"{d['date'] or 'nodate'}_{d['kind'].replace(' ', '_')}_{hashlib.sha1(d['url'].encode()).hexdigest()[:10]}.pdf"
    tail = urllib.parse.unquote(urllib.parse.urlsplit(d["url"]).path.rsplit("/", 1)[-1]) or "document"
    tail = re.sub(r"[^A-Za-z0-9._-]+", "_", re.sub(r"\.pdf$", "", tail, flags=re.I))[-80:]
    m = re.search(r"fileId=(\d+)", d["url"])
    if m:
        tail = f"file{m.group(1)}"
    m = re.search(r"FileOpen\.aspx\?Type=(\d+)&ID=(\d+)", d["url"])
    if m:
        tail = f"iqm2_type{m.group(1)}_id{m.group(2)}"
    m = re.search(r"showpublisheddocument/(\d+)", d["url"])
    if m:
        tail = f"doc{m.group(1)}"
    m = re.search(r"/document/(\d+)/", d["url"])
    if m:
        tail = f"cw{m.group(1)}_{tail}"
    m = re.search(r"AgendaViewer\.php\?.*?(?:clip|event)_id=(\d+)", d["url"])
    if m:
        tail = f"agenda{m.group(1)}"
    m = re.search(r"DocumentId=(\d+)", d["url"])
    if m:
        tail = f"escribe{m.group(1)}"
    m = re.search(r"/pfiles/([^/]+)/\$file/([^/]+)$", d["url"])
    if m:
        tail = f"bd{m.group(1)}_" + re.sub(r"[^A-Za-z0-9._-]+", "_", urllib.parse.unquote(m.group(2)))[-50:]
    m = re.search(r"GetMeetingFileStream\(fileId=(\d+)", d["url"])
    if m:
        tail = f"file{m.group(1)}"
    m = re.search(r"/DocumentCenter/View/(\d+)", d["url"])
    if m:
        tail = f"doc{m.group(1)}"
    m = re.search(r"/Matters/(\d+)/Attachments/(\d+)/File", d["url"])
    if m:
        tail = f"matter{m.group(1)}_attachment{m.group(2)}"
    return folder / f"{d['date'] or 'nodate'}_{d['kind']}_{tail}.pdf"


def read(net, d, folder, ocr, max_bytes):
    """(text, state). A PDF is saved and kept; a host that refuses a plain request is read
    through fetch.py's ladder and only its text is kept."""
    pdf = doc_file(folder, d)
    txt = pdf.with_suffix(".txt")
    if d.get("text") is not None:
        folder.mkdir(parents=True, exist_ok=True)
        txt.write_text(d["text"])
        log_download(txt, d["url"], "harvest_local: text taken from the page or portal")
        d["saved"] = str(txt.relative_to(REPO))
        return d["text"], "text taken from the page or portal"
    if is_media(d["url"]):
        return "", "audio, video or image recording, not downloaded (no text to read)"
    if txt.exists():
        d["saved"] = str(txt.relative_to(REPO))
        return txt.read_text(errors="replace"), "saved (from an earlier run)"
    body, state = b"", ""
    try:
        r = net.s.get(d["url"], timeout=300, headers={"Referer": d["url"].split("/Board.nsf")[0] + "/Board.nsf/Public", "User-Agent": BOARDDOCS_UA} if "boarddocs.com" in d["url"] else None)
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
    elif body and is_media(d["url"], r.headers.get("Content-Type", ""), body):
        return "", f"{state}; an audio, video or image file, nothing to read"
    elif body[:4] in (b"PK\x03\x04", OLE_MAGIC) or body[:5] == b"{\\rtf":
        office = pdf.with_suffix(".office")
        folder.mkdir(parents=True, exist_ok=True)
        office.write_bytes(body)
        text = office_text(str(office))
        office.unlink()
        state += ", Word, Excel or RTF file read"
        if not text.strip():
            return "", state + ", no text"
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



# ---------------------------------------------------------------- finding ---
def findings(text, pats, county_plants):
    """What a document says: plants and leads named, and the sentences about power or data
    center projects (a plant or lead name, or a strong power word)."""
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
        if hit or STRONG.search(s):
            if s not in keep:
                keep.append(s)
    nearby = sorted(set(county_plants) - named) if keep else []
    return {"named": sorted(named), "leads": sorted(leads), "nearby": nearby,
            "context": sorted({m.group(0).lower() for s in keep for m in CONTEXT.finditer(s)})[:8],
            "sentences": keep[:12]}


# ----------------------------------------------------------------- output ---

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
    data = {"generated": today, "since": since, "bodies": bodies, "records": records,
            "by_plant": by_plant, "not_posted": no_minutes}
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

    L = [f"# Virginia local planning and commission records ({today})", "",
         f"Agendas, packets, staff reports and minutes posted since {since} by the bodies around the GEM plants "
         "and the leads, searched for plant and developer names and for power and data center words. A record "
         "is a lead: open the document at its address and cite it there. Copies are in scopes/us-va/work/local/ "
         "and are not committed.", "", "## Bodies read", ""]
    for b in bodies:
        L.append(f"- {b['name']} ({b['county']} County, {b['reader']}): {b['state']}")
    L += ["", "## Records that name a GEM plant", ""]
    for p in plants:
        idx = by_plant[p["id"]]
        if idx:
            L += [f"### {p['name']} ({p['id']}), {p['county'] or 'county blank'} County", ""]
            for i in idx:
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
    L += ["", "## Bodies whose records are not posted or sit behind a portal a person opens", ""]
    for n in no_minutes:
        L.append(f"- {n['name']} ({n['county']}): {n['why']}. Who to ask: {n.get('contact', 'the clerk')}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n")




PLANT_WORD = r"(station|generating|generation|power|plant|unit|units|cc|ct|combined|combustion|peaker|peaking|energy facility|energy center|cogeneration)"
LOCAL_KNOWN = {
    "L100000104233": [r"chesterfield (power )?station", r"chesterfield power plant"],
    "L100000104234": [r"clinch river " + PLANT_WORD],
    "L100000104236": [r"spruance"],
    "L100000104246": [r"yorktown " + PLANT_WORD],
    "L100000401626": [r"tenaska"],
    "L100000401853": [r"doswell " + PLANT_WORD, r"doswell limited partnership"],
    "L100000401992": [r"potomac energy center"],
    "L100000402086": [r"wolf hills"],
    "L100000402168": [r"louisa (generation|county generat)"],
    "L100000402169": [r"marsh run"],
    "L100000402350": [r"bear garden"],
    "L100000402351": [r"brunswick county power (station|plant)", r"dominion.{0,40}brunswick county"],
    "L100000402353": [r"darbytown"],
    "L100000402354": [r"elizabeth river " + PLANT_WORD],
    "L100000402355": [r"gordonsville " + PLANT_WORD],
    "L100000402356": [r"gravel neck"],
    "L100000402357": [r"greensville (county )?power (station|plant)"],
    "L100000402358": [r"ladysmith " + PLANT_WORD],
    "L100000402359": [r"possum point"],
    "L100000402360": [r"remington " + PLANT_WORD],
    "L100000402361": [r"warren county power (station|plant)"],
    "L100000402394": [r"c4gt"],
    "L100000402476": [r"hopewell " + PLANT_WORD],
    "L100000407478": [r"chickahominy " + PLANT_WORD],
    "L100000409245": [r"commonwealth chesapeake"],
    "L100001026043": [r"chesterfield energy reliability"],
    "L100001042994": [r"pittsylvania " + PLANT_WORD],
    "L100001064676": [r"expedition (generat|energy|power|station)"],
    "L100001080156": [r"cumberland energy center"],
    "L100001080252": [r"nrg.{0,40}data cent"],
    "L100001080255": [r"nrg.{0,40}data cent"],
    "L100001080258": [r"remington (technology park|tech park|data cent)"],
    "L100001083407": [r"wise innovation hub", r"innovation hub.{0,40}wise"],
    "L100001083417": [r"cloud ?hq"],
    "L100001089783": [r"cloud ?hq"],
    "L100001083421": [r"vantage.{0,60}ashburn"],
    "L100001083422": [r"vantage.{0,60}ashburn"],
    "L100001083423": [r"vantage.{0,60}ashburn"],
    "L100001083424": [r"vantage.{0,60}sterling"],
    "L100001083425": [r"vantage.{0,60}fredericksburg"],
}


def plant_patterns(plants):
    return {p["id"]: list(LOCAL_KNOWN[p["id"]]) for p in plants if p["id"] in LOCAL_KNOWN}



# ------------------------------------------------- readers new for Virginia ---

def build_terms(plants):
    """Search terms for the land use portals: the lead names, the generic power words and each GEM plant's
    own name with the common plant words dropped ('Spruance power station' becomes 'Spruance')."""
    drop = r"\b(power|station|plant|plants|generating|generation|facility|energy|center|data|centers|va|irp|the|of|county|cogeneration|campus|combustion|turbine|va\)|\(va)\b"
    names = []
    for p in plants:
        n = re.sub(r"\s+", " ", re.sub(drop, " ", re.sub(r"[()]", " ", p["name"]), flags=re.I)).strip()
        if len(n) >= 4 and not re.search(r"\d|nrg|irp|dominion", n, re.I) and n.lower() not in {x.lower() for x in names}:
            names.append(n)
    return names


def list_legistar_richmond(net, body, since, until):
    """Richmond: every event in the range with its agenda and minutes files, and item attachments whose
    item names a power or data center project (the Wisconsin Legistar reader, with every body)."""
    base = LEGISTAR.format(client=body["client"])
    bodies = net.json(f"{base}/Bodies") or []
    keep = [b for b in bodies if re.search(r"council|planning commission|land use|finance|economic|board of zoning|urban design|zoning appeals", b.get("BodyName", ""), re.I)]
    docs = []
    for b in keep:
        sub = dict(body, body_id=b["BodyId"], name=f"{body['name']} {b['BodyName']}")
        got = list_legistar(net, sub, since, until)
        docs += got or []
    return docs


def parse_granicus_rss(text, body, mode, since="0000", until="9999"):
    """Granicus ViewPublisherRSS.php items: a title with the meeting date, a viewer link and the publish
    date parts. mode is 'agendas' or 'minutes'."""
    docs = []
    for item in re.findall(r"<item>(.*?)</item>", text or "", re.S):
        title = re.search(r"<title>(.*?)</title>", item, re.S)
        link = re.search(r"<link>(.*?)</link>", item, re.S)
        if not title or not link:
            continue
        title = text_of(re.sub(r"<!\[CDATA\[|\]\]>", "", title.group(1)))
        if body.get("boards") and not re.search(body["boards"], title, re.I):
            continue
        date = date_of(title)
        if not date:
            p = re.search(r"pubDateParts yr='(\d+)' mo='(\d+)' day='(\d+)'", item)
            date = f"{p.group(1)}-{int(p.group(2)):02d}-{int(p.group(3)):02d}" if p else ""
        if not date or not since <= date <= until:
            continue
        docs.append(doc(body, html.unescape(link.group(1)).strip(), f"{title} {mode[:-1]}", date, mode[:-1]))
    return docs


def list_granicus_va(net, body, since, until):
    docs, seen, read = [], set(), 0
    for view in body["views"]:
        for mode in ("agendas", "minutes"):
            text = net.page(f"{body['site']}/ViewPublisherRSS.php?view_id={view}&mode={mode}")
            if text is None:
                continue
            read += 1
            for d in parse_granicus_rss(text, body, mode, since, until):
                if d["url"] not in seen:
                    seen.add(d["url"])
                    docs.append(d)
        text = net.page(f"{body['site']}/ViewPublisher.php?view_id={view}")   # the table reaches past the feed's 100 items
        if text:
            read += 1
            for d in parse_granicus(text, body, since, until):
                if d["url"] not in seen:
                    seen.add(d["url"])
                    docs.append(d)
    return docs if read else None


def parse_escribe(data, body, since="0000", until="9999"):
    """eSCRIBE GetCalendarMeetings: {'d': [meeting]}; each meeting lists its files in MeetingDocumentLink."""
    docs = []
    for m in (data or {}).get("d") or []:
        date = str(m.get("StartDate") or "")[:10].replace("/", "-")
        name = m.get("MeetingName") or m.get("MeetingType") or ""
        if not since <= date <= until or (body.get("boards") and not re.search(body["boards"], name, re.I)):
            continue
        for l in m.get("MeetingDocumentLink") or []:
            if l.get("Url"):
                title = f"{name} {l.get('Title') or l.get('Type') or ''}"
                docs.append(doc(body, urllib.parse.urljoin(body["site"] + "/", l["Url"]), title, date, kind_of(title)))
    return docs


def list_escribe(net, body, since, until):
    site = body["site"]
    start = max(since, body.get("from", since))
    try:
        net.s.get(site + "/", timeout=60)   # sets the Cloudflare cookie the calendar call needs
        hdr = {"Referer": site + "/", "Origin": site, "X-Requested-With": "XMLHttpRequest", "Content-Type": "application/json; charset=utf-8"}
        out = {"d": []}
        s, u = dt.date.fromisoformat(start), dt.date.fromisoformat(until)
        while s <= u:    # one call per quarter keeps each answer small
            e = min(u, (s.replace(day=1) + dt.timedelta(days=95)).replace(day=1) - dt.timedelta(days=1))
            r = net.s.post(site + "/MeetingsCalendarView.aspx/GetCalendarMeetings", headers=hdr, timeout=90,
                           data=json.dumps({"calendarStartDate": f"{s}T00:00:00-04:00", "calendarEndDate": f"{e}T23:59:59-04:00"}))
            if r.status_code != 200:
                report_failure(site, r.status_code, "local records listing failed")
                return out["d"] and parse_escribe(out, body, since, until) or None
            out["d"] += r.json().get("d") or []
            s = e + dt.timedelta(days=1)
    except (requests.RequestException, ValueError) as ex:
        log(f"  {site}: {str(ex)[:100]}")
        return None
    return parse_escribe(out, body, since, until)


BOARDDOCS_UA = "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/124 Safari/537.36"


def bd_headers(body):
    # BoardDocs answers a blank page to the full Chrome user agent string, so it gets a plain one.
    return {"Referer": body["index"], "X-Requested-With": "XMLHttpRequest", "Origin": "https://go.boarddocs.com",
            "User-Agent": BOARDDOCS_UA}


def parse_boarddocs_items(text):
    """(unique id, 'order title') for each agenda item of a BoardDocs BD-GetAgenda answer."""
    out = []
    for m in re.finditer(r'<li\b[^>]*\bunique="([^"]+)"[^>]*>(.*?)</li>', text or "", re.S):
        order = re.search(r'class="order">(.*?)</span>', m.group(2), re.S)
        title = re.search(r'class="title">(.*?)</span>', m.group(2), re.S)
        out.append((m.group(1), clean_ws(f"{text_of(order.group(1)) if order else ''} {text_of(title.group(1)) if title else ''}")))
    return out


def parse_boarddocs_files(text, body):
    """(address, name) for each public file of an agenda item; the href carries the file's path on go.boarddocs.com."""
    out = []
    for tag, label in re.findall(r'(<a\b[^>]*class="public-file"[^>]*>)(.*?)</a>', text or "", re.S):
        h = re.search(r'href="([^"]+)"', tag)
        if h:
            out.append(("https://go.boarddocs.com" + html.unescape(h.group(1)), text_of(label)))
    return out


def list_boarddocs(net, body, since, until):
    site, cid = body["site"], body["committee"]
    s = net.s
    try:
        s.get(site + "/Public", timeout=60, headers={"User-Agent": BOARDDOCS_UA})
        r = s.post(site + "/BD-GetMeetingsList?open", data={"current_committee_id": cid}, headers=bd_headers(body), timeout=90)
        meetings = r.json() if r.status_code == 200 else None
    except (requests.RequestException, ValueError) as e:
        log(f"  {site}: {str(e)[:100]}")
        meetings = None
    if meetings is None:
        report_failure(site, "000", "local records listing failed")
        return None
    docs = []
    for m in meetings:
        nd = str(m.get("numberdate") or "")
        date = f"{nd[:4]}-{nd[4:6]}-{nd[6:]}" if len(nd) == 8 else ""
        if not date or not since <= date <= until:
            continue
        try:
            a = s.post(site + "/BD-GetAgenda?open", data={"id": m["unique"], "current_committee_id": cid}, headers=bd_headers(body), timeout=90)
        except requests.RequestException:
            continue
        items = parse_boarddocs_items(a.text)
        d = doc(body, f"{body['index']}#meeting-{m['unique']}", f"{m.get('name', '')} agenda items", date, "agenda")
        d["text"] = f"{m.get('name', '')}, {date}.\n" + "\n".join(t for _, t in items)
        docs.append(d)
        for uid, title in items:
            if not INTEREST.search(title) and not any(re.search(p, title, re.I) for p in LEADS.values()):
                continue
            try:
                f = s.post(site + "/BD-GetPublicFiles?open", data={"id": uid, "current_committee_id": cid}, headers=bd_headers(body), timeout=90)
            except requests.RequestException:
                continue
            for url, label in parse_boarddocs_files(f.text, body):
                docs.append(doc(body, url, f"{m.get('name', '')} {label}", date, "packet", item=title))
        time.sleep(0.2)
    return docs


def energov_headers(tenant):
    return {"User-Agent": CHROME_UA, "Content-Type": "application/json;charset=UTF-8", "tenantId": "1", "tenantName": tenant,
            "Tyler-TenantUrl": tenant, "Tyler-Tenant-Culture": "en-US"}


def energov_text(e):
    parts = [e.get("CaseNumber"), e.get("CaseType"), e.get("CaseStatus"), e.get("ProjectName"), e.get("Description"),
             f"Address {e['AddressDisplay']}" if e.get("AddressDisplay") else "",
             f"Applied {str(e['ApplyDate'])[:10]}" if e.get("ApplyDate") else "",
             f"Started {str(e['StartDate'])[:10]}" if e.get("StartDate") else ""]
    return ". ".join(clean_ws(str(p)) for p in parts if p)


def parse_energov(data, body, term, module):
    """Rows of an EnerGov search answer ({'Result': {'EntityResults': [...]}}) as portal records. A row is
    kept only when its own text holds the term, because the portal's keyword match is loose."""
    docs = []
    for e in ((data or {}).get("Result") or {}).get("EntityResults") or []:
        text = energov_text(e)
        if term.lower() not in text.lower():
            continue
        kind = "project" if module == 11 else "plan" if module == 3 else "permit"
        d = doc(body, f"{body['site']}/#/{kind}/{e.get('CaseId')}", f"{e.get('CaseNumber')} {e.get('ProjectName') or e.get('CaseType') or ''}",
                str(e.get("ApplyDate") or e.get("StartDate") or "")[:10], "portal record", item=f"search: {term}")
        d["text"], d["keep"] = text, True
        docs.append(d)
    return docs


def energov_request(crit, term, module):
    """The search body the portal's form sends: the keyword, the module, and for a module with its own criteria
    (Permit 2, Plan 3, Project 11) that block's paging and sort, with every type, workclass and status id "none"
    (null ids make the Permit and Plan searches fail with HTTP 500)."""
    c = dict(crit, Keyword=term, SearchModule=module, FilterModule=module, PageNumber=1, PageSize=50, SortBy="relevance", SortAscending=False)
    key = {2: "PermitCriteria", 3: "PlanCriteria", 11: "ProjectCriteria"}.get(module)
    if key:
        k = c[key] = dict(c.get(key) or {}, PageNumber=1, PageSize=50, SortBy="relevance", SortAscending=False)
        for n in list(k):
            if n.endswith(("TypeId", "WorkclassId", "StatusId")):
                k[n] = "none"
    return c


def list_energov(net, body, since, until, terms=()):
    base, h, docs, seen, failed, reached = body["site"], energov_headers(body["tenant"]), [], set(), set(), 0
    for module in body["modules"]:
        try:
            r = net.s.get(base + "/api/energov/search/criteria", headers=h, timeout=60)
            crit = r.json()["Result"] if r.status_code == 200 else None
        except (requests.RequestException, ValueError, KeyError):
            crit = None
        if crit is None:
            continue
        for term in terms:
            c = energov_request(crit, term, module)
            try:
                r = net.s.post(base + "/api/energov/search/search", data=json.dumps(c), headers=h, timeout=90)
            except requests.RequestException:
                continue
            if r.status_code != 200:
                failed.add(f"module {module} HTTP {r.status_code}")
                break    # that module's search is down (Fauquier's plan module answers 500): skip its terms
            reached += 1
            for d in parse_energov(r.json(), body, term, module):
                if d["url"] not in seen:
                    seen.add(d["url"])
                    docs.append(d)
            time.sleep(0.2)
    body["note"] = ("; ".join(sorted(failed)) + " (search call refused)") if failed else ""
    return docs if reached else None


def asp_fields(page):
    """Hidden and text inputs of an ASP.NET page, for a postback (submit, button, image, checkbox and radio left out)."""
    f = {}
    for m in re.finditer(r"<input\b[^>]*>", page or ""):
        tag = m.group(0)
        n = re.search(r'name="([^"]*)"', tag)
        if not n:
            continue
        ty = re.search(r'type="([^"]*)"', tag)
        if (ty.group(1).lower() if ty else "text") in ("submit", "button", "image", "checkbox", "radio"):
            continue
        v = re.search(r'value="([^"]*)"', tag)
        f[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return f


def parse_accela(text, body, term, module):
    """Result rows of an Accela Citizen Access project-name search (ACA_TabRow rows); a search that matches
    one record jumps straight to its CapDetail page, which is read as one row."""
    docs = []
    rows = [text_of(r) for cls, r in re.findall(r"<tr[^>]*class=\"([^\"]*ACA_TabRow[^\"]*)\"[^>]*>(.*?)</tr>", text or "", re.S)
            if "ACA_TabRow_Header" not in cls and "ACA_TabRow_Pager" not in cls]
    if not rows and re.search(r"CapDetail|Record Status|Project Description", text or ""):
        title = re.search(r"<title>(.*?)</title>", text, re.S)
        rows = [clean_ws(text_of(title.group(1)) if title else "") + " " + clean_ws(text_of(re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", text)))[:600]]
    for row in rows:
        if not row.strip():
            continue
        d = doc(body, f"{body['base']}/Cap/CapHome.aspx?module={module}", row[:120], date_of(row[:30]), "portal record", item=f"search: {term}")
        d["text"], d["keep"] = row, True
        docs.append(d)
    return docs


def accela_next_page(text, number):
    """The postback target of page `number` in an Accela result grid's pager (a link whose text is that number), or ''."""
    for m in re.finditer(r"<a\b[^>]*__doPostBack\((?:&#39;|')([^'&]*gdvPermitList[^'&]*)(?:&#39;|')[^>]*>(.*?)</a>", text or "", re.S):
        if text_of(m.group(2)) == str(number) and "ctl01" not in m.group(1):
            return html.unescape(m.group(1))
    return ""


def list_accela(net, body, since, until, terms=()):
    docs, seen, reached = [], set(), 0
    origin = "https://aca-prod.accela.com"
    for module in body["modules"]:
        url = f"{body['base']}/Cap/CapHome.aspx?module={module}&TabName={module}"
        for term in terms:
            r = None
            for attempt in range(3):   # a refused or slow answer is retried; Chesapeake once failed every search in a long run
                try:
                    page = net.s.get(url, timeout=60).text
                    f = asp_fields(page)
                    f.update({"__EVENTTARGET": "ctl00$PlaceHolderMain$btnNewSearch", "__EVENTARGUMENT": "",
                              "ctl00$PlaceHolderMain$generalSearchForm$txtGSProjectName": term})
                    r = net.s.post(url, data=f, headers={"Referer": url, "Origin": origin}, timeout=90)   # without both headers the site answers a CSRF error
                except requests.RequestException as e:
                    log(f"  {url}: {str(e)[:80]}")
                    r = None
                if r is not None and r.status_code == 200 and "cross-site request forgery" not in r.text.lower():
                    break
                time.sleep(3 * (attempt + 1))
                net.s.cookies.clear()
            if r is None or r.status_code != 200 or "cross-site request forgery" in r.text.lower():
                log(f"  {body['id']} {module} '{term}': search refused")
                break
            reached += 1
            for page_no in range(2, 60):   # the grid shows 10 rows a page: click through every page
                for d in parse_accela(r.text, body, term, module):
                    if d["text"] not in seen:
                        seen.add(d["text"])
                        docs.append(d)
                target = accela_next_page(r.text, page_no)
                if not target:
                    break
                try:
                    f = asp_fields(r.text)
                    f.update({"__EVENTTARGET": target, "__EVENTARGUMENT": ""})
                    r = net.s.post(url, data=f, headers={"Referer": url, "Origin": origin}, timeout=90)
                except requests.RequestException:
                    break
                if r.status_code != 200:
                    break
                time.sleep(0.3)
            else:
                body["note"] = "more than 59 result pages for some search"
            time.sleep(0.3)
    return docs if reached else None


def parse_etrakit(text, body, term):
    docs = []
    for row in re.findall(r'<tr[^>]*class="rg(?:Alt)?Row"[^>]*>(.*?)</tr>', text or "", re.S):
        cells = [text_of(c) for attrs, c in re.findall(r"<td([^>]*)>(.*?)</td>", row, re.S) if "display:none" not in attrs.replace(" ", "")]
        cells = [c for c in cells if c]
        if not cells:
            continue
        line = " | ".join(cells)
        d = doc(body, f"{body['base']}/Search/project.aspx", f"{cells[0]} {cells[1] if len(cells) > 1 else ''}", "", "portal record", item=f"search: {term}")
        d["text"], d["keep"] = line, True
        docs.append(d)
    return docs


def list_etrakit(net, body, since, until, terms=()):
    base, docs, seen, reached, capped = body["base"], [], set(), 0, []
    url = base + "/Search/project.aspx"
    origin = "https://" + urllib.parse.urlsplit(base).netloc
    for term in terms:
        try:
            f = asp_fields(net.s.get(url, timeout=60).text)
            f.update({"__EVENTTARGET": "ctl00$cplMain$btnSearch", "__EVENTARGUMENT": "", "ctl00$cplMain$ddSearchBy": "Project_Main.PROJECT_NAME",
                      "ctl00$cplMain$ddSearchOper": "CONTAINS", "ctl00$cplMain$txtSearchString": term, "ctl00$cplMain$activeTab": "0"})
            r = net.s.post(url, data=f, headers={"Referer": url, "Origin": origin}, timeout=90)
        except requests.RequestException:
            break
        if r.status_code != 200:
            break
        reached += 1
        for _ in range(60):   # 20 rows a page: ask the grid for its next page until it says it is on the last
            got = parse_etrakit(r.text, body, term)
            fresh = [d for d in got if d["text"] not in seen]
            for d in fresh:
                seen.add(d["text"])
                docs.append(d)
            pg = re.search(r"page (\d+) of (\d+)", r.text)
            if not fresh or not pg or int(pg.group(1)) >= int(pg.group(2)):
                break
            try:
                f = asp_fields(r.text)
                f.update({"__EVENTTARGET": "ctl00$cplMain$rgSearchRslts", "__EVENTARGUMENT": "FireCommand:ctl00$cplMain$rgSearchRslts$ctl00;Page;Next",
                          "ctl00$cplMain$activeTab": "0"})
                r = net.s.post(url, data=f, headers={"Referer": url, "Origin": origin}, timeout=90)
            except requests.RequestException:
                break
            if r.status_code != 200:
                break
            time.sleep(0.3)
        else:
            capped.append(term)
        time.sleep(0.3)
    body["note"] = ("stopped at 60 pages for: " + ", ".join(capped)) if capped else ""
    return docs if reached else None


def list_agendacenter_va(net, body, since, until, terms=(), terms_only=False):
    """The date-range listing (every file) plus a quoted-phrase search per term. The search is an OR of its
    words, so a hit is only a reason to read the file."""
    s, u = dt.date.fromisoformat(since), dt.date.fromisoformat(until)
    docs, seen, hits = [], set(), set()
    rng = f"&startDate={s:%m/%d/%Y}&endDate={u:%m/%d/%Y}&dateRange=&dateSelector="
    reached = 0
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


LISTERS = {"municode": list_municode, "legistar": list_legistar_richmond, "civicclerk": list_civicclerk, "agendacenter": list_agendacenter_va,
           "pages": list_pages, "granicus": list_granicus_va, "escribe": list_escribe, "boarddocs": list_boarddocs,
           "energov": list_energov, "accela": list_accela, "etrakit": list_etrakit}
PORTALS = {"energov", "accela", "etrakit"}


# ------------------------------------------------------------------- main ---

def merge_previous(path, bodies, records, wanted):
    """Keep every body (and its records) from an earlier run except the ones just re-run, in BODIES order, so a
    partial `--only` run never wipes the rest. With no earlier file the new results stand alone."""
    path = Path(path)
    if not path.exists():
        return bodies, records
    old = json.loads(path.read_text())
    new_ids = {b["id"] for b in bodies}
    kept = [b for b in old.get("bodies", []) if b["id"] not in new_ids]
    merged = {b["id"]: b for b in kept + bodies}
    order = {b["id"]: i for i, b in enumerate(BODIES)}
    out_bodies = sorted(merged.values(), key=lambda b: order.get(b["id"], len(order)))
    out_records = [r for r in old.get("records", []) if r["body"] not in new_ids] + records
    return out_bodies, out_records


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--only", "--bodies", dest="only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", "--out", dest="batch", default=str(OUT), help="output directory (default batches/us-va/harvest)")
    ap.add_argument("--limit", "--max-docs", dest="limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=60)
    ap.add_argument("--dry-run", "--list-only", dest="dry", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true", help="skip OCR of scanned documents")
    ap.add_argument("--all-boards", action="store_true", help="ignore each body's `boards` filter")
    ap.add_argument("--terms-only", action="store_true", help="AgendaCenter: read only the files the term searches hit")
    ap.add_argument("--max-terms", type=int, default=0, help="use only the first N search terms (0: all)")
    a = ap.parse_args()
    tag_batch("us-va")
    until = dt.date.today().isoformat()
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    terms = LEAD_TERMS + GENERIC_TERMS
    portal_terms = LEAD_TERMS + build_terms(plants) + ["data center", "generator", "turbine", "power plant", "energy center", "natural gas"]
    if a.max_terms:
        terms, portal_terms = terms[:a.max_terms], portal_terms[:a.max_terms]
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-va") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        if b["reader"] in PORTALS:
            docs = LISTERS[b["reader"]](net, b, a.since, until, terms=portal_terms)
        elif b["reader"] == "agendacenter":
            docs = LISTERS[b["reader"]](net, b, a.since, until, terms=terms, terms_only=a.terms_only)
        else:
            docs = LISTERS[b["reader"]](net, b, a.since, until)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b.get("index") or b.get("site") or b.get("api") or b.get("base") or b["pages"][0]
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)" + (f"; {b['note']}" if b.get("note") else ""))
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        if b.get("boards") and b["reader"] not in ("granicus", "escribe") and not a.all_boards:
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
                if d.pop("keep", False) and not d["sentences"]:
                    d["sentences"] = [clean_ws(text)[:400]]
                if d["sentences"]:
                    records.append(d)
            time.sleep(0.2)
        for d in docs:
            d.pop("text", None)
        info.update(listed=len(docs), read=n_read, ocr=n_ocr,
                    state=(f"{len(docs)} {'records' if b['reader'] in PORTALS else 'documents'} listed since {a.since}"
                           + ("" if a.dry else f", {n_read} read" + (f" ({n_ocr} by OCR)" if n_ocr else ""))
                           + (f", newest {len(todo)} only" if a.limit and len(docs) > len(todo) else "")
                           + ("; no dated documents found on the index, check the address" if not docs else "")
                           + (f"; {b['note']}" if b.get("note") else "")))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}; {sum(1 for r in records if r['body'] == b['id'])} with findings")
    out = Path(a.batch)
    if "/" not in a.batch and not out.exists():   # a scope tag such as "us-va", like the other harvesters
        out = REPO / "batches" / a.batch / "harvest"
    if wanted:   # an --only run replaces just its bodies in the output already there
        bodies, records = merge_previous(out / "local_records.json", bodies, records, wanted)
    write_outputs(out, plants, bodies, records, a.since, until)
    log(f"{len(records)} records with findings; outputs in {out}")


if __name__ == "__main__":
    main()
