# UBE whole-chain basket for Denmark: first figure (1 Dec 2026)

Status: first complete run. Nothing is published, pushed or deployed. Model v5 and the matrix model are untouched. Healthcare stays PROVISIONAL.

## 1. Result

- The 59 basket lines, carried from their recipe energy to the whole supply chain, come to **12,082 kWh of primary energy per person per year** (exact run value 12,081.6).
- The recipes alone (matrix model) give 7,817.7. The whole chain adds 4,264 kWh, a factor of 1.545.
- Of the added energy, 1,604 kWh is capital worn out along the chain (buildings, machines, pipes, grids, vehicles). The rest is the supply chain of the energy carriers, the services every industry buys, the trade that brings goods to the shop, and imports carried at world figures.
- One assumption changed at a time moves the total between 10,478 and 12,960. All low choices together give 10,692, all high choices together 15,015.

| Need | Recipes, kWh | Whole chain, kWh | Added | Of which capital | Factor |
|---|---:|---:|---:|---:|---:|
| Food | 2,064 | 3,026 | 963 | 352 | 1.47 |
| Transport | 1,665 | 2,473 | 808 | 276 | 1.49 |
| Healthcare | 818 | 1,553 | 735 | 434 | 1.90 |
| Home | 569 | 1,237 | 668 | 110 | 2.17 |
| Heat | 1,119 | 1,194 | 75 | 34 | 1.07 |
| Clothing and bedding | 570 | 843 | 273 | 96 | 1.48 |
| Home electricity | 649 | 685 | 36 | 16 | 1.06 |
| Communication | 157 | 471 | 313 | 136 | 2.99 |
| Hygiene and waste | 157 | 382 | 225 | 78 | 2.44 |
| Water | 51 | 218 | 168 | 71 | 4.31 |
| **Whole basket** | **7,817.7** | **12,081.6** | **4,263.9** | **1,603.9** | **1.545** |

## 2. What was built

- **Danish block.** 69 Danish industries, 2023. Money flows from Statistics Denmark's input-output table (domestic and import matrices). Direct energy of each industry from the energy accounts, exactly as frozen model v5 reads them. Read through v5's own loader; the repository is not changed.
- **Energy counted once, physically.** Purchases of energy from refineries and energy supply are taken out of the money matrix. Each industry's fuel, electricity and district heat enter as delivered energy times a primary factor (electricity 1.5120, district heat 1.2297, fuels 1.10).
- **Capital, from Danish statistics.** Capital consumed in 2023 by each industry and asset type (Statistics Denmark NABK69, 488.8 bn DKK) is turned into products with the 2023 investment mix of each asset type. It enters the Leontief system as one more input, so loops include capital.
- **Imports, from the world table.** Each imported product class carries the world table's whole-chain energy (EXIOBASE 3.8.2, structure of 2011, with the open capital-use matrix), weighted by what Denmark imported, converted to 2023 prices and adjusted for the efficiency gain since 2011.
- **Basket.** Recipe energy stays as it is. The block supplies what the recipes leave out, by six rules (section 3).

Solved system, per million DKK of Danish output: m = d + m (A_dom + K_dom) + m_world (A_imp + K_imp), with d the direct primary energy, A the input coefficients, K the capital coefficients, m_world the import figures. Three versions are solved: physical inputs only (no services, no capital), all inputs, all inputs with capital.

## 3. How each kind of line is carried to the whole chain

| Rule | Lines | What is added | Recipes, kWh | Whole chain, kWh |
|---|---:|---|---:|---:|
| E: Energy the household buys itself (electricity, heat) | 12 | Delivered kWh keep their primary factor and gain the energy-supply industry's own chain: 0.0840 kWh per kWh sold. Electricity x1.0556, district heat x1.0683. | 1,850 | 1,965 |
| T: Bus and rail pass, propulsion | 2 | Fuel and power gain their carriers' chain. On top, what the land-transport industry buys and wears out per kWh of its own direct energy: 0.473. Its sea-freight purchases and its vehicle capital are left out (vehicles are line TR_02). | 1,516 | 2,266 |
| S: Services with an operating-energy recipe (water, wastewater, waste, telecom network, food shops) | 5 | Recipe energy plus the industry's purchases and capital. Water per cubic metre sold. Telecom and food trade per krone of household spending. Wastewater and waste per kWh of the industry's direct energy. | 489 | 1,555 |
| H: Healthcare | 1 | All final demand for the health industry (163.1 bn DKK) times its whole-chain figure (203.4 GJ per million DKK). PROVISIONAL. | 818 | 1,553 |
| G: Goods with a physical recipe (food, clothing, hygiene goods, devices, vehicles, furnishings) | 37 | Recipe energy times the producing class's ratio of whole chain with capital to physical chain. Danish ratio for Danish steps, world ratio for steps abroad. Non-food goods also gain the trade margin of their spending group. | 2,647 | 3,652 |
| M: The home's materials | 2 | Recipe energy times the construction industry's whole chain over the materials it buys: 2.186. | 499 | 1,091 |

