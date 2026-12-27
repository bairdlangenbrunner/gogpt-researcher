#!/usr/bin/env python3
"""Bring older staging up to eight rules (Baird 2026-10-08, 2026-10-09; 2026-11-03; 2026-12-15; 2026-12-23; 2026-12-24).

1. Status Detail carries its own links. A Status Detail record whose links
   sit under Status Data Source (which feeds the milestone and scheduled-event
   timeline in the web form) gets them keyed under "Status Detail" instead,
   and every new Status Detail entry is laid out as its text, a blank line,
   then one link per line (build_review_package.inline_value; the older
   "text: https://..." form is reflowed). The action is rewritten to match.
   The text already in the box is untouched.
2. One fully validated source is green. A `medium` record with a link whose
   verification loaded, names the plant and states the value is raised to
   `high` (build_review_package.validated_tier). A Status change is never
   raised, nor `low`, nor a record whose note says the sources disagree or
   the value is only implied.
3. Links sit under real Data Source columns (2026-11-03). A name column
   (schema_constants.IDENTITY_COLUMNS: Plant name, Unit name, Other Name(s))
   has no Data Source column, so a refs key like "Unit name Data Source" is
   dropped when its links already sit under the record's other keys and
   renamed to "links" otherwise. A record whose `fields` key is itself a Data
   Source column ("Fuel Data Source": "fossil gas: natural gas", the agent
   offering a link for a box whose link had died) becomes a re-verification
   of the value column that box backs: the value stays what the export holds
   and the links merge into the box. Its record_id changes to the value
   column's slug, the one change of key this script makes; it is only made
   where no review decision names the old id.
4. One card per status step (2026-12-15). A Status record keeps only the
   milestone entry for the status it proposes, and every other dated step
   moves to its own `<plant>:<unit>:milestone-<status>` record, or joins the
   unit's one-step record for that status on the same date
   (assemble_state.split_milestone_cards). Existing record ids stay; a moved
   step starts undecided.
5. A dated step says to date the row already there (Baird 2026-12-23, after
   the Motiva Port Arthur card read "add this dated step" for a
   pre-construction step the timeline already had with no date). The older
   action wording is replaced with assemble_state.step_action's: fill in the
   date on the existing row for that step, or add the row if there is none.
6. Numbers in a Notes entry go one to a line (Baird 2026-12-23): "RN100209451
   permit 175017" becomes the RN on one line and the permit on the next
   (build_review_package.note_id_lines). Only the new entry changes; the text
   already in the box stays word for word. A record with an accept in the
   review log, or named in --skip-ids, is left as it was accepted.
7. A Google Maps link is a Location Data Source only for a built plant seen
   in satellite imagery (Baird 2026-12-23, geo.pin_is_source). Any other map
   link is taken out of the record's Location Data Source links and its
   verifications, and the action's count of links is corrected. When the
   map link was the record's only location link, the documents that name
   the plant take its place (the web form needs a Location Data Source on
   every plant): up to two links from the same record, or from the plant's
   other records in the lane, taking first the ones whose check found the
   plant's name, then Status and Capacity sources. They need not state the
   city (Baird 2026-12-23). A record with no other link at all is listed.
8. MISO queue findings (Baird 2026-12-24, miso_queue.py). A new plant whose
   `queue_ids` name its own request gets the number in Notes, with a sentence
   first when nothing but the queue is behind it, and the older "Put MISO
   J4164 in Other IDs" wording goes. Every record in any lane that cites the
   queue data file also gets MISO's own queue page and the request's
   interconnection.fyi page. A new plant also gets a dated Wayback copy of the
   queue file, saved now when the newest is over a week old. Opens those pages,
   so it needs the network, in a dry run too. An accepted record is left as it was accepted.

A deterministic repair, not new research: no value other than the link (and
rule 8's Notes entry), no earlier verification and no `independent` flag changes. record_id stays the same
(rule 3's rekeyed re-verifications excepted), so review decisions keep their
keys. Dry run by default; --apply writes. Rebuild the review page and any
deliverable afterwards (a fresh stamp, never an overwrite).

Usage (from the repo root):
    python scripts/repair_staged.py batches/us-md/staging batches/us-ny/staging
    python scripts/repair_staged.py --all --apply
    python scripts/repair_staged.py --all --rules 3 --apply   # one rule only
"""
import argparse
import glob
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assemble_state import (build_action, step_action, note_lines_phrase, field_slug, load_export, split_milestone_cards,  # noqa: E402
                            unit_label, values_equal)
