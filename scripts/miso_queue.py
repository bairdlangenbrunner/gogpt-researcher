#!/usr/bin/env python3
"""What a new plant found in the MISO interconnection queue carries (Baird 2026-12-24).

Four things, on every new plant that names its own MISO request:

1. A Notes entry with the request number, one number to a line. When the queue
   is all there is behind the plant (a copy of it such as interconnection.fyi
   is not a second source), the entry says so first, so a person reading the
   database can see where the plant came from:

       Added from a MISO interconnection queue request. No source independent of the queue was found.
       MISO queue number J4110

   A plant with other sources gets the number line alone. When the only other
   link is a page that repeats the request, such as a county tracker, the
   record says `queue_only: true`.
2. MISO's own queue page, which a person can search, beside every link to the
   queue data file. The data file stays: it is the one that states every value.
3. The request's interconnection.fyi page, in the boxes for the values it
   shows. It does not show the turbine type, and the capacity box gets it only
   when it shows the megawatts staged. It is a copy of the queue, so it never
   raises a color. An expedited request (E number) is not on MISO's queue page,
   so its interconnection.fyi page goes beside the expedited list instead.
4. A dated Wayback Machine copy of the queue data file, or of the expedited
   list, in every box that cites the live one. Both change in place, so the
   saved copy is what still shows the evidence in a year. A copy over a week
   old is replaced by asking the Wayback Machine for a new one, and a copy is
   used only when it opens and names the request. A saved copy of MISO's queue
   page is no use, because its table is loaded separately. The request's
   interconnection.fyi page is saved too when it has no copy yet. The
   researcher note lists the copies.

The request numbers sit in the record's `queue_ids` (["MISO J4110"]): only
requests that are this plant's own, never one that may belong to it. Those go
in researcher_notes. Numbers never go in Other IDs, which has no MISO choice.

A request in any other operator's queue (`queue_ids` ["PJM C01-1192"],
["SPP GEN-2025-SR19"], ["ERCOT 26INR0597"]; the names are in OPERATORS) gets
the first item only, the Notes entry, with that operator's name. A request
alone is enough to add a project (Baird 2026-12-24). The review page puts a
red tag on every add that `grid_queue_only` is true for.

`apply(rec)` does all four and is safe to run twice; `apply_links(rec)` adds
the links to a question or watch item. assemble_state.py calls them, and
repair_staged.py rule 8 does it for older batches. An interconnection.fyi page
is opened first and is not added when it does not load and name the request.
"""
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pull_queues import MISO_API, MISO_PAGE  # noqa: E402

EVIDENCE_KEY = "links"
QUEUE_ID = re.compile(r"^MISO ([A-Z]\d{3,4})$")
ANY_NUMBER = re.compile(r"\b[JE]\d{4}\b")
ONLY_SOURCE = "Added from a MISO interconnection queue request. No source independent of the queue was found."
FYI = "https://www.interconnection.fyi/project/miso-"
HOW_TO = (f"To see request {{n}} yourself: 1. Open {MISO_PAGE} 2. Click Download All to CSV, just above the table. "
          "3. Open the file and search it for {n}. The row gives the status, queue date, in service date, county, "
          "connection point, megawatts, fuel and turbine type. When Summer MW and Winter MW show 0, the size is in the "
          "Decision Point 1 columns.")


SAVED = re.compile(r"^https://web\.archive\.org/web/(\d{14})(?:id_)?/(.+)$")
SAVED_HEAD = "Saved copies, because the live pages change:"
MAX_AGE_DAYS = 7


def fyi_url(number):
    return FYI + number.lower()


def numbers(rec):
    """The plant's own request numbers, from queue_ids."""
    return [m.group(1) for m in (QUEUE_ID.match(str(q).strip()) for q in rec.get("queue_ids") or []) if m]


def is_expedited_list(url):
    return "misoenergy.org/eras%20interconnection" in str(url).lower().replace(" ", "%20")


def is_queue_link(url):
    """A link to MISO's queue or to a site that copies it."""
    m = SAVED.match(str(url))
    u = (m.group(2) if m else str(url)).lower()
    return "misoenergy.org/api/giqueue" in u or "gi-interactive-queue" in u or is_expedited_list(u) or u.startswith(FYI)


