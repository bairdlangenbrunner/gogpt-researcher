# Nevada merge log, 2026-12-10

One line per call: what was decided, why, and how to reverse it. Plant files changed here were copied first to `shards_before_merge/`. The merge scripts are in the session scratchpad; the inputs are `nv-dc.json` and `nv-plans.json`.

## Known leads in scopes/us-nv/plan.md

- Fleet Data Centers, Peru Ridge and South Valley: already in GEM as the prime gas plants; their diesel backup fleets are added as two separate plants (below). Reverse: drop the two backup adds.
- Nexus Fulcrum: already in GEM; start year 2029 kept as Warda Ajaz set it, because no document read gives 2030 (the Environmental Integrity Project page could not be read). The plant's question stays. Reverse: change the start year if a filing gives 2030.
- Monarch Data Center (Copia, Lyon County): already in GEM; no state air permit exists, and the Lyon County records (August 6, 2026 staff report and minutes, August 3 ordinance workshop) give parcels but no point, so the location stays approximate and the plant's question stays. Reverse: none needed.
- Silverhawk 400 MW peaker: in GEM as units 3 and 4; queue requests Company 230 and 231 answered as Silverhawk. Question on unit 4 at 288 MW kept.
- North Valmy peakers and conversion: in GEM; owner of the converted units changed to Idaho Power Co 50 percent and Sierra Pacific Power Co 50 percent from the 2026 plan, Volume 8 page 14, replacing Warda Ajaz's Sierra 100 percent because the plan disagrees. Reverse: reject the two owner edits.
- North Valmy GT1 and GT2: the undated pre-construction step is now a Status Detail edit dated August 2025 from the commission order in docket 25-08009, which replaces the plant's validation question and the statewide Status Detail question. Reverse: reject the two Status Detail edits.
- Mark IV Capital, Fernley: watch item, possible duplicate of Stella; the Fernley Reporter names Stella Power as Mark IV's partner, so it is very probably the same plant. A document naming both for one parcel would settle it. Reverse: drop the watch item.
- Stella Power: in GEM. Entity lookup run (Stella Power Assets exists). Capacity kept at 324.8 MW and 29 engines (Warda Ajaz's value) with one question naming 403.2 MW for 36 installed turbines, since the permit limits operation to 29 and the city approval says 324 MW. The nv-dc duplicate capacity question was folded into the plant's own. Location made exact from the coordinates printed in the application, section 5.2. Reverse: accept 403.2 MW and 36 engines; reject the location record.
- Data center permits in the state permit search: Amazon, Vantage, NOVVA Reno, Silver Slate, MECP1, Switch Tahoe Reno, South Valley and Peru Ridge backup fleets added; Switch Las Vegas added from the Clark County permit; Colovore below threshold; Microsoft and the Elko site have no generators.
- South Valley backup engines (from the permit harvest): added as a separate plant, see below.
- Reno Power NR 1, docket 25-09008: answered in coverage from the nv-plans docket read; no gas add.
- Cleanview and interconnection.fyi lists: read by nv-plans; leads only, answered in coverage.
- Commission "new proposed generation" list: current address answers 404; the July 2025 edition was read through the Wayback Machine. Answered in coverage.
- NV Energy 2026 plan gas peakers (1,223 MW): verified in the volumes as Fort Churchill Additions 1 to 3, already in GEM.
- Retirements and conversions: Fort Churchill 1 and 2 kept at 2028 with a question for the plan's 2038; Tracy unit 3 question for 2038; Tracy G240 kept at 2049 (the order in docket 23-08015 approved 2049); Sun Peak kept mothballed with a question; Desert Star 2027 question kept; Reid Gardner is coal and retired; Nevada Cogeneration retirement years from the federal file staged by the plant agents.

## Brief items

- Item 2, Peru Ridge: the rerun file is the plant file; the first pass is in `first_pass/`. The backup fleet unit the rerun proposed was removed from the plant file and is carried by the separate backup plant.
- Item 3 and 13, South Valley location: stays a question. The cover letter text was checked for 8990 USA Parkway and does not contain it; the two hand readings of the point differ by about 2 km. Reverse: accept the question's point.
- Item 13, Peru Ridge location: moved about 25 km to the front gate coordinates printed in the application text, PDF page 9 (verifier passed on 2220 Peru Drive and 285,446.49), with method published and accuracy exact. The nv-dc location question was dropped as settled. Reverse: reject the location record.
- Item 4, Apex owner: changed to Southern California Public Power Authority [100%] from the Clark County permit, the Authority's project page and the LADWP LA100 Plan page 543; the owner question and the Apex watch item for queue requests 25-00402 and 25-00415 were removed (those requests are the Saguaro 138 kV add). Reverse: reject the owner edit.
- Item 5, Tracy: G240 2049 settled by the plan read; the Storey County queue question settled by the queue answers (25-00426 Wildhorse and 25-00430 Mackay added, 25-00427 withdrawn); both Tracy questions removed. Reverse: restore from `shards_before_merge/`.
- Item 6, Monarch: see Known leads.
- Item 7, Nexus Fulcrum start year: see Known leads.
- Item 8, Saguaro owner: a second publisher was found (an IPP Journal news item, verifier passed), so the owner changes to Nightpeak Energy [100%], an existing entity; the question was removed. Reverse: reject the owner edit.
- Item 9, Peru Ridge owner: Fleet Data Centers kept; the question now recommends keeping it unless a document names PR RNO Property Owner 1, LLC as owner. South Valley's owner question likewise recommends keeping Fleet Data Centers and accepting Aggreko as operator.
- Item 10, backup fleets and double counting: GEM's South Valley (144 MW) and Peru Ridge (218 MW) are the Jenbacher gas prime plants only, so the diesel backup fleets are separate plants. The black start generators were taken out of the backup adds because the cover letter says Aggreko owns and runs them with the prime engines. South Valley backup is 320.5 MW, Peru Ridge backup 248.5 MW. Reverse: put the black start rows back.
- Item 11, scanned permits: verifier rerun on every failed link. NOVVA, Silver Slate's 2019 letter, Switch Tahoe Reno and Mark IV now pass. Vantage's application and Silver Slate's 2025 application still have no text layer: each carries a verification with contains_value false and a note naming the page and line read by character recognition (Vantage PDF page 11 section 2.2.1; Silver Slate PDF pages 16 to 26), and those values are medium. Silver Slate capacity stays blank because the application gives only shaft power. The NOVVA house generator was dropped because its line was read only by character recognition and its build state is unknown. The Peru Ridge backup add now cites the application package that passes on every value, not the cover letter, which failed on 246.
- Item 12, Stella capacity: see Known leads.
- Item 14, watch items: TRI Peaking became a question, not a watch item, because its permit passes the verifier and the gate rejects an unverified watch item with a passing source. Switch Las Vegas NAP 14 to 16 changed from no generation to unverified, because the agenda PDF does not contain the names on a rerun. Reverse: restore the watch item.
- Item 15, queue adds: all seven kept. Tracy 345 kV checked against Tracy and Fort Churchill Additions (those are Walker River requests); Harry Allen-Red Butte checked against Harry Allen and the Obsidian peakers (all at Fort Churchill); Valmy 345 kV checked against GT1 and GT2 (218.3 MW for 2026 against 250.67 MW for 2030, no match). Battery wording removed from the Saguaro notes.
- Queue requests Company 224 and Company NQ: changed from watch items to adds with capacity blank, because the verified queue row names a gas turbine and the add rule needs no more; status announced from the request date because the agreement is not dated. Company NW and NX became possible duplicates of NQ; Company NV, executed then suspended, became not committed like Company 258. Reverse: turn the two adds back into watch items.
- Item 16: Nevada now has 18 new plants, logged not escalated (same call as California and Alaska). Every one has a duplicate check answer.
- Item 17: the plan reads are recorded plainly in coverage: NV Energy Volumes 11 to 41 and the LADWP plan were searched by keyword and only matching pages read; the 2024 plan's Volume 3 scan never passed the verifier and is not cited anywhere.
- Item 18: entity lookup run for every owner. Existing: Amazon Data Services, Vantage Data Centers, Novva Data Centers, Fleet Data Centers, Stella Power Assets, Nightpeak Energy, Southern California Public Power Authority, Idaho Power. Not found and used as the documents give them: Switch Ltd, Silver Slate LLC, MECP1 Reno 1 LLC, PR RNO Property Owner 1 LLC, SV RNO Property Owner 1 LLC.

## Gate fixes

- Harry Allen Employment Notes shortened to "Operational workforce size: 52." because the repeated per unit text ran past 120 characters. Reverse: keep the old text.
- Sun Peak's undated mothballed question now covers units 5658 and 5659 as well as 5657.
- Notes reworded where a phrase read as a give-up (Chuck Lenzie and Fort Churchill backup generator notes, the Apex operator line, the Fort Churchill oilandgaswatch log line).
- The `links` key was dropped from new plant refs because the records carry no name field for it to pair with; Capacity Data Source was added where an engine count is filled.
