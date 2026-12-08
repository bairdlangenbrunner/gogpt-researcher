import json,datetime
B="https://www.scc.virginia.gov/docketsearch/DOCS/"
APP=B+"8%23_v01%21.PDF"; COORD=B+"8%23p101%21.PDF"; MERGER=B+"8dgm01%21.PDF"
ua=json.load(open('batches/us-va/work_scope/fam_scc/ua.json'))
def v(url,note,name=True): return {"url":url,"ok":True,"contains_value":True,"name_found":name,"note":note}
vApp=v(APP,"Application of Tallmadge Power, LLC for a certificate in case PUR-2026-00151. It describes ten Siemens SGT-750 simple-cycle gas turbines of about 389 MW at Strasburg in Shenandoah County, with propane as backup fuel, and targets commercial operation in the first quarter of 2030.")
vCoord=v(COORD,"Attachment to the same application giving the site coordinates 39.011633 and -78.360230.")
vMerg=v(MERGER,"Joint petition in case PUR-2026-00112 for NextEra Energy to acquire Dominion Energy at an exchange ratio of 0.8138.")
plant={"plant_name":"Tallmadge Power Station","gem_plant_id":"","country":"United States",
 "fields":{"State/Province":"Virginia","Local area (taluk, county)":"Shenandoah","City":"Strasburg","Latitude":"39.011633","Longitude":"-78.360230","Location accuracy":"approximate","Owner(s)":"Tallmadge Power, LLC [100%]"},
 "refs":{"Location Data Source":[COORD],"Owners Data Source":[APP],"links":[APP]},
 "verifications":[vApp,vCoord],"tier":"medium","checks":[],"irp":False,
 "milestones":[{"status":"pre-construction","date":"2026-09-15","source":APP}],
 "not_found":["Start year: the application targets commercial operation in the first quarter of 2030 and no final order exists yet. Searched the application and the case document list.","Entity match: entity_lookup.py found no existing entity for Tallmadge Power, LLC or Takanock Tallmadge, LLC, so the names are used as written."],
 "researcher_notes":"Tallmadge Power, LLC filed a certificate application with the State Corporation Commission on September 15, 2026 in case PUR-2026-00151. The application (first pages and project description) names ten Siemens SGT-750 simple-cycle turbines totaling about 389 MW, burning natural gas with propane as backup, at Strasburg in Shenandoah County. The coordinates 39.011633 and -78.360230 sit in the site attachment. The company is wholly owned by Takanock Tallmadge, LLC, a Takanock, LLC affiliate with ArcLight financing. The application asks for approval in the third quarter of 2027. The point is approximate because it comes from the filing and was not checked in imagery. The data center agents hold the matching Takanock Tallmadge site entry, so the merge step should combine the two records.",
 "action":"Create the plant Tallmadge Power Station in Shenandoah County, Virginia, with the unit row below, status pre-construction.",
 "units":[{"unit_name":"Tallmadge Power gas turbines 1-10","fields":{"Fuel":"fossil gas: natural gas","Status":"pre-construction","Turbine/Engine Technology":"gas turbine","Number Of Engines":"10","Capacity Per Engine":"38.9","Capacity (MW)":"389.0","Captive industry use":"power","Captive industry type":"data center","Captive non-industry use":"none","Backup Power":"no"},
 "refs":{"Fuel Data Source":[APP],"Status Data Source":[APP],"Capacity Data Source":[APP],"Technology Data Source":[APP]}}],
 "record_id":"us-va:new:tallmadge-power-station"}
qa={"gem_plant_id":"","plant_name":"Dominion Energy Virginia plants","concern_type":"owner_change",
 "question":"Should the parent of Virginia Electric and Power Company be rechecked after the NextEra Energy purchase of Dominion Energy closes?",
 "finding":"In case PUR-2026-00112 NextEra Energy and Dominion Energy filed a joint petition for NextEra to acquire Dominion at an exchange ratio of 0.8138. The case is still pending and no order has been issued.",
 "recommendation":"Leave the owner chain on Dominion plants unchanged for now and recheck it when the Commission issues a final order in PUR-2026-00112.",
 "researcher_notes":"The merger agreement is dated May 15, 2026 and the exchange ratio appears in the first pages of the joint petition. Virginia Electric and Power Company stays the operating owner of its gas plants, so only the parent entity could change.",
 "refs":[MERGER],"verifications":[vMerg]}
def src(sid,how,found,read,status="searched"):
    return {"status":status,"how":how,"found":found,"read":read,"date":"2026-12-01"}