Ratios used for goods (whole chain with capital over physical chain):

| Class | Danish | World |
|---|---:|---:|
| 01000 Agriculture | 1.350 | 1.353 |
| 03000 Fishing | 1.197 | 1.225 |
| 10120 Food industry | 1.308 | 1.283 |
| 13150 Textiles | | 1.206 |
| 17000 Paper | | 1.097 |
| 20000 Chemicals | | 1.112 |
| 26000 Electronics | | 1.382 |
| 29000 Motor vehicles | | 1.357 |
| 30000 Other transport equipment | | 1.283 |
| 31320 Furniture and other goods | | 1.260 |

Trade margins (energy of shops and wholesalers per unit of energy in the goods, Danish household purchases 2023): ACP0310 0.47, ACP0520 0.75, ACP1310 0.25, ACP0560 0.98, ACP0810 0.31, ACP0710 0.22, ACP0510 0.66. Clothing uses kilograms instead: the Danish clothing trade spends 298 kWh per person on 10.9 kg; the basket's 4.75 kg get the same per kg.

## 4. Checks

| Check | Outcome |
|---|---|
| Danish table adds up: output = sales to industries + final demand, product by product | Largest gap 0.0000 % of output; all gaps together 0.1 million DKK on 5,152 bn |
| Block rebuilt with model v5's own conventions | Healthcare 94.23 GJ per million DKK = 782.2 kWh per person. Model v5: 94.2 and 782.2. Same data, same answer |
| Capital table as read from StatBank | Every asset type adds to its published total; every industry adds to its published fixed-assets figure; total 488,829 million DKK |
| First-tier parts of every whole-chain figure add back to the figure | Asserted in code for every industry used |
| Wastewater and waste by two routes | Per kWh of direct energy: 289 kWh. Per krone of household spending (17.2 bn DKK): 286 kWh |
| Food, bottom-up against top-down | Basket food, recipes plus tails: 3,026 kWh. Danish food purchases 2023 (no drinks) through the block: 3,025 kWh, of which trade 565. The goods parts are 2,234 and 2,460, about 10 % apart; the match of the totals to the kWh is chance |
| Bus and rail tail by two routes | Per kWh of direct energy 717 kWh; by cost of the pass at an assumed 2.5 DKK per passenger-km 621 kWh |
| Clean run | `run_all.sh` rebuilds every array from the stored inputs and returns the same total |
| Repository | `git status` empty after the run; model v5 untouched |

What the block says Danes actually used in 2023, whole chain with capital, kWh per person: household direct energy 13,556, household purchases 20,681, non profits 427, government individual 4,299, government collective 2,484, all consumption 41,448. The basket is 29 % of all consumption.

## 5. Sensitivity: one assumption changed at a time

