# World-table route: the money table passes, capital goods are inside, the basket is started (1 Dec 2026)

Follows `claude/UBE_World_Table_Step1_Closure_2026-12-01.md` (physical table: No). DJ's instruction: "do the 1.2.3. then....starting from 'Unpack the money table on your laptop and bring it over.'" Nothing pushed or published. Model v5 and the matrix model untouched.

Table tested: EXIOBASE 3.8.2, year 2011, product by product, 49 regions x 200 products = 9,800 rows, million EUR (Zenodo 5589597, CC BY-SA 4.0). Capital: `Kbar_exio_v3_8_2_2011_cfc_pxp.mat` (Zenodo 7073276, CC BY 4.0; Södersten, Wood and Hertwich 2018). Script: `claude/UBE_World_Table_step2_money_and_capital.py` (about 60 s; writes `step2_money_results.json`). Numbers below are from a clean run of that script.

## How the table got here

- The 736 MB zip is above the folder link's 400 MB per-file limit. It was split on the laptop with Git's `split` into `exiobase_3.8.2\_transfer_parts\IOT_2011_pxp.zip.part_aa` and `part_ab`, staged, joined in the workspace, and its MD5 matched Zenodo's (da353441b542bec95f6c29ecabae79e7). The two part files are still on the laptop (736 MB); they can be deleted.

## Verdict on the money table: Yes

| Check | Physical table | Money table |
|---|---|---|
| Rows balance | goods 0.86 % off, energy 2.48 % off | exact (1e-10 %) |
| Leontief identity | only with a closing item | exact, no closing item; spectral radius 0.861 |
| World energy taken from nature against IEA 2011 (549.0 EJ) | oil -0.5 %, nuclear -2.6 %, hydro -9.8 % | 549.6 EJ, +0.1 % |
| World energy counted where it is used ("Energy Carrier Net Total") | not available | 537.8 EJ, -2.0 % |
| Energy landing in stock changes | 9 to 16 % of each fossil fuel | 3.36 % (use side); 7.90 % (nature side) |
| Denmark | electricity -23 % | industries 768.0 PJ, of which ships abroad 266.1; final users 287.4; 789.4 PJ without ships against 792 (-0.3 %) |

- The use-side account is the one to carry: IEA-based, net of double counting, by type (non-energy use, non-transport, aviation, marine, other transport, rail, road, losses).
- Denmark also carries a separate stock entry of -54.6 PJ in the inventories column.
- Conventions are the IEA's: nuclear as heat, hydro, wind and sun as electricity.

## Capital goods inside the chain

- Method: A becomes A + K x^-1 (capital used up by each product, from the capital use matrix). Final use is then consumption + net investment + stock changes.
- World capital used up: 8.90 trillion EUR, against gross investment of 13.04 and output of 105.8. 93.9 % of capital goods are bought inside the using region (a scrambled ordering would give about 2 %, so the matrix lines up with the table).
- Capital goods by product: construction work 63.9 %, machinery 11.6 %, motor vehicles 4.7 %, computer services 3.0 %, real estate services 3.0 %, medical and precision instruments 2.7 %.
- Most capital per euro of output: hydro electricity 0.449, nuclear electricity 0.318, renting of machinery 0.268, real estate 0.246, railways 0.201, post and telecommunications 0.169.
- Identity with capital inside: exact (1e-12 %).
- World consumption (households, non-profits, government) carries 72.8 % of world energy with capital outside and 83.8 % with capital inside: capital adds 15.0 %.

## Denmark as lived, 2011, kWh per person per year (population 5.57 million)

| | Spending, EUR | Direct | Chain | Total | With capital | Capital adds |
|---|---|---|---|---|---|---|
| Households | 19,710 | 13,707 | 26,680 | 40,387 | 48,943 | 21.2 % |
| Non-profits | 1,549 | 133 | 875 | 1,008 | 1,510 | 49.8 % |
| Government | 11,786 | 493 | 9,967 | 10,460 | 13,109 | 25.3 % |
| All consumption | 33,045 | 14,333 | 37,522 | 51,855 | 63,563 | 22.6 % |

Direct = energy used by final users themselves: 9,160 at home, 5,173 on the road.

By need group (chain only; a coarse grouping of the 200 products, defined in the script):

