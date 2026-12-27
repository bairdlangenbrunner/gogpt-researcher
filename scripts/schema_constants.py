"""
Shared GOGPT column-name sets and controlled vocabulary — canonical source for
the read-only column lists and enum values used by pull_gem_db.py,
scope_filter.py, worklist.py, qc_checks.py, and build_review_package.py.

Column names are the exact gem_export_gogpt.csv header strings (the 91-column
layout in gem-db-ops/gem_all_fields.py GOGPT_COLUMNS); enum values follow the
GOGPT Editing Manual (September 2026) — see docs/reference/controlled_vocab.md and
docs/reference/lifecycle_rules.md. Enum casing in the live export can drift;
compare case-insensitively and update here if verification against a fresh
pull shows different display strings.
"""

# GEM-computed / DB-assigned columns. The build script must never write these
# (a blank here is not actionable research-wise — the backend assigns or
# recomputes them; IDs are auto-generated on record creation).
COMPUTED_COLUMNS = {
    "GEM location ID", "GEM unit ID",
    "Wiki URL",
    "Last Updated", "Researcher", "Research status",
    "Operator GEM Entity ID", "Owner(s) GEM Entity ID", "Parent GEM Entity ID",
    "Parent(s)",  # derived from the owner entity graph
    "Linked Projects",
    "Owner Share Imputed", "Parent Share Imputed",  # Y/blank flags set by the pull
    "Subregion", "Region",  # derived from Country/Area
}

# "Do not research" per the Editing Manual (hydrogen lane is explicitly
# deprioritized) — never write or flag as missing.
OUT_OF_SCOPE_COLUMNS = {
    "Hydrogen capable?", "Hydrogen Notes", "Hydrogen Data Source",
    "H2 ready turbine (%)?", "MOU for H2 supply?", "Contract for H2 supply?",
    "Financing for supply of H2?",
    "Co-located with electrolyzer/H2 production facility?",
    "What % of H2 blending currently?", "H2 Criteria Data Source",
}

READ_ONLY_COLUMNS = COMPUTED_COLUMNS | OUT_OF_SCOPE_COLUMNS

# --- Status vocabulary (lifecycle_rules.md) --------------------------------
# In-development statuses are the research priority; inferred variants are
# staged by the researcher after the worklist.py date-arithmetic flags them.
# The live DB stores the inferred variants with a plain hyphen
# ("shelved - inferred 2 y"); the Editing Manual prints an en-dash. Accept both.
STATUSES_IN_DEVELOPMENT = {"announced", "pre-construction", "construction"}
STATUSES_OPERATING = {"operating"}
STATUSES_PAUSED = {"shelved", "shelved - inferred 2 y",
                   "shelved – inferred 2 y", "mothballed"}
STATUSES_ENDED = {"cancelled", "cancelled - inferred 4 y",
                  "cancelled – inferred 4 y", "retired"}
STATUSES = (STATUSES_IN_DEVELOPMENT | STATUSES_OPERATING
            | STATUSES_PAUSED | STATUSES_ENDED)

# Start year must be blank for these. A projected start year is not a start
# year: it is a scheduled event (Event Year = the projected year, Source Year =
# the year the source reported it) and is staged as a new scheduled event entry.
STATUSES_NO_START_YEAR = {"shelved", "shelved - inferred 2 y",
                          "shelved – inferred 2 y",
                          "cancelled", "cancelled - inferred 4 y",
                          "cancelled – inferred 4 y"}

# --- Technology vocabulary --------------------------------------------------
# Turbine/Engine Technology display values (abbreviation -> meaning).
TECHNOLOGIES = {
    "CC": "combined cycle",
    "GT": "gas turbine (frame-type, simple cycle)",
    "AGT": "aeroderivative gas turbine (entered as gas turbine: the web form has no AGT option)",
    "ST": "steam turbine",
    "IC": "internal combustion (reciprocating engines)",
    "ICCC": "internal combustion in combined cycle",
    "ISCC": "integrated solar combined cycle",
    "AFC": "Allam-Fetvedt Cycle",
}