from build_review_package import note_id_lines  # noqa: E402
from build_review_package import (_ws, additive_value, inline_value,  # noqa: E402
                                  validated_tier, value_cols_for)
import miso_queue  # noqa: E402
from paths import gogpt_scoped_csv  # noqa: E402
from schema_constants import EVIDENCE_KEY, IDENTITY_COLUMNS, is_data_source_column  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VALUE_LANES = ("updates", "newplants", "newunits")
IDENTITY_KEYS = {f"{c} Data Source" for c in IDENTITY_COLUMNS}
NAME_BOX = re.compile(r" Add (?P<links>the link below|the \d+ links below) to the "
                      r"(?:" + "|".join(re.escape(c) for c in IDENTITY_COLUMNS)
                      + r") Data Source box(?: on each unit)?\. Keep the links already there\.")


def _all_urls(rec, skip=()):
    out = set()
    for h in [rec] + list(rec.get("units") or []):
        for key, urls in (h.get("refs") or {}).items():
            if key not in skip:
                out |= {u for u in (urls or []) if u}
    return out


def fix_identity_refs(rec, problems, rid):
    """Rule 3a: a refs key named after a name column is dropped when its links
    sit elsewhere in the record, else renamed to EVIDENCE_KEY."""
    changed = False
    elsewhere = _all_urls(rec, skip=IDENTITY_KEYS)
    for r in [rec] + list(rec.get("units") or []):
        refs = r.get("refs") or {}
        for key in [k for k in refs if k in IDENTITY_KEYS]:
            urls = [u for u in (refs.pop(key) or []) if u]
            missing = [u for u in urls if u not in elsewhere]
            if missing:
                kept = refs.setdefault(EVIDENCE_KEY, [])
                kept += [u for u in missing if u not in kept]
                elsewhere |= set(missing)
            changed = True
        if r.get("action"):
            m = NAME_BOX.search(r["action"])
            if m:
                n = 1 if m.group("links") == "the link below" else int(m.group("links").split()[1])
                r["action"] = r["action"][:m.start()] + (
                    f" {m.group('links').capitalize()} {'are' if n > 1 else 'is'} the evidence "
                    "for the name. A name has no Data Source box, so there is no link to "
                    "add.") + r["action"][m.end():]
                changed = True
    return changed


class Export:
    """The scoped export, loaded once and only when rule 3b needs it."""
    rows = None

    @classmethod
    def row(cls, uid):
        if cls.rows is None:
            p = gogpt_scoped_csv()
            cls.rows = load_export(p)[1] if p.exists() else {}
        return cls.rows.get(uid) or {}


def rekey_box_record(rec, problems, rid, decided):
    """Rule 3b: a record whose fields are keyed on a Data Source column becomes
    a re-verification of the value column the box backs. Returns the new
    record, None to drop it, or False when nothing applies."""
    fields = rec.get("fields") or {}
    boxes = [c for c in fields if is_data_source_column(c)]
    if not boxes:
        return False
    if len(fields) != 1 or rec.get("units"):
        problems.append(f"{rid}: fields mix a Data Source column with others; left alone")
        return False
    box, value = boxes[0], _ws(fields[boxes[0]])
    uid = rec.get("gem_unit_id") or ""
    row = Export.row(uid)
    cands = value_cols_for(box)
    fits = [c for c in cands if row.get(c) and values_equal(c, row.get(c), value)]
    if not fits and not row:
        if len(cands) == 1:
            fits = cands
        elif value.lower() in ("exact", "approximate"):
            fits = ["Location accuracy"]
    if not fits:
        problems.append(f"{rid}: {box} value {value!r} matches no value column in the "
                        "export; left alone")
        return False
    if rid in decided:
        problems.append(f"{rid}: a review decision names this id; left alone")
        return False
    col = fits[0]
    current = row.get(col) or value
    urls = []
    for us in (rec.get("refs") or {}).values():
        urls += [u for u in (us or []) if u and u not in urls]
    pid = rec.get("gem_plant_id") or ""
    new = dict(rec)
    new.update({
        "record_id": f"{pid}:{uid}:{field_slug(col)}", "verdict": "match",
        "reverified": True, "fields": {col: current}, "current": {col: current},
        "refs": {box: urls},
        "action": build_action("reverified", col, current, current,
                               unit_label(rec.get("unit_name", ""), uid), box, len(urls))})
    return new


