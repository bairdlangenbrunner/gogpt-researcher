# United States - Minnesota

Scope tag `us-mn`. The scoped export pulled on 2026-12-09 holds 46 unit rows at 30 plants: 34 operating, 4 retired, 4 announced, 3 pre-construction and 1 shelved. This note holds what is true of every Minnesota run.

## State context

- **Grid.** Almost all of Minnesota is in MISO. A few counties in the west touch SPP. The queue reader covers MISO.
- **Regulator.** The Public Utilities Commission (PUC) approves certificates of need and site permits for power plants of 50 MW or more, and that includes backup generator fleets at data centers. Natural gas plants get an environmental assessment. Diesel fleets over 80 MW get a full impact statement. Dockets are in eFiling at efiling.web.commerce.state.mn.us. The docket number reads like E002/CN-25-145: utility code, type (CN certificate of need, GS site permit, RP resource plan), year and number.
- **Air permits.** One agency, the Minnesota Pollution Control Agency (MPCA), issues all of them. The record is What's in My Neighborhood (WIMN). A permit that went to public notice also has a page at comment.pca.state.mn.us. A data center first goes through environmental review, which is listed in the Environmental Quality Board project search.
- **Resource plans.** Xcel Energy (Northern States Power) and Minnesota Power file with the PUC. So do Great River Energy, Otter Tail, the Southern Minnesota Municipal Power Agency, the Minnesota Municipal Power Agency, Missouri River Energy Services, Dairyland, Basin and Minnkota. The small municipal utilities file none.
- **Data centers.** The 2025 data center law covers 100 MW of load or more. Xcel's large load tariff was approved on 2026-05-15. The generation in the proposals found is diesel backup, which is an add at 50 MW summed nameplate.
- **Clean energy law.** Utilities must be carbon free by 2040. New utility gas is small peaking capacity and coal to gas refuels.
- **Two sites need a real Chrome.** The MPCA permit service and PUC eFiling put a bot check in front of every request. Plain requests get a captcha page. The harvesters drive Chrome through `scopes/us-mn/mn_browser.py`.

## Recent events 2024 to 2026

- On 2026-09-10 the PUC approved refueling Boswell Unit 3 with natural gas by 2030, and rejected Minnesota Power's 750 MW combined cycle plant as premature.
- Xcel's Lyon County Generating Station (two 210 MW turbines near Marshall) was reported approved in April 2026, for service in 2028.
- Great River Energy's April 2026 plan adds 420 MW of gas turbines in 2031 and 2032. Otter Tail's May 2026 plan adds a 50 MW gas plant.
- Amazon's Becker site, with about 250 diesel generators, was ruled to need a certificate of need in February 2025, then paused.
- Meta (Rosemount), Tract (Farmington, Cannon Falls), Google (Hermantown, Pine Island) and Scannell (Monticello) are advancing, each with backup generator questions still open.

## Watch items to raise with the reviewer

- The shelved Amazon row is 650 MW. The PUC docket says up to 600 MW.
- The 750 MW Minnesota Power placeholder was rejected by the PUC.
- The 800 MW Xcel placeholder may duplicate Lyon County.
- Steele Energy Station (49 MW) may be the same project as the Southern Minnesota Municipal Power Agency's Austin Energy Station.
- The Boswell Unit 3 refuel is a separate announced row from the coal unit.

## Still open

- Whether the Hermantown and Pine Island data centers will use any on-site generation beyond backup engines.
- Permit numbers for the Meta, Tract and Amazon engine fleets.
- The places whose council records a script cannot read: Rosemount, Faribault, Cannon Falls, Pine Island, Hampton, Elk River and Marshall.