def is_pjm_queue_link(url):
    """A link to PJM's queue files or status pages, or to a site that copies them. A study report is not one."""
    m = SAVED.match(str(url))
    u = (m.group(2) if m else str(url)).lower()
    return (u.startswith("https://www.interconnection.fyi/project/pjm-") or
            ("pjm.com/" in u and any(s in u for s in ("planningqueues.xml", "service-request-status",
                                                      "transitionprojects", "projecttransition/"))))


# The other operators' request lists, and the two sites that repeat them. ERCOT's request report is number 15933,
# and its download links carry no report number; SPP and the utilities outside the markets publish theirs on
# opsportal.spp.org and OASIS.
OTHER_QUEUES = ("https://www.interconnection.fyi/project/", "cleanview.co/power-projects/", "ercot.com/misapp/getreports.do?reporttypeid=15933",
                "ercot.com/misdownload/", "opsportal.spp.org/", "oasis.oati.com/")


def is_any_queue_link(url):
    """A link to a grid operator's request list, or to a page that repeats it. A Cleanview data center page is not one."""
    m = SAVED.match(str(url))
    u = (m.group(2) if m else str(url)).lower()
    return is_queue_link(url) or is_pjm_queue_link(url) or (any(s in u for s in OTHER_QUEUES) and "data-center" not in u)


def grid_queue_only(rec):
    """True when a grid operator's queue, or a copy of it, is all there is behind a new plant or unit."""
    if rec.get("queue_only") is not None:
        return bool(rec["queue_only"])
    urls = links(rec)
    return bool(urls) and all(is_any_queue_link(u) for u in urls)


def has_primary(url, urls):
    """True for an interconnection.fyi MISO page when MISO's own link is among the same record's links."""
    return str(url).startswith(FYI) and any("misoenergy.org" in str(u) and is_queue_link(u) for u in urls)


def holders(rec):
    return [rec] + list(rec.get("units") or [])


def links(rec):
    return {u for h in holders(rec) for us in (h.get("refs") or {}).values() for u in us or []}


def queue_only(rec):
    """True when every link is MISO's queue or a copy of it, or the record says the rest only repeat it."""
    if rec.get("queue_only") is not None:
        return bool(rec["queue_only"])
    urls = links(rec)
    return bool(urls) and all(is_queue_link(u) for u in urls)


# Prefix in `queue_ids`: the operator's name in Notes, and the words before the number.
OPERATORS = {
    "PJM": ("a PJM", "PJM queue number"),
    "ERCOT": ("an ERCOT", "ERCOT IRN:"),
    "SPP": ("a Southwest Power Pool", "Southwest Power Pool queue number"),
    "Southern": ("a Southern Company", "Southern Company queue number"),
    "Georgia Transmission": ("a Georgia Transmission", "Georgia Transmission queue number"),
    "DUKE": ("a Duke Energy", "Duke Energy queue number"),
    "PNM": ("a Public Service Company of New Mexico", "Public Service Company of New Mexico queue number"),
    "NVE": ("an NV Energy", "NV Energy queue number"),
    "PSCo": ("a Public Service Company of Colorado", "Public Service Company of Colorado queue number"),
    "PACE": ("a PacifiCorp", "PacifiCorp queue number"),
}
OPERATOR_ID = re.compile(rf"^({'|'.join(sorted(OPERATORS, key=len, reverse=True))}) (\S.*)$")


def operator_notes(rec):
    """The Notes lines for the plant's own requests outside MISO: where it came from, then one number to a line."""
    found = [m.groups() for m in (OPERATOR_ID.match(str(q).strip()) for q in rec.get("queue_ids") or []) if m]
    lines = [f"{OPERATORS[op][1]} {number}" for op, number in found]
    return ([ONLY_SOURCE.replace("a MISO", OPERATORS[found[0][0]][0])] if found and grid_queue_only(rec) else []) + lines


def notes_entry(rec):
    lines = [f"MISO queue number {n}" for n in numbers(rec)]
    return "\n".join(([ONLY_SOURCE] if lines and queue_only(rec) else []) + lines)