def decided_ids(path):
    log = path.parent / "review_log.jsonl"
    if not log.exists():
        return set()
    out = set()
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            out.add(json.loads(line).get("record_id"))
        except ValueError:
            pass
    return out


ACTION_TARGET = re.compile(r"^(?:Set Status Detail of (?P<a>.+?) to |Add (?:this|the entry "
                           r"below) at the top of the Status Detail box of (?P<b>.+?), above)")


def inline_status_detail(r, problems, rid):
    fields, refs = r.get("fields") or {}, r.get("refs") or {}
    if "Status Detail" not in fields or "Status" in fields:
        return False
    key = "Status Detail" if refs.get("Status Detail") else "Status Data Source"
    urls = [u for u in refs.get(key) or [] if u]
    if not urls:
        return False
    value = str(fields["Status Detail"])
    current = str((r.get("current") or {}).get("Status Detail") or "").strip()
    if current:
        if not _ws(value).endswith(_ws(current)):
            problems.append(f"{rid}: Status Detail does not end with the current text; left alone")
            return False
        new_part = value.rstrip()[:len(value.rstrip()) - len(current)].rstrip()
    else:
        new_part = value.strip()
    new_inline = inline_value(new_part, urls)
    new_value = additive_value(new_inline, current)
    if key == "Status Detail" and new_value == value:
        return False
    m = ACTION_TARGET.match(str(r.get("action") or ""))
    if not m:
        problems.append(f"{rid}: action text not in the expected form; rewrite it by hand")
        return False
    fields["Status Detail"] = new_value
    refs.pop("Status Data Source", None)
    refs["Status Detail"] = urls
    r["action"] = build_action("change" if current else "fill", "Status Detail",
                               new_inline, current, m.group("a") or m.group("b"),
                               "Status Detail", len(urls), additive=bool(current),
                               inline=True)
    return True


OLD_STEP_ACTION = re.compile(r"^In the unit's Milestone Timeline, add (?:this dated step|these dated steps): (.*?)\. "
                             r"Put the (?:\d+ )?links?(?: below)? in the entry's source\.(.*)$", re.S)


def reword_step_action(rec):
    """Rule 5: the older "add this dated step" action becomes step_action's wording. True when changed."""
    m = OLD_STEP_ACTION.match(str(rec.get("action") or ""))
    if not m:
        return False
    rec["action"] = step_action(m.group(1)) + m.group(2)
    return True


from geo import MAPS_URL, pin_is_source  # noqa: E402

PIN_ONLY = []           # rule 7: records whose only Location Data Source link is a map link


def plant_statuses(rec):
    """Statuses of the plant's units: the record's own for an add, the export's for an existing plant."""
    st = [(u.get("fields") or {}).get("Status") for u in rec.get("units") or []]
    st.append((rec.get("fields") or {}).get("Status"))
    if Export.rows is None:
        Export.row("")
    pid = rec.get("gem_plant_id")
    if pid:
        if getattr(Export, "by_plant", None) is None:
            Export.by_plant = {}
            for row in (Export.rows or {}).values():
                Export.by_plant.setdefault(row.get("GEM location ID"), []).append(row.get("Status"))
        st += Export.by_plant.get(pid, [])
    return [s for s in st if s]


def naming_links(rec, others=()):
    """Up to two document links that can stand as the Location Data Source in place of a map link: from this record
    (its own boxes, then its units'), then from the plant's other records; links whose check found the plant's name
    first, then Status and Capacity sources, then the rest."""
    found = []
    for r in [rec] + list(others):
        named = {v.get("url") for h in [r] + list(r.get("units") or []) for v in h.get("verifications") or []
                 if isinstance(v, dict) and v.get("ok") and v.get("name_found")}
        for h in [r] + list(r.get("units") or []):
            for box, urls in (h.get("refs") or {}).items():
                for u in urls if isinstance(urls, list) else []:
                    if not isinstance(u, str) or MAPS_URL.search(u) or not u.startswith("http"):
                        continue
                    rank = (0 if u in named else 1, 0 if box.startswith(("Status", "Capacity")) else 1)
                    found.append((rank, len(found), u))
        if found:
            break
    out = []
    for _, _, u in sorted(found):
        if u not in out:
            out.append(u)
    return out[:2]


