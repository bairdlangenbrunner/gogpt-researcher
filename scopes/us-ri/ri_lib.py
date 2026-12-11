"""
Rhode Island readers shared by scopes/us-ri/harvest_permits.py, harvest_psc.py and harvest_local.py (Stage A, 2026-12-10).

The generic New England code (plant list, name matching, PDF cache, ECHO, Agenda Center, the three shared output files) lives in
scopes/us-ct/ne_lib.py; this module holds only what is particular to Rhode Island pages:

  DEM Office of Air Resources (dem.ri.gov, a Drupal site behind Cloudflare that opens through fetch.py's browser-fingerprint step):
    parse_operating_permits  the Operating Permits table (facility, permit number, dates, type, PDF)
    parse_precon_index       the year pages of minor and major source approvals through 2016
    parse_precon_year        one year page (company, town, approval number, date, description, PDF)
    parse_major_list         the Major Source Permit Listing PDF text
    parse_oar_notices        the "Public Notices" block on the Office of Air Resources page
  ePlover (eplover.dem.ri.gov, the public site search): parse_plover_results, parse_plover_facility
  Public Utilities Commission and Energy Facility Siting Board (ripuc.ri.gov): parse_puc_docket_list, parse_efsb_list, parse_efsb_docket
  Providence City Council (Legistar web API): legistar_events

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import html as htmllib
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import clean, clean_ws  # noqa: E402

NE = load_scope_module("us-ct", "ne_lib")
DEM = "https://dem.ri.gov"
PUC = "https://ripuc.ri.gov"
PLOVER = "https://eplover.dem.ri.gov/ploverpublic/"
LEGISTAR = "https://webapi.legistar.com/v1/providenceri"


def txt(s):
    return clean_ws(clean(htmllib.unescape(s or "")))


def abs_url(base, href):
    return urljoin(base, htmllib.unescape(href))


# ------------------------------------------------------------------ DEM ---

def parse_operating_permits(page, base=DEM):
    """The Operating Permits table -> [{name, number, issued, renewed, revised, type, url, issued_note}]. A row with no link is a permit not yet issued."""
    out = []
    for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(cells) < 2:
            continue
        first = cells[0]
        link = re.search(r'<a [^>]*href="([^"]+)"', first)
        text = txt(re.sub(r"<br\s*/?>", " | ", first))
        name = txt(re.search(r"<strong>(.*?)</strong>", first, re.S).group(1)) if re.search(r"<strong>", first) else text.split("|")[0].strip()
        part = re.search(r"</strong>\s*(?:</a>)?\s*(\([^)<]*\))", first)
        if part:
            name += " " + part.group(1)
        num = re.search(r"Permit No\.\s*([A-Za-z0-9()\-]+)", text)
        if not num:
            continue
        d = {}
        for key, label in (("issued", "Issued"), ("renewed", "Renewed"), ("revised", "Last Revised")):
            m = re.search(label + r"\s+([A-Z][a-z]+\s+\d{1,2},\s+\d{4})", text)
            d[key] = NE.date_us(m.group(1)) if m else ""
        out.append({"name": name, "number": num.group(1), **d, "type": txt(cells[1]), "url": abs_url(base, link.group(1)) if link else "",
                    "issued_note": "Permit not yet issued" if "not yet issued" in text else ""})
    return out


def parse_precon_index(page, base=DEM):
    """The preconstruction permits page -> {"major_list": url, "years": {year: url}, "numerical": url, "alphabetical": url}."""
    major = re.search(r'<a href="([^"]*mjrlist[^"]*)"', page)
    years = {int(y): abs_url(base, u) for u, y in re.findall(r'<a href="([^"]*preperms-(\d{4})\.php)"', page)}
    return {"major_list": abs_url(base, major.group(1)) if major else "", "years": years}


def parse_precon_year(page, base=DEM):
    """One year page -> [{company, town, approval, issued, description, url}]."""
    out = []
    for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(cells) < 2:
            continue
        link = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', cells[0], re.S)
        parts = [p for p in (txt(x) for x in re.split(r"<br\s*/?>", cells[0])) if p]
        company = txt(link.group(2)) if link else (parts[0] if parts else "")
        rest = [p for p in parts if p != company and not p.startswith(company)]
        town = next((p for p in rest if not re.match(r"(Approval|Issued|Permit)", p)), "")
        appr = next((re.sub(r"^Approval Nos?\.?\s*", "", p) for p in rest if p.startswith("Approval")), "")
        iss = next((p for p in rest if p.startswith("Issued")), "")
        m = re.search(r"(\d{1,2}/\d{1,2}/\d{2,4})", iss)
        out.append({"company": company, "town": town, "approval": appr, "issued": NE.date_us(m.group(1)) if m else "",
                    "description": txt(cells[1]), "url": abs_url(base, link.group(1)) if link else ""})
    return out


MAJOR_NUMBER = re.compile(r"(RI-PSD-\d+|\d{3}-\d{3}-RI\d+|RI-NSR-\d+)\s+(\d+/\d+/\d{4})")


def parse_major_list(text):
    """The Major Source Permit Listing PDF text (pdftotext -layout) -> [{company, number, issued, description}]. Each approval spans three lines:
    a long company name wraps onto the lines above and below the number line, and so does the description, so both are read by column
    (the company is left of 'Approval No.', the description starts at 'Permit Description') from the number line and its two neighbors."""
    lines = text.splitlines()
    hdr = next((ln for ln in lines if "Approval No." in ln), "")
    c_num = hdr.find("Approval No.") if hdr else 31
    c_desc = hdr.find("Permit Description") - 8 if hdr else 77
    cell = lambda ln, lo, hi: ln[lo:hi].strip() if len(ln) > lo else ""  # noqa: E731
    out = []
    for i, ln in enumerate(lines):
        m = MAJOR_NUMBER.search(ln)
        if not m:
            continue
        near = [lines[j] for j in (i - 1, i, i + 1) if 0 <= j < len(lines)]
        company = cell(ln, 0, c_num - 1)
        if not company:
            company = " ".join(x for x in (cell(lines[i - 1], 0, c_num - 1) if i else "", cell(lines[i + 1], 0, c_num - 1) if i + 1 < len(lines) else "")
                               if x and not MAJOR_NUMBER.search(x))
        desc = " ".join(d for d in (cell(x, c_desc, 999) for x in near if not (x is not ln and MAJOR_NUMBER.search(x))) if d)
        out.append({"company": clean_ws(company), "number": m.group(1), "issued": NE.date_us(m.group(2)), "description": clean_ws(desc)})
    return out


def parse_oar_notices(page, base=DEM):
    """The 'Public Notices' block of the Office of Air Resources page -> [{title, url, posted}]. The posted month comes from the /files/YYYY-MM/ path."""
    i = page.find("Public Notices</h2>")
    block = page[i: page.find("</ul>", i)] if i >= 0 else ""
    out = []
    for u, t in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', block, re.S):
        m = re.search(r"/files/(\d{4})-(\d{2})/", u)
        out.append({"title": txt(t), "url": abs_url(base, u), "posted": f"{m.group(1)}-{m.group(2)}" if m else ""})
    return out


def parse_events(page, base=DEM):
    """The DEM events list -> [{title, url}] of hearings and public meetings."""
    out, seen = [], set()
    for u, t in re.findall(r'<a [^>]*href="(/events/[^"#?]+)"[^>]*>(.*?)</a>', page, re.S):
        if u not in seen and txt(t):
            seen.add(u)
            out.append({"title": txt(t), "url": abs_url(base, u)})
    return out


# --------------------------------------------------------------- ePlover ---

def parse_plover_results(page):
    """A search result page -> [{id, name, street, city}]."""
    out = []
    for m in re.finditer(r"<a href='FacilityInfo\.aspx\?ploverid=(\d+)'>(.*?)</a>", page, re.S):
        body = m.group(2)
        g = lambda c: txt(re.search(r'class="%s">(.*?)</div>' % c, body, re.S).group(1)) if re.search(r'class="%s">' % c, body) else ""  # noqa: E731
        out.append({"id": m.group(1), "name": g("name"), "street": g("street"), "city": g("municipality")})
    return out


def parse_plover_facility(page):
    """A FacilityInfo page -> {"programs": [{program, project, status, permit, text}], "text": ...}. Only the air programs are kept."""
    body = txt(re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S))
    progs = []
    for m in re.finditer(r"(Emissions Inventory|Pre-Construction|Stage II|Air Pollution)[^.]*?Program, Office of ([A-Za-z ]+)\.\s*Project ID:\s*([A-Za-z0-9\- ]+?)\s+(?=Status:|\d{4}|Permit|Underground|Pre-Construction|Emissions|$)(.*?)(?=(?:Emissions Inventory|Pre-Construction|Stage II|Air Pollution|Underground|Site Remediation|Hazardous|Freshwater|Water Pollution|Medical|Dam)\s*(?:Program|,)|$)", body):
        rest = m.group(4)
        st = re.search(r"Status:\s*([A-Za-z ]+?)(?:\s+Permit number|\s*$|\s+[A-Z][a-z]+ [A-Z])", rest)
        pn = re.search(r"Permit number:\s*([A-Z0-9\-]+(?: [A-Z0-9\-]+(?![A-Za-z]))*)", rest)
        progs.append({"program": m.group(1), "project": m.group(3).strip(), "status": st.group(1).strip() if st else "", "permit": pn.group(1).strip() if pn else ""})
    name = re.search(r"Facility:\s*(.*?)\s+Address:", body)
    addr = re.search(r"Address:\s*(.*?)\s+View on Google Map", body)
    return {"name": name.group(1) if name else "", "address": addr.group(1) if addr else "", "programs": progs}


# ------------------------------------------------- PUC and siting board ---

def parse_puc_docket_list(page):
    """The Commission docket menu -> [{docket, party, title, url, year}], newest first as listed. Dockets before 2020 have a plain number."""
    out = []
    for m in re.finditer(r'<tr>\s*<td><a href="(/Docket-([^"]+))">([^<]+)</a></td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>', page, re.S):
        href, _slug, number, party, title = m.groups()
        yr = re.match(r"(\d{2})-", number)
        out.append({"docket": f"RIPUC {txt(number)}", "number": txt(number), "utility": txt(party), "title": txt(title),
                    "url": PUC + href, "year": 2000 + int(yr.group(1)) if yr else 0})
    return out


def parse_efsb_list(page):
    """The Energy Facility Siting Board page -> [{docket, number, title, status, url}]. Newer dockets are rows of the table; older ones are links in the page."""
    out, seen = [], set()
    for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        link = re.search(r'<a href="([^"]+)"[^>]*>\s*(SB[- ]?\d{4}-\d+)', cells[0], re.S) if cells else None
        if link and len(cells) >= 2:
            num = re.sub(r"SB[ ]?", "SB-", txt(link.group(2))).replace("SB--", "SB-")
            seen.add(num)
            out.append({"docket": f"EFSB {num}", "number": num, "title": txt(cells[1]), "status": txt(cells[2]) if len(cells) > 2 else "",
                        "url": abs_url(PUC, link.group(1))})
    for u, n in re.findall(r'<a href="([^"]+)"[^>]*>\s*(SB[- ]?\d{4}-\d+)\s*</a>', page):
        num = re.sub(r"SB[ -]*", "SB-", n)
        if num not in seen:
            seen.add(num)
            out.append({"docket": f"EFSB {num}", "number": num, "title": "", "status": "", "url": abs_url(PUC, u)})
    return out


def parse_efsb_docket(page, base=PUC):
    """One docket page -> {"title", "documents": [{label, url}]}. The title is the first paragraph after the docket number."""
    art = re.search(r"<article.*?</article>", page, re.S)
    body = art.group(0) if art else page
    h = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    paras = [txt(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)]
    paras = [p for p in paras if len(p) > 30]
    docs, seen = [], set()
    for u, t in re.findall(r'<a [^>]*href="([^"]+\.pdf[^"]*)"[^>]*>(.*?)</a>', body, re.S | re.I):
        u = abs_url(base, u)
        if u not in seen:
            seen.add(u)
            docs.append({"label": txt(t)[:160] or u.rsplit("/", 1)[-1], "url": u})
    return {"heading": txt(h.group(1)) if h else "", "title": paras[0] if paras else "", "documents": docs}


# --------------------------------------------------------------- Legistar ---

def legistar_events(rows, since, body_rx=r"council|zoning|plan|ordinance|finance|economic|environment"):
    """Legistar web API event rows -> meetings in the shape ne_lib.scan_meetings reads: {date, title, body, files, page}."""
    out = []
    for r in rows:
        date = (r.get("EventDate") or "")[:10]
        if date < since or not re.search(body_rx, r.get("EventBodyName") or "", re.I):
            continue
        files = [f for f in (r.get("EventAgendaFile"), r.get("EventMinutesFile")) if f]
        if files:
            out.append({"date": date, "title": f"{r.get('EventBodyName')} {date}", "body": r.get("EventBodyName") or "", "files": files,
                        "page": r.get("EventInSiteURL") or ""})
    return sorted(out, key=lambda x: x["date"], reverse=True)
