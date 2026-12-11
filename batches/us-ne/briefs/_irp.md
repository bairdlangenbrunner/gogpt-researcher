## Integrated resource plans for Nebraska (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### NPPD (2023)

Plan files: https://docs.nppd.com/IntegratedResourcePlan.pdf

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

### OPPD (2021)

Plan files: https://www.oppd.com/about/energy-portfolio/

Notes already on the tab, newest first:

- Currently developing 2026 IRP.

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-ne

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Omaha Public Power District: 2026 Integrated System Plan (in progress; replaces the Integrated Resource Plan, due end of 2026)
Answer key: `plan Omaha Public Power District`.
- Document 1: https://www.oppd.com/media/322079/2026-10-oct-integrated-system-plan-update.pdf (NOT READ (status 404): read it by hand; text saved at scopes/us-ne/work/irp/oppd/1.txt)
- Document 2: https://oppd.com/media/321638/2026-6-jun-integrated-system-plan-update.pdf (read, 17 pages; text saved at scopes/us-ne/work/irp/oppd/2.txt)
- Document 3: https://oppd.com/media/321319/2026-1-jan-integrated-system-plan-timeline.pdf (NOT READ (status 200): read it by hand; text saved at scopes/us-ne/work/irp/oppd/3.txt)
- Document 4: https://www.oppd.com/media/321799/2026-11-nov-new-generation-and-transmission-update.pdf (read, 12 pages; text saved at scopes/us-ne/work/irp/oppd/4.txt)
- The next plan was due 2026-12. Look for it before using this one.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Nebraska Public Power District: 2023 Integrated Resource Plan with 2025 and 2026 board updates
Answer key: `plan Nebraska Public Power District`.
- Document 1: https://docs.nppd.com/Board/2023/January2.pdf (read, 66 pages; text saved at scopes/us-ne/work/irp/nppd/1.txt)
- Document 2: https://docs.nppd.com/Board/2023/August2a.pdf (read, 73 pages; text saved at scopes/us-ne/work/irp/nppd/2.txt)
- Document 3: https://docs.nppd.com/PrincetonRoadStation.pdf (read, 3 pages; text saved at scopes/us-ne/work/irp/nppd/3.txt)
- 91 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: escalation forecasts were generally used. Natural gas forecasts through 2034 were provided by
  - 1:11: Renewable resources include projects such as wind, solar, biomass, landfill gas, and new or
  - 1:11: biomass, landfill gas, or new hydro facilities is limited. For this reason, the IRP did not
  - 1:11: NPPD included new dual-fuel combustion turbines, Reciprocating Internal Combustion Engines
  - 1:11: (RICE), Combined Cycles (CC)3, and also Small Modular Reactors (SMR). In addition to
  - 1:16: 2050 Glide Path Base CCS at GGS 2 $4.8 $9.9
  - 1:20: BPS, a combined cycle gas fired unit, came on-line in January, 2005. BPS uses two combustion turbines
  - 1:20: and one steam unit to generate up to 220 MW. Canaday Station is a 99 MW gas fired unit. Canaday, [GEM: Canaday power station L100000402114]
  - 1:20: NPPD also owns three gas turbine units. The Hallam unit can generate 42 MW and can run on natural gas [GEM: Hallam power station L100000402115]
  - 1:20: or distillate oil. The Hebron and McCook units are 42 and 40 MWs respectively, and run on distillate oil. [GEM: Hebron power station L100000409239, McCook power station L100000409238]
  - 1:21: purchases, 287 MW are a WAPA Firm Peaking Power Service product available in summer months.
  - 1:25: were used. The Fuel Department provided the Natural Gas price forecast through 2034.
  - 1:25: respectively through 2053. Natural gas fuel costs were assumed to escalate approximately 2.2 over the
  - 1:25: the natural gas market forward curves through 2032.. Prices are expected to decline on average 4.3%
  - 1:30: Cycle (CC) – 386 30 $1,174 2% $46 50%
  - 1:30: CC – 2x1 1,000 30 $1,032 2% $43 50%
  - 1:30: RICE 216 30 $1,464 2% $111 15%
  - 1:31: required the model to also build one unit of solar and vice versa to diversify energy mix. The natural gas
  - 1:32: & Sequestration (CCS) equipment on unit 2, starting in 2028; Early shutdown, no sooner than 2030.
  - 1:33: converting NC2 to natural gas was a cost effective option in the 2035-2045 time period. For purposes of
  - 1:33: this IRP, NPPD assumed OPPD converts NC2 to run on natural gas in 2040.12 This is subject to change.
  - 1:33: The costs associated with converting NC2 to natural gas operation are not included in the IRP analysis, as they are
  - 1:34: 1. Representing all new natural gas resources as capable of also being fired with liquid fuels
  - 1:35: 43 CE22006a 14.560 Net Zero 2050 (BP-SD-05) Lower Load Low Forecast Base Forecast Base Forecast Select CCS for GGS2 - 2050
  - 1:35: 44 CE22006b 18.890 Net Zero 2050 w/ glide path Base Forecast Base Forecast Base Forecast Base Forecast Select CCS for GGS2 -2034

