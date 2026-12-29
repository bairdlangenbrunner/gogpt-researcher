#!/usr/bin/env python3
"""Check every staged owner and operator against a fresh pull of GEM's whole entity list.

Run it whenever an owner or operator card is staged, and again before a review page is
rebuilt (Baird 2026-12-28). The list is shared by every GEM tracker and every country and
other people add to it daily, so it is read from the live database each time and never
from the export.

    python scripts/owner_check.py --scope us-az --scope us-in
    python scripts/owner_check.py --all            # every batch on a review page

For each batch it writes `batches/<tag>/owner_check.json`:

    {"checked": "2026-12-28T16:05:00-05:00", "entities": 87689,
     "names": {"<name as staged>": {"act": "use", "id": "E100...", "gem": "NAES Corp"}
             | {"act": "ask", "name": .., "type": .., "near": [{"id":..,"gem":..}], "why": ..}
             | {"act": "create", "name": "Steele Energy Center", "type": "LLC",
                "etype": "legal entity", "related": [..]}}}

  use     GEM has it: the entity to pick, merged entities followed to the one kept.
  ask     GEM has a name so close that a new entry may be a duplicate (Microsoft against
          Microsoft Corp). The Chrome session asks Baird before it picks or creates.
  create  Nothing close. `name` is the company without its legal form, because the form
          has a separate Legal Entity Type dropdown, and `type` is the choice in it (blank
          when the source gives none).

A settled question goes in `review_app/owner_calls.json` ({"<staged name>": {"use": "E100..."}
or {"create": true}, plus "why"}), and is not asked again. The page builder carries the
result into the copied Chrome message, and `state_gate.py` gate `owner-check` fails when a
staged owner is missing from the file or the file is over a day old.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "gem-db-ops"))
ET = ZoneInfo("America/New_York")
COLS = ("Owner(s)", "Operator(s)")
CALLS = ROOT / "review_app" / "owner_calls.json"
FILE = "owner_check.json"
MAX_AGE_HOURS = 24
# how a legal form is spelled in a document, against the words of the web form's dropdown
SPELLED = {"corporation": "corp", "company": "co", "limited": "ltd", "incorporated": "inc", "l l c": "llc",
           "l p": "lp", "l l p": "llp", "limited liability company": "llc", "limited partnership": "lp"}
GOVERNMENT = re.compile(r"\b(city|town|village|county|borough) of\b|\b(authority|commission|department|agency|"
                        r"municipal utilit\w+|public utilit\w+|utility district|irrigation district|public power district)\b", re.I)
CITY = re.compile(r"^(city|town|village|borough|county) of\b(?!.*\b(utilit|power|electric|water|light))", re.I)


def norm(s):
    from gem_entities import norm as n
    return n(s)


@lru_cache(maxsize=400000)
def words(s):
    """Normalized words, with & and "and" dropped and dotted initials joined (L.L.C., L.P.)."""
    s = re.sub(r"\b((?:[A-Za-z]\.){2,})", lambda m: m.group(1).replace(".", ""), str(s or ""))
    return [w for w in norm(s).split() if w != "and"]


@lru_cache(maxsize=8)
def forms(types):
    return {" ".join(SPELLED.get(w, w) for w in words(t)): t for t in types if t not in ("Cooperative", "Board", "SF", "CA")}


@lru_cache(maxsize=8)
def endings(types):
    return {k.split()[-1] for k in forms(types)}


def split_legal(name, types):
    """("Steele Energy Center", "LLC") from "Steele Energy Center, LLC". The longest ending that is a
    choice in the dropdown wins, so "Consumers Energy Company LLC" is Co LLC. A name that would be
    left empty, or that ends in no known form, comes back whole with a blank type."""
    index = forms(tuple(types))
    toks = str(name or "").split()
    if len(toks) < 2:
        return " ".join(toks), ""
    last = words(toks[-1])
    if last and SPELLED.get(last[-1], last[-1]) not in endings(tuple(types)) and len(last[-1]) > 1:
        return " ".join(toks), ""
    for i in range(max(1, len(toks) - 5), len(toks)):
        tail = words(" ".join(toks[i:]))
        key = " ".join(SPELLED.get(w, w) for w in tail)
        key = SPELLED.get(" ".join(tail), key)
        if key in index and not (i and re.fullmatch(r"&|and", toks[i], re.I)):
            bare = " ".join(toks[:i]).rstrip(" ,&")
            if bare:
                return bare, index[key]
    return " ".join(toks), ""


def parse_owners(value):
    """The company names in an Owner(s) or Operator(s) cell, shares taken off."""
    return [n for n in (re.sub(r"\[[^\]]*\]", "", part).strip() for part in re.split(r";|(?<=\])\s*,", str(value or ""))) if n]


def staged_names(staging):
    """{name: [(record id, plant, column)]} for each owner and operator a batch proposes."""
    out = {}
    for lane in ("updates", "newplants", "newunits"):
        p = Path(staging) / f"staged_{lane}.json"
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for r in data if isinstance(data, list) else data.get("records", []):
            sets = [r.get("fields") or {}] + [(u.get("fields") or {}) for u in r.get("units") or [] if isinstance(u, dict)]
            for f in sets:
                for col in COLS:
                    if f.get(col) and str(f[col]) != str((r.get("current") or {}).get(col)):
                        for n in parse_owners(f[col]):
                            out.setdefault(n, []).append((r.get("record_id") or "", r.get("plant_name") or "", col))
    return out


class Matcher:
    def __init__(self, entities, types, calls=None):
        self.types, self.calls = types, {norm(k): v for k, v in (calls or {}).items()}
        self.by_id = {e["entity_id"]: e for e in entities}
        self.shows, self.full, self.bare, self.alias = {}, {}, {}, {}
        for e in entities:
            e = self.kept(e)
            b, t = split_legal(e["name"] or "", types)
            t = e["legal_type"] or t
            self.add(self.shows, " ".join(words(e["display_name"])), e)
            self.add(self.full, self.key(b, t), e)
            self.add(self.bare, " ".join(words(b)), e)
            for a in [e.get("name_local"), e.get("abbreviation")] + list(e.get("name_other") or []):
                if a:
                    self.add(self.alias, " ".join(words(split_legal(a, types)[0])), e)
        self.keys = [k for k in self.bare if len(k) > 3]
        self.first = {}
        for k in self.keys:
            self.first.setdefault(k.split()[0], []).append(k)

    def kept(self, e):
        for _ in range(5):
            if not e.get("merged_into") or e["merged_into"] not in self.by_id:
                break
            e = self.by_id[e["merged_into"]]
        return e

    @staticmethod
    def add(d, k, e):
        if k and all(x["entity_id"] != e["entity_id"] for x in d.setdefault(k, [])):
            d[k].append(e)

    @staticmethod
    def key(b, t):
        return " ".join(words(b)) + "|" + norm(t)

    @staticmethod
    def shown(e):
        return {"id": e["entity_id"], "gem": e["display_name"], "country": e.get("country") or ""}

    def check(self, name, country=""):
        call = self.calls.get(norm(name)) or {}
        bare, typ = split_legal(name, self.types)
        k = " ".join(words(bare))
        if call.get("use"):
            e = self.by_id.get(call["use"])
            if e:
                return {"act": "use", **self.shown(self.kept(e))}
        new = {"name": call.get("name") or bare, "type": call.get("type", typ),
               "etype": "legal entity" if typ or not GOVERNMENT.search(bare) else "state" if CITY.search(bare) else "state body"}
        # the name as GEM shows it, then the same name and legal form, then the same name where the source gave no form
        twin = self.bare.get(k, [])
        same = self.shows.get(" ".join(words(name))) or self.full.get(self.key(bare, typ)) or []
        if not same and not typ:
            same = ([e for e in twin if e.get("country") == country] or [e for e in twin if not e.get("country")]) if country else twin
        if call.get("create") and not same:
            return {"act": "create", **new}
        home = [e for e in same if country and e.get("country") == country]
        pick = same if len(same) == 1 else home if len(home) == 1 else []
        if pick:
            others = [e for e in twin if e is not pick[0] and (not e.get("country") or e["country"] == pick[0].get("country"))]
            out = {"act": "use", **self.shown(pick[0])}
            if others:
                out["twins"] = [self.shown(e) for e in others[:4]]
            return out
        if same:
            return {"act": "ask", **new, "near": [self.shown(e) for e in same[:5]], "why": "GEM has more than one entity with this name"}
        if twin:
            return {"act": "ask", **new, "near": [self.shown(e) for e in twin[:5]], "why": "GEM has this name with a different legal form or none"}
        if self.alias.get(k):
            return {"act": "ask", **new, "near": [self.shown(e) for e in self.alias[k][:5]], "why": "GEM lists this as another name of an entity"}
        close = self.close(k)
        starts = [x for x in self.first.get(k.split()[0], []) if x.startswith(k + " ") or (k.startswith(x + " ") and " " in x)] if k else []
        if close:
            return {"act": "ask", **new, "near": [self.shown(e) for x in close for e in self.bare[x]][:5], "why": "GEM has a name that is almost the same"}
        near = [self.shown(e) for x in sorted(starts, key=lambda x: abs(len(x) - len(k))) for e in self.bare[x]][:5]
        if near and not typ:
            # a trade name with no legal form may be shorthand for a company GEM has in full
            return {"act": "ask", **new, "near": near, "why": "GEM has longer or shorter forms of this name"}
        return {"act": "create", **new, **({"related": near} if near else {})}

    def close(self, k):
        from rapidfuzz import fuzz, process
        marks = lambda s: [w for w in s.split() if re.fullmatch(r"\d+|[ivx]+|[a-z]|north|south|east|west", w)]  # noqa: E731
        hits = process.extract(k, self.keys, scorer=fuzz.ratio, limit=8, score_cutoff=91)
        return [h[0] for h in hits if marks(h[0]) == marks(k)
                and fuzz.ratio(h[0].split()[0], k.split()[0]) >= 88]  # Tilton is not Triton, but Datacentres is Data Centers


def pull():
    """(entities, dropdown choices), read from the live database now."""
    import gem_entities as g
    from sqlalchemy import text
    ents = g.fetch_entities(g._engine(600000))
    with g._engine(60000).connect() as cx:
        types = [r[0] for r in cx.execute(text("select type from legal_entity_type")) if r[0]]
    return ents, types


def load(staging):
    """The check file of a staging folder's batch, or {}."""
    p = Path(staging).parent / FILE
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def age_hours(data, now=None):
    try:
        return ((now or datetime.now(ET)) - datetime.fromisoformat(data["checked"])).total_seconds() / 3600
    except (KeyError, ValueError, TypeError):
        return None


