# UBE tool, source review batch 1 (8 Dec 2026)

Plan steps 1, 6 and 7 (part). Nothing pushed or deployed. Model v5 and the repo clone untouched (git status empty). Snapshot before the changes: /home/claude/work/archive_1208.

## Result

| | Whole chain, kWh per person per year |
|---|---|
| Re-run of 4 Dec | 12,176.8 |
| After batch 1 | 11,907.2 (−269.6) |
| 5–95 % (2,000 draws, check run; full 20,000 at step 7) | 11,151 – 13,572, median 12,351 |
| After batch 2 and DJ's rulings of 8 Dec | 11,852.3 |
| After batch 3 (router, dairy rule) | 11,871.6 |
| After DJ's evening rulings (router kept at 29, bakery estimated) | 11,846.0; check run 5–95 % 11,156 – 13,574, median 12,268; grid cases 13,683.7 / 11,846.0 / 11,286.9 |
| After the red-team fixes (step 9) | 11,831.2 |
| After DJ's step-10 rulings (medical goods added to healthcare) | **12,151.4**; 5–95 % 11,507 – 14,024 (20,000 draws), median 12,695; grid cases 14,004.3 / 12,151.4 / 11,588.0 |

## Changes, line by line (whole chain)

| Line | Before | After | Change | What changed | Source (opened) | Status |
|---|---|---|---|---|---|---|
| T_01 clothing | 744.1 | 626.6 | −117.5 | 4.75 → 4.0 kg; unsourced Nordic premium dropped | Millward-Hopkins 2020, Table 2 | DJ ruled 28 Nov |
| A_02 lighting | 119.0 | 27.2 | −91.8 | 75 → 17.1 kWh: 2,500 lm × 6 h × 150 lm/W per household ÷ 2.13 | Millward-Hopkins 2020, Table 2 | DJ ruled 28 Nov |
| A_04 laundry | 131.6 | 84.6 | −47.0 | 83 → 53.3 kWh: 80 kg × 2.4 MJ/kg | Millward-Hopkins 2020, Table 2; band low from JRC wash study Table 5.1 (0.210 kWh/kg) | DJ ruled 28 Nov |
| A_03 cold storage | 155.4 | 91.0 | −64.4 | 98 → 57.4 kWh: 0.44 GJ per fridge-freezer per year ÷ 2.13; high 85 = EU average sold 2020 (181 kWh) | Millward-Hopkins 2020, Table 2; European Commission | ruled R1 |
| CM_05 laptop use | 33.3 | 45.5 | +12.2 | 21 → 28.7 kWh: 220 MJ per laptop per year ÷ 2.13 | Millward-Hopkins 2020, Table 2 | ruled R1 |
| C_04 appliances | 123.1 | 199.2 | +76.1 | ASSUMED 50 % share of Danish purchases → recipe: fridge-freezer 8.7 GJ / 16 yr, washer 4.9 GJ / 12.5 yr, radiant hob 1.05 GJ / 15 yr, per household ÷ 2.13 | VHK 2016 Table 38; JRC wash study Table 5.14; JRC cooking review Table 80 | ruled R2: recipe, money route 123.1 as band low |
| TR_04 bicycle | 37.7 | 42.5 | +4.8 | taxonomy sum → 17 kg bill of materials × published material energies × 1.10 factory (ASSUMED) / 15 years (ASSUMED) | openLCA bike-sharing report 2025 Table 1 (ecoinvent BOM); European Aluminium 2018; Hammond & Jones 2008; ACC 2020 | ruled R1 |
| A_01 cooking (band only) | 134.8 | 134.8 | 0 | band top 350 (withdrawn taxonomy) → 174 = all 2,150 kcal cooked at 0.8 kJ/kcal | Millward-Hopkins 2020, Table 2 | ruled R1 |
| Aluminium (M_alu) | | | | 155 MJ/kg recalled ICE → 122.1: primary consumed in Europe 160, recycled metal 7.2 (mean of remelted new scrap 5.9 and refined old scrap 8.5; red team W10), 33 % recycled (ASSUMED), forming 12.5 | European Aluminium 2018, Tables 4-17, 8-3, 8-6, 5-3, 7-3 | ruled R1 |
| Polyethylene (M_pe) | | | | 83.1 MJ/kg recalled ICE → 68.3 net, of which feedstock 45.8 (ruling B takes this off packaging): 73.8 and 49.5 on gross heating value × 0.925 (red team W3) | Franklin Associates (ERG) for the ACC, October 2020, Table 2 pp. 17–18; HHV-to-LHV factor from the same preparer's 2011 nine-resins report pp. 1-12 to 1-13 | ruled R1 |
| Material values on other lines | | | −42.0 | food packaging, envelope, home | as above | ruled R1 |