## Lincoln Electric System: Integrated Resource Plan approved by the Administrative Board on October 21 (year to confirm), with Resolution 2025-8 on resource planning and the 2026 generation additions
Answer key: `plan Lincoln Electric System`.
- Document 1: https://powerreview.nebraska.gov/sites/default/files/doc/PRB-4057-G%20--%20LES%20%281%29%20%28104%20MW%20Nat%20Gas%20%26%20Fuel%20Oil%20in%20Lancaster%20Co%29%20Application.pdf (read, 5 pages; text saved at scopes/us-ne/work/irp/les/1.txt)
- Document 2: https://www.les.com/fr/sites/default/files/bd.min.April.2026.pdf (read, 195 pages; text saved at scopes/us-ne/work/irp/les/2.txt)
- Named sites in gas lines that match no GEM plant (document:page): Rokeby Generation Station (2:150)
- 20 lines name gas or oil with a megawatt figure. The first ones:
  - 1:2: aeroderivative, dual-fuel combustion turbines, each nominally rated at 52 MW. The
  - 1:2: primary fuel source for these units will be natural gas, but they will also be capable of
  - 1:4: including wind, solar, battery storage and various natural gas resources, ultimately finding the proposed
  - 1:4: addition of two aeroderivative natural gas combustion turbines at the Applicant's existing Terry Bundy [GEM: Terry Bundy generating station L100000402048]
  - 2:149: natural gas combustion turbines expected to add a total of 100 MW to the Terry Bundy Generating Station. [GEM: Terry Bundy generating station L100000402048]
  - 2:150: J Street Generating Station Gas/Oil 1972 30 100 30
  - 2:150: Terry Bundy Generating Station[4] Gas/Oil 2003/2004 169 100 169 [GEM: Terry Bundy generating station L100000402048]
  - 2:150: Rokeby Generation Station[4] Gas/Oil 1975/1996/2001 253 100 253 [GEM: Rokeby power station L100000402047]
  - 2:150: (4) Does not include black start or diesel generators. [GEM: Diesel Generators power station L100000409212]
  - 2:151: peaking and 22 MW of winter firm peaking power from this hydropower resource.
  - 2:151: Bluff Road Landfill Gas to Energy Plant: LES completed construction of a 5-MW landfill gas-generated facility in
  - 2:152: J Street Generating Station: LES’ oil or natural gas-fired power plant, with one simple-cycle combustion turbine
  - 2:152: Rokeby Generation Station: LES’ power station with three oil or natural gas-fired simple-cycle combustion [GEM: Rokeby power station L100000402047]
  - 2:152: turbines, totaling 253 MW, including a 3-MW diesel gen-set. The combustion turbines were installed in 1975, 1996
  - 2:166: coal-fired plants to either retire by 2032, or retire by 2039 if cofiring with 40% natural gas by 2030, or
  - 2:167: PERFORMANCE STANDARDS FOR GREENHOUSE GAS EMISSIONS FROM NEW, MODIFIED AND/OR
  - 2:167: LES monitors this rule due to its impact on greenhouse gas emissions from new, modified, and/or
  - 2:167: The final rule required new combustion turbines operating above 40% capacity to install 80% carbon
  - 2:167: 2025, the EPA proposed repealing all greenhouse gas emission standards for fossil fuel-fired power
  - 2:190: 72 MW of firm peaking power from WAPA for the six-month summer season and 22 MW for the remaining

## Municipal Energy Agency of Nebraska (NMPP Energy): 2027 Integrated Resource Plan (in modeling in 2026)
Answer key: `plan Municipal Energy Agency of Nebraska (NMPP Energy)`.
- Document 1: https://www.nmppenergy.org/sites/default/files/public-files/20260520UnapprovedMinutes_PSC.pdf (read, 6 pages; text saved at scopes/us-ne/work/irp/mean/1.txt)
- Document 2: https://www.nmppenergy.org/sites/default/files/public-files/20260210IRPWrkshpAgenda_0.pdf (NOT READ (status 200): read it by hand; text saved at scopes/us-ne/work/irp/mean/2.txt)
- Document 3: https://www.nmppenergy.org/sites/default/files/public-files/20260820MeetingPacket_BOD.pdf (read, 33 pages; text saved at scopes/us-ne/work/irp/mean/3.txt)
- 4 lines name gas or oil with a megawatt figure. The first ones:
  - 1:1: May 20, 2026 – 1:00 p.m. (CT)
  - 1:1: Chair Tom Goulette called the meeting to order at 1:00 p.m. (CT). Pursuant to Section 84-1412 (8)
  - 1:4: Beatrice Gas Plant Opportunity [GEM: Beatrice power station L100000402113]
  - 3:8: Commodity costs (electric energy & gas) - 25,621,800 711,419 -

