## Integrated resource plans for Connecticut (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Eversource Energy (2020 IRP)

Plan files: https://portal.ct.gov/-/media/deep/energy/irp/2020-irp/2020-connecticut-integrated-resources-plan-10-7-2021.pdf?rev=732dd6192d1b489fad4170f417442521&hash=F1C287D7A5C42A3383AA07B52FF41729

Notes already on the tab, newest first:

- A new IRP is currently in development

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-ct

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Connecticut DEEP (statewide Integrated Resources Plan): 2025 Integrated Resources Plan (proceeding opened 2025-02-26, still in development in September 2026)
Answer key: `plan Connecticut DEEP (statewide Integrated Resources Plan)`.
- Document 1: https://portal.ct.gov/-/media/deep/energy/irp/irp-notice-of-proceeding-and-scoping.pdf (read, 8 pages; text saved at scopes/us-ct/work/irp/deep-irp/1.txt)
- 6 lines name gas or oil with a megawatt figure. The first ones:
  - 1:2: following Russia’s invasion of Ukraine. New England currently relies on natural gas for about
  - 1:2: constraints on natural gas deliveries—via pipeline or imports of liquified natural gas—into New
  - 1:3: long-term contracts for pipeline capacity, New England’s natural gas pipeline system has been
  - 1:3: days when thermal gas demand is highest and uses the majority of pipeline gas. In addition,
  - 1:3: around 6,000 MW of aging fossil generation, mostly oil units, which the region relies on when
  - 1:3: gas supplies are constrained, are at risk of retiring over the next several years and will need to

## Eversource Energy (Connecticut Light and Power): none found yet
Answer key: `plan Eversource Energy (Connecticut Light and Power)`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## The United Illuminating Company: none found yet
Answer key: `plan The United Illuminating Company`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Connecticut Municipal Electric Energy Cooperative: none found yet
Answer key: `plan Connecticut Municipal Electric Energy Cooperative`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Utility owners in the export with no plan listed

- Bridgeport Energy LLC (L100000401751)
- ArcLight Capital Partners LLC (L100000103817, L100000402039, L100000402087)
- Public Service Enterprise Group Inc (L100000103817)
- OPC Energy Ltd (L100000401838)
- Materials Innovation Recycling Authority (L100000200346)
- Capitol District Energy Center Cogeneration Associates (L100000402492)
- Hull Street Energy LLC (L100000401907, L100000402492)
- Vitis Energy LLC (L100000402413)
- NTE Energy LLC (L100000402413)
- Milford Power Company LLC (L100000402091)
- Plainfield Renewable Energy LLC (L100000200371)
- Plainfield Renewable Energy (L100000200371)
- Wallingford Energy LLC (L100000402364)
- LS Power Development LLC (L100000402364)
- Tamarack Energy Inc (L100000200335)

## Corrections for the US IRPs tab

- Eversource Energy: Eversource owns no gas plants in the export. It files a long-term transmission and distribution plan and takes part in the DEEP plan. Search the PURA dockets for a long-term plan and for any peaker retirement or battery contract..