def country_of(staging):
    for lane in ("updates", "newplants", "newunits"):
        p = Path(staging) / f"staged_{lane}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for r in d if isinstance(d, list) else d.get("records", []):
                if r.get("country"):
                    return r["country"]
    return ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scope", action="append", default=[])
    ap.add_argument("--all", action="store_true", help="every batch listed in review_app/artifacts.json")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    dirs = [ROOT / "batches" / s / "staging" for s in a.scope]
    if a.all:
        pages = json.loads((ROOT / "review_app" / "artifacts.json").read_text(encoding="utf-8"))["pages"]
        dirs += [ROOT / d for d in dict.fromkeys(d for p in pages for d in p["dirs"])]
    if not dirs:
        ap.error("name at least one --scope, or --all")
    ents, types = pull()
    calls = json.loads(CALLS.read_text(encoding="utf-8")) if CALLS.exists() else {}
    m, stamp = Matcher(ents, types, calls), datetime.now(ET).isoformat(timespec="seconds")
    for d in dirs:
        names, country = staged_names(d), country_of(d)
        res = {n: m.check(n, country) for n in sorted(names)}
        (d.parent / FILE).write_text(json.dumps({"checked": stamp, "entities": len(ents), "names": res}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        tally = {act: [n for n in res if res[n]["act"] == act] for act in ("use", "ask", "create")}
        print(f"{d.parent.name}: {len(tally['use'])} in GEM, {len(tally['ask'])} to ask about, {len(tally['create'])} to create")
        if a.quiet:
            continue
        for act in ("ask", "create"):
            for n in tally[act]:
                r = res[n]
                near = ", ".join(f"{x['gem']} ({x['id']})" for x in r.get("near") or r.get("related") or [])
                print(f"  {act}: {n}  ->  name {r['name']!r}, type {r['type'] or 'blank'}" + (f"  |  near: {near}" if near else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