# The live export stores the LONG form for the common technologies and the
# abbreviation only for the rare ones (observed 2026-07-27: "combined cycle",
# "gas turbine", "steam turbine", "internal combustion", "unknown", plus
# ICCC/ISCC/AFC). Accept both forms everywhere. The web form's Technology
# dropdown has no aeroderivative option, so an aeroderivative set is staged as
# "gas turbine" and that long form is not accepted. Interim choice pending the
# GOGPT leads (2026-11-07); see docs/reference/controlled_vocab.md.
TECHNOLOGY_LONG_FORMS = {
    "combined cycle", "gas turbine",
    "steam turbine", "internal combustion",
    "internal combustion combined cycle", "integrated solar combined cycle",
    "allam-fetvedt cycle", "unknown",
}

# --- Fuel vocabulary ---------------------------------------------------------
FUELS_FOSSIL_GAS = {
    "natural gas", "LNG", "coalbed methane", "gaseous propane",
    "waste heat from natural gas",
}
FUELS_FOSSIL_LIQUIDS = {
    "crude oil", "diesel", "fuel oil", "gasoline", "heavy fuel oil",
    "jet fuel", "kerosene", "light fuel oil", "LPG", "naphtha",
    "petroleum coke", "waste/other oil",
}
FUELS_BYPRODUCT = {"blast furnace gas", "coke oven gas"}
FUELS_HYDROGEN = {"hydrogen"}
GOGPT_FUELS = (FUELS_FOSSIL_GAS | FUELS_FOSSIL_LIQUIDS
               | FUELS_BYPRODUCT | FUELS_HYDROGEN)

# The live export writes fuel cells as comma-separated "category: detail"
# tokens ("fossil gas: natural gas, fossil liquids: fuel oil"). Category
# membership decides scope; the detail sets above cover bare-detail values
# (as the Editing Manual writes them, e.g. in staged records).
GOGPT_FUEL_CATEGORIES = {"fossil gas", "fossil liquids", "industrial by-product"}
NON_GOGPT_FUEL_CATEGORIES = {"coal", "bioenergy", "biomass", "waste",
                             "nuclear", "geothermal", "solar", "wind", "hydro"}

# Fuel tokens that indicate a NON-GOGPT combustion unit (coal/GCPT,
# bioenergy/GBPT) — used only by scope_filter.py's offline fallback.
NON_GOGPT_FUEL_HINTS = {
    "coal", "bituminous", "subbituminous", "sub-bituminous", "lignite",
    "anthracite", "coal refuse", "waste coal",
    "biomass", "biogas", "bagasse", "wood", "agricultural", "municipal solid waste",
}

# --- Capacity inclusion thresholds (MW) -------------------------------------
CAPACITY_THRESHOLD_MW = 50        # global floor (nameplate or installed electrical MW, per unit / per set)
CAPACITY_THRESHOLD_EU_UK_MW = 20  # EU + UK use a lower per-unit bar

EU_UK_COUNTRIES = {
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia",
    "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Germany",
    "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania",
    "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania",
    "Slovakia", "Slovenia", "Spain", "Sweden", "United Kingdom",
}

# --- Inferred-status thresholds (years since last evidence of activity) -----
SHELVED_INFERRED_YEARS = 2    # announced/pre-con/construction -> shelved (inferred)
CANCELLED_INFERRED_YEARS = 4  # same disappearance test -> cancelled (inferred)

# --- Research fields a state-agent subagent reports on -----------------------
# Exact CSV headers; imported by build_state_brief.py (brief header) and the
# sweep/assemble tooling. Plant-level fields apply to every unit of the plant.
RESEARCH_FIELDS = [
    "Status", "Capacity (MW)", "Fuel", "Turbine/Engine Technology",
    "Equipment Manufacturer/Model", "Number Of Engines", "Capacity Per Engine",
    "Start year", "Retired year", "Planned retire", "Cancellation year",
    "Latest Activity", "Status Detail", "CHP", "Owner(s)", "Operator(s)",
    "Latitude", "Longitude", "Location accuracy", "Captive industry use",
    "Captive industry type", "Captive non-industry use", "Backup Power",
    "Conversion/replacement?",
]