@lru_cache(maxsize=None)
def check_page(number):
    """None when the request's interconnection.fyi page does not load and name it; otherwise the megawatts it shows, or 0."""
    from fetch import fetch_page
    page = fetch_page(fyi_url(number))
    if str(page.status) != "200" or f"({number})" not in page.text:
        return None
    m = re.search(r"with ([\d,.]+) MW capacity", page.text)
    return float(m.group(1).replace(",", "")) if m else 0.0


def saved_on(url):
    """The day a Wayback copy was made, written out."""
    d = datetime.strptime(SAVED.match(url).group(1)[:8], "%Y%m%d")
    return f"{d:%B} {d.day}, {d.year}"


def save_page(url):
    """Ask the Wayback Machine to save a public page now. The new copy's address, or None."""
    for wait in (0, 60):
        time.sleep(wait)
        r = subprocess.run(["curl", "-s", "-m", "110", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}",
                            "https://web.archive.org/save/" + url], capture_output=True, text=True)
        code, _, copy = r.stdout.strip().partition(" ")
        if SAVED.match(copy):
            return copy
        if code != "429":                      # 429: too many requests, worth one more try
            return None
    return None


@lru_cache(maxsize=None)
def copy_text(copy):
    """The saved copy's bytes, a PDF as text; empty when it does not open. Read once per run."""
    raw = copy.replace("/http", "id_/http", 1) if "id_/" not in copy else copy
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "copy"
        subprocess.run(["curl", "-sL", "--compressed", "-m", "110", "--retry", "2", "-o", str(f), raw], check=False)
        if not f.exists():
            return b""
        body = f.read_bytes()
        if body[:4] == b"%PDF":
            body = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True).stdout
    return body


def copy_names(copy, words):
    """True when the saved copy opens and holds every word."""
    body = copy_text(copy)
    return bool(body) and all(w.encode() in body for w in words)


@lru_cache(maxsize=None)
def copies(url, max_age):
    """The Wayback copies of url, newest first, after asking for a new one when the newest is over max_age days old."""
    from url_verifier import _wayback_snapshots
    snaps = _wayback_snapshots(url)
    have = [] if snaps == "lookup-failed" else [u for u, _ in snaps]
    age = (datetime.now(timezone.utc).replace(tzinfo=None)
           - datetime.strptime(SAVED.match(have[0]).group(1), "%Y%m%d%H%M%S")).days if have else None
    if age is None or (max_age is not None and age > max_age):
        have = [c for c in (save_page(url),) if c] + have
    return tuple(have)


def saved_copy(url, words=(), max_age=MAX_AGE_DAYS):
    """A Wayback copy of url that names every word, saved now when the newest is over max_age days old
    (None: any age will do). None when there is no usable copy."""
    return next((c for c in copies(url, max_age) if copy_names(c, words)), None)


def _mw(rec):
    """The megawatts staged on each unit, and their sum."""
    out = []
    for u in rec.get("units") or []:
        try:
            out.append(float(str((u.get("fields") or {}).get("Capacity (MW)", "")).replace(",", "")))
        except ValueError:
            pass
    return out, sum(out)


def _verify(h, url, note):
    vs = h.setdefault("verifications", [])
    if not any(isinstance(v, dict) and v.get("url") == url for v in vs):
        vs.append({"url": url, "ok": True, "contains_value": True, "note": note})


