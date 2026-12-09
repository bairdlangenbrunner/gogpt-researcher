"""
Harvest Alaska borough and municipal meeting records before a research sweep (scope us-ak).

Alaska has no county governments. A data center, an on-site gas plant or a Railbelt project first shows in a borough assembly,
planning commission or Anchorage municipal agenda. What was found on 2026-12-09, with no login:

  Legistar web API (Kenai Peninsula Borough, tenant `kpb`; Matanuska-Susitna Borough, tenant `matanuska`): the open API at
  https://webapi.legistar.com/v1/<tenant> answers for these two tenants (it answers 403 for Anchorage, Fairbanks and others).
  /Events lists each meeting with EventAgendaFile and EventMinutesFile (PDF addresses on kpb.legistar1.com and
  matanuska.legistar1.com), /Events/<id>/EventItems the agenda items. The borough bodies kept are the assembly, planning commission,
  lands, legislative and committee-of-the-whole bodies and the Alaska LNG project body; fire, road, recreation and hospital service
  area boards are skipped.
  OnBase Agenda Online (Municipality of Anchorage, https://meetings.muni.org/AgendaOnline/Meetings): a form (POST, with the page's
  verification token) searches meeting documents by text and date and for the Assembly, Planning and Zoning Commission, Platting Board,
  Zoning Board of Examiners and Appeals and Urban Design Commission. The reply embeds the matching meetings as JSON (id, name, date,
  document names). An agenda or minutes PDF is served at /AgendaOnline/Documents/DownloadFileBytes/<name>.pdf?documentType=1 (agenda)
  or 2 (minutes) &meetingId=<id>. Agenda packets (documentType 5) run to 170 MB each and are not downloaded; a meeting whose packet
  matched the search text is listed as such so the sweep opens it.

Steps:
  1. List the meetings of every body since --since (Legistar), or the meetings the search texts return (Anchorage).
  2. Download each agenda and minutes PDF (at most --max-files meetings per body, newest first), extract text with pdftotext, search it
     for every GEM plant, lead and power or data center term, keep the matching sentences with the file address.
  3. Write batches/us-ak/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body,
     date, kind, title, url, named, leads and sentences, by_plant) and list every body no script could read so a person or the sweep
     searches it by hand for the leads in its borough.

Offline: `python scopes/us-ak/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-ak/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, clean, get, log_download, report_failure, sentences  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

SCOPE = "us-ak"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
LEGISTAR = "https://webapi.legistar.com/v1/{tenant}"
ANCHORAGE = "https://meetings.muni.org/AgendaOnline/"

# key: (label, county or borough, Legistar tenant, regex of the body names kept)
LEGISTAR_BODIES = {
    "kpb": ("Kenai Peninsula Borough assembly, planning commission, lands and legislative committees, Alaska LNG project body (Beluga, Nikiski, Soldotna, Bernice Lake)",
            "Kenai Peninsula", "kpb", r"^(assembly|planning commission|lands committee|legislative committee|committee of the whole|alaska liquefied)"),
    "matsu": ("Matanuska-Susitna Borough assembly (Eklutna, Port MacKenzie, Susitna)", "Matanuska-Susitna", "matanuska", r"assembly"),
}
# Anchorage OnBase meeting type ids and the search texts run since the start date.
ANCHORAGE_TYPES = "103,106,107,110,111,112,113,117,123"
ANCHORAGE_TERMS = ["data center", "power plant", "generation", "natural gas", "Chugach Electric", "turbine", "Southcentral Power", "Hank Nikkels",
                   "George Sullivan", "Beluga", "Hilcorp", "backup generator", "electric utility"]

# Bodies no script could list on 2026-12-09, with what was tried. The sweep name-searches them by hand for the leads in their borough only.
NOT_SCRIPTED = {
    "Fairbanks North Star Borough assembly and planning commission (North Pole, Zehnder, Chena)":
        "www.fnsb.gov and fnsb.us do not answer from here (connection time out on three tries and through the fetch ladder), and the Legistar API answers 403 for tenant fnsb",
    "City of Fairbanks and City of North Pole councils": "no agenda archive reached in the time allowed",
    "Mat-Su Borough planning commission and platting board": "matsu.gov posts planning commission packets as loose PDFs with no list page a script pages; the assembly is read through Legistar",
    "Anchorage Assembly legislation records (AO and AR text)": "the Anchorage Legistar API answers 403 and the legislation search is a script app; agendas and minutes are read through Agenda Online",
    "Kenai, Soldotna and Homer city councils": "each posts agendas on its own page with no machine list; the borough bodies above are read",
    "Denali Borough, North Slope Borough (Prudhoe Bay, Deadhorse, the STAK campus), Valdez, Seward": "no agenda archive reached in the time allowed",
}
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|Chugach|Matanuska Electric|Golden Valley|Homer Electric|hyperscale|crypto|bitcoin|"
                         r"blockchain|backup generator|on-?site generation|energy center|large load|Hilcorp|liquefied natural gas|\bLNG\b|"
                         r"Alaska Energy Authority|Railbelt|diesel generat", re.I)
LEAD_TERMS = re.compile(r"\bSTAK\b|Alaska LNG|8 Star|Glenfarne|Susitna (power|energy|generat|project)|Port MacKenzie.{0,60}(power|gas|data|generat)|"
                        r"Beluga (River|power|plant|station)|Nikiski (LNG|cogen|combined|power|plant|refinery)|Kenai LNG|Southcentral Power|Hank Nikkels|"
                        r"International Station|Zehnder|Chena (power|plant)|Bernice Lake|Eklutna (generation|power|plant)|George (M\. )?Sullivan|"
                        r"Healy (power|plant|clean)|Prudhoe.{0,60}(power|gas|data)|Deadhorse.{0,60}(power|gas|data|generat)|Railbelt Reliability|Hilcorp.{0,40}(power|gas supply)", re.I)
DATA_WORDS = r"data cent|generat|turbine|megawatt|\bMW\b|power plant|blockchain|crypto|gas[- ]fired|electric utility"


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


# ----------------------------------------------------------------- reads ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def read_file(url, folder, max_bytes=60_000_000):
    """Download one PDF into the cache, return (text, state). A file over max_bytes is not downloaded."""
    path = folder / (slug(url.split("://")[-1]) + ".pdf")
    if not path.exists() and path.with_suffix(".txt").exists():
        return path.with_suffix(".txt").read_text(encoding="utf-8"), "read"
    if not path.exists():
        ok = False
        for i in range(3):
            try:
                with requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=240, stream=True) as r:
                    if r.status_code == 200 and int(r.headers.get("content-length") or 0) > max_bytes:
                        return "", "not downloaded (over the size cap)"
                    body = r.content if r.status_code == 200 else b""
                if body[:4] == b"%PDF":
                    path.write_bytes(body)
                    log_download(path, url, "harvest_local: meeting record PDF")
                    ok = True
                    break
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        if not ok:
            page = get(url, timeout=300)
            if page.status == "200" and page.text.strip():
                t = path.with_suffix(".txt")
                t.write_text(clean(page.text) if "<html" in page.text[:500].lower() else page.text, encoding="utf-8")
                log_download(t, url, "harvest_local: record read through the fetch ladder")
                return t.read_text(encoding="utf-8"), "read through the fetch ladder"
            return "", "not read after three tries and the fetch ladder"
    text = pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_local: text of the saved PDF")
    return text, "read" if text.strip() else "saved, no text layer"


def api_json(url, params=None, tries=3):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=180)
            if r.status_code == 200:
                return r.json()
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed {tries} times: {last}")
    return None


def list_legistar(key, since, until):
    """Meetings of the kept bodies: [{date, title, body, files: [agenda, minutes]}] newest first, or None on failure."""
    label, _county, tenant, rx = LEGISTAR_BODIES[key]
    base = LEGISTAR.format(tenant=tenant)
    events = api_json(f"{base}/Events", {"$filter": f"EventDate ge datetime'{since}' and EventDate le datetime'{until}'", "$orderby": "EventDate desc"})
    if events is None:
        return None
    return parse_legistar_events(events, rx)


def parse_legistar_events(events, rx):
    out = []
    for e in events:
        name = e.get("EventBodyName") or ""
        if not re.search(rx, name, re.I):
            continue
        files = [u for u in (e.get("EventAgendaFile"), e.get("EventMinutesFile")) if u]
        if files:
            out.append({"date": (e.get("EventDate") or "")[:10], "title": f"{name} {(e.get('EventDate') or '')[:10]}", "body": name, "files": files})
    return out


def anchorage_search(session, terms, since_us, until_us):
    """Meetings that the Agenda Online text search returns for each term: {id: meeting dict with 'terms'}."""
    found = {}
    page = session.get(ANCHORAGE + "Meetings", timeout=120)
    token = re.search(r'name="__RequestVerificationToken" type="hidden" value="([^"]+)"', page.text)
    if not token:
        return None
    for term in terms:
        r = session.post(ANCHORAGE + "Meetings", data={"__RequestVerificationToken": token.group(1), "Keywords": term, "MeetingTypeIDs": ANCHORAGE_TYPES,
                                                        "DateRangeOptionID": "11", "DateRangeCustomStartDate": since_us, "DateRangeCustomEndDate": until_us}, timeout=180)
        for m in parse_anchorage_results(r.text):
            found.setdefault(m["ID"], {**m, "terms": []})["terms"].append(term)
        time.sleep(1)
    return found


def parse_anchorage_results(page_html):
    """The Meetings array of the JSON model the Agenda Online search page embeds."""
    try:
        model, _ = json.JSONDecoder().raw_decode(page_html.lstrip())
    except ValueError:
        return []
    return model.get("Meetings") or []


def anchorage_files(m):
    """Agenda and minutes PDF addresses of one meeting dict (packets are skipped: 170 MB each)."""
    out = []
    for flag, key, dt in (("IsAgendaAvailable", "AgendaUniqueName", 1), ("IsMinutesAvailable", "MinutesUniqueName", 2)):
        if m.get(flag) and m.get(key):
            out.append(f"{ANCHORAGE}Documents/DownloadFileBytes/{quote(m[key], safe='_')}.pdf?documentType={dt}&meetingId={m['ID']}&isAttachment=True")
    return out


# --------------------------------------------------------------- matching ---

def plant_patterns():
    """{plant_id: [regex]} for the scope's named GEM plants (the docket harvester's list)."""
    return dict(load_scope_module(SCOPE, "harvest_psc").PLANT_PATTERNS)


def load_plants():
    plants, seen = [], set()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Alaska" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "county": r.get("Local area (taluk, county)") or ""})
    return plants


def kind_of(label, url=""):
    blob = f"{label} {url}".lower()
    for k in ("minutes", "packet", "agenda", "ordinance", "resolution", "staff report"):
        if k in blob:
            return k
    return "record"


def findings(text, pats, county_plants=()):
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 25 or len(s) > 500:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for m in LEAD_TERMS.finditer(s):
            leads.add(m.group(0).title() if m.group(0).isupper() else m.group(0))
            hit = True
        if (hit or (POWER_TERMS.search(s) and re.search(DATA_WORDS, s, re.I))) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep else [],
            "sentences": keep[:12]}


def make_record(body, date, title, url, text, state, pats):
    r = {"body": body, "date": date, "kind": kind_of(title, url), "title": title[:200], "url": url, "state": state}
    r.update(findings(text, pats))
    return r


def cached_text(cache, url):
    t = (cache / (slug(url.split("://")[-1]) + ".pdf")).with_suffix(".txt")
    return t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""


def from_saved(saved, cache, pats):
    """The saved local_records.json (bodies list, records) with each record's findings rescanned from the saved text."""
    bodies, records = saved.get("bodies") or [], saved.get("records") or []
    for r in records:
        text = cached_text(cache, r["url"]) or " ".join(r.get("sentences") or [])
        r.update(findings(text, pats))
    return bodies, [r for r in records if r["sentences"]]


