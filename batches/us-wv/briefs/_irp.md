## Integrated resource plans for West Virginia (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Mon Power and Potomac Edison, subsidiaries of FirstEnergy Corp. (2025 IRP)

Plan files: https://www.firstenergycorp.com/newsroom/news_articles/mp-pe-submit-plan-to-support-power-needs-in-wv.html

Notes already on the tab, newest first:

- Q2 2026: In Feb 2026, Mon Power filed an application for a certificate of need and necessity for construction of a 1,200-MW CC plant at Fort Martin site (Unit 3).
- Q4 2025: Submitted an IRP to the Public Service Commission of West Virginia on October 2025. The IRP suggests keeping the Fort Martin Power Station and Harrison Power Station operational through the IRP's 10-year planning period and exploring the addition of a 1,200-MW gas combined-cycle unit to be operational around 2031. Case No. 25-0857-E-IRP. The PSC has scheduled an evidentiary hearing on the IRP beginning May 6, 2026, where the plan will be reviewed, and stakeholders can intervene or comment. The document is not available. FirstEnergy will seek to build additional generation in West Virginia to support data centers, if the current proposal is accepted. https://www.utilitydive.com/news/firstenergy-capex-transmission-doe-gas-plant-earnings/812548/?utm_source=Global+Energy+Monitor&utm_campaign=67338a24bc-EMAIL_CAMPAIGN_2026_02_25_08_52&utm_medium=email&utm_term=0_-67338a24bc-621538418

GEM plants in the state tied to this utility:

- Fort Martin power station (L100000104250): 2 unit(s), pre-construction, shelved; matched by owner; IRP box ticked on 1 of 2 units; its own brief carries an IRP task
- Harrison power station (L100000104252): 1 unit(s), shelved; matched by owner; IRP box ticked on 0 of 1 units; its own brief carries an IRP task

### Appalachian Power Company (APCo) and Wheeling Power Company (WPCo) (2025 IRP)

Plan files: https://www.appalachianpower.com/company/news/view?releaseID=10482, https://www.wvnews.com/news/wvnews/appalachian-power-may-stop-burning-coal-by-2035/article_979f303d-54eb-47ca-9293-d3f9e506d7b1.html, https://drive.google.com/file/d/1v_tNPg_xESg7_9uy0iyPd3bEvb30z0TP/view, https://www.psc.state.wv.us/WebDocket/default.htm, https://www.psc.state.wv.us/scripts/WebDocket/viewCaseForWebViewForm.cfm?CaseID=85371
Where to look in the file: (full text provided by SC), (track the case), (full text)

Notes already on the tab, newest first:

- Q2 2026: The IRP is still under review. Added 2 IRP power plants (each 1,227 MW) to be built in 2032 ans 2033 to replace Amos coal power plant (based on the Reference scenario - Table 24, p.103 of 2025 IRP).
- Q4 2026: Submitted to the PSC in October 2025. Case #25-0859-E-IRP. The company mapped out six scenarios for its coal-fired Mountaineer, Mitchell and Amos plants. Only Mountaineer would stay in operation through 2035 in all scenarios, and it may be converted from coal to 100% natural gas. In some scenarios, Amos would retire completely by 2035 or be partially converted to gas. The Mitchell plant also would partially retire or partially convert from coal to gas. The planning document outlined options for replacing the plants with wind, solar and combined-cycle natural gas. Delayed Environmental Approach (preferred scenario) assumes that the EPA guidelines are repealed or replaced, allowing APCo’s fossil fuel generation units to operate until the end of their useful lives. Sierra Club has 4 CC plants with unidentified locations.

GEM plants in the state tied to this utility:

