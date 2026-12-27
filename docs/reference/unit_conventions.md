# Unit Conventions — Unit Definition, Naming, and Conversions

Distilled from the GOGPT Editing Manual (September 2026); updated 2026-10-27.

Covers what counts as one GOGPT "unit," the naming conventions for numbering, blocks,
phases, replacements, and IRP units, which fields live at plant level vs. unit level,
co-located coal/gas plants, conversion vs. replacement (and how conversions link across
records), and captive-plant capacity scope. See `lifecycle_rules.md` for how status and
year fields interact with these unit records, and `controlled_vocab.md` for the
technology and fuel vocabularies referenced below.

## What counts as one unit

A unit is a technology (or group of technologies) that operates as a single system:

- **A combined-cycle block is one unit**, even though it's a combination of gas
  turbine(s), steam turbine, and heat-recovery (HRSG) technology working together as one
  system. Multiple CC blocks at a plant ("blocks") each get their own unit entry — but if
  a source describes gas + steam turbines running in combined cycle without explaining the
  block arrangement, stage it as **one CC unit with the whole capacity**; split it later
  if a per-block capacity breakdown turns up.
- **A gas turbine is its own unit** if it is not part of a combined-cycle system.
  **A steam turbine is its own unit** on the same condition.
- **Internal combustion (IC) engine sets and aeroderivative gas turbine (AGT) sets are entered as one unit for the whole set**, not one unit per engine or turbine. Fill "Number of Engines/Turbines" for the count and "Capacity of Engine/Turbine (MW)" for the per-engine figure. Total "Capacity (MW)" is calculated from those two and is not directly editable (manual, Total Capacity section). In the staged JSON these are `Number Of Engines` and `Capacity Per Engine`.
- Standard (open-frame, non-aeroderivative) gas turbines are the opposite case: enter only **one turbine per unit**, with its total capacity in the "Capacity (MW)" field directly.
- One "power station" can contain more than one "power plant" (e.g. "Ballylumford A/B/C,"
  or Roman-numeral-differentiated plants, sometimes called "blocks") — don't assume
  power station and power plant are always synonymous.

## Unit naming conventions

- **Default: plain numbers** (1, 2, 3…) for the unit name. Write `2`, not `Unit 2` (Baird 2026-12-27).
- **Never make up a label** (Baird 2026-12-27, after `GAS1` at Scrubgrass). Use the owner's published unit name if a source gives one, otherwise the next plain number at the plant, counting every unit GEM already has there (coal and retired units included) and every other new unit in the batch. Not `GAS1`, `NEW1`, `EXP1` or `RICE1`, not a building name or turbine model, not a range such as `EG1-36`, and not a grid request number (`GEN-2024-017`, `J4005`), which goes in `queue_ids` and Notes. A name that is not a plain number carries `unit_name_source`, one sentence naming the document that uses it and where. Gates `unit-names` and `unit-name-source` in `state_gate.py` check this. A unit already in the database is renamed only by a person.
- **A description is never a unit name.** Data center backup fleets especially: not `49 generators, 3,000 kW`, `CH5 generators`, `Units 1 to 66` or `Backup generators 3 MW`, but `1`, `2`, `3` in staged order. The engine count and size go in `Number Of Engines` and `Capacity Per Engine`, and a building name such as CH5 goes in Other Name(s) or Project Links. The `unit-names` gate in `state_gate.py` fails a staged new unit whose name reads like a description.
- If a source (company report, etc.) gives its own designated numbers, use theirs even if
  the order looks unusual (e.g. starts at 4). Convert Roman numerals to Arabic numbers. If
  the source uses a different unique identifier format, use that format instead.
- Proposed plant / minimal info, unit count unknown: enter unit name **"1"**. Rename once
  better information becomes available.
- **Blocks**: preface the unit number with the block number and a dash — `1-1`, `1-2`,
  `1-3`, then `2-1`, `2-2`… (restart numbering at 1 for each block). Don't include the word
  "Block" in the name.
- **Phases**: if a plant is built in distinct phases (e.g. two IC-engine sets with
  different start years), name units `Phase 1`, `Phase 2`, etc.
