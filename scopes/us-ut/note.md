# United States — Utah

Scope tag `us-ut`. The scoped export pulled on 2026-11-24 holds 23 unit rows at 14 plants: 12 operating and 11 in development (10,085 MW on the roster row). The batch goes onto Amalia Llano's review page. No row carries an "ALQ42026" note, so nobody is working Utah under the current cycle. The in-development rows were last edited by Andrew Mkali (May 2026), Natalia Fretz (Eagle Mountain, June 2026) and Dan O'Beirne (Red Butte, August 2026).

## State context

- **Grid.** No ISO. PacifiCorp (Rocky Mountain Power) runs the main balancing area and its own OASIS queue. The Los Angeles Department of Water and Power takes the output of the Intermountain Power Project. UAMPS and the Utah Municipal Power Agency are the municipal buyers. Deseret Power is the cooperative.
- **Regulator.** The Utah Public Service Commission (PSC) numbers dockets by utility, for example 25-035-NN for Rocky Mountain Power. Merchant and behind-the-meter plants need no commission approval, so the Division of Air Quality (DAQ) approval order is usually the first public record.
- **Air permits.** The DAQ register at `daqpermitting.utah.gov` lists every approval order issued since July 2008. It loads through a POST that a script can call (see the plan). Each order links the order, the project file and the compliance evaluation.
- **Resource plans.** PacifiCorp's 2025 plan and its update cover Utah and Wyoming. The Intermountain Power Agency, UAMPS, LADWP and Deseret file their own.
- **Where the leads are.** Millard County (Delta, Fillmore, the Intermountain site), Utah County (Eagle Mountain, Mosida, Fairfield), Iron County (Cedar City), Box Elder County (Hansel Valley) and Salt Lake County (West Jordan).

## Recent events 2024 to 2026

- **2024-12-19:** DAQ issued Novva SLC Common an approval order for the West Jordan data center.
- **2025:** The Intermountain Power Project's new gas units 3 and 4 started. DAQ issued the station's order on 2025-10-03. GEM says 420 MW each, EIA says 546.6 MW.
- **2025-12-18:** DAQ issued an order for Aligned's West Jordan data center.
- **2026-01-08:** DAQ issued a new order for PacifiCorp's Gadsby plant.
- **2026-01-22:** DAQ issued the first Joule Capital order (Site #1, Millard County).
- **2026-08-31:** DAQ issued orders for Mosida Energy and for the Granite Fortress data center in Juab County.
- **2026-09-11:** DAQ issued five more Joule orders (sites 2 to 6). GEM has only two Joule units.
- **2026-07-08 and 2026-01-22:** DAQ issued two orders for the NYDIG Duchesne Data Center power station.
- **2026-10-22:** DAQ issued an order for the UAMPS Veyo waste heat recovery facility.

## Watch items

- **Joule Capital sites 1 to 6.** Five of six orders came in one day. Read each for the engine count and nameplate before the units are added.
- **Mosida and Quicksilver.** County permit CU2025-01 and the DAQ order should settle capacity and owner.
- **Creekstone Gigasite, Stratos, Red Butte and Fairfield.** None is in the DAQ issued list yet. Check notices and notices of intent.
- **Data center orders GEM lacks.** Granite Fortress, NYDIG Duchesne, Running Foxes Grand Central, QTS and Stadion in Eagle Mountain, Aligned West Jordan, DataBank Bluffdale.
- **Operating plants GEM lacks.** West Valley Generation Project (217 MW, five units) and Millcreek Power Generation (St George, 80 MW).
- **PacifiCorp gas additions** in the 2025 plan and its update, and the Sierra Club "CC2 525 MW" and "CC5 199 MW" rows (reference only).

## Still open

- The real document path for the PSC's `pscdocs.utah.gov`.
- Millard County's working web address (the old address does not connect).
- The live PacifiCorp OASIS queue, which sits behind an OATI page. The Berkeley Lab file lags it by up to a year.

## Gotchas

- Use the page's own quoted start date (`"07/01/1900"`) when calling the DAQ register. A blank date returns an error.
- DAQ site names often carry the owner and site ID in the same string. Join on the site ID.
- Intermountain has coal units 1 and 2 (mothballed) and gas units 3 and 4 at the same site. Do not mix their dates.
- EIA splits combined cycle blocks by turbine. GEM keeps one unit per block.
