"""
Record a question that was settled in a chat, so its card on the review page shows a decision.

    python review_app/settle.py <record_id> --note "Answered. ..." [--call dismissed] [--dry-run] [--replace]

For an item card (a question, a watch item or an owner to create), not for an edit. It appends one call to the store spreadsheet's `log` tab first (origin 'chat') and then to the staging dir's review_log.jsonl, like every other decision. A settled question is `dismissed` with a note that starts "Answered." and gives the answer; `confirmed` means the question still stands for follow-up. An item that already has a call is left alone unless --replace.

Afterwards rebuild and publish the pages that show the batch (`build_all.py --check` names them).
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p in (ROOT / "scripts", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import ledger  # noqa: E402
import review_data  # noqa: E402
import store  # noqa: E402

LANES = ("qa", "monitor", "entity")


def staging_dir(record_id):
    """The one staging dir whose item files hold this record id."""
    needle = f'"{record_id}"'
    hits = sorted({f.parent for lane in LANES for f in ROOT.glob(f"batches/*/staging*/staged_{lane}.json")
                   if needle in f.read_text(encoding="utf-8")})
    if len(hits) != 1:
        raise SystemExit(f"{record_id}: found in {len(hits)} staging dirs, expected 1: {[str(h) for h in hits]}")
    return hits[0]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("record_id")
    ap.add_argument("--note", required=True, help="plain language; say what the answer is")
    ap.add_argument("--call", default="dismissed")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replace", action="store_true", help="record over an existing call")
    args = ap.parse_args(argv)

    d = staging_dir(args.record_id)
    ds = review_data.build([d], str(ROOT / "scripts" / "gem_export_gogpt_scoped.csv"))
    dirs = store.dir_paths(ds, ROOT)
    store.overlay(ds, dirs)
    found = [(k, obj) for k, (_, obj, grp) in store.index(ds).items() if grp == "items" and obj.get("record_id") == args.record_id]
    if len(found) != 1:
        raise SystemExit(f"{args.record_id}: {len(found)} item cards with this id (an edit is decided on the page, not here)")
    key, item = found[0]
    if item.get("call") and item.get("reviewed") and not args.replace:
        print(f"already decided: {item['call']} by {item.get('decided_by')} on {item.get('decided_at')}; nothing written")
        return
    if args.dry_run:
        print(f"would record {args.call} on {key}: {args.note}")
        return

    email = ledger.whoami()
    if not email:
        raise SystemExit("cannot read which account writes the store (gws-gem-write); nothing written")
    led = ledger.Ledger.for_data(ds, "chat", reviewer_email=email)
    if led is None:
        raise SystemExit("no store configured (review_app/google.json); nothing written")
    recs = store.record_items([{"key": key, "call": args.call, "note": args.note}], ds, email, dirs=dirs, sink=led.sink)
    print(f"recorded {recs[0]['call']} by {recs[0]['reviewer']} in the store (row {recs[0].get('row')}) and {d.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
