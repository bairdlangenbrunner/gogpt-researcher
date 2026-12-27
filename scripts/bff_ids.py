"""Beyond Fossil Fuels (BFF) gasDB IDs for GEM plants: the ones GEM already holds and the
missing ones the GEM-BFF crosswalk is sure of.

GEM stores BFF IDs in the two Other IDs columns: "Beyond Fossil Fuels: DE-168" in
Other IDs (location), "Beyond Fossil Fuels: DE-168-1" in Other IDs (unit). The review page
lists them on each plant it suggests a change to, so the reviewer can type a missing one into
the web form while the plant is open (Dan O'Beirne, 2026-12-21). An ID is never a suggestion
of its own: a plant with nothing else to change gets no card for it.

Where the crosswalk comes from: Dan's GEM-BFF R project. The newest
`bff-to-gem-mapping-<date>.csv` (the crosswalk) and `gasDB_units-<date>.csv` (BFF's own unit
list, for the coordinates) are read from the first folder that has them:
`$GOGPT_BFF_DIR`, `work/external/bff/`, `../GEM-BFF/data/` (searched recursively). With
neither file, every plant shows only the IDs GEM already holds.

A missing unit ID counts as sure only when every test passes:
  1. the crosswalk row pairs this GEM unit with a BFF unit ID (a "XX-n-n" code);
  2. the row's "GEM unit ID in BFF if different" is blank (BFF names no other GEM unit);
  3. the row's Comments are blank or only "GEM does not have BFF ID" (anything else, such as
     "BFF excluded", "renamed" or "to review", is a known doubt);
  4. the BFF unit is in BFF's newest unit list and its point is within 3 km of GEM's;
  5. no unit at another GEM plant already carries that BFF unit ID;
  6. the BFF plant code is not already on another GEM plant or its units, and when this plant already has
     BFF plant codes, it is one of them.
A missing plant code is suggested when the plant has none, its units' BFF codes (held and
sure) all share one BFF plant, and no other GEM plant carries that code or a unit code under it.

A plant GEM does not track yet (a new row) is matched against the BFF units no GEM unit holds and
the crosswalk pairs with no GEM unit (Dan O'Beirne 2026-12-21: keep the two datasets matched).
A new plant gets a BFF plant code only when exactly one BFF plant in its country passes both tests:
  1. names: the distinctive words of one name (generic words such as power, station, plant, data
     center and company forms dropped) are all among the other's, in BFF's English or local name;
  2. place: the two points are within 3 km, or, with no GEM point, the totals agree within 5 percent.
Its units then get BFF unit codes: a one-unit plant takes BFF's one free unit; otherwise a unit
takes the BFF unit with the same name (letters and digits only, "timepoint" and brackets dropped)
or the only one with its capacity (within 2 percent). A new unit at a plant GEM tracks is paired
the same way with the free units of the BFF plants that plant already holds. Anything less is left.

Run on its own to list what it would suggest:
  python scripts/bff_ids.py --country Germany
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

LABEL = "Beyond Fossil Fuels"
MAX_KM = 3.0
OK_COMMENTS = {"", "gem does not have bff id"}
UNIT_CODE = re.compile(r"^[A-Z]{2}-\d+-\d+[A-Za-z]?$")
# any label that starts "Beyond Fossil Fuels" ("Beyond Fossil Fuels (on converted unit): IE-33-1" too)
HELD = re.compile(r"Beyond Fossil Fuels[^:,]*:\s*([A-Z]{2}-\d+(?:-\d+[A-Za-z]?)?)")


def _dirs():
    env = os.environ.get("GOGPT_BFF_DIR")
    out = [Path(env)] if env else []
    root = paths.repo_root()
    return out + [root / "work" / "external" / "bff", root.parent / "GEM-BFF" / "data"]


def _newest(pattern):
    for d in _dirs():
        if d.is_dir():
            hits = sorted(d.rglob(pattern))
            if hits:
                return hits[-1]
    return None


def _read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def held(cell):
    """The BFF codes in one Other IDs cell, in order."""
    out = []
    for c in HELD.findall(cell or ""):
        if c not in out:
            out.append(c)
    return out


def _km(a, b):
    try:
        la1, lo1, la2, lo2 = (math.radians(float(x)) for x in (*a, *b))
    except (TypeError, ValueError):
        return None
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


class Crosswalk:
    def __init__(self, all_rows):
        """all_rows: every export row (the unfiltered export, so codes held at any plant count)."""
        mp, units = _newest("bff-to-gem-mapping-*.csv"), _newest("gasDB_units-*.csv")
        self.source = mp.name if mp else ""
        self.by_gem = {}
        for r in _read(mp) if mp else []:
            for uid in re.split(r"[,\s]+", r.get("GEM unit ID", "")):
                if uid:
                    self.by_gem.setdefault(uid, []).append(r)
        self.units = _read(units) if units else []
        self.points = {r["BFF unit ID"]: (r.get("Latitude"), r.get("Longitude")) for r in self.units}
        paired = {r.get("BFF unit ID") for ms in self.by_gem.values() for r in ms}
        # which GEM plant holds each BFF code now
        self.unit_at, self.plant_at, self.bplant_units_at = {}, {}, {}
        for row in all_rows:
            lid = str(row.get("GEM location ID") or "").strip()
            for c in held(row.get("Other IDs (unit)")):
                self.unit_at.setdefault(c, set()).add(lid)
                self.bplant_units_at.setdefault(c.rsplit("-", 1)[0], set()).add(lid)
            for c in held(row.get("Other IDs (location)")):
                self.plant_at.setdefault(c, set()).add(lid)
        # BFF units no GEM unit holds and the crosswalk pairs with none: what a new row can match
        self.free = {}
        for u in self.units:
            code = u.get("BFF unit ID", "")
            if UNIT_CODE.match(code) and code not in self.unit_at and code not in paired:
                self.free.setdefault(code.rsplit("-", 1)[0], []).append(u)

    def sure_unit(self, row, lid, plant_codes):
        """The crosswalk's BFF unit codes for one export row that pass every test, minus the ones held."""
        uid = str(row.get("GEM unit ID") or "").strip()
        have = set(held(row.get("Other IDs (unit)")))
        out = []
        for m in self.by_gem.get(uid, []):
            code, bplant = m.get("BFF unit ID", ""), m.get("BFF plant ID", "")
            if not UNIT_CODE.match(code) or code in have or code in out:
                continue
            if m.get("GEM unit ID in BFF if different") or m.get("Comments", "").strip().lower() not in OK_COMMENTS:
                continue
            if code not in self.points:
                continue
            d = _km((row.get("Latitude"), row.get("Longitude")), self.points[code])
            if d is None or d > MAX_KM:
                continue
            if self.unit_at.get(code, set()) - {lid}:
                continue
            bplant = bplant or code.rsplit("-", 1)[0]
            if (self.plant_at.get(bplant, set()) | self.bplant_units_at.get(bplant, set())) - {lid} or (plant_codes and bplant not in plant_codes):
                continue
            out.append(code)
        return out

    def plant(self, lid, rows):
        """{"plant": {"have": [...], "add": code or ""}, "units": [{gem_unit_id, unit_name, have, add}], "source"}
        for one GEM plant's export rows, or None when it holds no BFF code and the crosswalk is sure of none."""
        plant_codes = []
        for r in rows:
            for c in held(r.get("Other IDs (location)")):
                if c not in plant_codes:
                    plant_codes.append(c)
        units, all_unit_codes = [], []
        for r in rows:
            have = held(r.get("Other IDs (unit)"))
            add = self.sure_unit(r, lid, plant_codes)
            all_unit_codes += have + add
            if have or add:
                units.append({"gem_unit_id": str(r.get("GEM unit ID") or "").strip(),
                              "unit_name": str(r.get("Unit name") or "").strip(), "have": have, "add": add})
        add_plant = ""
        bplants = {c.rsplit("-", 1)[0] for c in all_unit_codes}
        if not plant_codes and len(bplants) == 1:
            bp = next(iter(bplants))
            if not ((self.plant_at.get(bp, set()) | self.bplant_units_at.get(bp, set())) - {lid}):
                add_plant = bp
        if not (plant_codes or add_plant or units):
            return None
        return {"plant": {"have": plant_codes, "add": add_plant}, "units": units, "source": self.source}


