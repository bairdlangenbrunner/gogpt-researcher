"""
Duke Energy readers that serve both Carolinas scopes. Duke Energy Carolinas and Duke Energy Progress plan as one Carolinas system and
file one Carolinas Resource Plan (CRP) with the North Carolina Utilities Commission and a South Carolina version with the South Carolina
Public Service Commission. A South Carolina scope (scopes/us-sc) imports this module the way scopes/us-nc/harvest_psc.py imports
scopes/us-nj/njde_lib.py:

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nc"))
    import duke_lib

What is here (probed 2026-12-10):
  - CRP_PAGE and crp_documents(): the plan page https://www.duke-energy.com/our-company/about-us/irp-carolinas/2025-crp lists the executive
    summary, four chapters, thirteen appendices (A to M), an attachment and the stakeholder meeting files as PDFs, all open to plain curl.
  - NC_DOCKETS: the NCUC docket numbers for Duke's plans and large load cases (E-100 Sub 207 is the 2025 Biennial CPIRP, the plan itself).
  - LBNL_ENTITY: Duke's queue is one entity ("Duke") in the Berkeley Lab Queued Up file, North Carolina and South Carolina together; Duke's own OASIS
    (oasis.oati.com/DUK) answers a 455 byte stub, so pull_queues.py reads the file.
  - OWNERS: the owner names the GEM export uses for the Duke operating companies.

Nothing here is cited; the addresses it returns are the addresses a note may cite.
"""
from __future__ import annotations

import re
from urllib.parse import urljoin

CRP_PAGE = "https://www.duke-energy.com/our-company/about-us/irp-carolinas/2025-crp"
IRP_PAGE = "https://www.duke-energy.com/our-company/about-us/irp-carolinas"
SC_IRP_UPDATE = "https://www.duke-energy.com/-/media/pdfs/our-company/2025-sc-irp-update.pdf"
NC_DOCKETS = {
    "E-100 Sub 207": "2025 Biennial Carolinas Resource Plan and Carolinas Plan stakeholder process (filed 2025-10-15 per the Duke page; docket opened 2025-01-16)",
    "E-100 Sub 190": "2023 Biennial CPIRP (order issued in 2024)",
    "E-100 Sub 179": "2021 Carbon Plan",
    "E-100 Sub 208": "Large Load Additions (data centers)",
    "E-100 Sub 205": "Carolinas Transmission Planning Collaborative Process",
}
LBNL_ENTITY = "Duke"
OWNERS = ("Duke Energy Carolinas LLC", "Duke Energy Progress LLC", "Duke Energy Corp")

_KIND = re.compile(r"executive summary|chapter \d|appendix [a-m]|attachment|fact sheet|notice of public hearings|meeting|south carolina irp", re.I)


def pdf_links(html, base=CRP_PAGE):
    """Every PDF link on a Duke plan page as {label, url} (the ?rev= part kept: it is the address the page gives)."""
    out, seen = [], set()
    for href, label in re.findall(r'href="([^"]+\.pdf[^"]*)"[^>]*>(.*?)</a>', html or "", re.S | re.I):
        url = urljoin(base, href.replace("&amp;", "&"))
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label)).replace("&ndash;", "-").replace("&amp;", "&").strip()
        if url not in seen:
            seen.add(url)
            out.append({"label": text, "url": url})
    return out


def crp_documents(get, page=CRP_PAGE):
    """The plan's own documents (summary, chapters, appendices, attachments) from the live page. `get` is harvest_lib.get."""
    p = get(page, timeout=180)
    if p.status != "200":
        return []
    return [x for x in pdf_links(p.text, page) if _KIND.search(x["label"]) and "carolinas-resource-plan" in x["url"]]
