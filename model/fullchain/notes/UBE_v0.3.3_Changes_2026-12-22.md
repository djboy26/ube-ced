# Model v0.3.3: clothing, bedding and imported medicines (22 Dec 2026)

Status: adopted by DJ on 22 Dec 2026, in two rulings: the three values (03:22 UTC, decision card, "Adopt all three") and dropping the old capital correction on clothing (03:51 UTC, decision card, "Drop the correction"). An independent check in a separate session on the same day reproduced every model result of the first draft (commit 374fa2c: 11,875.3, 11,241.8 to 13,415.6) and of this version (commit 3f815be) from the raw inputs, and passed this version. Not checked there: matrix stages 1 to 4, which this version does not touch, and the source passages named in section 4.
Evidence, scripts and the tables behind each value: `proposals/2026-12-22_healthcare_clothing/`. No value was fitted to a target.
The comparison with what Danes use now was corrected later the same day: `UBE_v0.3.3_Paper_Review_Fixes_2026-12-22.md`.

## 1. Result

| Figure, kWh per person per year | v0.3.2 | v0.3.3 | Change |
|---|---|---|---|
| Decent living, central | 11,869.861275 | 11,887.775630 | +17.914 |
| Recipes alone | 7,607.175 | 7,452.485 | −154.690 |
| 5 % / median / 95 %, 20,000 draws | 11,195.7 / 12,215.7 / 13,355.9 | 11,255.2 / 12,275.3 / 13,425.9 | +59.5 / +59.6 / +70.0 |
| Mean ± standard deviation | 12,237.7 ± 652.2 | 12,300.4 ± 663.2 | +62.7 |
| Survival floor, central | 8,620.6 | 8,635.0 | +14.4 |
| Survival floor, 5 to 95 % | 8,094.0 to 9,822.0 | 8,140.7 to 9,900.5 | +46.7 / +78.5 |
| What decent living adds beyond the floor, central | 3,249.2 | 3,252.8 | +3.6 |

| Line | Recipe | Whole chain, central | 5 to 95 % |
|---|---|---|---|
| T_01 clothing | 455.42 → 240.00 | 626.6 → 390.8 (−235.8) | 449 to 866 → 303 to 545 |
| T_02 bedding | 29.27 → 90.00 | 58.2 → 131.5 (+73.3) | 22 to 97 → 99 to 188 |
| HC_02 healthcare | 817.85, unchanged | 1,854.9 → 2,026.7 (+171.7) | 1,545 to 2,314 → 1,692 to 2,582 |
| The other 56 lines together | unchanged | +8.7 | |

The total hardly moves because the three changes nearly cancel. That is a coincidence of three separate corrections. The 56 other lines move a little because every industry that buys imported medicines carries the new figure.

The changes at the ends of the ranges include sampling noise, estimated by the independent check at 8 to 15 kWh: the new medicines band shifts the random numbers of 20 other chain inputs, so the two versions do not share their draws.

## 2. What changed

