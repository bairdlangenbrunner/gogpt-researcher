"""
Shared parts of the Alabama (us-al) harvesters: the same shapes as scopes/us-ga/ga_lib.py and scopes/us-nj/njde_lib.py (psc_dockets.json,
local_records.json, facilities.json), so scripts/build_state_brief.py and scripts/data_center_fleets.py read them unchanged.

Georgia's library is loaded by path under its own module name (a private copy, so patching it here never reaches the Georgia scope), and
this module adds Alabama's hand-checked plant name patterns and an Alabama location test. Every other name falls through to the Georgia
module (`import al_lib as lib; lib.write_local_outputs(...)`).

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import al_lib as lib

Nothing here is cited; the addresses the harvesters print are the addresses a note may cite.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402

_ga = load_scope_module("us-ga", "ga_lib", alias="ga_lib_loaded_for_us_al")

STATE = "Alabama"
SCOPE = "us-al"
UA = _ga.UA

# GEM plant id -> name regexes that tie a docket filing, permit or meeting record to the plant. A hand list replaces the automatic one.
# The Alabama Power 2022 IRP placeholder plant is left out on purpose: the sweep resolves it against the plan and the commission dockets.
PLANT_EXTRA = {
    "L100000103776": [r"plant barry", r"barry (steam|electric|generating|plant|unit)", r"james m\.? barry"],
    "L100000401530": [r"calhoun (energy|power|facility|center)", r"\bcalhoun\b.*(turbine|plant)"],
    "L100000103777": [r"\blowman\b", r"charles r\.? lowman"],
    "L100000103778": [r"colbert (fossil|combustion|plant|reservation)", r"\bcolbert\b.*(turbine|cts?\b|fossil)"],
    "L100000401843": [r"decatur energy"],
    "L100000402284": [r"e\.? ?b\.? harris", r"harris (electric|generating)"],
    "L100000103779": [r"gadsden (steam|plant)"],
    "L100000103780": [r"gaston (steam|plant|electric|unit)", r"e\.? ?c\.? gaston", r"plant gaston"],
    "L100000401697": [r"general electric plastic", r"ge plastic"],
    "L100000103782": [r"greene county (steam|plant|electric)"],
    "L100000402286": [r"franklin (combined|power|energy)", r"h\.? allen franklin"],
    "L100000401944": [r"hillabee"],
    "L100000402098": [r"hog bayou"],
    "L100001088870": [r"longleaf"],
    "L100000402210": [r"mcintosh"],
    "L100000402211": [r"mcwilliams"],
    "L100000402522": [r"morgan energy"],
    "L100000401620": [r"central alabama (generating|station|power)", r"tenaska central"],
    "L100000401621": [r"lindsay hill"],
    "L100000401698": [r"theodore cogen", r"\btheodore\b.*cogen"],
    "L100000402366": [r"walton discover"],
    "L100000401699": [r"washington county cogen"],
    "L100000103781": [r"\bgorgas\b"],
    "L100000103783": [r"\bmiller (steam|plant|electric)", r"\bmiller\b.*(steam|plant)"],
    "L100000103784": [r"mobile energy"],
    "L100000103785": [r"widows creek"],
}

# Coal-only plants (and one retired coal plant) that sit in the unfiltered export only. They are never researched except for a gas unit on the
# site (a conversion or a new turbine at a coal plant), so the harvesters read them by name to find that.
COAL_IDS = ["L100000103781", "L100000103783", "L100000103784", "L100000103785"]


def load_all_plants():
    """The scope's scoped plants plus the coal-only plants from the unfiltered export, so a name search also covers the coal sites."""
    plants = _ga.load_plants(STATE)
    have = {p["id"] for p in plants}
    for p in _ga.load_plants(STATE, csv_path=str(_ga.CSV).replace("_scoped", "")):
        if p["id"] in COAL_IDS and p["id"] not in have:
            plants.append(p)
    return plants


LOCATION_RX = re.compile(r"located (at|in|on|near)|county, alabama|, al\b|acres?|latitude|longitude", re.I)


def _doc_facts(text):
    facts = _orig_doc_facts(text)
    facts["location"] = _ga.pick_lines(text, LOCATION_RX, 5, hi=300)
    return facts


_orig_doc_facts = _ga.doc_facts
_ga.doc_facts = _doc_facts  # docket_record and the matchers inside the private copy see the Alabama test


def __getattr__(name):
    return getattr(_ga, name)