# --- Location methods (the staged `location_method` of a Location record) -----
# `published` covers the manual's five routes to an exact point that need no
# imagery: coordinates or a map published by a government body, the owner or
# the operator; coordinates in a permit or similar document; a Google map
# embedded on the owner's or operator's site; Wikimapia or OpenStreetMap; a
# project Google Maps identifies by name. The record's `location_route` text
# names which route. `imagery` is the satellite look; `dataset`, `site_reference`
# (both exact only when the route text names the publisher), `address` and
# `map` (a georeferenced figure) are the other ways a point is found.
LOCATION_METHODS = ("address", "site_reference", "dataset", "map", "imagery", "published")

# --- Free-text boxes that are only ever added to ------------------------------
# Status Detail and Notes are running logs in the GEM web form, newest entry at
# the top. A staged value for either is the new text placed ABOVE the text
# already there, which stays word for word; never a rewrite, never a deletion
# (Baird 2026-10-07). build_review_package.additive_value composes the cell,
# assemble_state.py uses it, and state_gate.py (gate `additive`) plus
# build_review_package.validate reject anything else. The manual lets a human
# clean up Notes; the researcher never does. An outdated Notes entry is flagged
# with a qa record of concern type `notes_cleanup` for a human to remove
# (Baird 2026-10-27).
ADDITIVE_TEXT_COLUMNS = ("Status Detail", "Notes")

# --- Boxes that carry their own source link -----------------------------------
# A Status Detail entry carries its source link in the text itself ("... target
# operation June 2029: https://..."), the way GEM researchers already write it.
# Its link never goes to Status Data Source, which feeds the unit's milestone
# and scheduled-event timeline (Baird 2026-10-08). ref_col_for maps such a
# column to itself, so a staged record keys the link under the column's own
# name and the build never merges it into a Data Source cell.
INLINE_SOURCE_COLUMNS = ("Status Detail",)

# --- Identity columns: no Data Source column of their own ---------------------
# The export pairs every researched value with a "... Data Source" column,
# except the columns that name the plant and the unit (docs/reference/
# gem_db_schema.md). A staged value for one of these carries its evidence
# under the generic refs key EVIDENCE_KEY ("links", the key the qa and
# monitor lanes already use) and the build never merges that into any Data
# Source cell. Before 2026-11-03 ref_col_for invented "Unit name Data Source"
# and "Other Name(s) Data Source" for them, the build skipped those keys with
# a warning, and the review page showed them as boxes to fill.
IDENTITY_COLUMNS = ("Country/Area", "Plant name", "Plant Name in Local Language / Script",
                    "Other Name(s)", "Unit name")
EVIDENCE_KEY = "links"

# Free-text columns with no Data Source column of their own. The Texas rule
# (Dan O'Beirne 2026-11-24, Baird 2026-12-09) stages TCEQ RN and ERCOT INR lines
# in Notes; their evidence goes under EVIDENCE_KEY like a name's, never under an
# invented "Notes Data Source" (Texas merge, 2026-12-11).
SOURCELESS_TEXT_COLUMNS = ("Notes",)

# --- A finding is never keyed on a Data Source column -------------------------
# A research finding names the VALUE column (Fuel, Status, Location accuracy)
# and carries its link in `refs`; the assembler pairs the link with the Data
# Source column itself. A finding keyed on "Fuel Data Source" (seen in the
# North Dakota batch, 2026-11-03: the brief asked for "a new link for that
# box" when a Data Source link had died, and the agent keyed the finding on
# the box) is remapped by assemble_state to its value column as a
# re-verification, and state_gate gate `headers` rejects one that reaches
# staging. ref_col_for returns such a column unchanged, so nothing can build
# "Fuel Data Source Data Source".
DATA_SOURCE_SUFFIX = " Data Source"


def is_data_source_column(col) -> bool:
    return str(col).endswith(DATA_SOURCE_SUFFIX)

