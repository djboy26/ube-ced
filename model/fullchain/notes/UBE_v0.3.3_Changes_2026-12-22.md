# Model v0.3.3: clothing, bedding and imported medicines (22 Dec 2026)

Status: DRAFT on branch `claude/project-thread-pkj0jp`. Not merged, tagged or released. DJ adopted the three values on 22 Dec 2026 (03:22 UTC, decision card, "Adopt all three"). Merging and releasing wait for his word. An independent check in a separate session (22 Dec 2026) reproduced every figure here and asked for the wording corrections now made; two changes wait for one final rerun (section 4, first two points).
Evidence, scripts and the tables behind each value: `proposals/2026-12-22_healthcare_clothing/`. No value was fitted to a target.

## 1. Result

| Figure, kWh per person per year | v0.3.2 | v0.3.3 draft | Change |
|---|---|---|---|
| Decent living, central | 11,869.861275 | 11,875.305394 | +5.444 |
| Recipes alone | 7,607.175 | 7,452.485 | −154.690 |
| 5 % / median / 95 %, 20,000 draws | 11,195.7 / 12,215.7 / 13,355.9 | 11,241.8 / 12,264.1 / 13,415.6 | +46.1 / +48.4 / +59.7 |
| Mean ± standard deviation | 12,237.7 ± 652.2 | 12,287.6 ± 663.3 | +49.9 |
| Survival floor, central | 8,620.6 | 8,622.5 | +1.9 |
| Survival floor, 5 to 95 % | 8,094.0 to 9,822.0 | 8,130.0 to 9,887.2 | +36.0 / +65.2 |
| What decent living adds beyond the floor, central | 3,249.2 | 3,252.8 | +3.6 |

| Line | Recipe | Whole chain, central | 5 to 95 % |
|---|---|---|---|
| T_01 clothing | 455.42 → 240.00 | 626.6 → 378.4 (−248.3) | 449 to 866 → 292 to 525 |
| T_02 bedding | 29.27 → 90.00 | 58.2 → 131.5 (+73.3) | 22 to 97 → 93 to 200 |
| HC_02 healthcare | 817.85, unchanged | 1,854.9 → 2,026.7 (+171.7) | 1,545 to 2,314 → 1,692 to 2,582 |
| The other 56 lines together | unchanged | +8.7 | |

The total hardly moves because the three changes nearly cancel. That is a coincidence of three separate corrections. The 56 other lines move a little because every industry that buys imported medicines carries the new figure.

The changes at the ends of the ranges include sampling noise, estimated by the independent check at 8 to 15 kWh: the new medicines band shifts the random numbers of 20 other chain inputs, so the two versions do not share their draws.

## 2. What changed

1. **Clothing (`matrix_dk/stage5_sources_1208.py`).** Making a kilogram of garment takes 60 kWh of primary energy, drawn over 35 to 113.9. It was 113.9, drawn over 57 to 199. Five routes on one boundary give 43.6, 44.4, 61.1, 67.8 and 75.3 kWh per kg (mean 58.5, median 61.1). The old value, from Sandin and others (2019), stays as the top of the band. The quantity stays 4 kg a year.
2. **Bedding (same file; `worldtable/basket_full_chain.py`).** 1.5 kg a year at clothing's 60 kWh per kg, same band. It was 19.5 kWh per kg, a value model v5 marks as having no source. Two consequences:
   - The shops' part of the line stays at the kWh it had (`BEDDING_TRADE_RECIPE_KWH`). It was a margin on the old recipe, and shops use no more energy because the goods took more to make. In this draft that holds for the central value only (section 4).
   - The old recipe counted 12.6 of its 29.3 kWh as Danish grid electricity. The new one is a single figure for goods made abroad, so bedding no longer moves with the Danish grid. The central value is the same either way.