def strip_unseen_pins(rec, rid, others=()):
    """Rule 7. True when a map link was taken out."""
    refs = rec.get("refs") or {}
    urls = refs.get("Location Data Source") or []
    pins = [u for u in urls if MAPS_URL.search(u)]
    if not pins:
        return False
    text = " ".join(str(rec.get(k) or "") for k in ("researcher_notes", "location_route"))
    if pin_is_source(plant_statuses(rec), text, rec.get("location_method") or (rec.get("location") or {}).get("method")):
        return False
    rest = [u for u in urls if not MAPS_URL.search(u)]
    if not rest:
        rest = naming_links(rec, others)
        if not rest:
            PIN_ONLY.append(rid)
            return False
    refs["Location Data Source"] = rest
    rec["verifications"] = [v for v in rec.get("verifications") or []
                            if not (isinstance(v, dict) and v.get("url") in pins)]
    act, n, m = str(rec.get("action") or ""), len(urls), len(rest)
    old = f"Add the {n} links below to the Location Data Source box" if n > 1 else "Add the link below to the Location Data Source box"
    if old in act and n != m:
        rec["action"] = act.replace(old, "Add the link below to the Location Data Source box" if m == 1
                                    else f"Add the {m} links below to the Location Data Source box")
    return True


SKIP_IDS = set()        # record ids rule 6 leaves alone (accepted on a review page, not yet in the log)


def accepted_ids(path):
    """Record ids whose newest call in the review log is an accept."""
    log = path.parent / "review_log.jsonl"
    last = {}
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            last[d.get("record_id")] = None if d.get("undecided") else d.get("decision")
    return {k for k, v in last.items() if v == "accept"}


def split_note_ids(rec):
    """Rule 6: the new Notes entry with each number on its own line. True when changed."""
    changed = False
    for r in [rec] + list(rec.get("units") or []):
        fields = r.get("fields") or {}
        value = str(fields.get("Notes") or "")
        if not value.strip():
            continue
        current = str((r.get("current") or {}).get("Notes") or "").strip()
        entry = value.strip()
        if current and entry.endswith(current):
            entry = entry[:-len(current)].strip()
        elif current:
            continue
        new = note_id_lines(entry)
        if new == entry:
            continue
        fields["Notes"] = f"{new}\n\n{current}" if current else new
        old = entry.rstrip(". ")
        if r.get("action") and old in r["action"]:
            r["action"] = r["action"].replace(old, note_lines_phrase(new), 1)
        changed = True
    return changed