# --- Milestone timeline entries (Baird 2026-11-02) ---------------------------
# A staged status always comes with a dated milestone entry for that status:
# the database's milestone_timeline row (status, eventYear,
# eventMonthOrHalfYear, statusDatasource). The period is the finest the source
# gives: a full month name, a quarter or a half, as the web form stores it.
# Staged on the unit (a newplants unit, a newunits or updates record) as
#   "milestones": [{"status": "construction", "year": 2025, "period": "May",
#                   "sources": [url, ...], "note": "the air construction permit
#                   was issued May 16, 2025"}]
# A blank period needs a period_note saying what was looked for. Earlier steps
# (announced, pre-construction) may be added when found; they are optional.
MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")
MILESTONE_PERIODS = MONTHS + ("Q1", "Q2", "Q3", "Q4", "H1", "H2")


def milestone_label(m):
    """'May 2025', 'H2 2024', '2023' for one staged milestone entry."""
    return " ".join(str(x) for x in (m.get("period") or "", m.get("year") or "") if str(x).strip())


def milestone_rows(rec):
    """(fields, refs) to show a record's staged milestone timeline entries on its card:
    "Milestone: construction" = "May 2025", with the entry's own sources under
    "Milestone: construction Data Source". Display only; the staged fields stay export columns."""
    fields, refs = {}, {}
    for m in rec.get("milestones") or []:
        col = f"Milestone: {m.get('status') or '?'}"
        val = milestone_label(m) or "(no date)"
        if not m.get("period") and m.get("period_note"):
            val += f" (no month, quarter or half found: {m['period_note']})"
        fields[col] = val
        srcs = [u for u in (m.get("sources") or []) if u]
        if srcs:
            refs[f"{col} Data Source"] = srcs
    return fields, refs

# --- The add threshold and the watch list (Baird 2026-10-23) -----------------
# A project GEM lacks is ADDED (newplants or newunits) as soon as one verified
# public source names a gas or oil generating project, places it in scope, and
# gives a capacity at the threshold, a unit count with a plant total, or no
# capacity at all (the manual: leave capacity blank and remove it later if it
# turns out small). The manual's status ladder decides the status, never the
# add: a planning document, a grid-operator queue entry or a press
# announcement is `announced`; a permit application, land, financing, a
# prior-approval docket or a signed interconnection agreement is
# `pre-construction`. Start year, owner, turbine model and exact coordinates
# never hold an add back; they stay blank with a note saying what was not
# found. A gas-fired data center plant is added like any other
# project, and a backup or emergency engine fleet at a data center is a plant
# at its summed nameplate (Baird 2026-10-27; the old data_center_hold case is
# gone). A request in any grid operator's queue is enough on its own when it is
# active, at the threshold and no duplicate, whoever filed it; the review page
# puts a red tag on it (Baird 2026-12-24). A watch item (monitor, new_to_tracker or lead_for) is
# only for the cases below, and names its case in `watch_case`; state_gate.py
# gate `watch-case` (advisory) flags a watch item that names none or whose
# case the record's own values contradict.
WATCH_CASES = {
    "no_generation": "no gas or oil generating unit is named yet (a campus, a site or a "
                     "program with no plant in it)",
    "under_threshold": "every unit is under the add threshold and they are not an engine or "
                       "aeroderivative set that sums to it",
    "drive_or_storage": "generator or mechanical drive, or thermal or storage, is unresolved",
    "duplicate_check": "it may be a plant or unit GEM already has under another name (really "
                       "a question for the qa lane)",
    "not_committed": "a plan studies it as an option or a sensitivity case; no project is "
                     "described",
    "other_scope": "it sits in another state or country; the evidence file lists it as a "
                   "handoff",
    "unverified": "no source has passed the verifier yet; a lead for the next batch",
}
# Queue requests moved to the watch list on 2026-12-24, before a request alone became
# enough. Baird moved them back to adds in every state on 2026-12-25, except six Texas
# requests with no identifiable company, which stay on watch. They carry the add they would become
# in `proposed_add`. Never used for new work.
HELD_QUEUE_CASE = "grid_queue_only"