## Hastings Utilities, Grand Island Utilities and Fremont Department of Utilities: 2026 Load and Capability Report sections and each city's own plan
Answer key: `plan Hastings Utilities, Grand Island Utilities and Fremont Department of Utilities`.
- Document 1: https://powerreview.nebraska.gov/sites/default/files/doc/2026%20Load%20%26%20Capability%20Report%20%28FINAL%29.pdf (read, 111 pages; text saved at scopes/us-ne/work/irp/hastings-grand-island-and-fremont/1.txt)
- Document 2: https://www.wapa.gov/power-marketing/irp/ugp-irp/ (read, 1 pages; text saved at scopes/us-ne/work/irp/hastings-grand-island-and-fremont/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:26
- 49 lines name gas or oil with a megawatt figure. The first ones:
  - 1:26: converting units 4-5 from coal to natural gas by the earliest feasible date. The earliest feasible date to complete the NOS transition is winter
  - 1:34: CT w/ Onsite Fuel Storage 9.90% 18.66% 12.76% 21.91% 979.8 1,042.7 854.7 814.2
  - 1:34: CT w/o Onsite Fuel Storage 6.65% 32.10% 5.70% - 321.0 - 302.7 -
  - 1:34: NG Fired Combined Cycle 4.73% 11.19% 4.76% 11.68% 246.9 248.1 235.2 219.1
  - 1:34: RICE w/ Onsite Fuel Storage 5.30% 6.89% 5.31% 6.59% 218.4 218.4 206.8 204.0
  - 1:34: RICE w/o Onsite Fuel Storage 2.89% 7.87% 7.62% 14.56% 4.7 4.7 4.3 4.0
  - 1:36: are conventional combustion turbines and diesel generation amounting to 6,131 MW (24 projects). Based on history, many or most of these
  - 1:38: applications are electrifying transportation and converting building heating from natural gas or other fossil fuels to electrically powered equipment.
  - 1:40: • In March of 2024, OPPD obtained NPRB approval for the construction of 900 MW of dual fuel combustion turbines to be
  - 1:40: fuel combustion turbines and reciprocating internal combustion engines.
  - 1:41: • LES has also added committed resources to its portfolio plan, consisting of two 52-MW dual fuel, aeroderivative combustion
  - 1:41: units 1-3 and converting units 4-5 from coal to natural gas by the earliest feasible date. The earliest feasible date to complete
  - 1:45: There are 945 MW of accredited Planned resources anticipated in this report which includes 669 MW of dual fueled thermal resources,
  - 1:53: Future Peaking (LES) in 2034 160.0
  - 1:53: Future CT 1 (OPPD) in 2032 300.0
  - 1:53: Future CT 2 (OPPD) in 2035 300.0
  - 1:53: Future CT 3 (OPPD) in 2035 300.0
  - 1:61: Future Peaking (LES) in 2034 160.0
  - 1:61: Future CT 1 (OPPD) in 2032 300.0
  - 1:61: Future CT 2 (OPPD) in 2035 300.0
  - 1:61: Future CT 3 (OPPD) in 2035 300.0
  - 1:65: • Planned – 717 MWs of dual fuel CTs that would use natural gas as a primary fuel source and have the option to utilize diesel.
  - 1:65: Based on indicative cost and delivery estimates provided to NPPD by equipment vendors, the ”Committed” CT (478 MWs) & RICE (216
  - 1:65: MWs) resources are targeted to be in service by the Summer of 2029. The “Planned” CTs (239 MW each) are tentatively targeted for June,
  - 1:67: decades. This includes 442 MW of simple-cycle combustion turbines at Turtle Creek Station, 151 MW of reciprocating internal combustion [GEM: Coal Creek Station L100000104090, Turtle Creek power station L100000407374]

## Corrections for the US IRPs tab

- NPPD: No 2025 or 2026 NPPD integrated resource plan document was found on 2026-12-10. The 2023 plan appendices are in the January 2023 board file. The newer gas plans (Princeton Road 694 MW, then three more turbines) are in the 2025 and 2026 monthly board presentations and the Power Review Board applications PRB-4061-G and later. Read each month from June 2025 to November 2026..
- OPPD: the tab shows 2021, but the newest plan is the 2026 Integrated System Plan (in progress; replaces the Integrated Resource Plan, due end of 2026), filed 2026-10-01 (https://www.oppd.com/media/322079/2026-10-oct-integrated-system-plan-update.pdf); next plan due 2026-12; The Integrated System Plan is a five year plan that replaces the old integrated resource plan. Its updates are monthly committee items (June and October 2026 are listed); the final plan is due at the end of 2026, so look for it on the landing pages. The 2026 plan assumes a refuel or retirement choice at North Omaha Station. The monthly New Generation and Transmission Update gives progress for Cass County and Turtle Creek (43 percent complete in August 2026)..

