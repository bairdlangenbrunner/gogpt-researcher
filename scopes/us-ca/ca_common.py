"""Shared parts of the California harvesters (harvest_cec.py, harvest_permits.py, harvest_local.py): the plant list, name
matching, date reading, the lead names and one saved-file helper that logs every download.

California has no single air permit system and no single siting system. The Energy Commission, thirty-five air districts
and hundreds of cities each keep their own records, so every harvester reads one family of sources and writes the same
facility shape (see slim()) so build_state_brief.py --harvest and data_center_fleets.py can read them together.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, clean_ws, log_download, norm_county  # noqa: E402,F401

SCOPE = "us-ca"
WORK = REPO / "scopes" / SCOPE / "work"
STATE = "California"

SUFFIX = re.compile(r"\s+(power (plant|station|project)|energy (center|facility|project)|generating (station|plant|facility)|"
                    r"generation station|cogeneration (power )?(station|project|facility)|peaker (power )?(plant|station|project)|"
                    r"peaking (power )?(station|facility)|power|energy|project|facility|limited|llc|inc|lp|data center( power station)?|"
                    r"hybrid power station|critical energy center|reliability center|resource center)$", re.I)
GENERIC = {"california", "valley", "power", "energy", "center", "plant", "station", "creek", "river", "mountain", "ripon", "gilroy", "lodi",
           "oxnard", "sacramento", "yuba", "stanton", "harbor", "carson", "midway", "delano", "panoche", "olive", "lake", "canyon"}

# Leads named in the 2026-12-08 plan and found by search. key -> names that must appear in a facility name, company or hint.
LEADS = {
    "avaio-pittsburg": ["AVAIO", "Pittsburg Backup", "Pittsburg Data Hub"],
    "bowers": ["Bowers Backup", "Bowers Data"],
    "charcot": ["Charcot"],
    "vernon-backup": ["Vernon Backup", "Goodman Energy Park", "GIC Vernon"],
    "silver-creek": ["Silver Creek Backup", "Hellyer"],
    "ca3": ["CA3 Backup"],
    "northtown": ["NorthTown Backup", "Northtown Backup"],
    "inyokern": ["Inyokern"],
    "great-oaks": ["Great Oaks"],
    "mclaren": ["McLaren", "Mclaren"],
    "laurelwood": ["Laurelwood"],
    "stack-trade-zone": ["Trade Zone"],
    "amazon-gilroy": ["Amazon Data Services", "Camino Arroyo"],
    "microsoft-san-jose": ["Alviso-Milpitas", "Alviso Milpitas"],
    "vantage-santa-clara": ["Vantage Data", "Walsh Avenue"],
}
GEN_EQUIP = re.compile(r"turbine|engine|generator|genset|combustion|boiler|cogeneration|ic engine|diesel|natural gas", re.I)
POWER_NAME = re.compile(r"power|energy|electric|generat|cogen|peaker|turbine|data ?cent|backup|utility|irrigation district|"
                        r"water and power|refinery|equinix|vantage|stack|digital realty|amazon|microsoft|google|switch|cyrusone|qts|aligned", re.I)


def iso_date(s):
    """'12/4/2026', '11/26/26', '2026-12-04', 'December 4, 2026', '18-MAY-26' -> 'YYYY-MM-DD' ('' when none)."""
    s = clean_ws(s)
    months = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
    if m:
        y = int(m.group(3))
        y += 2000 if y < 100 else 0
        return f"{y:04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.match(r"(\d{1,2})-([A-Za-z]{3})[A-Za-z]*-(\d{2,4})", s)
    if m and m.group(2).lower() in months:
        y = int(m.group(3))
        y += 2000 if y < 100 else 0
        return f"{y:04d}-{months[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
    m = re.match(r"([A-Za-z]{3})[A-Za-z.]*\s+(\d{1,2}),?\s+(\d{4})", s)
    if m and m.group(1).lower() in months:
        return f"{int(m.group(3)):04d}-{months[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"
    return ""


def name_terms(name):
    """Search and match terms for a GEM plant name: the full name and the name without its generic tail."""
    n = clean_ws(name)
    if not n:
        return []
    n = re.sub(r"\s*\((ca|california)\)", "", n, flags=re.I)
    terms, core = {n.lower()}, n
    for _ in range(3):
        nc = SUFFIX.sub("", core).strip()
        if nc == core:
            break
        core = nc
    if core and len(core) >= 5:
        terms.add(core.lower())
    return [t for t in sorted(terms, key=len, reverse=True) if not (len(t.split()) == 1 and (t in GENERIC or len(t) < 5))]


def term_in(term, text):
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", (text or "").lower()))


def load_plants(csv_path=None):
    """The California plants of the scoped export: id, name, match terms, owner, city, county, unit count and capacity."""
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == STATE]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        cap = pd.to_numeric(rows["Capacity (MW)"], errors="coerce").sum()
        out.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                    "owner": clean_ws(str(r.get("Owner(s)", "") or "")), "county": norm_county(str(r.get("Local area (taluk, county)", "") or "")),
                    "city": clean_ws(str(r.get("City", "") or "")), "units": len(rows), "mw": round(float(cap), 1)})
    return out


def match(fac, plants):
    """(plants matched, lead keys matched). A name match is a lead for the researcher to confirm, never a fact."""
    text = " ".join([fac.get("name", ""), fac.get("company", ""), fac.get("hint", "")])
    mp = [p for p in plants if any(term_in(t, text) for t in p["terms"])]
    ml = [k for k, names in LEADS.items() if any(term_in(n.lower(), text) for n in names)]
    return mp, ml


def power_like(fac):
    n = fac.get("name") or ""
    return bool(POWER_NAME.search(n) or fac.get("sic") in ("4911", "4931", "7374") or "4911" in " ".join(fac.get("codes") or [])
                or any(GEN_EQUIP.search(e) for e in fac.get("equipment") or []))


def save_text(path, text, url, route):
    """Write a downloaded document's text and log it in scopes/us-ca/downloads.jsonl."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    log_download(path, url, route)
    return path
