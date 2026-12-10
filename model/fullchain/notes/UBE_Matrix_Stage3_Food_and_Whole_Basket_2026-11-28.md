# Matrix model, Denmark 2023: dairy, meat, fish as recipes, the whole basket in the matrix, and three rulings (28 Nov 2026)

Follows `claude/UBE_Matrix_Stage3_Recipes_2026-11-28.md` (home goods). Its table of the 22 goods is superseded by the status below.
The totals in `claude/UBE_Matrix_Stage1_Denmark_2026-11-28.md` and `claude/UBE_Matrix_Stage2_and_Ruling_2026-11-28.md` are superseded by the pump-fuel ruling below.
Nothing was pushed, published or deployed. Model v5 is untouched (repo clone clean at 8ccad95).

## DJ's rulings of 28 Nov, after the first whole-basket solve

| Call | Ruling, in DJ's words | What was done |
|---|---|---|
| Fittings and furnishings | "A" | Kept at 70 kWh as an assumed sum behind the tick, fittings and furnishings only, until a list is set |
| Pump-fuel supply factor | "take EU standard figure" | DS/EN ISO 52000-1 Table B.16 defaults on the Danish pump blend: 0.937 × 1.1 + 0.063 × 1.5 = 1.1252 for 1, in place of v5's assumed 1.18. Band 1.10 to 1.21. Applied in every switch setting; the check of v5's own factors keeps 1.18 |
| Mix inside each plant-food group | "What Danes eat today, from the national dietary survey" | Fruit, vegetables, grains, nuts and oils are each to be built as that mix of products (not built yet) |

Effect of the pump-fuel ruling: travel fuel (line TR_01L) 1,373.3 → 1,309.5 (−63.8); the three fish lines −15.0; lorries −0.6. Whole basket 7,532.8 → 7,453.5 (−79.4).

## Status after the rulings

| Route | Lines | kWh per person per year | v5, same lines |
|---|---|---|---|
| Measured energy route (heat, electricity, fuel, water, shops) | 18 | 3,805.1 | 3,832.6 |
| Recipe (home structure, envelope extras, milk, yoghurt, cheese, pork, beef, poultry, three fish lines) | 11 | 1,251.1 | 1,325.8 |
| Healthcare, input-output, provisional | 1 | 817.8 | 782.2 |
| Fittings and furnishings, kept sum behind the tick (ruling A) | 1 | 70.0 | 70.0 |
| Carried from v5 with a label (10 big goods + 18 small) | 28 | 1,509.3 | 1,532.9 |
| Whole basket | 59 | 7,453.5 | 7,543.4 |

- 12 of the 22 stage-3 goods are settled. Whole basket: matrix 7,453.45 against v5 7,543.44 (−1.19 %).
- Core battery 13/13 on the whole-basket system. Solve gap 1.7e-10. v5 reproduction check still 4,614.78 (gap −8.6e-06). National fuel balance still reproduced.
- Range, 100,000 draws, seed 20260907: p05 7,589, median 8,119, p95 8,745. The central figure sits below p05. Cause: many bands stretch upward far more than downward (healthcare with residential care, cheese with all milk charged, shellfish, heat calibration). DJ's earlier ruling says the range leads and a basket's figure sits inside it; the two conflict today. To be settled at step 8 (total and range).
- By need, v5 → matrix: food 2,138.5 → 2,136.0; transport 1,744.0 → 1,664.7; heat 1,009.1 → 1,119.0; healthcare 782.2 → 817.8; home electricity 686.8 → 649.1; home 667.0 → 568.9; clothing and bedding 162.1 → 158.1; communication 165.3 → 157.3; hygiene and waste 134.9 → 132.1; water 53.5 → 50.6.

### Stage 1 and 2 scope after the ruling (18 metered lines + healthcare)

| Switch setting | Electricity | District heat | Total |
|---|---|---|---|
| Default: current statistic, wind and sun 1 for 1, fuel supply counted | 1.5120 | 1.2297 | 4,622.97 (metered 3,805.12 + healthcare 817.85) |
| Previous edition of the statistic (200 % rule) | 1.6884 | 0.9987 | 4,605.88 |
| Ambient heat counted | 1.5120 | 1.2514 | 4,885.40 |
| Wind, sun, hydro at 2.5 | 2.5377 | 1.3043 | 5,850.86 |
| Grid all fossil | 2.9586 | 1.3349 | 6,354.74 |
| Grid all wind and sun | 1.0758 | 1.1980 | 4,100.82 |
| Plant gate only | 1.4174 | 1.0794 | 4,344.36 |
| Check: v5's own factors (pump fuel 1.18) | 1.6 | 1.08 | 4,614.78 |

Interval for the default, this scope: p05 4,635, median 5,125, p95 5,716.

## The nine recipes

