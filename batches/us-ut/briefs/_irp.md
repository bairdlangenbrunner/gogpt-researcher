## Integrated resource plans for Utah (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Pacificorp (2025 Integrated Resource Plan)

Plan files: https://web.archive.org/web/20250716134254/https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_2.pdf

GEM plants in the state tied to this utility:

- Currant Creek power station (L100000402186): 1 unit(s), operating; matched by owner; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Gadsby power station (L100000402187): 6 unit(s), operating; matched by owner; IRP box ticked on 0 of 6 units; no task of its own, compare it here
- Lake Side power plant (L100000402188): 2 unit(s), operating; matched by owner; IRP box ticked on 0 of 2 units; no task of its own, compare it here

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-ut

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## PacifiCorp (Rocky Mountain Power): 2025 IRP and 2025 IRP Update, case 25-035-22
Answer key: `plan PacifiCorp (Rocky Mountain Power)`.
- Document 1: https://pscdocs.utah.gov/electric/25docs/2503522/339035RMP2025IRPVlmII3-31-2025.pdf (read, 553 pages; text saved at scopes/us-ut/work/irp/pace/1.txt)
- Document 2: https://pscdocs.utah.gov/electric/25docs/2503522/344582RdctdRMP2025IRPUpd3-31-2026.pdf (read, 275 pages; text saved at scopes/us-ut/work/irp/pace/2.txt)
- Document 3: https://pscdocs.utah.gov/electric/25docs/2503522/344747RMPSprtng2025IRPUpdtWrkprs4-10-2026.pdf (read, 4 pages; text saved at scopes/us-ut/work/irp/pace/3.txt)
- Document 4: https://pscdocs.utah.gov/electric/25docs/2503522/3459302503522o6-25-2026.pdf (read, 50 pages; text saved at scopes/us-ut/work/irp/pace/4.txt)
- Pages that name the preferred or recommended plan (document:page): 1:4, 1:6, 1:10, 1:14, 1:29, 1:39, 1:47, 1:48, 1:50, 1:54, 1:55, 1:60, 1:65, 1:66, 1:70, 1:72, 1:73, 1:76, 1:78, 1:80, 1:81, 1:89, 1:92, 1:93, 1:96, 1:105, 1:109, 1:111, 1:112, 1:113
- 274 lines name gas or oil with a megawatt figure. The first ones:
  - 1:41: Order No. 07-002, Investigation Docket 90-2035-01 Standards WAC 480-100-620 Content of Order 22299 Wyoming Electric, Gas
  - 1:46: Order No. 35514 p. 17 …we encourage the Company to continue As a consequence of changing exogenous risks, new natural gas resources are included
  - 1:54: Docket No. 21-035-09, PacifiCorp must comply with Guidelines 4(b) and 4(i) by not The 2025 IRP included natural gas resource options, which had been
  - 1:54: UPSC June 2, 2022 constraining its model to preclude selection of new natural gas excluded in the 2021 IRP and restricted in the 2023 IRP.
  - 1:61: 90000-144-XI-19 types including nuclear and natural gas. side table as part of the 2025 IRP. Advanced nuclear and natural gas resources have both
  - 1:61: specific sensitivity or variant). New to the 2025 IRP is the combined gas plant with
  - 1:63: In soliciting bids for new gas-fired generating units, PacifiCorp should
  - 1:64: transmission of power – or gas purchases, capacity expansion optimization model, PLEXOS, and selected by the model based on load
  - 1:72: portfolios from which the preferred portfolio is Early retirement and gas conversion alternatives to coal unit environmental investments were
  - 1:79: such as 24-hour Hydrogen storage, 100-hour battery and 20 MW biodiesel
  - 1:79: peaking units. Chapters 7 (Resource Options) and 8 (Modeling and Portfolio
  - 1:84: a cost adder, as required by RCW 19.280.030(3): policy scenario assumptions and nominal electric, natural gas price
  - 1:94: WAC 480-100-620(12)(i) Plan (both IRP and CEAP) considers cost of greenhouse gas PacifiCorp updated its social cost of greenhouse gas pricing consistent
  - 1:98: prospective early retirement and gas conversions of existing coal units as alternatives to environmental
  - 1:157: contrast, both coal and gas-converted steam turbines have slower ramp rates and may ramp from
  - 1:173: (a) Thermal coal and gas resources are endogenously optimized for retirements, conversions, and technology installations.
  - 1:173: (b) Optimized proxy portfolio selections include renewables, offshore wind, storage, natural gas, transmission, DSM, purchases, and sales, etc.
  - 1:173: No CCS No coal units are able to select CCS technology -
  - 1:173: No Coal 2032 All coal must retire or convert to gas by January 1, 2032 -
  - 1:173: No New Gas No new gas resources allowed See the Preferred
  - 1:173: Force All Gas Force all coal-to-gas options See the No Coal 2032
  - 1:211: small wind, small hydro, reciprocating engines, and microturbines over a 20-year forecast horizon (2024-2043) for all
  - 1:227: to a crankshaft that converts the linear motion of the piston into a rotating motion. Reciprocating engines start quickly and
  - 1:227: reciprocating engine sizes were used in this analysis based on the ability to meet the average customer's minimum electric
  - 1:227: reciprocating engine forecast and the source for each.

## Utah Associated Municipal Power Systems: UAMPS integrated resource plan, results in board materials (2024)
Answer key: `plan Utah Associated Municipal Power Systems`.
- Document 1: https://www.utah.gov/pmn/files/1092801.pdf (read, 23 pages; text saved at scopes/us-ut/work/irp/uamps/1.txt)
- Document 2: https://www.utah.gov/pmn/files/1189229.pdf (read, 219 pages; text saved at scopes/us-ut/work/irp/uamps/2.txt)
- Document 3: https://www.uamps.com/documents/annual/2025-uamps-annual-report.pdf (read, 14 pages; text saved at scopes/us-ut/work/irp/uamps/3.txt)
- 41 lines name gas or oil with a megawatt figure. The first ones:
  - 1:3: IPP Project – coal fired (converting to natural gas)
  - 1:12: acquisition of approximately 300 MW of CCGT and 200 MW of
  - 1:12: Development / Acquisition peaking generation (either RICE or CT, or both).
  - 2:1: 200 MW Peaking Project Millard County, UT (Washington share 15.25 MW [GEM: Millard County Peaking Plant Power Station L100001046250]
  - 2:2: New Natural Gas Projects:
  - 2:4: WHEREAS, UAMPS proposes to acquire and construct a combined cycle natural gas-fired
  - 2:7: WHEREAS, UAMPS proposes to acquire and construct a natural gas-fired electric
  - 2:12: Peaker 200 MW 2029 Gas-Fired Recip Engines
  - 2:12: Baseload 360 MW 2031 Combined Cycle
  - 2:13: • 200 MW fleet of 10-12 Reciprocating Internal Combustion Units (RICE)
  - 2:15: • 360 MW 1x1 frame-style combined cycle plant
  - 2:15: • Highly efficient system includes a gas turbine and steam turbine,
  - 2:17: • Peaker LCOE: $93-$167 (2024$)
  - 2:30: • 15.25 MW subscription for Millard County Peaker [GEM: Millard County Peaking Plant Power Station L100001046250]
  - 2:48: construct, commission, test and deliver the combined cycle generating facility using a contractual
  - 2:53: The Peaking Project consists of the planning, design, construction and installation of a
  - 2:54: the Peaking Project. If necessary, UAMPS will be responsible for the design and construction
  - 2:54: Construction and Use Permits. Construction and operation of the Peaking Project will
  - 2:54: Peaking Project. The engineering, procurement and construction of the project is currently
  - 2:56: estimates that the total cost of construction of the Peaking Project will be approximately $600
  - 2:56: contingencies. The following table summarizes the estimated costs of construction of the Peaking
  - 2:56: Costs of Acquisition and Construction of the Peaking Project to be financed with the proceeds of
  - 2:59: Acquisition and Construction of the Peaking Project under lines of credit and the issuance of
  - 2:60: • costs of capital improvements, replacements and additions to the Peaking
  - 2:61: Facilities to improve or add to the Peaking Project. All Additional Facilities require the approval

## Los Angeles Department of Water and Power: 2022 Strategic Long-Term Resource Plan (LA100)
Answer key: `plan Los Angeles Department of Water and Power`.
- Document 1: https://webprod.ladwp.com/sites/default/files/2023-08/2022%20LADWP%20Power%20Strategic%20Long-Term%20Resource%20Plan_0.pdf (read, 547 pages; text saved at scopes/us-ut/work/irp/ladwp/1.txt)
- Named sites in gas lines that match no GEM plant (document:page): O. Harbor Generating Station (1:175); Los Angeles Basin Station (1:413)
- 54 lines name gas or oil with a megawatt figure. The first ones:
  - 1:24: coal-fired generation, adding more efficient gas generation, expanding energy efficiency, and
  - 1:41: by cleaner generation from new combined-cycle units capable of operating on a blend of green
  - 1:41: hydrogen and natural gas. In 2025, the new IPP units operate on a fuel blend of up to 30%
  - 1:41: Further reductions can be observed starting in 2030. As natural gas-fired once-through cooling
  - 1:73: Haynes Wet Cooling. Built in 2005, the relatively new combined-cycle generation unit at LADWP’s
  - 1:77: (e.g., converting from gas to electric water heating) are provided by the LADWP Efficiency
  - 1:81: beginning with the construction of a new combined-cycle generating unit located at the Scattergood
  - 1:82: replace IPP’s capacity. The goal of converting IPP from a coal-fired to combined-cycle natural gas or
  - 1:82: cycle natural gas generating units totaling 1,200 MW. However, the total repowering size that is
  - 1:104: As part of our analysis, we also evaluated the potential construction of new gas-fired combustion
  - 1:105: 1, 2035. Several power plants will begin to use a blend of natural gas and renewably-derived hydrogen,
  - 1:105: increasing their proportion of hydrogen until 2035, when all combustion turbines and combined cycle
  - 1:121: predicted rapid increase in gas rates after 2030. The operation of gas products may begin to become
  - 1:145: derived from electricity and natural gas end-uses double by 2030. The law also requires publicly owned
  - 1:153: fuel at Intermountain Power Project, new hydrogen-fueled combustion turbines were not allowed prior [GEM: Intermountain power station L100000104225]
  - 1:153: free energy by 2035. This means that, by 2035, all natural gas-fueled generation would be either
  - 1:154: This conversion is commonly referred to in the industry as power-to-gas (P2G). The electrolyzers
  - 1:154: perhaps months later—the hydrogen can be converted back to electricity using a combustion turbine or
  - 1:160: ► New Generation Technologies - LADWP currently holds the idea that hydrogen-fueled gas
  - 1:175: O. Harbor Generating Station (HGS), Units 1 and 2 Net Maximum Capacity is approximately 73 MW each due to gas turbine wear. Units [GEM: Harbor power station L100000402051]
  - 1:175: capacity of 105 MW. The Net Max Capacity of the combined cycle is reduced by 2 MW when Unit 4 is run in a 1+1 configuration with
  - 1:206: generation is retired by 2025, and by 2035 all natural gas-fired generation has been retired or
  - 1:208: gas, is completely eliminated by the beginning of 2035. All energy is provided by wind, solar PV,
  - 1:227: combustion turbines are deployed to meet the firm capacity deficit by 2035. Outside
  - 1:230: of the expected peak demand in-basin, including 2.3 GW of in-basin H2 combustion turbines.

## Intermountain Power Agency: No resource plan of its own found; project documents are the Intermountain Power Project renewal page and DAQ approval order of 2025-10-03
Answer key: `plan Intermountain Power Agency`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Deseret Generation and Transmission Cooperative: No standalone plan found; resource decisions are in Public Service Commission applications (Bonanza reciprocating engine plant, docket 23-506-01; selective catalytic reduction, docket 24-506-01), case 24-506-01
Answer key: `plan Deseret Generation and Transmission Cooperative`.
- Document 1: https://pscdocs.utah.gov/electric/23docs/2350601/328142RdctdAplctnCPCNBonanzaRecip1Prjct5-30-2023.pdf (read, 11 pages; text saved at scopes/us-ut/work/irp/deseret/1.txt)
- Document 2: https://pscdocs.utah.gov/electric/24docs/2450601/333274RdctdAplctnCPCNBonanzaSCRPrjct4-12-2024.pdf (read, 16 pages; text saved at scopes/us-ut/work/irp/deseret/2.txt)
- 8 lines name gas or oil with a megawatt figure. The first ones:
  - 1:1: acquire up to 51 MW of peaking generation resources that can be provided from reciprocating
  - 1:3: natural gas supply available, and this project includes the construction of an approximately 5-mile
  - 1:3: south of the Plant. The addition of the gas pipeline will allow dual-fuel capability for some systems
  - 1:5: been allocated to construct a pipeline that will transport gas to the Bonanza site. [GEM: Bonanza power station L100000104220]
  - 1:6: further described in Attachment 1); (iii) Installing the gas pipeline adds significant
  - 1:6: generation, possibly including construction of gas-fired generation to replace/succeed
  - 1:6: attractive priced gas in the Uintah Basin, and with anticipated heat rate of the new
  - 2:10: approval of a 51 MW gas peaking resource at the Bonanza site. [GEM: Bonanza power station L100000104220]

## Heber Light & Power: Integrated Resource Plan (final, posted 2026-10-22)
Answer key: `plan Heber Light & Power`.
- Document 1: https://www.heberpower.gov/wp-content/uploads/IRP_FINAL_10.22.2026.pdf (read, 29 pages; text saved at scopes/us-ut/work/irp/heber/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:16, 1:18, 1:19, 1:23, 1:24, 1:27
- 6 lines name gas or oil with a megawatt figure. The first ones:
  - 1:15: being repowered to natural gas with the capability of supplementing with hydrogen.
  - 1:17: HL&P is participating in two new UAMPS natural gas projects which are currently in the
  - 1:17: Millard County Natural Gas Peaker (8.69MW) [GEM: Millard County Peaking Plant Power Station L100001046250]
  - 1:17: A 200 MW natural gas fired reciprocating internal combustion engine peaking power plant
  - 1:17: American Falls, ID Power County Natural Gas Base Load (16.4MW)
  - 1:17: A 360 MW baseload combined cycle natural gas power plant project in American Falls

## Utility owners in the export with no plan listed

- Bridger Valley Electric Association (L100000104220, L100000104223)
- Dixie Power (L100000104220, L100000104223)
- Garkane Power Association Inc (L100000104220, L100000104223)
- Moon Lake Electric Association Inc (L100000104220, L100000104223)
- Mt. Wheeler Power Inc (L100000104220, L100000104223)
- Creekstone Energy LLC (L100001081008)
- Will-Power, OH LLC (L100001083286)
- Will-Power, OH (L100001083286)
- Enyo Renewable Energy LLC (L100001083337)
- Mosida Energy LLC (L100001046336)
- Enyo Renewable Energy (L100001046336)
- BrightNight Power Marketing LLC (L100001084833)
- NEVCO Energy Company LLC (L100000104226)

## Corrections for the US IRPs tab

- Pacificorp: next plan due 2027-03.

