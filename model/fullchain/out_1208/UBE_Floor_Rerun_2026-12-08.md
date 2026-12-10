# Step 7: full re-run of the survival floor (8 Dec 2026, after the red-team fixes and DJ's step-10 rulings)

Model state: matrix overlay `stage5_sources_1208.py` (batches 1–3, red-team fixes W1–W10) + whole-chain script with DJ's rulings R1–R4 of 8 Dec evening. Nothing pushed or deployed. Earlier versions kept as `*_before_redteam_fixes.*`.

## Headline

| | kWh per person per year |
|---|---|
| Central (whole supply chain, Denmark 2023) | **12,151.4** |
| 5–95 % (20,000 draws, recipes and chain) | 11,507 – 14,024 |
| Median | 12,695 |
| Halves of the run (stability) | 11,510–14,037 and 11,503–14,012 |
| Recipes alone (before the whole-chain step) | 7,738.4 |
| All low choices together / all high together | 10,726.8 / 15,780.0 |
| Blind recalculation (step 8) | 11,885 (−2.2 %) |

Central sits below the median: the bands lean upward (more ways to be higher than lower).

## How the headline moved today

| Step | kWh | Change |
|---|---|---|
| Re-run of 4 Dec | 12,176.8 | |
| Source batches 1–3 and DJ's afternoon rulings | 11,846.0 | −330.8 |
| Red-team fixes (bakery gas net, polyethylene net, aluminium scrap) | 11,831.2 | −14.8 |
| Ruling R3: medical goods bought outside the health industry added to healthcare | **12,151.4** | +320.1 |

Rulings R1 (source swaps), R2 (appliances by recipe, money route as band low) and R4 (car fuel keeps the transport tail) confirm what was already in the model.

## Grid switch (DJ's ruling: re-derived in the model)

| Case | Electricity / district heat factor | kWh |
|---|---|---|
| Fossil plants at 40 % | 2.959 / 1.335 | 14,004.3 |
| Denmark 2023 (headline) | 1.512 / 1.230 | 12,151.4 |
| Wind and sun | 1.076 / 1.198 | 11,588.0 |

## By need

| Need | Central | 5 % | 95 % |
|---|---|---|---|
| Food | 2,755 | 2,275 | 3,306 |
| Transport | 2,594 | 2,372 | 2,983 |
| Healthcare (PROVISIONAL) | 1,855 | 1,649 | 2,643 |
| Home | 1,394 | 1,087 | 1,849 |
| Heat | 1,185 | 1,037 | 1,486 |
| Clothing and bedding | 685 | 504 | 931 |
| Communication | 656 | 583 | 805 |
| Home electricity | 414 | 387 | 503 |
| Hygiene and waste | 398 | 305 | 537 |
| Water | 217 | 167 | 293 |

## Largest lines

| Line | kWh | 5–95 % | Recipe basis |
|---|---|---|---|
| Bus, rail and car fuel (TR_01L) | 1,934.0 | 1,732–2,274 | statistic |
| Healthcare (HC_02) | 1,854.9 | 1,649–2,643 | statistic (whole economy) |
| Home structure (C_01) | 991.5 | 699–1,422 | assumed quantities |
| Food shops (F_25) | 704.5 | 558–838 | statistic 67 % |
| Clothing (T_01) | 626.6 | 451–866 | published |
| Space heat (H_01) | 613.8 | 476–848 | assumed quantities |
| Hot water (H_02) | 482.3 | 451–573 | assumed quantities |
| Telecom network (CM_01) | 334.0 | 266–443 | statistic |
| Bus and rail electricity (TR_01E) | 314.1 | 279–368 | statistic |
| Vehicle making (TR_02) | 303.2 | 253–367 | life-cycle studies |

All 59 lines: `UBE_Floor_lines_2026-12-08.csv`.

## What the recipe energy rests on (7,738 kWh)

Split corrected by red-team W1: published values sourced outside Denmark were counted as Danish statistics before.

| Basis | kWh | Share |
|---|---|---|
| Danish statistic or standard default | 2,667 | 34 % |
| Assumed quantity, share or yield on the way | 2,625 | 34 % |
| Published value | 1,286 | 17 % |
| Published life-cycle study | 529 | 7 % |
| Assumed energy value | 351 | 5 % |
| Carried from model v5 | 280 | 4 % |

18 records marked DERIVED or DATABASE hold an assumed part inside (milling, bread ratio and the like): `review_1208/assumed_inventory_after_redteam_inside_derived.csv`.

## What moves the total most

| Driver | Share of the variance |
|---|---|
| Error of the proportional-tail method itself (one shared draw) | 37 % |
| Food-loss regime | 13 % |
| Energy per unit of output abroad, 2023 vs 2011 | 9 % |
| Home structure (C_01) | 8 % |
| Fit of the health industry's tail | 5 % |
| Share of imported medicines at the world chemicals figure | 5 % |

## Sensitivity (one choice at a time)

| Choice | kWh | Change |
|---|---|---|
| Capital left out everywhere | 10,577.8 | −12.9 % |
| Healthcare with residential care | 13,558.2 | +11.6 % |
| Imports made the Danish way | 10,808.1 | −11.1 % |
| All imported medicines at the world chemicals figure | 13,309.4 | +9.5 % |
| Bus and rail keep sea-freight purchases | 13,011.6 | +7.1 % |
| Healthcare: services only (before R3) | 11,831.2 | −2.6 % |
| Appliances by the money route | 12,075.2 | −0.6 % |
| Other electronics back in the floor | 12,214.8 | +0.5 % |

Full table: `step7/sensitivity.log`, `basket_sensitivity.json`.

## Context: what Danes actually consume (same method, 2023)

All consumption 41,444 kWh a person. The floor is 29 % of it.