cov={"sources":{
 "scc-case-list":src("", "Read the harvest of the Commission case list (every electric, resource plan and generation docket from 2021 to 2026, 725 cases) and sorted the 88 that matched no GEM plant by caption and by plant names in the filings.","725 cases listed; 88 unmatched cases answered one by one. One new gas project found (PUR-2026-00151). Resource plan cases noted for other agents.",["batches/us-va/harvest/psc_dockets.json","batches/us-va/briefs/_harvest.md"]),
 "scc-case-documents":src("","Read the filing lists for every unmatched case, plus the full text of the downloaded filings for the certificate, merger, cooperative and data center load cases.","Tallmadge application, NextEra merger petition, Rappahannock Hyperscale filings and the data center load growth orders read. No other named gas or oil project found.",["scopes/us-va/work/psc/PUR-2026-00151","scopes/us-va/work/psc/PUR-2026-00112","scopes/us-va/work/psc/PUR-2026-00119","scopes/us-va/work/psc/PUR-2024-00144"]),
 "scc-filing-pdf":src("","Opened the filing documents at the Commission document address and ran each cited one through the verifier.","Seven documents verified: the Tallmadge application and coordinate attachment, the merger petition, the Hyperscale Generation Services application, the Rappahannock petition, the order denying the guaranty, and the 2026-00119 application.",[APP,COORD,MERGER,B+"8d0_01%21.PDF",B+"7wvn01%21.PDF",B+"89dv01%21.PDF",B+"8d_s01%21.PDF"]),
 "scc-fulltext":src("","Called the Commission full text search (FilterPdfSearch) with the terms Tallmadge, Takanock, Strasburg, Dominion and Chesterfield, with a plain request, with a session cookie, with several parameter sets, and through the harvester's own search method. Every call returned zero records. Searched the downloaded case texts and filing lists with grep for the same terms instead.","The text search returned zero records for every term, including terms that are in the filings, so the service gave no usable result. The grep of the downloaded cases found the Tallmadge case and no other lead.",["scopes/us-va/harvest_psc.py","scopes/us-va/work/psc"],status="blocked")}}
cov["sources"]["scc-fulltext"]["blocked_steps"]=["plain GET with browser user agent","GET with session cookie from the search page","parameter variants (value, numberRecords, sort)","harvester Scc.fulltext method"]
slog=[{"url":APP,"used_for":["Tallmadge add","capacity","status","owner"],"outcome":"verified","note":"Passes for ten Siemens SGT-750, 389, Strasburg, Takanock, propane and commercial operation."},
 {"url":COORD,"used_for":["coordinates"],"outcome":"verified","note":"Coordinates 39.011633 and -78.360230."},
 {"url":MERGER,"used_for":["merger question"],"outcome":"verified","note":"NextEra and 0.8138 found."},
 {"url":B+"8d0_01%21.PDF","used_for":["PUR-2026-00091 answer"],"outcome":"verified","note":"Hyperscale Generation Services and load colocation found."},
 {"url":B+"7wvn01%21.PDF","used_for":["PUR-2024-00015 answer"],"outcome":"verified","note":"Hyperscale and 8,000 MW found."},
 {"url":B+"89dv01%21.PDF","used_for":["PUR-2025-00178 answer"],"outcome":"verified","note":"Order denying the guaranty."},
 {"url":B+"8d_s01%21.PDF","used_for":["PUR-2026-00119 answer"],"outcome":"verified","note":"Hyperscale found; the application names no plant."},
 {"url":"https://www.scc.virginia.gov/docketsearch/FilterPdfSearch","used_for":["full text search"],"outcome":"blocked","note":"Returned zero records for every term after four distinct attempts."}]
out={"meta":{"task":"fam_scc","model":"sonnet","generated":datetime.datetime.now().astimezone().isoformat(timespec='seconds'),"done":True,"urls_attempted":9,"urls_verified":7,
 "searched":["Triaged all 88 unmatched Commission dockets by caption and by plant names in the filings.","Read the Tallmadge Power certificate application and coordinate attachment.","Read the NextEra and Dominion joint merger petition.","Read the Rappahannock Hyperscale petitions, applications and orders for named generation.","Read the data center load growth orders in PUR-2024-00144 for on-site generation.","Checked rate clause cases for Dresden (Ohio), Yorktown and coal ash sites against GEM."]},
 "newplants":[plant],"newunits":[],"monitor":[],"qa":[qa],"coverage":cov,"source_log":slog,"unmatched_answers":ua}
json.dump(out,open('batches/us-va/shards/_state.parts/fam_scc.json','w'),indent=1)
print(len(ua))