3. **Imported medicines (`worldtable/dk_block.py`, `worldtable/basket_intervals.py`).** `pharma_world_share` is 0.15, drawn over 0 to 0.45, where 0 is the Danish medicine industry's energy per krone and 1 the world chemicals figure. Five readings give 0.115, 0.119, 0.167, 0.174 and 0.436. The first four are variants of one Eurostat table (FIGARO 2023); only 0.436 is separate, so the value rests on two sources. It was held at 0 as a stated convention. This replaces the medicines part of DJ's ruling 2 of 10 Dec 2026; sea freight and food loss stay held conventions.
4. **The switch `pharma_danish` is gone.** With a central value of 0.15 it would have been ignored without a message. Every place that used it now sets `pharma_world_share` itself.
5. **`basket_sensitivity.py`** gains two cases: medicines made the Danish way, and clothing without the capital correction (section 4). The "all low choices" case now has medicines at 0.
6. **`run.sh`, `tools/check_release.py` and `tools/period_scenarios.py`** use `out_1222/` by default.

## 3. Scenarios, central values

| Case | v0.3.2 | v0.3.3 |
|---|---|---|
| Imported medicines as made in Denmark (0) | 11,869.9 | 11,694.5 |
| Imported medicines at the world chemicals figure (1) | 13,026.1 | 12,850.8 |
| Bus and rail keep all sea freight | 12,730 | 12,735.6 |
| Food loss, household only / cascade high | 11,454 / 12,093 | 11,458.8 / 12,098.4 |
| Danish electricity all from fossil plants / all from wind and sun | 13,723.3 / 11,306.3 | 13,701.8 / 11,319.3 |
| All low choices / all high choices | 10,470.1 / 15,496.8 | 10,295.4 / 15,218.2 |
| Home over 50 / 100 / 120 years | 12,151.4 / 11,765.0 / 11,679.2 | 12,157.1 / 11,770.3 / 11,684.4 |

## 4. Open points

- **Capital taken off clothing's recipe, +12.5 kWh if dropped. Found while building this version; not part of what DJ was shown.** Since 4 Dec the model takes 5.2 % off clothing's recipe, because Sandin's background database already counts suppliers' plant and the chain adds it again. Of the five routes now used, none states that it counts capital: China's statistics and the step build carry none, Allwood and others do not say, and the Apparel Impact figure rests on databases that may include some. The correction was weakly based even for Sandin, whose p. 34 says machinery is left out of the foreground models and is "insignificant" where background data include it (passage read by the independent check). The draft keeps it, so its figures are the ones DJ adopted. Without it clothing is 390.8 instead of 378.4 and decent living 11,887.8. Bedding never had the correction. Dropping it risks counting at most 12.5 kWh twice. A full rerun by the independent check without it gives 11,255.4 to 13,428.4 and a floor of 8,143 to 9,901. The independent check also recommends dropping it. DJ decides.
- **Bedding's shop part moves with the recipe in the draws.** It is held at 23 kWh only in the central value. Held in the draws too, bedding would read about 100 to 189 instead of 93 to 200, and the total moves by about 2 kWh. To be corrected in the same rerun as DJ's ruling above.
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
Run twice from the raw inputs on 22 Dec 2026 (EXIOBASE 3.8.2 and the capital-use matrix as in the v0.3.2 note); the second run PASSED against the stored outputs to 1e-9. The proposal scripts reached 11,875.305257 and 11,241.8 to 13,415.3 by patching v0.3.2 from outside. The last-digit differences come from the matrix rounding recipes to 0.01 kWh, and from bedding no longer following the draw of the Danish electricity factor. A second calculation with its own random stream agreed with the proposal within 0.21 %.

## 6. What goes out of date when this is released

- The journal paper (rev4) and its Table S1: central values, ranges, the clothing, bedding and healthcare rows, the medicines convention, the scenarios.
- The white paper: the same, plus the needs table and section 19.
- The site: healthcare and clothing figures, the calculator's data. Rounded for public text, decent living stays at about 11,200 to 13,400 and the floor goes from about 8,100 to 9,800 to about 8,100 to 9,900. If the capital correction is dropped, the lower end of decent living (11,255) rounds to 11,300 instead of 11,200. That step is smaller than the sampling noise.
- The figures table in the project's AGENTS.md and the rules of the text checker.