- **"R" replacement suffix**: when a new turbine/unit replaces an old one (old one is not kept), append `R` to the unit name, e.g. old unit `5` retires, new unit is named `5R`. In the Replacement/Change of Plans section of the new unit, choose type "replacement" and add the old unit's ID. See "Conversion vs. replacement" below.
- **"IRP" naming**: the IRP checkbox is ticked for any unit that appears in Integrated Resource Plan data, whatever its status or level of detail (manual, IRP section). Add the suffix `IRP` to the unit name (`1 IRP`, `2 IRP`) only for planning-stage units: they lack the detail for the public data release, so they get status `announced`, the IRP checkbox and the `IRP` name suffix. A unit that meets the threshold for `announced` or beyond keeps the checkbox but has no `IRP` in its name.
- **Data center and LNG terminal plants**: a plant that will serve a data center or an LNG terminal and has no individual name of its own is named "XYZ Data Center power station" or "XYZ LNG terminal power station" (manual, Project Name section). Name the data center or terminal in the Project Links field.
- **No "No." before a number in a plant name** (Baird 2026-12-24). When a plant name needs a number to tell it from a sibling, write the bare number: "Venture Global Cameron Campus Data Center 1 power station", not "Data Center No. 1 power station". Keep "No." only when the plant's own official name carries it.
- **Avoid "CC"/"ST" in the unit name** by default, since the Technology field says it. **Exception**: at bigger stations mixing older simple-cycle steam or gas turbines with newer combined-cycle units, prefacing with the technology type to disambiguate is fine: `ST1`, `GT1`, `CC1`. For a combined-cycle unit assembled from parts each named separately in a source (GT, HRSG, ST), collapse it to one unit named `1` or `CC1`.
- **Combined-cycle set built from older GT and ST units**: when a gas turbine `GT1` entered operation in simple cycle and a steam turbine `ST1` was added later, they are separate units, each with its own operating milestone. When they are officially switched into a combined-cycle set: add a new unit `CC1` with an operating milestone for that year; add a retired milestone to `GT1` and `ST1` for the same year and **never delete them**; on `GT1` choose the type "Use of GT in a CC set" and on `ST1` "Use of ST in a CC set", and add the CC unit's ID to both (manual, Combined-Cycle Units section). A proposed steam turbine added to older gas turbines is a separate new unit; say in Status Detail that it will combine with them.
- **Change of plans**: when initial plans change (a coal plant was announced but a gas plant will be built, a plant moves to a different state, a gas-turbine plant becomes a combined-cycle plant), the new unit takes the type "change of plans" and the ID of the unit it replaces. The initial plant must already be in the database to use this option.
- All unit names within one plant must stay unambiguous — see "Co-located coal and gas
  units" below for the naming overlap rule when a plant tracks in two trackers.

## Plant-level vs. unit-level fields

- **Location is plant-level by default.** Even though units within one "complex" or
  development can be in physically different spots, the whole power station is treated as
  one location — GOGPT does not differentiate unit-level locations within a plant.
- **Owner** and **Operator** can each be set at plant level or unit/phase level; in most
  cases the same owner/operator applies to the whole plant, so plant-level is the default
  and unit-level is the exception (e.g. a plant where different units have different
  owners).