def miso_repair(path, apply):
    """Rule 8 on one lane file, any lane. The record ids it changed."""
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    m = re.search(r"\n( +)\S", text)
    accepted, changed = accepted_ids(path), []
    for rec in (data.get("records") if isinstance(data, dict) else data) or []:
        rid = rec.get("record_id") or "?"
        if rid in accepted or rid in SKIP_IDS:
            continue
        if path.name == "staged_newplants.json":
            hit = miso_queue.apply(rec)
        else:
            hit = miso_queue.MISO_API in miso_queue.links(rec) and miso_queue.apply_links(rec, miso_queue.item_numbers(rec))
        if hit:
            changed.append(rid)
    if apply and changed:
        path.write_text(json.dumps(data, indent=len(m.group(1)) if m else 2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


def repair_file(path, apply, rules=(1, 2, 3, 4, 5, 6, 7)):
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    # keep the file's own indent so the diff shows only what changed
    m = re.search(r"\n( +)\S", text)
    indent = len(m.group(1)) if m else 2
    recs = data.get("records") if isinstance(data, dict) else data
    inlined, promoted, problems, rekeyed, named = [], [], [], [], []
    reworded = 0
    split, accepted = [], accepted_ids(path)
    pins = []
    decided = decided_ids(path)
    ids = {r.get("record_id") for r in recs or []}
    kept = []
    for rec in recs or []:
        rid = rec.get("record_id") or rec.get("gem_unit_id") or "?"
        new = rekey_box_record(rec, problems, rid, decided) if 3 in rules else False
        if new:
            if new["record_id"] in ids:
                # the value column already has a record: give it the links
                twin = next(r for r in recs if r.get("record_id") == new["record_id"])
                box = next(iter(new["refs"]))
                have = twin.setdefault("refs", {}).setdefault(box, [])
                have += [u for u in new["refs"][box] if u not in have]
                twin.setdefault("verifications", [])
                twin["verifications"] += [v for v in rec.get("verifications") or []
                                          if v not in twin["verifications"]]
                rekeyed.append(f"{rid} merged into {new['record_id']}")
                continue
            ids.add(new["record_id"])
            rekeyed.append(f"{rid} -> {new['record_id']}")
            rec = new
        kept.append(rec)
        if 5 in rules and reword_step_action(rec):
            reworded += 1
        if 7 in rules and strip_unseen_pins(rec, rid, [r for r in recs or [] if r is not rec and rec.get("gem_plant_id")
                                                       and r.get("gem_plant_id") == rec.get("gem_plant_id")]):
            pins.append(rid)
        if 6 in rules and rid not in SKIP_IDS and rid not in accepted and split_note_ids(rec):
            split.append(rid)
        if 3 in rules and fix_identity_refs(rec, problems, rid):
            named.append(rid)
        for r in [rec] + list(rec.get("units") or []):
            if 1 in rules and inline_status_detail(r, problems, rid):
                inlined.append(rid)
        if 2 not in rules:
            continue
        # a Status change as the gate reads it: the box has a status and
        # the record proposes a different one
        fields = rec.get("fields") or {}
        cur = _ws((rec.get("current") or {}).get("Status"))
        if "Status" in fields and cur and cur.lower() != _ws(fields["Status"]).lower():
            continue
        urls = [u for us in (rec.get("refs") or {}).values() for u in us]
        if validated_tier("", "fill", rec.get("tier"), urls, rec.get("verifications"),
                          rec.get("researcher_notes")) != str(rec.get("tier") or "").lower():
            rec["tier"] = "high"
            promoted.append(rid)
    if 4 in rules and path.name == "staged_updates.json":
        kept, moves = split_milestone_cards(kept)
        rekeyed += moves
    changed = bool(inlined or promoted or rekeyed or named or reworded or split or pins)
    if pins:
        print(f"{path}: map links taken out of Location Data Source {len(pins)}{'' if apply else ' (dry run)'}")
    if split:
        print(f"{path}: Notes numbers put on their own lines {len(split)}{'' if apply else ' (dry run)'}: " + ", ".join(split))
    if reworded:
        print(f"{path}: dated-step actions reworded {reworded}{'' if apply else ' (dry run)'}")
    if changed:
        if isinstance(data, dict):
            data["records"] = kept
        else:
            data = kept
    if apply and changed:
        path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n", encoding="utf-8")
    return inlined, promoted, problems, rekeyed, named


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("staging", nargs="*", help="staging dirs")
    ap.add_argument("--all", action="store_true", help="every batches/*/staging dir")
    ap.add_argument("--apply", action="store_true", help="write the changes")
    ap.add_argument("--skip-ids", help="file of record ids, one per line, that rule 6 leaves alone")
    ap.add_argument("--rules", default="1,2,3,4",
                    help="which rules to apply, comma-separated (default 1 to 4)")
    args = ap.parse_args(argv)
    rules = tuple(int(x) for x in args.rules.split(",") if x.strip())
    if args.skip_ids:
        SKIP_IDS.update(x.strip() for x in Path(args.skip_ids).read_text(encoding="utf-8").splitlines() if x.strip())
    dirs = [Path(d) for d in args.staging]
    if args.all:
        dirs += [Path(d) for d in sorted(glob.glob(str(ROOT / "batches" / "*" / "staging")))]
    if not dirs:
        ap.error("give staging dirs or --all")
    for d in dirs:
        for p in sorted(d.glob("staged_*.json")) if 8 in rules else []:
            done = miso_repair(p, args.apply)
            if done:
                print(f"{p}: MISO queue pages and numbers {len(done)}{'' if args.apply else ' (dry run)'}: " + ", ".join(done))
        for lane in VALUE_LANES:
            p = d / f"staged_{lane}.json"
            if not p.exists():
                continue
            inlined, promoted, problems, rekeyed, named = repair_file(p, args.apply, rules)
            if not (inlined or promoted or problems or rekeyed or named):
                continue
            print(f"{p}: Status Detail entries laid out with their links {len(inlined)}, "
                  f"raised medium to high {len(promoted)}, box findings rekeyed "
                  f"{len(rekeyed)} (status steps split included), name-column links moved or dropped {len(named)}"
                  f"{'' if args.apply else ' (dry run)'}")
            for rid in promoted:
                print(f"  raised {rid}")
            for msg in rekeyed:
                print(f"  rekeyed {msg}")
            for rid in named:
                print(f"  name links {rid}")
            for msg in problems:
                print(f"  PROBLEM {msg}")


if __name__ == "__main__":
    main()