## Cross-checks

| Check | Finding |
|---|---|
| C_04 against the money route | Floor set 199.2 kWh; all appliances Danish households buy, whole chain, 246.2 kWh. Set = 81 % of all purchases: high for 3 appliances out of many. Induction hob (5.4 GJ) would give 256.7, above all purchases; radiant hob used. Either the money route undercounts appliances or EcoReport runs high. Ruling item. |
| C_04 against Millward-Hopkins | M-H indirect: cooker 1, fridge-freezer 4, washer 2 GJ (final energy); EcoReport primary 1.05, 8.7, 4.9. Same order; fridge and washer 2–2.5× (final vs primary plus distribution). |
| Bus making | ESU-services 2011 (Primärenergiefaktoren Transportsysteme, Table 4.2): Swiss city bus, vehicle incl. upkeep 0.11 MJ/pkm at 14 persons → 0.139 at Danish 11.1. Model (Volvo EPD × CO2 ratio for diesel): 0.223. Model is 1.6× higher; ESU includes upkeep (counted again in the transport tail). Not changed; ruling item. |
| Rail making | ESU 2011 long-distance train 7.8 MJ per train-km; model 7.04 (150 t, 4 million km; Hitachi HTR412 hybrid multiple unit EPD). Consistent. Regional train 1.4. Mass and life stay ASSUMED. |
| Laptop making | Deng 2011 read in full (DJ's copy, 8 Dec): Table 4, 3,010–4,340 MJ primary = process sum 1,315–2,645 + input-output 1,693; electricity at 2.76 MJ fossil per MJ; US EIOLCA holds no capital, so the model's capital add-on stands. M-H Table 2: 3 GJ. Agree. No value change. |

## Still open from steps 1–5

| Item | State |
|---|---|
| Deng 2011 laptop paper | Closed 8 Dec: read in full, values unchanged |
| Diesel bus energy | No openable diesel-bus EPD with energy; Solaris Urbino 12 hybrid EPD blocks fetching (robots). Choice above |
| Danish train mass per train-km | ASSUMED 150 t; fleet data not found yet |
| Bicycle life and factory share | ASSUMED (15 yr; 10 %) |
| Aluminium recycled share | ASSUMED 33 % (20–50 %) |
| HDPE heating-value basis | Closed by the red team: gross (North American practice); brought to net × 0.925 |

## Batch 2 (same day): 11,907.2 → 11,915.8 (+8.6)

| Line | Change | Source (opened) | Status |
|---|---|---|---|
| F_18 shellfish | −13.7: shrimp peeled yield 0.33 → 0.35 (band 0.30–0.40); mussel meat yield 0.25 → 0.14 (0.08–0.20) | Torry Advisory Note 17 (FAO), sec 7 | ruled R1; species mix 80/20 still assumed |
| HY_01 toilet paper | +20.4: 8 → 9.7 kg (14.3 kg tissue × 68 %) | Metsä Tissue article (producer, no year); no open Danish statistic found | ruled R1; weak source |
| Grain line, bakery energy | not changed | EU JRC best-practice sheet for bakeries: baking alone 3.7–7 MJ/kg (Purlis 2012), 26–78 % of a bakery's energy | flag: the model's whole bakery 2.9 MJ/kg sits below the baking-alone range. Needs Purlis 2012 or a Danish bakery figure read before changing |

## DJ's rulings of 8 Dec (afternoon): 11,915.8 → 11,852.3

| Call | Ruling | Done |
|---|---|---|
| 11 Exergy | Out for v1 | — |
| 12 Electricity switch | Re-derive inside the model; retires the locked 2.5 / 1.6 / 1.0 triple | Three cases, fuel supply counted (matrix stage 1 variants): fossil plants at 40 % (electricity 2.959, district heat 1.335) 13,711.6; Denmark 2023 (1.512, 1.230) 11,852.3; wind and sun (1.076, 1.198) 11,286.5. After batch 3: **13,748.5 / 11,871.6 / 11,300.4**. Goods made abroad do not move. `basket_full_chain.grid_cases()` |
| 13 Front door | Build both the guided questions and the full page; test which works better | Steps 14–15 |
| Other household electronics (A_05) | Out of the floor (no row in Millward-Hopkins Table 2, no published source); offered on the page as an add-on, 63.4 kWh whole chain | matrix coefficient set to 0; whole-chain script keeps it under `meta["addons"]` |

## Batch 3 (same day): 11,852.3 → 11,871.6 (+19.3)

| Line | Change | Source (opened) | Status |
|---|---|---|---|
| CM_02 router | proposed 29 → 41.1; **DJ kept 29** (about 7 W). Published 10 W (41.1) and 111 kWh measured (52.1) now set the band's top | Prysmian white paper; Malmodin, Ericsson 2023 | ruled 8 Dec |
| Dairy allocation (milk, yoghurt, cheese, butter) | 0: values kept, status ASSUMED → DERIVED | IDF Bulletin 520/2022 sec 2.4.9 p. 14: allocation by mass of dry matter or milk solids recommended | DJ: no input needed |
| Bakery energy (F_01) | −6.3, then −9.6 (red team W5): 0.745 kWh/kg of bread = electricity 0.224 + gas 0.560 on gross calorific value × 0.902 to net + oil and LPG 0.016; band from UNIDO's best and average | Carbon Trust 2010, 89 large UK bakeries, as tabulated in López-Avilés, Veldhuis, Leach and Yang (2019), Sustainable Production and Consumption 20: 98–116, doi 10.1016/j.spc.2019.05.004, Table 1 p. 10; band: UNIDO 2012, 14 Ukrainian bakeries | DJ: estimate it. The JRC sheet's 3.7–7 MJ/kg for baking (Purlis 2012) was not read; the Carbon Trust figure is measured at whole plants |

## Remaining assumed inputs (step 6), state after the evening of 8 Dec

| Swing kWh (before batch 1) | Input | State |
|---|---|---|
| +148 / −110 | shellfish: species mix 80/20 | yields sourced (Torry); mix still assumed |
| +96 / −44 | H_03 vulnerable-group +2 K heat uplift (v5 ILLUSTRATIVE) | open: source, keep as a tick, or drop (ruling) |
| +79 / −59 | C_02 fittings and furnishings, v5 sum | ruled 28 Nov: a sum behind a tick |
| +77 / −61 | HY_07 waste collection, carried v5 sum | open: check against Millward-Hopkins' waste row |
| +74, +62, +27 | dairy allocation | done: IDF 2022 rule |
| ±73 | factory fuel supply factor 1.1 | standard default (EN 52000-1); keep, label |
| +64, +63 | bakery | done: Carbon Trust 2010 |
| +49 / −37 | toilet paper | done: 9.7 kg (weak source) |
| +41, +37, +14, +19, +13 | food packaging grams | open |
| ±32, ±20 | poultry, pork carcass yields | open |
| +32 / −13 | router | ruled: 29 |
| +32 / −24 | other electronics | ruled: add-on |
| 10 lines | sums carried from v5 with no recipe: F_02, F_06, F_10, F_14, F_15, F_19, F_20, F_22, F_24, T_02 | open: give each a unit and a source |
| small | banana, seeds, paint, board, rubber, train mass, bike life, aluminium recycled share | open |

## Files

| File | What |
|---|---|
| matrix_dk/stage5_sources_1208.py | the overlay on the stage-4 model (keeps system_full_stage4.yaml) |
| matrix_dk/stage3/stage5_changes.csv | old and new value, band, status of each record |
| worldtable/lca_recipes.py | C_04 and TR_04 recipes added |
| worldtable/basket_full_chain.py | clothing 4.0 kg, polyethylene 68.3 / 45.8 (net), C_04 as a goods line (class 27000, margin ACP0530); old rule kept as opts appliances="share"; transport tail by physical amounts (W4); medical goods in healthcare (R3, opts health_goods) |
| worldtable/basket_intervals.py | bands of re-sourced lines from the matrix; ratio key w:27000 added |
| review_1208/assumed_inventory.py | re-ranked on the new line table |

## Step 9 red team and step 10 rulings (8 Dec, evening): 11,846.0 → 11,831.2 → 12,151.4

| Item | Change | Note |
|---|---|---|
| Bakery citation | 0 | The author list given earlier ("Jensen, Vilchez and others") was wrong; corrected to López-Avilés et al. 2019 |
| Polyethylene, bakery gas | −13.4 | gross heating values brought to net (W3, W5) |
| Aluminium recycled metal | −1.4 | old scrap needs refining, 8.5 MJ/kg; mean 7.2 (W10) |
| Grid switch | central 0 | transport tail now shared by physical amounts, so the grid cases move only what they claim (W4) |
| Healthcare, ruling R3 | +320.1 | medicines, aids and glasses bought outside the health industry (households, ACP0610; the state's medicine subsidies, classes 21000 and 47000), whole chain; healthcare 1,854.9, still PROVISIONAL |
| Blind recalculation | | 11,885 from its own sources (−2.2 %); groups differ by 5–60 % and partly cancel |