| Good (line) | kWh/kg at the shop door, v5 | Recipe | kWh/person/yr, v5 | Recipe |
|---|---|---|---|---|
| Milk (F_07) | 1.30 | 1.10 | 136.46 | 115.90 |
| Yoghurt (F_08) | 2.00 | 1.31 | 51.81 | 33.85 |
| Cheese (F_09) | 9.00 | 5.09 | 85.89 | 48.62 |
| Pork (F_11) | 10.00 | 8.71 | 66.04 | 57.53 |
| Beef (F_12) | 22.00 | 13.08 | 54.05 | 32.13 |
| Poultry (F_13) | 6.00 | 6.33 | 111.40 | 117.53 |
| White fish (F_16) | 14.00 | 15.97 | 78.43 | 89.44 |
| Oily fish (F_17) | 3.00 | 4.21 | 36.11 | 50.69 |
| Shellfish (F_18) | 12.00 | 22.83 | 108.59 | 206.56 |
| Nine goods | | | 728.78 | 752.25 |

Structure of every recipe: farm or sea, then the Danish dairy or slaughterhouse, then yield, pack, lorry, then v5's quantity eaten × v5's loss factor (perishable 1.40, band 1.10 to 1.55, one shared draw for the nine lines).

### Inputs

| Step | Value | Status | Source |
|---|---|---|---|
| Raw milk at the farm gate | 2.5 MJ primary per litre, 1.03 kg/L (band 1.6 organic to 3.5) | DATABASE | Williams, Audsley & Sandars 2006, Defra IS0205; read from a search excerpt of Defra report SCP007, Table 8, row label cut off |
| Pig, cattle, poultry at the farm gate | 17, 28, 12 GJ primary per tonne of carcass (band ±35 %) | DATABASE | same report, as quoted in UK Parliament written evidence SF 37 |
| Danish dairies | 6,888 TJ in 2023 (electricity 2,456, district heat 61, fuels 4,371) over 5,683 kt of raw milk = 0.337 kWh/kg | DERIVED | Danmarks Statistik ENE2HA 2023, industry 100030, cached in v5 `_dsdata/ene2ha_2023.csv`; milk weighed in: Q1 1,413.0, Q2 1,462.1, Q4 1,366.4 read (dst.dk/nyt/46001, 46002, 47026), Q3 not read; year as used earlier in the project |
| Danish meat industry | 3,828 TJ (electricity 1,753, district heat 98, fuels 1,978) over 1,631 kt of carcass = 0.652 kWh/kg, one average for all species | DERIVED | ENE2HA 2023, industry 100010; tonnage as used earlier in the project, not read back on 28 Nov (band ±5 %) |
| Raw milk charged per kg of product | milk 0.815, yoghurt 1.00, cheese 4.38 (cheese band up to 10) | ASSUMED | shared by dry matter (raw milk 13.0 %, semi-skimmed 10.6 %, cheese 57 %), typical compositions not read back |
| Carcass per kg of meat sold | pork 1/0.70, beef 1/0.70, poultry 1/0.75 (band 1.0 to 1/0.60) | ASSUMED | |
| Vessel fuel, litres per kg caught, mass allocation | cod 0.47, flatfish 0.56, herring 0.18, mackerel 0.06, shrimp 1.02, prawn 0.54, mussels 0.01 | DERIVED | Thrane 2004 (year 2000) as tabulated in FAO Circular 1080, Table 12, p. 17; the automated reader called the table layout garbled |
| Fish group mixes | white fish: cod and flatfish half and half; oily fish: herring and mackerel half and half; shellfish: 80 % shrimp and prawn, 20 % mussels by eaten weight | ASSUMED | Norway lobster (1.16 to 6.05 L/kg) left out |
| Edible yields | white fish 0.40, oily fish 0.50, shrimp and prawn 0.33, mussels 0.25 | ASSUMED | Thrane's own flatfish figure implies 0.325 |
| Diesel | 35.9 MJ per litre; supply through the matrix's pump-fuel process (1.125 after the ruling) | project constant | |
| Fish processing | 0.5 kWh electricity per kg (0.2 to 1.0) | ASSUMED | industry 100020 mixes in fishmeal plants and is not used |
| Packs | 30 g carton per kg of milk and yoghurt (17 MJ/kg), 10 g film per kg of cheese, 30 g plastic per kg of meat and fish (83.1 MJ/kg) | ASSUMED | |
| Lorry | 300 km (100 to 600), 0.75 MJ of diesel per tonne-km | ASSUMED distance | per-tkm figure from the project's tomato route note |

Per kg, solved: raw milk through a dairy 1.094 kWh; pig, cattle, poultry carcass 5.565, 8.620, 4.176; landed white fish 5.779, oily fish 1.346, shrimp and prawn 8.752, mussels 0.112.

### What moved, and why