def apply_links(rec, nums, check=check_page):
    """Put MISO's queue page and each request's interconnection.fyi page beside the queue links. True when changed."""
    before = repr(rec)
    found = {n: mw for n, mw in ((n, check(n)) for n in nums) if mw is not None}
    each, total = _mw(rec)

    def extended(urls, box=""):
        urls = list(urls or [])
        api, expedited = MISO_API in urls, any(is_expedited_list(u) for u in urls)
        if api and MISO_PAGE not in urls:
            urls.insert(urls.index(MISO_API) + 1, MISO_PAGE)
        for n, mw in found.items():
            if not (expedited if n.startswith("E") else api) or fyi_url(n) in urls or box.startswith("Turbine/Engine"):
                continue
            if box.startswith("Capacity") and not (mw and (mw in each or abs(mw - total) < 0.6)):
                continue
            urls.append(fyi_url(n))
        return urls

    for h in holders(rec):
        for box in list(h.get("refs") or {}):
            h["refs"][box] = extended(h["refs"][box], box)
        for m in h.get("milestones") or []:
            if m.get("sources"):
                m["sources"] = extended(m["sources"])
        cited = {u for us in (h.get("refs") or {}).values() for u in us or []}
        cited |= {u for m in h.get("milestones") or [] for u in m.get("sources") or []}
        if MISO_PAGE in cited:
            _verify(h, MISO_PAGE, "MISO's own queue page, for people. The Download All to CSV button above the table gives "
                                  "every column of the queue" + (f"; search the file for {', '.join(nums)}." if nums else "."))
        for n in found:
            if fyi_url(n) in cited:
                _verify(h, fyi_url(n), f"interconnection.fyi's copy of the MISO queue row for {n}. It is a copy, not a second source.")
    return repr(rec) != before


def live_files(rec):
    """The queue data file and expedited list addresses a record cites, the live ones only."""
    return sorted(u for u in links(rec) if u == MISO_API or (is_expedited_list(u) and not SAVED.match(u)))


def copies_of(rec, url):
    return sorted(u for u in links(rec) if (m := SAVED.match(u)) and m.group(2) == url)


def apply_saved(rec, nums, saver=saved_copy):
    """Put a dated Wayback copy beside every link to a live MISO file, and list the copies in the note."""
    before, listed = repr(rec), []
    for live in live_files(rec):
        mine = tuple(n for n in nums if n.startswith("E") == is_expedited_list(live))
        if not mine:
            continue
        copy = (copies_of(rec, live) or [None])[-1] or saver(live, mine)
        if not copy:
            print(f"no saved copy of {live} names {', '.join(mine)}: run repair_staged.py again later", file=sys.stderr)
            continue
        listed.append(f"- MISO's {'expedited request list' if is_expedited_list(live) else 'queue file'}, saved {saved_on(copy)}: "
                      f"{copy} Search it for {' and '.join(mine)}.")
        for h in holders(rec):
            boxes = [us for us in (h.get("refs") or {}).values() if us]
            boxes += [m["sources"] for m in h.get("milestones") or [] if m.get("sources")]
            hit = [us for us in boxes if live in us]
            for us in hit:
                if copy not in us:
                    us.append(copy)
            if hit:
                _verify(h, copy, f"Wayback Machine copy saved {saved_on(copy)}, naming {', '.join(mine)}. "
                                 "The live file changes; this copy does not.")
    if listed and SAVED_HEAD not in str(rec.get("researcher_notes") or ""):
        for n in nums:
            copy = saver(fyi_url(n), (n,), None) if fyi_url(n) in links(rec) else None
            if copy:
                listed.append(f"- The interconnection.fyi page for {n}, saved {saved_on(copy)}: {copy}")
        rec["researcher_notes"] = (str(rec.get("researcher_notes") or "").rstrip() + f"\n\n{SAVED_HEAD}\n" + "\n".join(listed)).strip()
    return repr(rec) != before


def item_numbers(rec):
    """The request a question or watch item is about: named in its title, or the only number in its text."""
    title = ANY_NUMBER.findall(str(rec.get("plant_name") or ""))
    if title:
        return sorted(set(title))
    text = " ".join(str(rec.get(k) or "") for k in ("question", "finding", "recommendation", "note", "researcher_notes"))
    seen = set(ANY_NUMBER.findall(text))
    return sorted(seen) if len(seen) == 1 else []


def _notes_action(act, notes):
    """The action with the instruction to fill in the Notes box, once."""
    if "Notes box" in act:
        return act.strip()
    lines = [ln.strip() for ln in notes.split("\n") if ln.strip()]
    return (act + " Fill in the plant's Notes box with " + ("this line: " if len(lines) == 1 else
            "these lines, each on its own line: ") + ", then ".join(f'"{ln}"' for ln in lines)).strip()