| Case | Whole basket, kWh | Change | % |
|---|---:|---:|---:|
| central | 12,082 | +0 | +0.0 |
| capital left out everywhere | 10,478 | -1,604 | -13.3 |
| capital counted in Denmark only, not abroad | 11,422 | -659 | -5.5 |
| Danish capital consumption x0.75 | 11,715 | -367 | -3.0 |
| Danish capital consumption x1.25 | 12,464 | +382 | +3.2 |
| no efficiency gain abroad since 2011 | 12,633 | +551 | +4.6 |
| efficiency gain abroad twice as large | 11,637 | -445 | -3.7 |
| imports made the Danish way (model v5's rule) | 10,786 | -1,295 | -10.7 |
| imported medicines at the world chemicals figure | 12,699 | +617 | +5.1 |
| import prices: one deflator 1.246 for goods and services | 12,035 | -46 | -0.4 |
| import prices: goods deflator 1.10 | 12,202 | +120 | +1.0 |
| import prices: goods deflator 1.30 | 11,903 | -179 | -1.5 |
| fuel supply tail left out | 12,037 | -44 | -0.4 |
| fuel supply tail doubled | 12,104 | +22 | +0.2 |
| services by the ratio rule only | 12,589 | +508 | +4.2 |
| trade margins on non-food goods left out | 11,800 | -282 | -2.3 |
| clothing trade by embodied energy, not by kilograms | 12,262 | +180 | +1.5 |
| bus and rail keep the industry's sea-freight purchases | 12,960 | +878 | +7.3 |
| pump fuel upstream at the world table's 1.187 | 12,154 | +72 | +0.6 |
| healthcare with residential care added | 13,484 | +1,402 | +11.6 |
| bus and rail tail by cost of the pass, 2.5 DKK per passenger-km (assumed) | 11,986 | -95 | -0.8 |
| home: site energy of house building at half the construction average | 11,991 | -91 | -0.8 |
| All low choices together (capital x0.75, double efficiency gain, no fuel tail, goods deflator 1.30, no trade margins, pass tail by cost, site energy halved) | 10,692 | -1,390 | -11.5 |
| All high choices together (capital x1.25, no efficiency gain, medicines at world chemicals, fuel tail doubled, goods deflator 1.10, clothing trade by energy, ratio rule for all services, pump upstream 1.187) | 15,015 | +2,933 | +24.3 |

Two rows are layers, not doubts. Leaving capital out is a known undercount. Making imports the Danish way is the rule model v5 used, and it gives Danish intensities to goods Denmark does not make that way.

## 6. Assumptions register

Marks: **statistic** = measured by a statistics office. **published** = from a named publication or open dataset. **model** = computed in this run. **assumed** = set by judgement. **ruling** = DJ's decision. The last column gives the change of the whole basket (central 12,082 kWh) when the assumption is replaced by the alternative named.

| # | Assumption | Value | Basis | Mark | Leans | Effect of the alternative, kWh |
|---|---|---|---|---|---|---|
| 1 | Recipe energy of the 59 lines is kept as it is and taken as complete for the physical inputs it names | 7,817.7 kWh | Matrix model, 28 to 29 Nov | model | Low: process recipes leave out small physical inputs | Not tested |
| 2 | One industry makes one average product | 69 industries | Input-output convention | assumed | Either way. Matters most for land transport, construction, sewerage and waste | Rows 22, 26, 33 |
| 3 | Population | 5,935,000 | Model v5 (Statistics Denmark) | statistic | | |
| 4 | Years | Danish table, energy and capital 2023. World table structure 2011 | | | | Rows 17, 18 |
| 5 | Primary factors, Danish system 2023 | Electricity 1.5120, district heat 1.2297 | Matrix model, measured system | model | | |
| 6 | Fuel burned by industry | x1.10 | EN ISO 52000-1 default supply | assumed | | |
| 7 | Diesel and petrol at the pump | x1.1252 | EU standard figure | ruling | Low against the world table's 1.187 | +72 |
| 8 | Energy bought with money is taken out of the money matrix: refineries, energy supply, imported mining products, wood chips, pellets and straw bought by energy supply | | Counted once, physically | model | Low a little: bitumen and lubricants drop out | Not tested |
| 9 | The energy-supply industry's own chain is spread evenly over every kWh it sells | 0.0840 kWh per kWh (0.0427 without capital) on 327.7 PJ sold: electricity incl. 56.0 PJ exported, district heat, gas to users | Danish block | model, allocation assumed | Low: applied to electricity and district heat; gas keeps its default | |
| 10 | Supply tail of fuels (services and capital of extraction, refining, delivery) | 0.014 per kWh industry fuel, 0.019 per kWh pump fuel | World table, mean of five fuels and gas/diesel oil | model | | -44 without, +22 doubled |
| 11 | Capital consumed in 2023, by industry and asset type | 488.8 bn DKK, 9.5 % of output | Statistics Denmark NABK69 | statistic | | -367 at x0.75, +382 at x1.25 |
| 12 | Each asset type is made of products in the proportions of 2023 investment in it, the same for every industry | Dwellings, buildings and structures 97 to 99 % made in Denmark, almost all by construction; machinery 48 % imported; transport equipment 57 % imported | Investment columns of the 2023 table | assumed | Either way | Inside row 11 |
| 13 | Intellectual property products count as capital | 152.2 bn of the 488.8 | National accounts | statistic | | |
| 14 | Capital abroad | Open capital-use matrix for EXIOBASE 3.8.2, 2011 | Sodersten, Wood and Hertwich; Zenodo 7073276 | published | High, possibly: for Denmark it implies 666 bn against 489 measured | -659 without |
| 15 | Imports carry world-table energy by product class | Net energy use account, weighted by Danish imports of 2011 | EXIOBASE 3.8.2, Zenodo 5589597 | published | Either way | -1,295 if imports are made the Danish way (model v5's rule) |
| 16 | 200 world products mapped to 69 Danish classes by hand; 20 classes by proxy | E.g. architects, advertising, security under other business services | This run | assumed | Either way | Not tested |
| 17 | Prices 2011 to 2023 | Goods 1.172, services 1.372, 7.45 DKK per EUR | Statistics Denmark NAN1, import deflators | statistic | | -46 with one deflator 1.246; +120 at goods 1.10; -179 at goods 1.30 |
| 18 | Energy per unit of output abroad, 2023 against 2011 | x0.8165, the same for every product | IEA yearly improvement: 1.8 % a year 2012 to 2020, 0.6 % in 2021 (assumed equal to 2020), 2.0 % in 2022, 1.3 % in 2023 | published, even spread assumed | Either way | +551 with no gain; -445 with the gain doubled |
| 19 | Imported medicines carry the Danish pharmaceutical industry's figure | 243 GJ per million DKK | The world table has chemicals, no medicines | assumed | Low if foreign plants are less efficient | +617 at the world chemicals figure |
| 20 | Physical chain, for the ratio rules: no purchased services, no capital; transport, water, waste kept | | Mirrors what process recipes cover | assumed | | |
| 21 | Household energy lines gain the carriers' chain only | 12 lines | Scope of the recipes | model | Low: making of appliances and heating equipment is not in these lines | |
| 22 | Bus and rail pass: tail per kWh of direct energy at the land-transport industry's average | 0.473 | Danish block | model, fit assumed | High a little: the industry is mostly freight | -95 by cost of the pass at 2.5 DKK per passenger-km (assumed) |
| 23 | Sea freight bought by land transport (9 % of its output) belongs to freight, not to buses and trains | Left out | Judgement | assumed | | +878 if kept |
| 24 | Vehicle capital of land transport is left out of the tail | | Line TR_02 carries vehicles | model | | |
| 25 | Water sold through waterworks | 55.0 m3 per person (59.43 m3 less 7.5 % pipe loss); basket 18.3 m3 | DANVA; Statistics Denmark | published | | Small |
| 26 | Wastewater and waste carry the average of industry 37390 (sewerage, waste, recycling) | Tail 3.4 kWh per kWh direct | Danish block | model, fit assumed | Either way | Two routes agree: 289 and 286 |
| 27 | Telecom: households buy 15.7 bn of the industry's 49.2 bn DKK; the recipe keeps the whole network's electricity per person | | Statistics Denmark; recipe | statistic | Recipe part high, tail consistent | Inside +508 (ratio rule for all services) |
| 28 | Food trade: the basket's food passes through shops and wholesalers as all Danish food purchases do | Retail margin 26.1 bn, wholesale margin 11.9 bn DKK, food without drinks | Statistics Denmark; scale 1 assumed | statistic, scale assumed | High if the basket's 656 kg is less than Danes buy | |
| 29 | Healthcare: all final demand for the health industry; residential care outside, as in model v5 | 163.1 bn DKK | Statistics Denmark | statistic, scope from v5 | PROVISIONAL | +1,402 with residential care |
| 30 | Food lines: producing class by line; steps abroad take the world ratio | 24 lines | This run | assumed | Either way | Not tested |
| 31 | Other goods are made abroad; trade margin in proportion to the energy in the goods | 13 lines | This run | assumed | Either way | -282 without trade margins |
| 32 | Clothing trade by kilograms | 4.75 kg in the basket, 10.9 kg bought per person | Danish EPA, Mapping of textile flows, 2018 | published | | +180 by energy instead |
| 33 | Home: construction's whole chain over the materials it buys | 2.186 | Danish block, industry average incl. roads and repair | model, fit assumed | High a little: site energy of earthworks is in the average | -91 with site energy halved |
| 34 | Food recipes hold some freight and delivery fuel; the wholesalers' bought freight is also in the trade tail | | | assumed harmless | High a little | Not tested |
| 35 | Outside the basket as before: public roads and state rail track (ruled 28 Nov), schools, other government services | | | ruling | | |

## 7. Findings

Verdicts kept apart: new, already known, checked.

| Finding | Verdict |
|---|---|
| Statistics Denmark publishes capital consumption by industry and asset type (NABK69). The Danish block needs no borrowed capital data | New |
| The open capital matrix (2011) implies 666 bn DKK of capital use on Denmark's 2023 output. Measured: 488.8 bn. Construction 423 against 184 | New. Bears on the world figures (row 14) |
| Model v5's healthcare figure reproduces exactly from the extracted arrays: 782.2 kWh | Checked; nothing wrong |
| Healthcare on the same statistics, step by step: 719 kWh under v5's rule on final demand; 711 with measured factors and the carriers' chain; 1,052 with imports at world figures; 1,553 with capital | New |
| Imports made the Danish way (model v5) understate: Danish plastics, chemicals and metal industries mostly work up imported materials, so their own figures are low | New |
| World table: upstream of motor fuel 0.18 to 0.19 per kWh, against the EU standard 0.125 in use | New. Ruling stands |
| Clothing recipe 114 kWh per kg. The block gives 57 kWh per kg for what Danes buy (627 kWh on 10.9 kg) | Already known as an open line; now with a second number |
| Danish housing as bought, whole chain: 2,921 kWh per person. Basket home: 1,237 | Already known signal. The gap is now 2.4 to 1 (it was 5 to 1 on recipes) |
| Passenger transport through the block's average comes out below the recipe's own propulsion energy. The industry average is freight | New. Shows the limit of 69 industries; the recipe's physical figure is kept |

## 8. Weak points

- **69 industries.** Buses and freight share one industry. Houses and roads share one. Sewerage and waste share one. Statistics Denmark also publishes a 117-industry table; it splits construction and transport further.
- **World table of 2011.** Structure and capital abroad are 12 years old. One scalar carries the efficiency gain.
- **Ratio rules.** Where no spending figure fits the line, the tail is taken in proportion to energy. Services and capital follow money more closely than energy.
- **Healthcare.** Still PROVISIONAL. Medicines rest on row 19.
- **Home.** The recipe's quantities (floor area, lifetime, no renovation) have not been set against Danish housing as built.
- **Appliances.** Fridges, cookers, washing machines and heating equipment appear in use, not in manufacture. To check at review step 3.
- **Licence.** EXIOBASE 3.8.2 is CC BY-SA 4.0. Class figures derived from it carry share-alike if published. The capital matrix is CC BY 4.0. Statistics Denmark data are free with the source named.

## 9. Open points for DJ

1. Method of record. Does the whole-chain figure become the UBE number for Denmark, with the recipe figure shown as its traced part? This is the step 8 ruling in a new form.
2. Healthcare scope. Health industry alone (1,553) or with residential care (2,955).
3. Efficiency gain abroad. Central case applies x0.8165. Without it the basket is 12,633.
4. Publishing derived tables under share-alike. A yes or no before step 13.
5. The two split part files on the laptop (736 MB). Still waiting for the word to delete.
6. Next build, if the route holds: the 117-industry Danish table for construction and transport; then the method statement.

## 10. Files and sources

Scripts (project docs, same names):

| File | Does |
|---|---|
| `UBE_Full_Chain_dk_extract.py` | Dumps the Danish 2023 table and energy vectors through model v5's loader, read only |
| `UBE_Full_Chain_dk_final_demand.py` | Reads final demand and investment by asset type from the same table |
| `UBE_Full_Chain_dk_world_link.py` | World-table figures per Danish product class, fuel tails |
| `UBE_Full_Chain_dk_capital.py` | Capital consumption 2023 (NABK69) with checksums, capital coefficients |
| `UBE_Full_Chain_dk_block.py` | The Danish block: three Leontief systems, checks |
| `UBE_Full_Chain_basket.py` | The 59 lines by the six rules |
| `UBE_Full_Chain_sensitivity.py` | Sensitivity cases and the top-down comparison |

Workspace: `/home/claude/work/worldtable/` (`run_all.sh`, `dk/`, `out_basket/`). Laptop data folder unchanged: `C:\Users\soura\projects\UBE research\CALCULATIONS\world_tables\`.

Sources:

- Statistics Denmark, StatBank: NAIO1F (input-output table 2023, 69 industries), ENE2HA and ENE3H (energy accounts 2023), as stored with model v5; NABK69 (fixed assets, consumption of fixed capital 2023), https://api.statbank.dk/v1/data/NABK69/CSV?lang=en&valuePresentation=Code&BEHOLD=P51C&AKTIV=N11&BRANCHE=*&PRISENHED=V&Tid=2023 ; NAN1 (imports in current and chained prices, 2011 and 2023), https://api.statbank.dk/v1/tableinfo/NAN1?lang=en . Read 1 Dec 2026.
- EXIOBASE 3.8.2, Zenodo 5589597 (CC BY-SA 4.0). Capital-use matrices for EXIOBASE 3.8.2, Zenodo 7073276 (CC BY 4.0).
- DANVA, Declining water consumption since 1987: https://www.danva.dk/om-danva/the-danish-water-sector/declining-water-consumption-since-1987
- Statistics Denmark, Vandregnskab 2024 (pipe loss 7.5 %): https://www.dst.dk/nyt/51142
- Danish Environmental Protection Agency, Mapping of textile flows in Denmark (2018): https://mst.dk/publikationer/2018/august/mapping-of-textile-flows-in-denmark ; VIA University College sheet (10.9 kg clothing, 2.3 kg household textiles): https://via.dk/-/media/VIA/forskning/tekstil-design-og-cirkularitet/3d.pdf
- IEA, SDG7 data and projections, energy intensity: https://www.iea.org/reports/sdg7-data-and-projections/energy-intensity ; IEA, Energy Efficiency 2023: https://www.iea.org/reports/energy-efficiency-2023/why-is-energy-intensity-progress-lower-in-2023-despite-significant-policy-action
- Trafikstyrelsen, Noegletal for offentlig buskoersel, regnskab 2023 (bus operating expenses 7,155.3 million DKK), used only for the assumed cost per passenger-km in one sensitivity case.

## 11. All 59 lines

| Line | Need | Name | Recipes, kWh | Whole chain, kWh | Factor | Rule |
|---|---|---|---:|---:|---:|---|
| TR_01L | Transport | passenger propulsion liquid fuel component | 1,309.5 | 1,950.5 | 1.49 | T |
| HC_02 | Healthcare | healthcare, PROVISIONAL | 817.9 | 1,552.6 | 1.90 | H |
| C_01 | Home | the home's structure and envelope | 465.9 | 1,018.5 | 2.19 | M |
| F_25 | Food | food retail and cold chain | 343.5 | 792.4 | 2.31 | S |
| T_01 | Clothing and bedding | clothing | 540.8 | 781.8 | 1.45 | G |
| H_01 | Heat | space heating | 579.7 | 618.3 | 1.07 | E |
| H_02 | Heat | domestic hot water | 455.6 | 485.9 | 1.07 | E |
| CM_01 | Communication | telecommunications network share | 45.4 | 329.7 | 7.27 | S |
| TR_01E | Transport | passenger propulsion electric component | 206.7 | 315.9 | 1.53 | T |
| F_01 | Food | grains and cereals | 222.7 | 289.6 | 1.30 | G |
| F_03 | Food | vegetables excluding fresh tomato | 212.3 | 286.9 | 1.35 | G |
| F_05 | Food | fruits and berries | 183.8 | 248.6 | 1.35 | G |
| F_18 | Food | crustaceans and shellfish | 206.6 | 247.2 | 1.20 | G |
| HY_07 | Hygiene and waste | waste collection and treatment service | 49.2 | 215.2 | 4.38 | S |
| TR_02 | Transport | vehicle manufacture | 124.0 | 168.3 | 1.36 | G |
| W_02 | Water | wastewater collection and treatment | 36.7 | 162.3 | 4.42 | S |
| A_03 | Home electricity | cold storage | 148.2 | 156.4 | 1.06 | E |
| F_13 | Food | poultry | 117.5 | 153.8 | 1.31 | G |
| F_07 | Food | drinking milk | 115.9 | 151.6 | 1.31 | G |
| C_02 | Home | fittings and furnishings | 70.0 | 146.3 | 2.09 | G |
| A_01 | Home electricity | cooking | 128.5 | 135.7 | 1.06 | E |
| A_04 | Home electricity | laundry | 125.5 | 132.5 | 1.06 | E |
| A_02 | Home electricity | artificial lighting | 113.4 | 119.7 | 1.06 | E |
| F_16 | Food | demersal fish | 89.4 | 107.0 | 1.20 | G |
| HY_01 | Hygiene and waste | toilet paper | 72.6 | 99.7 | 1.37 | G |
| F_23 | Food | nuts and seeds | 72.1 | 97.6 | 1.35 | G |
| F_04 | Food | fresh tomato | 67.7 | 91.5 | 1.35 | G |
| H_03 | Heat | vulnerable group plus 2K uplift | 83.7 | 89.3 | 1.07 | E |
| V_01 | Home electricity | ventilation fan electricity | 73.0 | 77.0 | 1.06 | E |
| F_11 | Food | pork | 57.5 | 75.3 | 1.31 | G |
| C_03 | Home | envelope extras of the reference dwelling | 33.0 | 72.1 | 2.19 | M |
| A_05 | Home electricity | other household electronics | 60.5 | 63.8 | 1.06 | E |
| F_09 | Food | cheese | 48.6 | 63.6 | 1.31 | G |
| T_02 | Clothing and bedding | bedding | 29.3 | 61.6 | 2.11 | G |
| F_17 | Food | pelagic fish | 50.7 | 60.7 | 1.20 | G |
| W_01 | Water | water supply and distribution | 13.8 | 55.8 | 4.04 | S |
| F_21 | Food | fats and oils | 42.6 | 55.7 | 1.31 | G |
| CM_02 | Communication | customer premises router | 43.9 | 46.3 | 1.06 | E |
| F_02 | Food | potatoes | 33.8 | 45.6 | 1.35 | G |
| F_08 | Food | yoghurt and fermented milk | 33.9 | 44.3 | 1.31 | G |
| CM_06 | Communication | laptop embodied | 24.5 | 44.2 | 1.80 | G |
| F_12 | Food | beef | 32.1 | 42.0 | 1.31 | G |
| TR_04 | Transport | bicycle | 24.5 | 38.3 | 1.57 | G |
| HY_05 | Hygiene and waste | laundry detergent | 15.6 | 34.3 | 2.20 | G |
| F_20 | Food | eggs | 25.3 | 34.2 | 1.35 | G |
| CM_05 | Communication | laptop in use | 31.8 | 33.5 | 1.06 | E |
| F_10 | Food | butter and cream | 23.2 | 30.3 | 1.31 | G |
| F_06 | Food | legumes and pulses | 22.2 | 30.0 | 1.35 | G |
| F_15 | Food | farmed salmon and trout | 22.1 | 26.4 | 1.20 | G |
| F_22 | Food | sugar and sweeteners | 19.1 | 25.1 | 1.31 | G |
| F_19 | Food | other and processed fish | 16.3 | 21.3 | 1.31 | G |
| HY_06 | Hygiene and waste | dish detergent | 6.8 | 15.0 | 2.20 | G |
| HY_02 | Hygiene and waste | soap and body wash | 7.8 | 10.9 | 1.39 | G |
| CM_04 | Communication | smartphone embodied | 6.0 | 10.8 | 1.80 | G |
| CM_03 | Communication | smartphone in use | 5.9 | 6.2 | 1.06 | E |
| HY_03 | Hygiene and waste | shampoo | 3.4 | 4.7 | 1.39 | G |
| F_14 | Food | other meat and offal | 3.3 | 4.3 | 1.31 | G |
| HY_04 | Hygiene and waste | toothpaste | 1.4 | 1.9 | 1.39 | G |
| F_24 | Food | salt and condiments | 1.2 | 1.6 | 1.31 | G |
| | | **Total** | **7,817.7** | **12,081.6** | **1.545** | |