def write_outputs(hv, bodies, records, plants, since, failed, stamp):
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant.setdefault(pid, []).append(i)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "bodies": bodies, "records": records,
            "by_plant": by_plant, "not_read": failed, "not_scripted": NOT_SCRIPTED,
            "not_posted": [{"name": k, "why": v} for k, v in NOT_SCRIPTED.items()]}
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "local_records.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        L += [f"  - \"{x[:300]}\"" for x in r["sentences"][:5]]
        return L

    L = [f"# Alaska local records, {stamp}", "",
         f"Records filed since {since}. Every file address below is citable as it stands. A record is a lead: open it and cite it there.",
         "", "## Bodies read", ""]
    L += [f"- {b['name']}: {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for pid, idx in by_plant.items():
        if idx:
            L += [f"### {names.get(pid, pid)} ({pid})", ""]
            for i in idx:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions", ""]
    for r in records:
        if not r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Not read by a script", ""] + [f"- {x}" for x in failed] + [f"- {k}: {v}" for k, v in NOT_SCRIPTED.items()]
    (hv / "local_records.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant


def scan_meetings(key, label, meetings, cache, pats, max_files, county=""):
    """Read each meeting's files and return (body entry, records), newest meetings first."""
    records, read = [], 0
    for mt in meetings[:max_files]:
        for u in mt["files"][:2]:
            text, state = read_file(u, cache)
            read += 1 if text.strip() else 0
            if text.strip():
                records.append(make_record(key, mt["date"], mt["title"] or mt["body"], u, text, state, pats))
    body = {"id": key, "name": label, "county": county, "reader": "meetings", "index": "", "listed": len(meetings), "read": read,
            "state": f"{len(meetings)} meetings listed since the start date, newest {min(len(meetings), max_files)} read, {read} files read"}
    return body, [r for r in records if r["sentences"]]


def packet_record(mt):
    """A meeting whose agenda packet (not downloaded, 170 MB) may hold what the text search matched."""
    return {"body": "anchorage", "date": (mt.get("Time") or "")[:10], "kind": "packet", "title": f"{mt.get('Name')} packet",
            "url": f"{ANCHORAGE}Meetings/ViewMeeting?id={mt['ID']}&doctype=1", "state": "listed, packet not downloaded (170 MB)", "named": [], "leads": [],
            "nearby": [], "sentences": [f"The Agenda Online text search returned this meeting for: {', '.join(mt.get('terms', []))}. The match may be in the agenda packet, "
                                        "which this script does not download. Open the meeting page."]}


def anchorage_meetings(found):
    out = []
    for m in sorted(found.values(), key=lambda x: x.get("Time") or "", reverse=True):
        files = anchorage_files(m)
        if files:
            out.append({"date": (m.get("Time") or "")[:10], "title": f"{m.get('Name')} (search text: {', '.join(m['terms'][:3])})", "body": m.get("MeetingTypeName", ""), "files": files})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=40, help="meetings read per body (newest first)")
    ap.add_argument("--only", help="comma-separated body keys: kpb, matsu, anchorage")
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    plants, pats = load_plants(), plant_patterns()
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = from_saved(saved, cache, pats)
        by_plant = write_outputs(hv, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    until = time.strftime("%Y-%m-%d")
    for key, (label, county, _t, _rx) in LEGISTAR_BODIES.items():
        if only and key not in only:
            continue
        meetings = list_legistar(key, args.since, until)
        if meetings is None:
            failed.append(f"{label}: Legistar API not read after three tries")
            continue
        log(f"{key}: {len(meetings)} meetings with files")
        b, rs = scan_meetings(key, label, meetings, cache, pats, args.max_files, county)
        b["index"] = f"https://{LEGISTAR_BODIES[key][2]}.legistar.com/Calendar.aspx"
        bodies.append(b)
        records += rs
    if not only or "anchorage" in only:
        s = requests.Session()
        s.headers.update(UA)
        m, d, y = args.since[5:7], args.since[8:10], args.since[:4]
        found = anchorage_search(s, ANCHORAGE_TERMS, f"{int(m)}/{int(d)}/{y}", time.strftime("%-m/%-d/%Y"))
        if found is None:
            failed.append("Municipality of Anchorage Agenda Online: search page token not found")
        else:
            meetings = anchorage_meetings(found)
            log(f"anchorage: {len(found)} meetings matched the search texts, {len(meetings)} with agenda or minutes files")
            b, rs = scan_meetings("anchorage", "Municipality of Anchorage Assembly, Planning and Zoning Commission, Platting Board and zoning bodies (Agenda Online)",
                                  meetings, cache, pats, args.max_files, "Anchorage")
            b["index"] = ANCHORAGE + "Meetings"
            bodies.append(b)
            records += rs
            for mt in found.values():
                if mt.get("IsAgendaPacketAvailable"):
                    records.append(packet_record(mt))
    log(f"bodies read: {sorted(b['id'] for b in bodies)}")
    write_outputs(hv, bodies, records, plants, args.since, failed, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