| Need group | EUR | Chain | With capital | Capital adds |
|---|---|---|---|---|
| Food and drink | 1,939 | 3,855 | 4,679 | 21.4 % |
| Home energy: electricity, heat, gas, solid fuel | 666 | 1,248 | 1,691 | 35.4 % |
| Liquid fuels | 644 | 2,973 | 3,183 | 7.1 % |
| Vehicles and transport services | 1,903 | 8,119 | 9,015 | 11.0 % |
| Housing: rent, building, water, waste | 4,883 | 1,598 | 4,927 | 208.4 % |
| Clothing and textiles | 516 | 1,429 | 1,593 | 11.5 % |
| Communication and media | 1,510 | 1,445 | 2,069 | 43.1 % |
| Health and social work | 6,118 | 5,996 | 7,092 | 18.3 % |
| Education and public administration | 6,219 | 4,108 | 5,629 | 37.0 % |
| Shops and wholesale (trade margins) | 659 | 568 | 831 | 46.3 % |
| Hotels, restaurants, recreation, other services | 4,214 | 2,200 | 3,467 | 57.6 % |
| Finance, insurance, business services | 2,440 | 1,350 | 1,966 | 45.6 % |
| Household goods, chemicals, materials, other | 1,334 | 2,633 | 3,088 | 17.3 % |

- The matrix model's floor, 7,818 kWh, is 12 % of Denmark as lived (63,563).
- "Vehicles and transport services" is inflated by Danish shipping: 339 EUR per person of Danish sea transport at 66 TJ per million EUR is about 6,230 of the 8,119 kWh. Ferries are priced at the intensity of the ocean fleet.

## Finding: the world table is too rough for Danish-made services

Whole-chain energy per million EUR, the world table's Denmark (2011) against the Danish input-output table and energy accounts already inside model v5 (2023 prices, electricity x 1.6, district heat x 1.08):

| Sector | World table, Denmark | Danish statistics (v5) | Ratio |
|---|---|---|---|
| Water supply | 12.63 (direct 8.59) | 2.54 (direct 1.61) | 5.0 |
| Health care / residential and social care | 3.49 (direct 1.12) | 0.70 / 0.87 (direct 0.34 / 0.36) | 4 to 5 |

- Not like for like (2011 against 2023, prices, imports treated as Danish-made in v5, no capital in v5). But direct energy is measured per industry in the Danish accounts, and the world table's direct figures are 3 to 5 times higher. The world table spreads national service-sector energy over industries by proxy.
- The world table also books Danish power-plant losses oddly: Danish electricity products together carry 8.7 PJ of direct net energy, steam and hot water 46.5 PJ, wind 7.0 PJ.
- Conclusion: national totals are right, national sector detail is not. Danish-made goods and services need Danish data.

## Design that follows (Claude's technical call, told to DJ)

| Layer | Source | Role |
|---|---|---|
| Danish energy carriers | Measured 2023 system, matrix model stage 1 | Electricity, district heat, pump fuel |
| Danish sectors | Danish input-output table and energy accounts 2023 (the layer in `io_model_v5.py`) | Danish-made goods and services |
| Imports and capital goods | World table EXIOBASE 3.8.2 with the capital matrix | Everything made abroad; pipes, plants, machines, buildings |
| Physical recipes | The 19 built | Where a product group is too coarse |

- The basket's line-by-line run was NOT produced on the world table alone, on purpose: it would have priced Danish water, health and transport from sector figures that are 3 to 5 times off.
- Next build: put the Danish block into the world table (replace Denmark's rows by the Danish table, keep the world table for imports and capital), then map the 59 lines.

## Signals for the floor (not results)

- Home: Danish households pay 4,571 EUR per person for real estate services; its chain is 1,008 kWh without capital and 4,179 with. The dwelling itself is about 3,170 kWh per person per year of capital. The matrix model's home line is 569 kWh for the floor's smaller dwelling. Per m2 the table may be near three times the recipe (assumes about 52 m2 per person; not read back).
- Capital will add less to the floor than the 22.6 % it adds to Danish consumption as a whole, because half the floor is direct energy, where capital adds 3 to 4 %.

## Weak points

- Year 2011 for structure and capital.
- The product-by-product table blurs electricity by source; the industry-by-industry tables were not downloaded.
- 138 product columns have capital use above their output (tiny sectors); the spectral radius is unchanged at 0.861 and the identity holds.
- The need grouping is coarse; heating oil sits under liquid fuels, trade margins are their own group.
- The comparison with Danish statistics rests on two sectors.

## Files

- Workspace: `/home/claude/work/worldtable/` (`world_table_step2_money.py`, `out/step2_money_results.json`, unpacked table in `data/exio382/IOT_2011_pxp/`).
- Laptop: `C:\Users\soura\projects\UBE research\CALCULATIONS\world_tables\`.