GENERIC = {"power", "station", "plant", "powerplant", "kraftwerk", "hkw", "heizkraftwerk", "gud", "bhkw", "cogeneration", "chp",
           "data", "center", "centre", "campus", "energy", "energie", "ltd", "limited", "gmbh", "ag", "plc", "co", "kg", "se",
           "the", "and", "of", "und", "der", "die", "das", "ocgt", "ccgt", "gas", "backup", "station"}


def _words(name):
    return {w for w in re.findall(r"[a-z0-9]+", _fold(name)) if w not in GENERIC and len(w) > 1}


def _fold(s):
    s = str(s or "").lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss"), ("é", "e"), ("á", "a"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        s = s.replace(a, b)
    return s.replace("ae", "a").replace("oe", "o").replace("ue", "u")


def _uname(name):
    s = re.sub(r"\(.*?\)", "", _fold(name))
    s = re.sub(r"timepoint\s*\d+", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def _num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None


def _close(a, b, tol):
    return a is not None and b is not None and b > 0 and abs(a - b) <= tol * b


def _pair_units(new_units, free):
    """[(new unit name, [BFF codes])] for the new units a BFF unit is sure for (see the docstring)."""
    out, used = [], set()
    if len(new_units) == 1 and len(free) == 1:
        return [(new_units[0][0], [free[0]["BFF unit ID"]])]
    for name, cap in new_units:
        hit = [u for u in free if _uname(u.get("Unit name")) and _uname(u.get("Unit name")) == _uname(name)]
        if len(hit) != 1:
            hit = [u for u in free if _close(_num(u.get("Capacity (MW)")), cap, 0.02)]
            if len(hit) != 1 or sum(1 for _, c in new_units if _close(c, _num(hit[0].get("Capacity (MW)")), 0.02)) != 1:
                hit = []
        if hit and hit[0]["BFF unit ID"] not in used:
            used.add(hit[0]["BFF unit ID"])
            out.append((name, [hit[0]["BFF unit ID"]]))
    return out


def _cw_new_plant(self, country, name, point, new_units):
    """{"plant": {"have": [], "add": code}, "units": [{unit_name, have, add}], "source"} for a plant GEM does not track, or None."""
    words = _words(name)
    total = sum(c for _, c in new_units if c) or None
    hits = []
    for bp, us in self.free.items():
        if not us or us[0].get("Country") != country or self.plant_at.get(bp) or self.bplant_units_at.get(bp):
            continue
        names = [_words(us[0].get("Plant name")), _words(us[0].get("Plant name local"))]
        if not words or not any(n and (n <= words or words <= n) for n in names):
            continue
        d = _km(point, (us[0].get("Latitude"), us[0].get("Longitude"))) if point and all(point) else None
        if d is not None:
            ok = d <= MAX_KM
        else:
            ok = not (point and all(point)) and _close(total, sum(_num(u.get("Capacity (MW)")) or 0 for u in us), 0.05)
        if ok:
            hits.append(bp)
    if len(hits) != 1:
        return None
    pairs = _pair_units(new_units, self.free[hits[0]])
    return {"plant": {"have": [], "add": hits[0]}, "units": [{"gem_unit_id": "", "unit_name": n, "have": [], "add": c} for n, c in pairs],
            "source": self.source}


def _cw_new_units(self, lid, plant_rows, new_units):
    """{"units": [...], "source"} for new units at a plant GEM tracks, from the free units of the BFF plants it holds, or None."""
    bps = set()
    for r in plant_rows:
        bps.update(held(r.get("Other IDs (location)")))
        bps.update(c.rsplit("-", 1)[0] for c in held(r.get("Other IDs (unit)")))
    free = [u for bp in sorted(bps) if not ((self.plant_at.get(bp, set()) | self.bplant_units_at.get(bp, set())) - {lid})
            for u in self.free.get(bp, [])]
    pairs = _pair_units(new_units, free) if free else []
    if not pairs:
        return None
    return {"plant": {"have": [], "add": ""}, "units": [{"gem_unit_id": "", "unit_name": n, "have": [], "add": c} for n, c in pairs],
            "source": self.source}


Crosswalk.new_plant = _cw_new_plant
Crosswalk.new_units = _cw_new_units


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--country", required=True)
    ap.add_argument("--csv", default=None, help="export csv (default: the unfiltered export)")
    a = ap.parse_args()
    rows = _read(a.csv or paths.gem_export_csv())
    cw = Crosswalk(rows)
    print(f"crosswalk: {cw.source or 'not found'}")
    by = {}
    for r in rows:
        if r.get("Country/Area") == a.country:
            by.setdefault(r.get("GEM location ID", ""), []).append(r)
    n = 0
    for lid, rs in sorted(by.items()):
        b = cw.plant(lid, rs)
        if not b or not (b["plant"]["add"] or any(u["add"] for u in b["units"])):
            continue
        n += 1
        print(f"{lid} {rs[0].get('Plant name')}: plant {b['plant']['add'] or '(held: ' + ', '.join(b['plant']['have']) + ')'}")
        for u in b["units"]:
            if u["add"]:
                print(f"    {u['gem_unit_id']} {u['unit_name']}: {', '.join(u['add'])}")
    print(f"{n} plants with an ID to add")


if __name__ == "__main__":
    main()
