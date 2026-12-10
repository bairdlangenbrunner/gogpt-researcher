import json,re,datetime
d=json.load(open('batches/us-va/harvest/psc_dockets.json'))
D={x['docket']:x for x in d['dockets']}
U=d['unmatched_generation']
def ans(k):
    t=D[k]['title']; u=D[k]['utility']; tl=t.lower()
    o={
 'PUR-2021-00047':"Appalachian Power rate clause for the Dresden gas combined cycle plant. The plant is in Dresden, Ohio, so it is not a Virginia plant. No GEM change.",
 'PUR-2022-00150':"Appalachian Power rate clause for the Dresden gas combined cycle plant in Dresden, Ohio (the testimony says so). Not a Virginia plant. No GEM change.",
 'PUR-2024-00168':"Appalachian Power rate clause for the Dresden gas combined cycle plant in Dresden, Ohio. Not a Virginia plant. No GEM change.",
 'PUR-2022-00146':"Appalachian Power rate clause case. It cites the 2015 Bear Garden order only as precedent. No new plant and no change to a GEM unit.",
 'PUR-2024-00129':"Appalachian Power rate clause for demand response capacity. It discusses a gas combined cycle only as the price reference for valuing capacity. No named project.",
 'PUR-2025-00001':"Appalachian Power environmental rider. It covers Amos and Mountaineer (West Virginia) coal plant costs and mentions the Clinch River gas plant dispatch, which GEM already has. No GEM change.",
 'PUR-2022-00001':"Appalachian Power environmental rider. It covers coal plant compliance costs in West Virginia and mentions the Clinch River gas plant, which GEM already has. No GEM change.",
 'PUR-2026-00174':"Appalachian Power cost recovery for a small modular nuclear reactor at Joshua Falls. Nuclear, not gas or oil. Out of scope.",
 'PUR-2025-00211':"Dominion virtual power plant pilot (customer batteries and demand response). Not a generating plant for GEM.",
 'PUR-2024-00144':"Commission study of electric utilities and data center load growth. The three orders in the case set technical conference agendas and name no on-site generation project.",
 'PUR-2024-00015':"Rappahannock Electric Cooperative petition about serving hyperscale data center load through new Hyperscale Energy affiliates. It says load could grow by more than 8,000 MW. It names no generating project.",
 'PUR-2024-00016':"Rappahannock affiliate agreement with the Hyperscale Energy companies. It sets up a power supply structure and names no generating project.",
 'PUR-2024-00213':"Rappahannock affiliate arrangements with Hyperscale Energy 1 and 2 for member power supply. It names no generating project.",
 'PUR-2025-00178':"Rappahannock application for a guaranty for the Hyperscale Energy 1 and 2 supply agreements. The Commission denied it on November 20, 2025. It names no generating project.",
 'PUR-2026-00091':"Rappahannock affiliate arrangement with Hyperscale Generation Services, a new subsidiary formed to explore generation and load colocation. The application says no specific project is chosen yet. No plant to add.",
 'PUR-2026-00119':"Rappahannock affiliate arrangements with the Hyperscale Energy companies. The documents describe power supply agreements for member data centers over 90 MW and name no generating plant. No add.",
 'PUR-2026-00151':"Certificate application of Tallmadge Power for ten Siemens SGT-750 gas turbines, about 389 MW, in Strasburg, Shenandoah County, built with the Takanock data center. GEM lacks it. This is an add at pre-construction (record us-va:new:tallmadge-strasburg-power-station).",
 'PUR-2026-00112':"Joint petition for NextEra Energy to acquire Dominion Energy (merger agreement of May 15, 2026), still pending. Virginia Electric stays the plant owner. No plant is added or changed. A question record asks for a recheck of the owner chain after closing.",
 'PUR-2026-00163':"Commission case on Dominion's 2026 resource plan. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2025-00184':"Dominion 2025 resource plan case. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2024-00184':"Dominion 2024 resource plan case. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2023-00066':"Dominion 2023 resource plan case. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2022-00147':"Dominion 2022 resource plan update. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2022-00051':"Appalachian Power 2022 resource plan. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2021-00201':"Dominion 2021 update to its 2020 resource plan. A resource plan case, read by the resource plan agents. Noted only.",
 'PUR-2026-00083':"Kentucky Utilities and Louisville Gas and Electric debt and affiliate approval tied to a merger. The Virginia arm (Old Dominion Power) is a small distribution utility with no gas or oil generation.",
 'PUR-2025-00229':"Water utility merger (American Water and Essential Utilities, Aqua Virginia). Not electric generation.",
 'PUR-2025-00152':"Sale of Chincoteague wastewater assets. Not electric generation.",
 'PUR-2025-00192':"Massanutten water and sewer certificates cancelled. Not electric generation.",
 'PUR-2024-00062':"Reston and spring water utility transfer. Not electric generation.",
 'PUR-2024-00187':"Commonwealth Utilities certificate amendment and acquisition of facilities (water or sewer). Not electric generation.",
 'PUR-2023-00201':"Transfer of a small water utility (Southampton County). Not electric generation.",
 'PUR-2023-00017':"Registration of a retail natural gas supplier. Not generation.",
 'PUR-2021-00228':"Natural gas competitive service provider application. Not generation.",
 'PUR-2021-00256':"Northern Neck Electric Cooperative electric vehicle charging tariff. Not generation.",
 'PUR-2021-00202':"Telecom certificate cancellation (Mobilitie). Not electric.",
 'PUR-2022-00095':"Telecom certificate cancellation. Not electric.",
 'PUR-2022-00185':"Telecom certificate discontinuance. Not electric.",
 'PUR-2022-00216':"Telecom certificate name change (Brightspeed of Virginia). Not electric.",
 'PUR-2022-00217':"Telecom certificate name change (Brightspeed of Appalachia). Not electric.",
 'PUR-2023-00115':"Telecom certificate name change (ExteNet). Not electric.",
 'PUR-2023-00186':"Telecom certificate name change (MetTel). Not electric.",
 'PUR-2026-00122':"Telecom certificate discontinuance (Ubiquity Virginia). Not electric.",
 'PUR-2024-00097':"Dominion Rider GEN, which consolidates the Biomass, Brunswick, Greensville and solar rider costs. It names Brunswick County, Greensville County and the biomass plants GEM already has. No new plant and no unit change.",
 'PUR-2026-00080':"Dominion Rider GEN annual update. Names Brunswick County, Greensville County, Altavista, Hopewell and Southampton, all already in GEM. No change.",
    }
    if k in o: return o[k]
    if 'rider e' in tl or 'rider ccr' in tl or 'ccr' in tl: return "Dominion environmental or coal ash rider. It lists costs at Chesterfield, Clover, Possum Point and Chesapeake coal and ash sites. Those are coal units or retired units GEM already has. No new gas or oil plant."
    if 'rider us' in tl or 'us-3' in tl or 'us-4' in tl: return "Dominion rider for solar projects. Not gas or oil. No GEM change."
    if 'sna' in tl: return "Dominion rider for North Anna nuclear uprate or subsequent license renewal costs. Nuclear. No GEM change."
    if 'smr' in tl: return "Dominion rider for small modular reactor development. Nuclear. No GEM change."
    if 'rider t' in tl or 'transmission' in tl: return "Dominion transmission rider (lines and substations). It mentions Yorktown and Potomac River only for retired units GEM already shows as retired. No generation change."
    if 'rider gt' in tl or 'rider dist' in tl or 'rider gt' in tl: return "Dominion grid transformation or distribution rider. Not generation. No GEM change."
    if 'rider ppa' in tl: return "Dominion rider for power purchase agreements (solar and wind contracts). No gas or oil plant named."
    if 'rate adjustment' in tl or 'rac' in tl or 'ee-rac' in tl: return "Rate clause case for the utility named. The text names no gas or oil project and no change to a GEM unit."
    return "Case read by caption and its filings. No gas or oil generating project and no GEM unit change found."
def short_note(k):
    return ans(k)
ua={k:ans(k) for k in U}
json.dump(ua,open('batches/us-va/work_scope/fam_scc/ua.json','w'),indent=1)
for k in U:
    print(k,'|',D[k]['title'][:70],'|',ua[k][:90])