1. **Clothing (`matrix_dk/stage5_sources_1208.py`).** Making a kilogram of garment takes 60 kWh of primary energy, drawn over 35 to 113.9. It was 113.9, drawn over 57 to 199. Five routes on one boundary give 43.6, 44.4, 61.1, 67.8 and 75.3 kWh per kg (mean 58.5, median 61.1). The old value, from Sandin and others (2019), stays as the top of the band. The quantity stays 4 kg a year. The 5.2 % that the model took off clothing's recipe since 4 Dec, for suppliers' plant the Sandin source was thought to include, is dropped (DJ's ruling, 22 Dec 2026): none of the five routes states that it counts capital. China's statistics and the step build carry none, Allwood and others do not say, and the Apparel Impact figure rests on databases that may include some. The correction was weakly based even for Sandin, whose p. 34 says machinery is left out of the foreground models and is "insignificant" where background data include it (passage read by the independent check). Effect: +12.5 kWh, which is also the most that could now be counted twice.
2. **Bedding (same file; `worldtable/basket_full_chain.py`).** 1.5 kg a year at clothing's 60 kWh per kg, same band. It was 19.5 kWh per kg, a value model v5 marks as having no source. Two consequences:
   - The shops' part of the line stays at the kWh it had (`BEDDING_TRADE_RECIPE_KWH`). It was a margin on the old recipe, and shops use no more energy because the goods took more to make. It is 23 kWh in the central value. In the draws it moves with the trade margin and the goods ratio, and no longer with the recipe.
   - The old recipe counted 12.6 of its 29.3 kWh as Danish grid electricity. The new one is a single figure for goods made abroad, so bedding no longer moves with the Danish grid. The central value is the same either way.
3. **Imported medicines (`worldtable/dk_block.py`, `worldtable/basket_intervals.py`).** `pharma_world_share` is 0.15, drawn over 0 to 0.45, where 0 is the Danish medicine industry's energy per krone and 1 the world chemicals figure. Five readings give 0.115, 0.119, 0.167, 0.174 and 0.436. The first four are variants of one Eurostat table (FIGARO 2023); only 0.436 is separate, so the value rests on two sources. It was held at 0 as a stated convention. This replaces the medicines part of DJ's ruling 2 of 10 Dec 2026; sea freight and food loss stay held conventions.
4. **The switch `pharma_danish` is gone.** With a central value of 0.15 it would have been ignored without a message. Every place that used it now sets `pharma_world_share` itself.
5. **`basket_sensitivity.py`** gains two cases: medicines made the Danish way, and clothing with the old capital correction (11,875.3). The "all low choices" case now has medicines at 0.
6. **`run.sh`, `tools/check_release.py` and `tools/period_scenarios.py`** use `out_1222/` by default.

## 3. Scenarios, central values

| Case | v0.3.2 | v0.3.3 |
|---|---|---|
| Imported medicines as made in Denmark (0) | 11,869.9 | 11,707.0 |
| Imported medicines at the world chemicals figure (1) | 13,026.1 | 12,863.4 |
| Bus and rail keep all sea freight | 12,730 | 12,748.0 |
| Food loss, household only / cascade high | 11,454 / 12,093 | 11,471.3 / 12,110.9 |
| Danish electricity all from fossil plants / all from wind and sun | 13,723.3 / 11,306.3 | 13,714.1 / 11,331.8 |
| All low choices / all high choices | 10,470.1 / 15,496.8 | 10,308.6 / 15,234.9 |
| Home over 50 / 100 / 120 years | 12,151.4 / 11,765.0 / 11,679.2 | 12,169.6 / 11,782.8 / 11,696.9 |

## 4. Open points

- Sandin's figure is about 1.5 times a step build from the same group. The process behind the gap is unresolved. The report's text was read to about p. 66 by the independent check only (https://web-test.research.chalmers.se/publication/514322/file/514322_Fulltext.pdf); its 6,000 MJ a person and 69.1 % in production were not reached there.
- The five clothing routes are not fully independent of each other. China's fibre volume is derived. Zamani 2014, table 1, was refused to the independent check, so the step build's inputs have been read once only.
- Eurostat's world table gives 28.6 to 34.6 kWh per kg for Danish clothing purchases, about half of 60. It leaves out capital and the energy held in polymers, and prices blur the kilograms, so it is shown beside the five routes and not among them.
- The Apparel Impact route turns CO2e into CO2 with a factor of 1.20 (1.10 to 1.30), ASSUMED. It removes cutting loss only, so it probably reads a little low.
- Bedding's 1.5 kg a year has no source, and clothing's energy per kg is ASSUMED to hold for bed textiles.
- Clothing and bedding are drawn independently, though they share one source. Drawn together, the range would be slightly wider.
- The top of the medicines band rests on one study of emissions, applied to energy (ASSUMED equal), known here from its abstract.
- Energy outside Europe in the Eurostat route is estimated from CO2.
- Capital goods in healthcare were not tested. Healthcare stays PROVISIONAL.

## 5. Reproduction

```
bash model/fullchain/run.sh <out folder>                    # about 2 minutes; CHECK PASSED against out_1222/
python3 model/fullchain/tools/period_scenarios.py           # about 2 minutes
python3 -m pytest tests/test_fullchain.py
```
Run twice from the raw inputs on 22 Dec 2026 (EXIOBASE 3.8.2 and the capital-use matrix as in the v0.3.2 note); the second run PASSED against the stored outputs to 1e-9. The first draft gave 11,875.305394 and 11,241.8 to 13,415.6, also run twice; the proposal scripts had reached 11,875.305257 and 11,241.8 to 13,415.3 by patching v0.3.2 from outside. The last-digit differences come from the matrix rounding recipes to 0.01 kWh, and from bedding no longer following the draw of the Danish electricity factor. A second calculation with its own random stream agreed with the proposal within 0.21 %.

## 6. What goes out of date when this is released

- The journal paper (rev4) and its Table S1: central values, ranges, the clothing, bedding and healthcare rows, the medicines convention, the scenarios.
- The white paper: the same, plus the needs table and section 19.
- The site: healthcare and clothing figures, the calculator's data. Rounded for public text, decent living goes from about 11,200 to 13,400 to about 11,300 to 13,400 and the floor goes from about 8,100 to 9,800 to about 8,100 to 9,900. The new lower end (11,255) lies 5 kWh above the rounding line, less than its own sampling error of about 8 kWh (bootstrap; the two halves of the run give 11,273 and 11,235). The step from 11,200 to 11,300 is rounding and not a finding.
- The figures table in the project's AGENTS.md and the rules of the text checker.
