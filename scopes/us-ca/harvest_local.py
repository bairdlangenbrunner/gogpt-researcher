"""
Harvest California local planning records and state environmental review notices before a research sweep.

Data center backup fleets and new gas plants reach city and county agendas, staff reports and environmental review long before an
air permit is public. Probed 2026-12-08, no sign-in anywhere.

  1. Legistar web API (webapi.legistar.com/v1/<client>/matters, open JSON). One call per client lists every matter since the start
     date whose title or name carries a power or data center term or a GEM plant or lead name; /matters/<id>/attachments lists the
     staff reports and packets, which are read in full (PDF text). Clients that answered on 2026-12-08: San Jose, Santa Clara,
     Hayward, Mountain View, Stockton, Newark, San Leandro, Oakland, Long Beach, San Francisco, Sacramento. The API answers 403
     for a client name that does not exist, so a city that is not listed here is another platform (see coverage.json).
  2. CEQAnet (ceqanet.lci.ca.gov/Search, the State Clearinghouse database). Every environmental review notice a city, county or
     agency files: notices of preparation, draft and final reports, mitigated negative declarations, notices of determination.
     The search filters by development type and date and shows 100 rows at most, so each month is its own call. Power, Industrial,
     Commercial and Other types are read, and each row is kept when its title names a plant, a generator, a turbine, a data center or
     a GEM plant or lead. Each notice page (/<SCH number>) links the documents.

Cities on other platforms (Gilroy, Milpitas, Sunnyvale, Fremont, Vernon, Pittsburg, Los Angeles, Imperial County, Kern County, Monterey
County and the rest) are listed in coverage.json and read by hand, or through CEQAnet.

Output in scopes/us-ca/work/local/: _legistar.md, _ceqa.md, docs/<client>/<matter>_<file>.txt (read attachments).
batches/us-ca/harvest/local_records.md and local_records.json. The json carries the shared shape build_state_brief.py --harvest reads
(bodies, records with body, date, kind, title, url, named, leads and sentences, by_plant) beside the raw "legistar" and "ceqa" lists.

    python scopes/us-ca/harvest_local.py --batch batches/us-ca                          # everything
    python scopes/us-ca/harvest_local.py --client santaclara --since 2026-06-01 --limit 2
    python scopes/us-ca/harvest_local.py --no-ceqa --no-docs
    python scopes/us-ca/harvest_local.py --match-only --batch batches/us-ca             # rebuild the shared shape from the saved json and texts, no network
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ca_common as cc  # noqa: E402
from ca_common import REPO, WORK, clean_ws, iso_date, save_text  # noqa: E402
from harvest_lib import DOCKET_MAKER, DOCKET_SIZE, clean, get, pick, report_failure, sentences  # noqa: E402

LOCAL = WORK / "local"
API = "https://webapi.legistar.com/v1"
CEQA = "https://ceqanet.lci.ca.gov"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CLIENTS = {"sanjose": "City of San Jose", "santaclara": "City of Santa Clara", "hayward": "City of Hayward", "mountainview": "City of Mountain View",
           "stockton": "City of Stockton", "newark": "City of Newark", "sanleandro": "City of San Leandro", "oakland": "City of Oakland",
           "longbeach": "City of Long Beach", "sfgov": "City and County of San Francisco", "sacramento": "Sacramento (check which body)"}
TERMS = ["data center", "data centre", "backup generat", "emergency generat", "standby generat", "generator", "turbine", "power plant", "energy center",
         "cogeneration", "natural gas", "peaker", "microgrid", "fuel cell", "behind-the-meter", "substation", "battery energy storage"]
TITLE_KEEP = re.compile(r"data cent|generat|turbine|power plant|energy (center|facility|project)|cogeneration|natural gas|peaker|microgrid|fuel cell|"
                        r"backup|standby|electric|power", re.I)
CEQA_TYPES = ["Power", "Industrial", "Commercial", "Other"]
READ_FIRST = re.compile(r"staff report|agenda|packet|memo|initial study|mitigated|environmental|air quality|resolution|ordinance|agreement|permit", re.I)


class Net:
    def __init__(self):
        self.calls = 0
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA

    def json(self, url, params=None):
        self.calls += 1
        for i in range(3):
            try:
                r = self.s.get(url, params=params, timeout=90)
                if r.status_code == 200:
                    return r.json()
                if r.status_code in (400, 403, 404):
                    report_failure(r.url, r.status_code, "Legistar client or filter")
                    return None
            except (requests.RequestException, ValueError):
                pass
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "harvest_local request failed")
        return None

    def page(self, url):
        self.calls += 1
        p = get(url)
        if p.status != "200":
            report_failure(url, p.status)
            return None
        return p


def odata_filter(since, terms):
    """The OData filter for matters introduced since a date whose title or name contains any term."""
    ors = " or ".join(f"substringof('{t.replace(chr(39), chr(39) * 2)}',MatterTitle) eq true or substringof('{t.replace(chr(39), chr(39) * 2)}',MatterName) eq true" for t in terms)
    return f"MatterIntroDate ge datetime'{since}T00:00:00' and ({ors})"


def parse_matters(rows, client):
    out = []
    for r in rows or []:
        out.append({"client": client, "id": r.get("MatterId"), "file": clean_ws(r.get("MatterFile")), "title": clean_ws(r.get("MatterTitle") or r.get("MatterName")),
                    "name": clean_ws(r.get("MatterName")), "type": clean_ws(r.get("MatterTypeName")), "status": clean_ws(r.get("MatterStatusName")),
                    "body": clean_ws(r.get("MatterBodyName")), "intro": iso_date(str(r.get("MatterIntroDate") or "")), "agenda": iso_date(str(r.get("MatterAgendaDate") or "")),
                    "url": f"https://{client}.legistar.com/LegislationDetail.aspx?ID={r.get('MatterId')}&GUID={r.get('MatterGuid')}"})
    return out


def parse_attachments(rows):
    return [{"name": clean_ws(r.get("MatterAttachmentName")), "url": r.get("MatterAttachmentHyperlink") or ""} for r in rows or [] if r.get("MatterAttachmentHyperlink")]


def collect_legistar(net, client, since, plant_terms, chunk=4):
    """Matters since `since`, searched in chunks of four terms (Legistar rejects a filter with more than 100 expression nodes)."""
    terms = TERMS + plant_terms
    out, seen = [], set()
    for i in range(0, len(terms), chunk):
        rows = net.json(f"{API}/{client}/matters", {"$filter": odata_filter(since, terms[i:i + chunk]), "$orderby": "MatterIntroDate desc", "$top": 500})
        if rows is None:
            break
        for m in parse_matters(rows, client):
            if m["id"] not in seen:
                seen.add(m["id"])
                out.append(m)
    return out


def parse_ceqa(html):
    """[{sch, type, agency, received, title}] from a CEQAnet results page; also the count line as (found, shown_all)."""
    rows = []
    for tr in re.findall(r"<tr itemscope.*?</tr>", html, re.S):
        sch = re.search(r'itemprop="reportNumber">(\d+)', tr)
        typ = re.search(r'itemprop="articleSection">\s*([A-Z]+)', tr)
        ag = re.search(r'itemprop="sourceOrganization">(.*?)</td>', tr, re.S)
        dd = re.search(r'datetime="(\d{4}-\d{2}-\d{2})"', tr)
        nm = re.search(r'itemprop="name">(.*?)</td>', tr, re.S)
        if sch:
            rows.append({"sch": sch.group(1), "type": typ.group(1) if typ else "", "agency": clean(ag.group(1)) if ag else "", "received": dd.group(1) if dd else "",
                         "title": clean(nm.group(1)) if nm else "", "url": f"{CEQA}/{sch.group(1)}"})
    m = re.search(r"([\d,]+)\s+document\(s\) found", clean(html))
    found = int(m.group(1).replace(",", "")) if m else 0
    return rows, found


def month_windows(since, until):
    d = dt.date.fromisoformat(since)
    end = dt.date.fromisoformat(until)
    while d <= end:
        nxt = (d.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
        yield d, min(nxt - dt.timedelta(days=1), end)
        d = nxt


def ceqa_url(dev, a, b):
    f = "%m/%d/%Y"
    return f"{CEQA}/Search?DevelopmentType={quote(dev)}&StartRange={quote(a.strftime(f), safe='')}&EndRange={quote(b.strftime(f), safe='')}"


def collect_ceqa(net, since, until, plant_terms, types=CEQA_TYPES):
    out, seen, capped = [], set(), []
    kept = re.compile(TITLE_KEEP.pattern + ("|" + "|".join(re.escape(t) for t in plant_terms) if plant_terms else ""), re.I)
    for dev in types:
        for a, b in month_windows(since, until):
            p = net.page(ceqa_url(dev, a, b))
            if not p:
                continue
            rows, found = parse_ceqa(p.text)
            if found > len(rows) and len(rows) >= 100:
                capped.append(f"{dev} {a} to {b}: {found} found, 100 shown")
            for r in rows:
                if (r["sch"], r["type"]) in seen or not kept.search(r["title"] + " " + r["agency"]):
                    continue
                seen.add((r["sch"], r["type"]))
                r["development_type"] = dev
                out.append(r)
    return out, capped


def read_attachments(net, matters, cap):
    n = 0
    for m in matters:
        if n >= cap:
            break
        atts = net.json(f"{API}/{m['client']}/matters/{m['id']}/attachments")
        m["attachments"] = parse_attachments(atts)
        for a in sorted(m["attachments"], key=lambda a: not READ_FIRST.search(a["name"]))[:2]:
            dest = LOCAL / "docs" / m["client"] / (re.sub(r"[^A-Za-z0-9]+", "-", f"{m['id']}-{a['name']}")[:90] + ".txt")
            if dest.exists():
                text = dest.read_text(encoding="utf-8")
            else:
                p = net.page(a["url"])
                text = p.text if p else ""
                if len(text) < 200:
                    a["state"] = "not downloaded; open the address by hand"
                    continue
                save_text(dest, text, a["url"], "harvest_local: Legistar attachment text")
                time.sleep(1)
            sents = sentences(text)
            a["saved"] = str(dest.relative_to(REPO))
            a["facts"] = {"engines": [s[:260] for s in sents if re.search(r"generator|engine|turbine", s, re.I) and DOCKET_SIZE.search(s)][:10],
                          "makers": pick(text, DOCKET_MAKER, 5, 8, 220), "sizes": pick(text, DOCKET_SIZE, 6, 8, 220)}
        n += 1


def matter_md(m):
    L = [f"- {m['intro']} {m['file']} {m['type']} ({m['status']}): {m['title'][:240]} [{m['body']}] {m['url']}"]
    for a in m.get("attachments") or []:
        L.append(f"    - {a['name']}: {a['url']}" + (f" (saved {a['saved']})" if a.get("saved") else "") + (f" ({a['state']})" if a.get("state") else ""))
        for k, v in (a.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {s}")
    return L


# ------------------------------------------------------- shared records ---

BODY_CEQA = "ceqanet"


def saved_text(m_or_a):
    p = m_or_a.get("saved")
    f = REPO / p if p else None
    return f.read_text(encoding="utf-8", errors="replace") if f and f.exists() else ""


def find_names(text, plants):
    """(plant ids, lead keys) whose names appear in text."""
    pids = [p["id"] for p in plants if any(cc.term_in(t, text) for t in p["terms"])]
    leads = [k for k, names in cc.LEADS.items() if any(cc.term_in(n.lower(), text) for n in names)]
    return pids, leads


def record_of(body, date, kind, title, url, pieces, plants, state):
    """One shared-shape record from a title and the text pieces (attachment names, saved texts) that belong to it."""
    text = " ".join([title] + pieces)
    named, leads = find_names(text, plants)
    keep = [title[:300]]
    for piece in pieces:
        for sent in sentences(piece):
            if 25 < len(sent) < 500 and (DOCKET_SIZE.search(sent) and re.search(r"generator|engine|turbine|data cent", sent, re.I)
                                         or find_names(sent, plants) != ([], [])) and sent not in keep:
                keep.append(sent)
    return {"body": body, "date": date, "kind": kind, "title": title[:240], "url": url, "state": state, "named": named, "leads": leads,
            "nearby": [], "sentences": keep[:8]}


def shared_shape(matters, ceqa, plants, capped=()):
    """(bodies, records, by_plant) from the raw Legistar matters and CEQAnet notices."""
    bodies, records = [], []
    for c in dict.fromkeys(m["client"] for m in matters):
        ms = [m for m in matters if m["client"] == c]
        n_read = sum(1 for m in ms for a in m.get("attachments") or [] if a.get("saved"))
        bodies.append({"id": c, "name": CLIENTS.get(c, c), "county": "", "reader": "legistar", "index": f"https://{c}.legistar.com/",
                       "listed": len(ms), "read": n_read, "state": f"{len(ms)} matters since the start date, {n_read} attachments read"})
        for m in ms:
            pieces = [a["name"] for a in m.get("attachments") or []] + [saved_text(a) for a in m.get("attachments") or []]
            records.append(record_of(c, m.get("intro") or m.get("agenda") or "", (m.get("type") or "matter").lower(),
                                     f"{m['file']} {m['title']} [{m['body']}]".strip(), m["url"], pieces, plants, "read" if any(pieces[len(m.get('attachments') or []):]) else "listed"))
    if ceqa or capped:
        bodies.append({"id": BODY_CEQA, "name": "CEQAnet, State Clearinghouse environmental review notices", "county": "", "reader": "search",
                       "index": CEQA + "/Search", "listed": len(ceqa), "read": len(ceqa),
                       "state": f"{len(ceqa)} notices kept" + (f"; {len(capped)} month windows hit the 100 row limit and were not split" if capped else "")})
        for r in ceqa:
            records.append(record_of(BODY_CEQA, r["received"], f"ceqa {r['type']}".strip().lower(), f"{r['title']} [{r['agency']}]", r["url"], [], plants, "listed"))
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant[pid].append(i)
    return bodies, records, by_plant


def write_outputs(matters, ceqa, capped, plants, out_dir, today, calls, ok):
    LOCAL.mkdir(parents=True, exist_ok=True)
    (LOCAL / "_legistar.md").write_text("# Legistar matters that name a power or data center term, a plant or a lead\n\n" + "\n".join(
        f"## {CLIENTS.get(c, c)}\n\n" + "\n".join("\n".join(matter_md(m)) for m in matters if m["client"] == c) for c in dict.fromkeys(m["client"] for m in matters)) + "\n", encoding="utf-8")
    (LOCAL / "_ceqa.md").write_text("# CEQAnet notices that name a power or data center term, a plant or a lead\n\n" + "\n".join(
        f"- {r['received']} {r['type']} {r['agency']}: {r['title']} ({r['development_type']}) {r['url']}" for r in sorted(ceqa, key=lambda r: r["received"], reverse=True))
        + ("\n\nWindows over 100 rows (split these by hand):\n" + "\n".join(f"- {c}" for c in capped) if capped else "") + "\n", encoding="utf-8")
    lines = ["# California local planning records", "", f"Harvested {today}. {len(matters)} Legistar matters, {len(ceqa)} CEQAnet notices. A name match is a lead, not a fact.", ""]
    for p in plants:
        hits = [m for m in matters if any(cc.term_in(t, m["title"]) for t in p["terms"])] + [r for r in ceqa if any(cc.term_in(t, r["title"]) for t in p["terms"])]
        if hits:
            lines.append(f"## {p['name']} ({p['id']})")
            lines += [f"- {h.get('intro') or h.get('received')} {h['title'][:200]} {h['url']}" for h in hits[:10]] + [""]
    bodies, records, by_plant = shared_shape(matters, ceqa, plants, capped)
    lead_rows = [r for r in records if r["leads"] and not r["named"]]
    if lead_rows:
        lines += ["## Records that name a lead", ""] + [f"- {r['date']} {r['body']}: {r['title'][:200]} (leads: {', '.join(r['leads'])}) {r['url']}" for r in lead_rows] + [""]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "local_records.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "local_records.json").write_text(json.dumps({"harvested": today, "complete": ok, "bodies": bodies, "records": records, "by_plant": by_plant,
                                                           "legistar": matters, "ceqa": ceqa, "capped_windows": capped, "calls": calls}, indent=1), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-ca")
    ap.add_argument("--client", action="append", help="one Legistar client (repeatable); default all")
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--limit", type=int, default=10, help="matters per client whose attachments are read (default 10)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--no-ceqa", action="store_true")
    ap.add_argument("--no-legistar", action="store_true")
    ap.add_argument("--max-plants", type=int, default=0)
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and texts, no network")
    args = ap.parse_args(argv)
    plants = cc.load_plants()
    if args.match_only:
        out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
        old = json.loads((out / "local_records.json").read_text(encoding="utf-8"))
        write_outputs(old.get("legistar") or [], old.get("ceqa") or [], old.get("capped_windows") or [], plants, out, old.get("harvested") or dt.date.today().isoformat(),
                      old.get("calls", 0), old.get("complete", True))
        print(f"rebuilt {out}/local_records.json from {len(old.get('legistar') or [])} saved Legistar matters and {len(old.get('ceqa') or [])} CEQAnet notices")
        return 0
    net, ok = Net(), True
    if args.max_plants:
        plants = plants[:args.max_plants]
    plant_terms = sorted({p["terms"][-1] for p in plants if p["terms"]} | {n.lower() for v in cc.LEADS.values() for n in v})
    matters, ceqa, capped = [], [], []
    if not args.no_legistar:
        for client in args.client or CLIENTS:
            rows = collect_legistar(net, client, args.since, plant_terms)
            ok = ok and rows is not None
            matters += rows
            if not args.no_docs:
                read_attachments(net, rows, args.limit)
    if not args.no_ceqa:
        ceqa, capped = collect_ceqa(net, args.since, dt.date.today().isoformat(), plant_terms)
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    write_outputs(matters, ceqa, capped, plants, out, dt.date.today().isoformat(), net.calls, ok)
    print(f"wrote {out}/local_records.md: {len(matters)} Legistar matters, {len(ceqa)} CEQAnet notices, {len(capped)} capped windows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