- Shellfish +98.0. v5's own note says 12 kWh/kg is below the vessel fuel alone. The result rests on the assumed 80/20 mix and the 0.33 peeled yield.
- Cheese −37.3. Dry-matter sharing charges 4.38 kg of milk per kg. Charging all 10 kg gives 11.2 kWh/kg and 107 kWh/yr.
- Beef −21.9. 28 GJ per tonne of carcass is an English and Welsh average that includes dairy-herd calves.
- Milk −20.6, yoghurt −18.0, pork −8.5, poultry +6.1, white fish +11.0, oily fish +14.6.

### Weak spots

- Farm values are English and Welsh, 2006. They do not follow the page switch. A Danish farm dataset should replace them.
- Fish fuel is from 2000 (fleet 197 million litres). ENE2HA 2023 shows 5,111 TJ of oil in fishing, about 142 million litres. Fuel per kg today is unchecked: the 2023 landings (DST FISK2) were not read.
- Slaughter tonnage and third-quarter milk not read back.
- Co-product rules (whey, bones and offal, by-catch) decide a large part of cheese, meat and fish. Central choices are physical shares (dry matter, weight), in line with "cost, not value".

## The ten big goods still carried

How a line is carried (`stage4_full_basket.py`): its electricity at the socket, read off v5's grid columns as (Fossil − DK) / 0.9, is linked to the matrix's Electricity; the rest enters as one sum with v5's band and status. 267.4 kWh of electricity is carried this way.

| # | Good still carried | kWh | What its recipe needs |
|---|---|---|---|
| 1 | Fruit and berries (F_05) | 275.1 | the Danish fruit mix, farm and transport value for each |
| 2 | Vegetables (F_03) | 187.4 | the Danish vegetable mix, farm values |
| 3 | Grains and cereals (F_01) | 184.1 | Danish mix of bread, oats, rice, pasta; mill and bakery energy per kg (ENE2HA industry 100040 is 2,849 TJ; tonnage missing) |
| 4 | Clothing (T_01) | 128.8 | fibre mix, energy per kg of cloth; v5's basis is contested |
| 5 | Vehicles (TR_02) | 124.0 | vehicle mass and build energy per kg, by mode |
| 6 | Tomato (F_04) | 88.6 | two routes as DJ's either-or: Danish greenhouse and Almería (route note gives 2.55 kWh/kg) |
| 7 | Nuts and seeds (F_23) | 76.6 | the Danish nut mix, farm values |
| 8 | Fats and oils (F_21) | 62.0 | rapeseed route; farm value read (5.32 GJ per tonne of seed, Williams 2006 via Woods et al. 2010), press yield not |
| 9 | Waste service (HY_07) | 49.2 | collection fuel and treatment energy per person |
| 10 | Toilet paper (HY_01) | 47.9 | kg per person, tissue-mill energy per kg |
| | Ten goods | 1,223.6 | |
| | 18 small goods | 285.7 | stay at carried or database values (stage 4) |

## Web reading on 28 Nov

- JRC 2015 "Energy use in the EU food sector": per-kg values by product and step exist only as charts (figures 1.1 to 1.5). Only bread is stated in text (16.1 MJ/kg). Not usable for recipes.
- Woods et al. 2010, "Energy and the food system" (Phil. Trans. R. Soc. B): page failed to load. Search excerpt gave bread wheat 2.52 and oilseed rape 5.32 GJ/t.
- FAO Circular 1080: only the first 100,000 characters were read; the post-harvest section was not reached.

## Files

- `claude/UBE_Matrix_Stage1_build_stage1.py`: updated for the pump-fuel ruling (the `PumpFuel` supply record; the convention line).
- `claude/UBE_Matrix_Stage3_food_animal_sea_recipe.py` (= `stage3_food_animal_sea.py`): reads `system_stage3b.yaml`, writes `system_stage3c.yaml`.
- `claude/UBE_Matrix_Stage4_full_basket.py` (= `stage4_full_basket.py`): reads the furthest stage-3 file, carries the rest, writes `system_full.yaml`, `full_basket_lines.csv`, `full_basket_results.json`.
- `claude/UBE_Matrix_Stage3_home_extras_recipe.py`: unchanged; its comment on the fittings line still says the list is DJ's call. The ruling is A; the value (70) is the same.
- Run order: `build_stage1.py`, `analyse_stage1.py`, `stage3_dwelling.py`, `stage3_home_extras.py`, `stage3_food_animal_sea.py`, `stage4_full_basket.py`, each with `<model v5 dir> <out dir>`.

## Open

- Headline against a range whose low end sits above it (step 8).
- Step 4 (conversion to primary energy) no longer waits on a call. Left to close: the source of the heat-pump figure (COP 3.5) and each carried line's electric share.
- Read back: slaughter tonnage 2023, Q3 milk, Thrane's table by eye, milk farm value, 2023 landings.