# An old instruction to type a request number into Other IDs, which has no choice for a queue.
OTHER_IDS = re.compile(rf"\s*Put (?:{'|'.join(['MISO', *OPERATORS])}) [^.]*? in Other IDs\.")


def apply_operator(rec):
    """Put the request numbers of an operator other than MISO, and where the plant came from, in Notes. True when the record changed."""
    lines = operator_notes(rec)
    if not lines:
        return False
    before = repr(rec)
    fields = rec.setdefault("fields", {})
    have = str(fields.get("Notes") or "").strip()
    if not all(ln in have.split("\n") for ln in lines):
        rest = "\n".join(ln for ln in have.split("\n") if ln.strip() not in lines).strip()
        fields["Notes"] = "\n".join(lines) + (f"\n\n{rest}" if rest else "")
    rec["action"] = _notes_action(OTHER_IDS.sub("", str(rec.get("action") or "")).rstrip(), fields["Notes"])
    return repr(rec) != before


def apply(rec, check=check_page, saver=saved_copy):
    """Add the Notes entry, the links, the saved copies and the instructions to a new plant. True when the record changed."""
    nums = numbers(rec)
    if not nums:
        return apply_operator(rec)
    before = repr(rec)
    fields = rec.setdefault("fields", {})
    entry, have = notes_entry(rec), str(fields.get("Notes") or "").strip()
    if not all(f"MISO queue number {n}" in have for n in nums):
        fields["Notes"] = f"{entry}\n\n{have}" if have else entry
    refs = rec.setdefault("refs", {})
    source = [u for u in (MISO_API, *live_files(rec)) if u in links(rec)][:1]
    if source and source[0] not in refs.get(EVIDENCE_KEY, []):
        refs.setdefault(EVIDENCE_KEY, []).append(source[0])
        if not any(v.get("url") == source[0] for v in rec.get("verifications") or []):
            rec.setdefault("verifications", []).extend(
                [dict(v) for u in rec.get("units") or [] for v in u.get("verifications") or [] if v.get("url") == source[0]][:1])
    apply_links(rec, nums, check)
    apply_saved(rec, nums, saver)
    note = str(rec.get("researcher_notes") or "")
    regular = [n for n in nums if not n.startswith("E")]
    if regular and MISO_API in links(rec) and "Download All to CSV" not in note:
        rec["researcher_notes"] = (note.rstrip() + "\n\n" + HOW_TO.format(n=regular[0])).strip()
    act = OTHER_IDS.sub("", str(rec.get("action") or "")).rstrip()
    rec["action"] = _notes_action(act, fields["Notes"])
    return repr(rec) != before


def problems(rec):
    """Why a new plant that cites the queue breaks the rule."""
    urls = links(rec)
    other = operator_notes(rec)
    if other and not numbers(rec):
        have = [ln.strip() for ln in str((rec.get("fields") or {}).get("Notes") or "").split("\n")]
        return [f'the plant\'s Notes do not say "{ln}"' for ln in other if ln not in have]
    if not numbers(rec):
        return ["cites the MISO queue but names no request of its own: set queue_ids, such as [\"MISO J4110\"]"] \
            if any(is_queue_link(u) for u in urls) else []
    notes = str((rec.get("fields") or {}).get("Notes") or "")
    out = [f"the plant's Notes do not give MISO queue number {n}" for n in numbers(rec) if f"MISO queue number {n}" not in notes]
    if queue_only(rec) and ONLY_SOURCE not in notes:
        out.append("the MISO queue is all there is behind this plant and its Notes do not say so")
    if MISO_API in urls and MISO_PAGE not in urls:
        out.append("cites the MISO queue data file without MISO's own queue page beside it")
    out += [f"no dated Wayback copy beside {u}: the live file changes (repair_staged.py rule 8 adds it)"
            for u in live_files(rec) if not copies_of(rec, u)]
    if re.search(r"MISO [A-Z]\d+ in Other IDs", str(rec.get("action") or "")):
        out.append("the action puts the MISO number in Other IDs, which has no MISO choice; it goes in Notes")
    return out
