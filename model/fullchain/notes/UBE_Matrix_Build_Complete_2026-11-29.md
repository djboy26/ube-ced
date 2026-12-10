# Matrix model, Denmark 2023: build finished as far as sources reach (29 Nov 2026)

DJ's instruction: "complete the two of building". Follows `claude/UBE_Matrix_Stage3_Food_and_Whole_Basket_2026-11-28.md`. Nothing pushed or published. Model v5 untouched (clone clean at 8ccad95).

## Final solve

| Route | Lines | kWh per person per year | v5 |
|---|---|---|---|
| Measured energy route | 18 | 3,805.1 | 3,832.6 |
| Recipe | 19 | 2,665.9 | 2,391.1 |
| Healthcare, input-output, provisional | 1 | 817.8 | 782.2 |
| Fittings and furnishings, kept sum (ruling A) | 1 | 70.0 | 70.0 |
| Carried from v5 (vehicles 124.0, waste service 49.2, 18 small goods 285.7) | 20 | 458.9 | 467.6 |
| Whole basket | 59 | 7,817.7 | 7,543.4 |

- Matrix 7,817.71 against v5 7,543.44: +274.3, +3.64 %. Clothing alone +408.8; without it the matrix is 135 below v5.
- Range, 100,000 draws, seed 20260907: p05 7,915, median 8,472, p95 9,113. The central figure sits below p05 (open for step 8).
- Core battery 13/13. Solve gap 1.7e-10. The range run now takes about 15 minutes.
- By need, v5 → matrix: food 2,139 → 2,064; transport 1,744 → 1,665; heat 1,009 → 1,119; healthcare 782 → 818; home electricity 687 → 649; clothing and bedding 162 → 570; home 667 → 569; communication 165 → 157; hygiene and waste 135 → 157; water 54 → 51.

## The eight recipes of 29 Nov

| Good (line) | kWh/kg, v5 | Recipe | kWh/person/yr, v5 | Recipe |
|---|---|---|---|---|
| Grains and cereals (F_01) | 1.80 | 2.15 | 186.3 | 222.7 |
| Vegetables (F_03) | 1.40 | 1.57 | 189.7 | 212.3 |
| Fruit and berries (F_05) | 1.90 | 1.25 | 278.5 | 183.8 |
| Nuts and seeds (F_23) | 4.20 | 3.91 | 77.5 | 72.1 |
| Fats and oils (F_21) | 6.25 | 4.25 | 62.7 | 42.6 |
| Tomato (F_04) | 11.33 per kg eaten | 7.16 per kg bought | 89.5 | 67.7 |
| Clothing (T_01) | 27.8 | 113.9 | 132.1 | 540.8 |
| Toilet paper (HY_01) | no quantity | 9.07 | 49.0 | 72.6 |

- Tomato either-or: all heated glasshouse 100.0 kWh/yr (10.57 kWh per kg bought); all Almería 21.0 (2.22). Start figure uses a market mix, 59.2 % heated (Danish growers 8,636 t in 2025 over 47.1 kt eaten = 18 %; half of imports ASSUMED heated).
- Plant foods: product energies from González, Frostell & Carlsson-Kanyama 2011, Food Policy 36:562, Table 1 (MJ per kg delivered to Gothenburg; primary or delivered not stated).
- Mixes. DJ ruled the Danish dietary survey mix; the survey reports (2011-2013, 2021-2024) give group totals only. Used: grains by dry grain wheat 0.44, rye 0.39, oats 0.12, rice 0.05 (bread 145 g/day from the 2021-2024 survey; the rest from a 2013 DTU report and assumptions); vegetables from Danmarks Statistik consumption by type 2003 (dst.dk/nytudg/3961, a selection of 72.5 kg); fruit ASSUMED (apples and pears 0.30, bananas 0.25, citrus 0.20, other 0.25); nuts ASSUMED half tree nuts, half seeds and peanuts; fats one third butter (survey), two thirds rapeseed oil.
- Assumed and weak: bakery 0.8 kWh per kg bread (more than half the grain line); cucumbers 67.5 % from heated greenhouses at 35 MJ/kg (43 % of the vegetable line); banana 4.0 MJ/kg; toilet paper 8 kg a year; milling, pressing, packs, lorries.
- Clothing: Sandin et al. 2019 (Mistra Future Fashion 2019:05): 6,000 MJ primary energy per person per year, 69.1 % in production, over 10.1 kg per person = 410 MJ/kg. One line of the reading was inconsistent (600 million MJ national against 6,000 per person). Quantity 4.75 kg unchanged. v5's 100 MJ/kg was a final-energy figure marked contested.
- Toilet paper: EU Ecolabel tissue criteria, Annex Table 3 reference values (tissue 1,750 fuel + 900 electricity kWh/t; pulp chemical 4,650/750, recovered fibre 2,700/900), half and half, electricity at 1.9.

## Not built

- Vehicles (TR_02, 124.0) and waste service (HY_07, 49.2): no readable source gave an inventory. They stay carried and labelled.

## Files

- `claude/UBE_Matrix_Stage3_plants_and_goods_recipe.py` (= `stage3_plants_and_goods.py`): reads `system_stage3c.yaml`, writes `system_stage3d.yaml`.
- `stage4_full_basket.py` changed in two places since its project copy: it now reads `system_stage3d.yaml` first, and labels lines F_01, F_03, F_05, F_23, F_21, F_04, T_01, HY_01 as recipes. The project copy still needs that update.
- Run order: `build_stage1.py`, `analyse_stage1.py`, `stage3_dwelling.py`, `stage3_home_extras.py`, `stage3_food_animal_sea.py`, `stage3_plants_and_goods.py`, `stage4_full_basket.py`.

## Open

- Step 8: headline against a range that starts above it.
- Clothing: confirm the Mistra reading by eye; decide whether one Swedish study may carry a line of 541 kWh.
- Read-backs listed in the 28 Nov note; a source for vehicles and waste service.
