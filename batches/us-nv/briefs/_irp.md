## Integrated resource plans for Nevada (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Nevada Energy (2024)

Plan files: https://www.nvenergy.com/about-nvenergy/rates-regulatory/recent-regulatory-filings, https://ob.nv.gov/PUC/api/Document/AdÉukcÁYDuJlÁTkRBWl2J4MÉ6oXXFzyKbQyAnKqG0l5ymGzW3a17Jea79sKY4hsULEvP9ITKOV4kxRuIOA6lgÁU%3D/?OverlayMode=View

Notes already on the tab, newest first:

- Approved in December 2024. Docket No. 24-05041. NV Energy’s January 2026 stakeholder briefing says the filing was delayed from November 2025 to
- Q1 2026: , and its April 2026 consumer-session materials are public.

GEM plants in the state tied to this utility:

- Chuck Lenzie generating station (L100000402116): 2 unit(s), operating; matched by owner; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- Clark (NVE) power station (L100000402117): 15 unit(s), operating; matched by owner; IRP box ticked on 0 of 15 units; no task of its own, compare it here
- Fort Churchill power station (L100000402274): 5 unit(s), announced, operating; matched by owner; IRP box ticked on 3 of 5 units; its own brief carries an IRP task
- Harry Allen power station (L100000402118): 3 unit(s), operating; matched by owner; IRP box ticked on 0 of 3 units; no task of its own, compare it here
- Higgins generating station (L100000402119): 1 unit(s), operating; matched by owner; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Las Vegas generating station (L100000402120): 3 unit(s), operating; matched by owner; IRP box ticked on 0 of 3 units; no task of its own, compare it here
- North Valmy Station (L100000104045): 4 unit(s), operating, pre-construction; matched by operator, owner; IRP box ticked on 0 of 4 units; its own brief carries an IRP task
- Silverhawk power station (L100000401584): 3 unit(s), operating; matched by owner; IRP box ticked on 0 of 3 units; no task of its own, compare it here
- Sun Peak generating station (L100000402121): 3 unit(s), mothballed; matched by owner; IRP box ticked on 0 of 3 units; its own brief carries an IRP task
- Tracy power station (L100000402275): 5 unit(s), operating; matched by owner; IRP box ticked on 0 of 5 units; no task of its own, compare it here

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-nv

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Nevada Power Company and Sierra Pacific Power Company (NV Energy): 2026 Joint IRP (2027-2046 plan, 2027-2029 action plan and energy supply plan), case 26-05007
Answer key: `plan Nevada Power Company and Sierra Pacific Power Company (NV Energy)`.
- Document 1: https://puc-onbase.nv.gov/api/Document/AaZjqS1XyvnwSddF59PJ5RLHVeLET0gAdtmG5%C3%896%C3%819uQYarX0%C3%81pmvBGaQ%C3%89yeyNDBCCPjE5gQ5fOhdaNltPvEcrgc%3D/ (read, 1 pages; text saved at scopes/us-nv/work/irp/nv-energy/1.txt)
- Document 2: https://puc-onbase.nv.gov/api/Document/Aap5u3ZVn4l%C3%81CpK0NZ9qkW4Bnn6daOu4uGxy1YXJ%C3%89bja%C3%890ctSFQmbBAHRVyH8T%C3%8916JTTAaIWSTzUo23ORjj2FgM%3D/ (read, 1 pages; text saved at scopes/us-nv/work/irp/nv-energy/2.txt)
- Document 3: https://puc-onbase.nv.gov/api/Document/AfbThRryBvE5Yv43IdgILS7SMJ%C3%81yH946eX9c1RsbEPZ9fBhtxbnJFsyvBFHrgZpt4gnCXBcB%C3%81oYPVlj3G3XR0FI%3D/ (read, 1 pages; text saved at scopes/us-nv/work/irp/nv-energy/3.txt)
- Document 4: https://puc-onbase.nv.gov/api/Document/ARWPlHbSlDLuEGQfiL3zyi53c1uJmIlNEcvuHfCa9HdJFNL76NpXsvIom6qc4D8YE3dspqrpY88tUjt5Di1XUnc%3D/ (read, 1 pages; text saved at scopes/us-nv/work/irp/nv-energy/4.txt)
- Document 5: https://puc-onbase.nv.gov/api/Document/AYZ1Gd47XLKM406P2SmKezLxy3fvbRz39xRldQxsk3jQ7AIc9l1E2H9GqRBejvVVW97F17maHEMG3eOyBK2yLz0%3D/ (read, 1 pages; text saved at scopes/us-nv/work/irp/nv-energy/5.txt)
- Document 6: https://puc-onbase.nv.gov/api/Document/ARnr%C3%81zrXfJseOzjucTi3YtS1HbbjfzppCo0vNgMwIz3j2zdNhAW9pGMHMhmd3R2pylmJLf8dSGC0XqQA2RKvC%C3%89M%3D/ (NOT READ (status 200): read it by hand; text saved at scopes/us-nv/work/irp/nv-energy/6.txt)
- Pages that name the preferred or recommended plan (document:page): 1:1, 2:1, 3:1, 4:1
- Named sites in gas lines that match no GEM plant (document:page): Brunswick Diesel Plant (4:1)
- 69 lines name gas or oil with a megawatt figure. The first ones:
  - 1:1: 21 Likewise, the thermal additions in the Obsidian Plan include 802 MW of aeroderivative
  - 1:1: 22 || peaking turbines (centered around 2030-2031) and 421 MW of frame peaking turbines in the
  - 1:1: 2 을 15 || discussion of the development of new gas transportation infrastructure necessary to supply the
  - 2:1: Likewise, the thermal additions in the Obsidian Plan include 802 MW of aeroderivative peaking
  - 2:1: turbines (centered around 2030-2031) and 421 MW of frame peaking turbines in the early-2030s,
  - 2:1: multiple frame combustion turbines with 2031 CODs—while also limiting near-term capital
  - 2:1: natural gas combustion turbines.°
  - 4:1: 1. Current Physical Gas Supply and Proposed Pipeline Expansion. 41
  - 4:1: 20) Fort Churchill Additions 1 Project - 401 MW (nominal) new simple-cycle aeroderivative [GEM: Fort Churchill power station L100000402274]
  - 4:1: gas turbines (“Aeroderivative CTs”) at Fort Churchill Generating Station with an in-service [GEM: Fort Churchill power station L100000402274]
  - 4:1: 21) Fort Churchill Additions 2 Project - 401 MW (nominal) new Aeroderivative CTs at Fort [GEM: Fort Churchill power station L100000402274]
  - 4:1: 22)Fort Churchill Additions 3 Project - 421 MW (nominal) new simple-cycle frame gas [GEM: Fort Churchill power station L100000402274]
  - 4:1: turbines (“Frame CTs”) at Fort Churchill Generating Station with an in-service date of June [GEM: Fort Churchill power station L100000402274]
  - 4:1: Aeroderivative CTs in 2030 and eight more in 2031 and two Frame CTs in 2032.
  - 4:1: including the eight-hour Castor Storage project, along with 12 Aeroderivative CTs in 2030
  - 4:1: and two Frame CTs each in 2031 and 2032. The plan has a lower open position in 2030
  - 4:1: addition of eight Aeroderivative CTs in 2030, four Frame CTs in 2031, and two Frame CTs
  - 4:1: projects as the Wildhorse Case but adds an incremental pair of Frame CTs (421 MW) in
  - 4:1: aeroderivative models with shorter lead times. The Obsidian Plan add less total thermal capacity
  - 4:1: with Frame CT additions in 2031.The Obsidian plan has the least capital commitment of the
  - 4:1: of frame CTs in 2031. It provides more flexibility to pivot in future filings than the Wildhorse and
  - 4:1: execution risk associated with relying on Frame CTs in 2031. In the selection of the Preferred Plan
  - 4:1: e Brunswick Diesel Plant — Sierra: The Brunswick Diesel Plant is a 6 MW peaking plant,
  - 4:1: comprised of three reciprocating diesel fired engines located in Carson City, Nevada. This
  - 4:1: approximately 24 miles northeast of Las Vegas, Nevada, and consists of two 2x1 natural gas- [GEM: Las Vegas generating station L100000402120]