- **Captive** fields (industry type, industry use, non-industry use) are entered at plant level, except the **Backup Power** checkbox (the manual's Emergency/Backup box), which is unit-level only and requires the captive data center fields to also be entered at the unit level even if they are already present at plant level (this is what reveals the checkbox).
- **Manufacturer and model** (manual, Technical details): for in-development units use the manufacturer's current name (GE Vernova, not GE Power, since GE Vernova was formed in 2024). For older units use the name the document gives (GE Power for a turbine made before the merger). In the Model field enter the model of the turbine or engine, not the package name (for the LM6000VELOX DLE package, enter LM6000).

## Co-located coal and gas units

Some power plants have both coal-fired and gas-fired units. These plants are tracked in
**both** GCPT (coal) and GOGPT (gas/oil) trackers, but each individual unit appears in
only one tracker, based on its fuel. All units at such a plant share the **same Project
ID and the same wiki URL** across trackers.

- A new gas unit takes the next number after the coal units when no official name is available: a coal plant with "Unit 1" gets a new gas unit named `2`. The manual's coal and gas section writes "Unit 2" here; Baird ruled on 2026-12-27 that the plain number is used, as in the manual's general rule.
- **Gas unit names must not overlap coal unit names.** If a coal plant already has "Unit
  1" and the official name of a newly-added gas unit is also "1", rename the gas unit
  (e.g. "GT1" or otherwise disambiguated) rather than duplicating "1".
- Validation errors on a coal or bioenergy unit are ignored, even when it also burns some gas or oil (Baird 2026-12-23). Every other validation error at a co-located plant must be fixed: the ones on its gas and oil units, and the plant-wide ones such as a missing location or owner source (Baird 2026-11-06, Update SOP §3 step 6).

## Conversion vs. replacement

GOGPT tracks fuel **conversion** — modifying an existing unit to run on a different
primary fuel than originally designed — as distinct from **replacement** (a new
turbine/unit installed and the old one retired, "R" suffix, see above). Conversion types
tracked:

- Full conversion from coal to gas (most common).
- Full conversion between two GOGPT-tracked fuels (e.g. gas to oil, gas to hydrogen).
- Partial conversion from coal to gas where gas becomes the primary fuel (the unit already
  burns both; this is staged as a conversion because the unit transfers from GCPT to
  GOGPT).

If a unit already burns multiple fuels and only the *primary* fuel designation is
changing, no conversion record is needed — just move the "Primary" checkbox under
Technical Details to the new fuel. Only stage an actual conversion when one fuel fully
replaces another.

**Coal-to-gas conversion vs. coal-to-gas replacement** — don't conflate the two:

- **Conversion**: the boiler of a coal-fired steam plant is converted to burn gas, possibly
  along with repowering into combined cycle (adding gas turbine(s) + HRSG to the existing
  steam turbine). For the converting coal unit, set "Type (replacement/change)" to **"use
  of ST in CC set"** and add the Unit ID of the new combined-cycle unit.
- **Replacement**: the coal-fired plant is retired outright and replaced by a new,
  separate gas-fired plant. This is a normal replacement ("R" suffix / Replacement
  workflow), not a conversion timepoint.

### Timepoint linking mechanism

Since conversions are staged as linked records (see `datasource_conventions.md`'s "Fuel
conversions (timepoint mechanics)" section for the full procedure), the GOGPT-specific
steps are:

1. Rename the existing (pre-conversion) unit to append `, timepoint 1` to its name. Make
   no other changes to that unit in GCPT or any other tracker besides GOGPT.
2. Clone that unit ("Clone this Unit") — creates a new unit record/ID, auto-named `Clone
   of <name>, timepoint 1`.
3. Rename the clone to `<name>, timepoint 2`.
4. On the timepoint-2 unit, use the **"converted from"** dropdown to select the timepoint-1
   unit — this is what links the two records as a conversion pair (surfaced via the
   linked-timepoints table and the **GEM unit ID** columns).
5. For an already-completed conversion (e.g. already converted from coal to gas), confirm
   the old unit is marked `retired` in the other tracker (e.g. GCPT) and add the new unit
   to GOGPT as `operating`. The gas unit's start year should not precede the coal unit's
   retired year — in most cases they're the same year.

## Captive plants

Captive plants are in GOGPT's scope. A captive plant sits within an industrial facility and primarily supplies power (and, for CHP captive plants, heat) to that facility; it may also export a portion of power or heat externally (grid sales, nearby industrial heat supply). Fill the captive fields for every captive plant, including one that exports, and record the export in Captive Non-Industry Use (power, heat, both, none); see `controlled_vocab.md`.

**Capacity is nameplate or installed electrical capacity in MW**, per the manual's Capacity section. Never shaft or mechanical-drive capacity, never MWt. GOGPT tracks power *generation*: a captive gas turbine or engine that drives a compressor or other mechanical load directly (shaft power, no generator) is out of scope for the Capacity field even if co-located with generating units on the same industrial site. Gas-fed fuel cells (Bloom Energy and similar) are out of scope too, because they make electricity without burning the gas (Baird 2026-11-17, Project Jupiter in New Mexico); backup engines at a fuel cell site still count under the data center backup fleet rule. Note that the manual's "generating capacity" means the lower available or operational figure (a 200 MW plant with one unit under maintenance may have 100 MW generating capacity). That is **not** what GEM records; record the nameplate or installed figure.

### Backup engine fleets at data centers

Emergency and backup generator sets at a data center are captive units and are tracked (manual, Emergency/Backup checkbox and the 50 MW engine-set threshold). Add the plant when the summed nameplate reaches the threshold (50 MW, 20 MW in the EU and UK); capacity unknown means add with capacity blank, not a watch item. Enter one unit row per permit phase or building group, technology internal combustion (or the turbine type the permit lists), with `Number Of Engines` and `Capacity Per Engine` from the permit. The per-engine figure is the generator's electrical rating, never the total divided by the count. A fleet of mixed sizes gets one unit row per engine size within each building or phase, each with its own count, `Capacity Per Engine` and engine IDs, so no row leaves `Capacity Per Engine` blank (Baird 2026-11-04). Watch for brake kilowatts: Illinois EPA permits print the engine as "X kW (Y BHP)" and X is sometimes the engine's shaft output (Y horsepower times 0.7457 equals X), not the generator's electrical rating; Microsoft's 4,376 BHP sets are 3,266 BkW but 3,100 kW electrical, and Iron Mountain's Cummins C3000 D6e is 3,213 BkW but 3,000 kW electrical. Check the horsepower arithmetic, then take the electrical figure from the company's emissions report table, a permit that says "ekw", or the maker's product page. At unit level set Backup Power to yes, Captive industry type to data center and Captive industry use to power. The Backup Power box appears only once the captive data center fields are also entered at the unit level, even if they are already at plant level. Name the plant "<Operator> <Place> Data Center power station" and name the data center in Project Links. A unit that provides primary or routine power to the data center does not get the Backup Power box.

The same split holds for modular turbines and engines that run as a main supply, at a data center or anywhere else: one unit row per group of machines with the same electrical rating, with its count and per-machine capacity, never one unit carrying the whole fleet's total, even when each machine is below the threshold and only the sum reaches it (Baird 2026-12-09). The team has not settled this with Jenny, and some past entries lump a fleet into one unit; leave those as they are unless a task touches them, and flag the difference in a question.

## Cross-references

- `lifecycle_rules.md` — status/year handling for replaced units, and how a converted
  unit's `retired`/`operating` statuses line up across the old and new records.
- `controlled_vocab.md` — Technology vocabulary (CC/GT/AGT/ST/IC/ICCC/ISCC/AFC), capacity
  thresholds and rounding, captive-field dropdown values.
- `datasource_conventions.md` — the full fuel-conversion timepoint procedure (naming,
  cloning, "converted from" dropdown) and general plant-level vs. unit-level field
  behavior in the DB UI.
