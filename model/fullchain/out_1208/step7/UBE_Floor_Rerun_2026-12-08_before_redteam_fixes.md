# Step 7: full re-run of the survival floor (8 Dec 2026)

Model state: matrix overlay `stage5_sources_1208.py` (batches 1–3 and DJ's rulings of 8 Dec) + whole-chain script. Nothing pushed or deployed.

## Headline

| | kWh per person per year |
|---|---|
| Central (whole supply chain, Denmark 2023) | **11,846.0** |
| 5–95 % (20,000 draws, recipes and chain) | 11,105 – 13,517 |
| Median | 12,252 |
| Halves of the run (stability) | 11,105–13,534 and 11,105–13,511 |
| Recipes alone (before the whole-chain step) | 7,749.3 |
| All low choices together / all high together | 10,488.7 / 14,682.7 |

Central sits below the median: the bands lean upward (more ways to be higher than lower).

## Grid switch (DJ's ruling: re-derived in the model)

| Case | Electricity / district heat factor | kWh |
|---|---|---|
| Fossil plants at 40 % | 2.959 / 1.335 | 13,683.7 |
| Denmark 2023 (headline) | 1.512 / 1.230 | 11,846.0 |
| Wind and sun | 1.076 / 1.198 | 11,286.9 |

## By need

| Need | Central | 5 % | 95 % |
|---|---|---|---|
| Food | 2,768 | 2,280 | 3,326 |
| Transport | 2,594 | 2,375 | 2,987 |
| Healthcare (PROVISIONAL) | 1,535 | 1,279 | 2,035 |
| Home | 1,395 | 1,099 | 1,859 |
| Heat | 1,185 | 1,035 | 1,486 |
| Clothing and bedding | 685 | 503 | 929 |
| Communication | 656 | 582 | 803 |
| Home electricity | 414 | 387 | 503 |
| Hygiene and waste | 398 | 304 | 536 |
| Water | 217 | 166 | 293 |

## Largest lines

| Line | kWh | 5–95 % | Recipe basis |
|---|---|---|---|
| Bus and rail fuel (TR_01L) | 1,934.0 | 1,733–2,278 | statistic |
| Healthcare (HC_02) | 1,534.8 | 1,279–2,035 | statistic (whole economy) |
| Home structure (C_01) | 992.9 | 700–1,423 | assumed quantities |
| Food shops (F_25) | 704.5 | 557–837 | statistic 67 % |
| Clothing (T_01) | 626.6 | 451–868 | published |
| Space heat (H_01) | 613.8 | 476–848 | assumed quantities |
| Hot water (H_02) | 482.3 | 451–573 | assumed quantities |
| Telecom network (CM_01) | 334.0 | 265–442 | statistic |
| Bus and rail electricity (TR_01E) | 314.1 | 279–368 | statistic |
| Vehicle making (TR_02) | 303.2 | 253–367 | life-cycle studies |

All 59 lines: `UBE_Floor_lines_2026-12-08.csv` (recipe, whole chain, factor, rule, range, change since 4 Dec, recipe basis).

## What the recipe energy rests on (7,749 kWh)

| Basis | kWh | Share |
|---|---|---|
| Statistic or standard default | 3,237 | 41 % |
| Assumed quantity, share or yield on the way | 2,684 | 34 % |
| Published value | 733 | 9 % |
| Published life-cycle study | 529 | 7 % |
| Assumed energy value | 358 | 5 % |
| Carried from model v5 | 280 | 4 % |

## What moves the total most

| Driver | Share of the variance |
|---|---|
| Error of the proportional-tail method itself (one shared draw) | 40 % |
| Food-loss regime | 16 % |
| Home structure (C_01) | 8 % |
| Energy per unit of output abroad, 2023 vs 2011 | 8 % |
| Fit of the health industry's tail | 6 % |

## Sensitivity (one choice at a time)

| Choice | kWh | Change |
|---|---|---|
| Capital left out everywhere | 10,320.5 | −12.9 % |
| Healthcare with residential care | 13,252.8 | +11.9 % |
| Imports made the Danish way | 10,656.8 | −10.0 % |
| Bus and rail keep sea-freight purchases | 12,706.2 | +7.3 % |
| Imported medicines at world chemicals figure | 12,461.9 | +5.2 % |
| Appliances by the money route (half of Danish purchases) | 11,769.8 | −0.6 % |
| Appliances left out | 11,646.8 | −1.7 % |
| Other electronics back in the floor | 11,909.4 | +0.5 % |

Full table: `step7/sensitivity.log`, `basket_sensitivity.json`.

## Context: what Danes actually consume (same method, 2023)

All consumption 41,444 kWh a person (households' own energy 13,507; their purchases 20,736; government and non-profits 7,201). The floor is 29 % of it.