## NV Energy, 2024 plan and first amendment (superseded, read for the gas units it approved): 2024 Joint IRP and 2025 first amendment, case 25-10028
Answer key: `plan NV Energy, 2024 plan and first amendment (superseded, read for the gas units it approved)`.
- Document 1: https://puc-onbase.nv.gov/api/Document/ATA3XoUU8RS7VSJhxMxvztmRShvff9GGc9aQ1juRV%C3%892sLllJzxwhcT6oWXZ5h8P3o%C3%89IPTH7B%C3%89%C3%89Gv9731kQ%C3%81A01A%3D/ (NOT READ (status 500): read it by hand; text saved at scopes/us-nv/work/irp/nv-energy-2024/1.txt)
- Document 2: https://puc-onbase.nv.gov/api/Document/AQfYkcLDJuF%C3%81hXX3zONSIRWBWZq5Sf%C3%89CVPqA7cZkYcvPyXrxCXwJFzSxDibPCRr7EKmugWVzRpBGiFWZQTa1HFY%3D/ (NOT READ (status 000): read it by hand; text saved at scopes/us-nv/work/irp/nv-energy-2024/2.txt)
- Document 3: https://puc-onbase.nv.gov/api/Document/ATTMCVXY%C3%81gQXJe91riu1gcVL6N8RHxvgrmfwFkDcX%C3%89ggrmnIzZfa3Puw%C3%89EmjPXoGABlV4DGUYHvd4VhY%C3%898SrO6c%3D/ (NOT READ (status 500): read it by hand; text saved at scopes/us-nv/work/irp/nv-energy-2024/3.txt)
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Utility owners in the export with no plan listed

- Los Angeles Department of Water & Power (L100000104692, L100000402050)
- Desert Star Energy Center (L100000402266)
- Copia Power Devco LLC (L100001080993)
- Stella Power Assets LLC (L100001083817)
- Sithe Global Power LLC (L100000104047)

## Utilities on the US IRPs tab missing from the plan list

- Nevada Energy

