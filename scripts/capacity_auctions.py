"""Capacity auctions and tenders by country: the list in docs/reference/capacity_auctions.json
(explained in docs/reference/capacity_auctions.md), and the blocks build_state_brief.py puts on
every brief of a country that has one.

    python capacity_auctions.py --due                  # rounds with results out and not yet read
    python capacity_auctions.py --country Germany      # one country's entry, plain text
    python capacity_auctions.py --mark-read de-stromvkg-2026-09 --batch germany

For a country in the list, build_state_brief.py (update mode) adds without any flag:
- one whole-plant task on every brief: the country's mechanism and what an award means for
  GEM's status there (the rule, or "to confirm" with a fallback), so the plant's agent reports
  any bid or award it finds;
- a "Capacity auctions" block in briefs/_scope.md for the scope-wide agent: the results pages
  and the rounds whose results are out and not yet read, each to be read in full;
- the source id (the entry's `coverage_id`, default `capacity-auctions`) in the index, so
  state_gate.py gate `statewide-coverage` wants an answer in coverage.json for it.

A round's award list is matched to GEM through external_compare.py (record_type `award`, file
`<round id>awards_<YYYYMMDD>.csv` in work/external/). Once the batch that read a round is
assembled, --mark-read records it, so the round stops showing as due.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REGISTRY = REPO / "docs" / "reference" / "capacity_auctions.json"
DEFAULT_SOURCE_ID = "capacity-auctions"


def load(path=None) -> dict:
    p = Path(path) if path else REGISTRY
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8")).get("countries") or {}


def entry(country, path=None):
    """The country's entry (GEM country name, case-insensitive), or None."""
    for name, e in load(path).items():
        if name.lower() == (country or "").strip().lower():
            return dict(e, country=name)
    return None


def source_id(e) -> str:
    return e.get("coverage_id") or DEFAULT_SOURCE_ID


def due_rounds(e, today=None) -> list[dict]:
    """Rounds whose results date has passed and that no batch has read yet."""
    today = today or dt.date.today().isoformat()
    return [r for r in e.get("rounds") or []
            if r.get("results_date") and r["results_date"] <= today and not r.get("read_in")]


def rule_text(e) -> str:
    s = e.get("award_status") or {}
    if s.get("confirmed"):
        return f"GEM rule for {e['country']}: {s['rule']}"
    return f"What an award means for GEM's status in {e['country']} is not yet agreed. {s.get('rule') or ''}".strip()


def plant_task(e):
    """The (text, fields, checks) task every brief in the country carries."""
    text = (f"Capacity auctions: {e['country']} has the {e['mechanism']} ({e['runs_it']}). If a "
            "document shows this plant or one of its units bid in or won a round, report it: add it "
            "to Status Detail with the results document as the link. " + rule_text(e) + " "
            + (e.get("derated") or ""))
    s = e.get("award_status") or {}
    # A confirmed rule with no minimum status (Ireland) never moves Status.
    fields = ["Status Detail"] + (["Status"] if s.get("confirmed") and s.get("minimum_status") else [])
    return (text.strip(), fields, [])


def scope_block(e, batch_tag, today=None) -> list[str]:
    """Lines for briefs/_scope.md."""
    sid = source_id(e)
    L = [f"## Capacity auctions: {e['mechanism']}", "",
         f"Run by {e['runs_it']}. {rule_text(e)} {e.get('derated') or ''}".strip(), ""]
    if e.get("pages"):
        L += ["Results pages:", ""] + [f"- {p['name']}: {p['url']}" for p in e["pages"]] + [""]
    due = due_rounds(e, today)
    if due:
        L += ["Rounds with results out that no batch has read yet. Read each award list in full and "
              "match every gas or oil project in it to GEM. If the list is not already in "
              "work/external/ as an award file, write one (docs/reference/external_comparisons.md, "
              "record_type award) and run external_compare.py, or stage each finding directly: an "
              "awarded GEM plant is a status and Status Detail finding on that plant; an awarded or "
              "bidding project GEM lacks is an add.", ""]
        L += [f"- {r['id']}: {r['name']}. Results {r['results_date']}: {r.get('results_url') or 'link not recorded'}"
              for r in due] + [""]
    else:
        L += ["No round with results out is waiting to be read. Still check the results pages for a round "
              "published since the list was last updated, and say what you found.", ""]
    L += [f"Record what you read in batches/{batch_tag}/coverage.json under `sources`, id `{sid}`, as for "
          "the other statewide sources.", ""]
    if e.get("notes"):
        L += [e["notes"], ""]
    return L


def source_entry(e) -> dict:
    """The coverage source the gate wants answered."""
    first = (e.get("pages") or [{}])[0]
    return {"id": source_id(e), "name": f"{e['mechanism']} ({e['runs_it']})", "url": first.get("url", ""),
            "what": "Read the results pages and every round with results out; match each gas or oil "
                    "project to GEM."}


def mark_read(round_id, batch, path=None) -> bool:
    p = Path(path) if path else REGISTRY
    data = json.loads(p.read_text(encoding="utf-8"))
    for e in data["countries"].values():
        for r in e.get("rounds") or []:
            if r["id"] == round_id:
                r["read_in"] = f"batches/{batch} ({dt.date.today().isoformat()})"
                p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
                return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--due", action="store_true")
    g.add_argument("--country")
    g.add_argument("--mark-read", metavar="ROUND_ID")
    ap.add_argument("--batch", help="with --mark-read: the batch folder name that read the round")
    a = ap.parse_args()
    if a.mark_read:
        if not a.batch:
            sys.exit("ERROR: --mark-read needs --batch")
        if not mark_read(a.mark_read, a.batch):
            sys.exit(f"ERROR: no round {a.mark_read!r} in {REGISTRY}")
        print(f"{a.mark_read}: read in batches/{a.batch}")
        return
    if a.country:
        e = entry(a.country)
        if not e:
            sys.exit(f"{a.country}: no capacity auction entry in {REGISTRY}")
        print("\n".join(scope_block(e, "<tag>")))
        return
    rows = [(c, r) for c, e in load().items() for r in due_rounds(dict(e, country=c))]
    for c, r in rows:
        print(f"{c}: {r['id']} {r['name']}, results {r['results_date']} ({r.get('results_url') or 'no link'})")
    unconfirmed = sorted(c for c, e in load().items() if not (e.get("award_status") or {}).get("confirmed"))
    print(f"{len(rows)} round(s) due. Award rule to confirm: {', '.join(unconfirmed) or 'none'}.")


if __name__ == "__main__":
    main()