- Appalachian Power 2025 IRP power station 1 (L100001083287): 1 unit(s), announced; matched by owner; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Appalachian Power 2025 IRP power station 2 (L100001083288): 1 unit(s), announced; matched by owner; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Ceredo generating station (L100000401706): 6 unit(s), operating; matched by owner; IRP box ticked on 0 of 6 units; no task of its own, compare it here

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-wv

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Appalachian Power Company: 2025 IRP, case 25-0859-E-IRP
Answer key: `plan Appalachian Power Company`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=649716&NotType=WebDocket (read, 211 pages; text saved at scopes/us-wv/work/irp/apco/1.txt)
- Document 2: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=649765&NotType=WebDocket (NOT READ (status 200): read it by hand; text saved at scopes/us-wv/work/irp/apco/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:10, 1:98, 1:136
- Named sites in gas lines that match no GEM plant (document:page): Multi-Shaft Multi-Shaft Combined Cycle Plant (1:77); Cycle Piant Combined Cycle Plant (1:77)
- 79 lines name gas or oil with a megawatt figure. The first ones:
  - 1:11: peak demand. In both Winter Peak Portfolios, additional natural gas resources were selected to
  - 1:27: service area industrial electricity prices and state industrial natural gas price. In addition, binary
  - 1:46: Ceredo 1-6 West Virginia Gas 2001 2041 §05 [GEM: Ceredo generating station L100000401706]
  - 1:46: Clinch River 1-2 Virginia Gas 1958 2030 470 [GEM: Clinch River Plant L100000104234]
  - 1:46: Dresden Ohio Gas 2012 2047 580
  - 1:48: EPA proposed to eliminate GHG standards for existing coal and gas units. These proposals have
  - 1:48: e Alternative A3: Install FGD ZLD by December 31, 2029, implement 40% gas co-firing by
  - 1:48: January 1, 2030, but no CCS investment; retire the coal unit by January 1, 2039.
  - 1:48: e Alternative B: 100% natural gas conversion by January 1, 2030, with no FGD ZLD
  - 1:48: operations because CCS is not a proven technology that can be deployed at utility scale by 2032.
  - 1:49: Additionally, EPA’s proposed actions with respect to the GHG Rule make it unlikely that CCS
  - 1:49: above, the EPA has already proposed actions that would eliminate all CCS obligations for existing
  - 1:52: In April 2024, the Federal EPA finalized new GHG standards and guidelines for new gas-fired and
  - 1:52: to reduce COz emissions from new gas turbines. The rule also offers early retirement of coal
  - 1:52: existing coal and gas units, which would eliminate the need for the Company to either convert
  - 1:74: Multi-Shaft 1,200 MW Combined Cycle Plant (H-Class)
  - 1:74: The 1,200 MW NGCC plant is configured in a 2x2x1 multi-shaft arrangement, utilizing two H-class
  - 1:75: Multi-Shaft 600 MW Combined Cycle Plant (F-Class)
  - 1:75: The 600 MW NGCC plant is configured in a 2x2x1 multi-shaft arrangement, utilizing two F-class
  - 1:75: Multi-Shaft 600 MW Combined Cycle Plant with Carbon Capture and Sequestration (CCS)
  - 1:75: This configuration mirrors the 600 MW F-class NGCC plant but incorporates a 95% CCS system
  - 1:75: approximately 535 MW at ISO conditions due to the parasitic load associated with the CCS
  - 1:75: The deployment of a multi-shaft 600 MW NGCC plant with 95% CCS technology presents several
  - 1:76: —— Combined Cycle Plant H Class Multi-Shaft - 1,200 MW
  - 1:76: woe Combined Cycle Plant F Class Multi-Shaft - 600 MW

## Wheeling Power Company: 2025 IRP, case 25-0860-E-IRP
Answer key: `plan Wheeling Power Company`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=649717&NotType=WebDocket (read, 172 pages; text saved at scopes/us-wv/work/irp/wpco/1.txt)
- Document 2: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=649764&NotType=WebDocket (NOT READ (status 200): read it by hand; text saved at scopes/us-wv/work/irp/wpco/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:9, 1:92, 1:129
- 81 lines name gas or oil with a megawatt figure. The first ones:
  - 1:25: service area industrial electricity prices and state industrial natural gas price. In addition, binary
  - 1:45: EPA proposed to eliminate GHG standards for existing coal and gas units. These proposals have
  - 1:46: e Alternative A3: Install FGD ZLD by December 31, 2029, implement 40% gas co-firing by
  - 1:46: January 1, 2030, but no CCS investment; retire the coal unit by January 1, 2039.
  - 1:46: e Alternative B: 100% natural gas conversion by January 1, 2030, with no FGD ZLD
  - 1:46: operations because CCS is not a proven technology that can be deployed at utility scale by 2032.
  - 1:46: Additionally, EPA’s proposed actions with respect to the GHG Rule make it unlikely that CCS
  - 1:47: above, the EPA has already proposed actions that would eliminate all CCS obligations for existing
  - 1:49: In April 2024, the Federal EPA finalized GHG standards and guidelines for new gas-fired and
  - 1:50: to reduce CQz emissions from new gas turbines. The rule also offers early retirement of coal
  - 1:50: existing coal and gas units, which would eliminate the need for the Company to either convert
  - 1:61: Gas Combined Cycle 74% 74% 75% 75% 75% 76% 77% 78% 78% 78%
  - 1:61: Gas Combustion Turbine 60% 61% 61% 62% 63% 64% 66% 68% 69% 70%
  - 1:69: Combined Cycle Plant With 95% CO2 Capture - 600 MW 2034 30 §35 63% 2,869 3,061
  - 1:69: Combined Cycle Plant H Class Multi-Shaft - 1.200 Mw 2032 30 1,227 40% 1,367 1,458
  - 1:69: Combined Cycle Plant F Class Muiti-Shaft- 600 MW 2032 30 617 40% 1,521 1,623
  - 1:69: Combustion Turbine Simple Cycle H Class - 400 MW 2031 30 430 19% 951 1.015
  - 1:69: Combustion Turbine Simple Cycle F Class - 200 MW 2031 30 200 13% 1,076 4,148
  - 1:69: Combustion Turbine Simple Cycle Aeroderivative - 216 MW 2031 30 216 10% 4,836 1,959
  - 1:69: Reciprocating Internal Combustion Engine - 108 Mw 2031 30 108 20% 2.140 2,283
  - 1:71: Multi-Shaft 1,200 MW Combined Cycle Plant (H-Class)
  - 1:71: The 1,200 MW NGCC plant is configured in a 2x2x1 multi-shaft arrangement, utilizing two H-class
  - 1:72: Multi-Shaft 600 MW Combined Cycle Plant (F-Class)
  - 1:72: The 600 MW NGCC plant is configured in a 2x2x1 multi-shaft arrangement, utilizing two F-class
  - 1:72: Multi-Shaft 600 MW Combined Cycle Plant with Carbon Capture and Sequestration (CCS)

## Monongahela Power Company and The Potomac Edison Company: 2025 IRP, case 25-0857-E-IRP
Answer key: `plan Monongahela Power Company and The Potomac Edison Company`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=649694&NotType=WebDocket (read, 448 pages; text saved at scopes/us-wv/work/irp/mon-power-and-potomac-edison/1.txt)
- Document 2: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=675364&NotType=WebDocket (read, 33 pages; text saved at scopes/us-wv/work/irp/mon-power-and-potomac-edison/2.txt)
- Document 3: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=675722&NotType=WebDocket (read, 27 pages; text saved at scopes/us-wv/work/irp/mon-power-and-potomac-edison/3.txt)
- Pages that name the preferred or recommended plan (document:page): 1:5, 1:6, 1:7, 1:9, 1:12, 1:13, 1:14, 1:15, 1:16, 1:20, 1:21, 1:22, 1:24, 1:60, 1:76, 1:79, 1:87, 1:100, 1:101, 1:102
- Named sites in gas lines that match no GEM plant (document:page): Both Plant (1:80); Harrison Generation Station (1:282); Mon Power Fort Martin Plant (1:354)
- 237 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: Figure 10. Capital Cost Assumptions for NGCT .000..... cc cececceccesceseecceeeeeeeseeeeeseeseesesstessesseeseses 44
  - 1:9: e Exploring the addition of a 1,200 MW natural gas combined cycle unit around 2031.
  - 1:14: Preferred Plan adds a 1,200 megawatt (“MW”) natural gas combined-cycle (“CC”) unit in 2031
  - 1:15: greenhouse gas (““GHG”’) emissions by 2050 while maintaining reliability and affordability for our
  - 1:16: e Evaluate opportunities to develop a 1,200 MW natural gas CC unit with a 2031 in-service
  - 1:21: purchases with building renewable generation, or building new gas capacity. Details of the
  - 1:21: e Develops a 1,200 MW natural gas CC unit with a 2031 in-service date to meet long-run
  - 1:22: Through the addition of a 1,200 MW natural gas CC plant, the Companies would be
  - 1:45: Gas Emissions From New, Modified, and Reconstructed Fossil Fuel-Fired Electric Generating
  - 1:49: ability to load-follow. A multi-shaft 2x1 NGCC configuration at a capacity of 1,200 MW and a
  - 1:49: single-shaft 1x1 NGCC configuration at a capacity of 600 MW are made available for selection in
  - 1:49: A 540 MW capacity NGCC unit with 95% Carbon Capture and Sequestration (“CCS”)
  - 1:49: technology is also made available to the model for selection. The CCS technology provides an
  - 1:49: volume of steam. In addition to the steam requirements of the CCS technology, auxiliary power is
  - 1:50: technology availability, longer construction timelines, and the fact that no large-scale NGCC-CCS
  - 1:50: H-Class Multi-Shaft H-Class Single H-Class CCS
  - 1:50: 'S Note that the NGCC-CCS resource was made available in the final year of the study period (2035) at a cost of $3,191/kW (nominal
  - 1:51: In addition, turbine manufacturers continue to improve on the ability of new gas turbines
  - 1:52: F-Class CT (240
  - 1:62: H2 CT is made available in AURORA starting in 2031 in 240 MW block sizes. H2 CT
  - 1:73: generating units were considered, and the April 2024 final rules—applying to new natural gas
  - 1:73: around coal retirement dates and co-firing with natural gas. In addition, for planning prudence, the
  - 1:74: e New NGCC: capped at <40% annual capacity factor.
  - 1:74: e Existing NGCT/NGCC: capped at <50% annual capacity factor beginning January 1, 2030.
  - 1:75: Across all 2035 scenarios, total capacity rises, gas remains the largest block, coal shrinks, and

## City of New Martinsville: 2026 IRP, case 26-0580-E-IRP
Answer key: `plan City of New Martinsville`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=665338&NotType=WebDocket (read, 33 pages; text saved at scopes/us-wv/work/irp/new-martinsville/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:7, 1:10, 1:32
- 19 lines name gas or oil with a megawatt figure. The first ones:
  - 1:19: life 20yr) (grey). Gas price: 2030 annual avg. MICHCON blended forward curve ($3.604/MMBtu; Ascend Analytics).
  - 1:19: Heat rates: CCGT 6.431, SCCT 9.905, NG RICE 8.295 MMBtu/MWh. All resources annualized at 7% discount rate.
  - 1:19: annual MWh output per kW of nameplate 1,000 converts $/kW-yr to $/MWh (kW — MW basis), Gas price = 2030
  - 1:20: gas-fired thermal resources at 2030, with fuel and fixed cost components shown separately.
  - 1:23: potential new AMP CCGT project or a long-term capacity PPA. However, given NMEU's small size and
  - 1:23: the high capital cost and minimum economic scale of CCGT facilities (typically 250-600 MW for a
  - 1:23: greenfield plant), a CCGT is unlikely to be developed specifically for NMEU. Rather, NMEU's participation
  - 1:23: In the capacity expansion analysis, CCGT is included as a 1 MW candidate block representing a slice of a
  - 1:23: hypothetical CCGT project, with costs consistent with Ascend's levelized cost assumptions for natural gas
  - 1:23: Natural gas reciprocating internal combustion engines (RICE) are modular, fast-starting generation units
  - 1:23: well-suited to peaking and reliability applications for smaller utilities. RICE unlts can be deployed in 1 MW
  - 1:24: RICE is included as a 1 MW candidate resource block in the capacity expansion analysis.
  - 1:24: _ candidate resource in 1 MW increments. In this configuration, a diesel reciprocating unit is interconnected
  - 1:24: to the grid and operated as a dispatchable peaking resource, capable of providing firm capacity during
  - 1:24: consistent with a pure peaking and reliability role. Diesel reciprocating units are included in the capacity
  - 1:24: operational parameters reflecting a grid-connected peaking application.
  - 1:25: reciprocating engine technology, a utility-owned BTM reciprocating generator — either natural gas or
  - 1:30: * 2030 —First new resource eligibility: Utility-scale solar PV, wind, BESS, CCGT, natural gas RICE,
  - 1:31: Sm Market Capacity Purchase (PJM) Ml AFEC (Gas CC) — 3.7 MW @@B AMP Hydro (ROR) — 0.3 MW

## Harrison Rural Electrification Association, Inc.: 2026 IRP, case 26-0717-E-IRP
Answer key: `plan Harrison Rural Electrification Association, Inc.`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=668216&NotType=WebDocket (read, 9 pages; text saved at scopes/us-wv/work/irp/harrison-rea/1.txt)
- 0 lines name gas or oil with a megawatt figure. The first ones:

## City of Philippi: 2026 IRP, case 26-1002-E-IRP
Answer key: `plan City of Philippi`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=674317&NotType=WebDocket (read, 25 pages; text saved at scopes/us-wv/work/irp/philippi/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:5, 1:23
- 23 lines name gas or oil with a megawatt figure. The first ones:
  - 1:4: CCGT (Natural Gas) Thermal 1 2030 ELCC- 74% project; Ascend MI costs
  - 1:4: Simple Cycle CT Thermal 1 2030 ELCC- 61% Frame CT; fast-start
  - 1:4: (RICE) Thermal 1 2030 ELCC- 61% Aachits Ml coata
  - 1:5: life 20yr) (grey). Gas price: 2030 annual avg. MICHCON blended forward curve ($3.604/MMBtu; Ascend Analytics).
  - 1:5: Heat rates: CCGT 6.431, SCCT 9.905, NG RICE 8.295 MMBtu/MWn. All resources annualized at 7% discount rate.
  - 1:14: Diesel reciprocating engines stand out at $427/MWh driven primarily by diesel fuel at $18.93/MMBtu
  - 1:14: life 20yr) (grey). Gas price: 2030 annual avg. MICHCON blended forward curve ($3.604/MMBtu; Ascend Analytics).
  - 1:14: Heat rates: CCGT 6.431, SCCT 9.905, NG RICE 8.295 MMBtu/MWn. All resources annualized at 7% discount rate.
  - 1:14: annual MWh output per kW of nameplate x 1,000 converts $/kW-yr to $/MWh (kW — MW basis), Gas price = 2030
  - 1:17: new AMP CCGT project or a long-term capacity PPA. In the capacity expansion analysis, CCGT is
  - 1:17: included as a 1 MW candidate block representing a slice of a hypothetical CCGT project.
  - 1:17: 2.4.2 Simple Cycle / Combustion Turbine Peakers
  - 1:17: Natural gas reciprocating internal combustion engines (RICE) are modular, fast-starting generation units
  - 1:17: well-suited to peaking and reliability applications for smaller utilities. RICE units can be deployed in 1 MW
  - 1:17: and suitability for islanding applications. RICE is included as a 1 MW candidate resource block in the
  - 1:17: Diesel-fueled reciprocating internal combustion engines are evaluated in this IRP as a front-of-meter,
  - 1:17: grid-connected candidate resource in 1 MW increments. Diesel reciprocating engines offer fast start
  - 1:19: reciprocating engine technology, a utility-owned BTM reciprocating generator — either natural gas or
  - 1:20: CCGT (Natural Gas) Thermal 1 2030 ELCC- 74% project; Ascend MI costs
  - 1:20: Simple Cycle CT Thermal 1 2030 ELCC- 61% Frame CT; fast-start
  - 1:20: (RICE) Thermal 1 2030 ELCC- 61% ‘Ascend MI costs
  - 1:22: ¢ 2030 —First new resource eligibility: Utility-scale solar PV, wind, BESS, CCGT, natural gas RICE,
  - 1:22: and diesel reciprocating engines become available as candidate resources beginning in 2030.

## Craig-Botetourt Electric Cooperative: 2025 supplemental IRP, case 25-0486-E-IRP
Answer key: `plan Craig-Botetourt Electric Cooperative`.
- Document 1: https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=642408&NotType=WebDocket (read, 7 pages; text saved at scopes/us-wv/work/irp/craig-botetourt/1.txt)
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Dominion Energy Virginia: 2026 IRP Update
Answer key: `plan Dominion Energy Virginia`.
- Document 1: https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf?rev=22c87cd8027d4db69b4e31945e488103 (read, 401 pages; text saved at scopes/us-wv/work/irp/dominion/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:5, 1:8, 1:9, 1:16, 1:17, 1:18, 1:55, 1:56, 1:58, 1:59, 1:60, 1:61, 1:62, 1:63, 1:64, 1:65, 1:66, 1:67, 1:68, 1:69, 1:70, 1:71, 1:72, 1:73, 1:74, 1:75, 1:76, 1:77, 1:78
- 336 lines name gas or oil with a megawatt figure. The first ones:
  - 1:4: the targets are reasonably achievable. In addition, Virginia resumed participation in the Regional Greenhouse Gas
  - 1:5: new natural gas-fired resource expected to enter service by June 2029 and soliciting proposals from a competitive
  - 1:42: For future new natural gas facilities, the Company is considering using advanced-class gas turbines to leverage
  - 1:43: The Company is currently considering a combined-cycle (“CC”) approach for new baseload natural gas generation
  - 1:50: at existing units 16 Consistent with this strategy, new natural gas, wind, solar, and energy storage resources will be
  - 1:50: 960 MW - Simple-Cycle Combustion Turbines
  - 1:53: AH1-687 Bear Garden CC CIR Uprate 2029 51 [GEM: Bear Garden power station L100000402350]
  - 1:53: AH1-678 Brunswick CC CIR Uprate 2025 34 [GEM: Brunswick County power station L100000402351]
  - 1:53: AH1-677 Greensville CC CIR Uprate 2025 67 [GEM: Greensville County power station L100000402357]
  - 1:53: AH1-696 Possum Point 6 CC CIR Uprate 2030 94 [GEM: Possum Point power station L100000402359]
  - 1:57: Natural Gas (MW) 8,965 3,083 7,099 8,965 4,949 10,793 8,965
  - 1:58: Two 2x1 CC 2034 3,083 - 2
  - 1:58: 2X Advanced CT 2034 933 - 3
  - 1:58: 4X CT (Aero) 2033 228 - 2
  - 1:59: and include an additional 8.9 GW of additional gas-fired assets to address future energy and system reliability
  - 1:65: • The model could select an additional pair of combined cycle generation resources outside of the
  - 1:65: • The model was constrained so that no new gas units could be selected after 2035; and
  - 1:65: Natural Gas Generation No new gas selection after 2035
  - 1:65: 10.6 GW of nuclear, and 3 GW of out-of-state natural gas.
  - 1:68: GW of solar, 3.4 GW of wind, 7 GW of natural gas, and 1.3 GW of nuclear resources to meet customer needs,
  - 1:77: • The Company must offer a third-party (i.e., PPA) gas unit to the model for potential economic selection.
  - 1:77: PPA Gas Unit – Generic 1x1 CC 2033 700 - 1
  - 1:79: deployment and additional natural gas development. The model does economically select to develop more
  - 1:79: additional natural gas as that build limit is adjusted, and the resulting portfolio cost is similar to the Company
  - 1:87: capacity compared to approximately 39.2 GW in the Company Preferred Plan, with identical natural gas additions

## Corrections for the US IRPs tab

- Mon Power and Potomac Edison, subsidiaries of FirstEnergy Corp.: next plan due 2030-10; The plan is the 447 page document at the first address (about 245 MB). The second and third addresses are supplemental information filed December 2 and December 7, 2026 on the commission's order of August 28, 2026. The combined cycle plant at Fort Martin is in certificate case 26-0108-E-CN (order November 17, 2026; petition for reconsideration filed November 30)..
- Appalachian Power Company (APCo) and Wheeling Power Company (WPCo): next plan due 2030-10; The plan is the 210 page document at the first address (about 108 MB). The second address is the supporting Excel files. A hearing was held July 21, 2026 and the commission ordered supplemental filings due in December 2026 (case activity list). GEM holds two placeholder stations for this plan at 1,227 MW each; AEP has since announced about 3 GW of new gas in three plants, with no sites named as of December 2026. Ohio Power (AEP Ohio) co-owns Amos and Mitchell units and plans in Ohio..

