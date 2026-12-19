# Model v0.3.2, changes on the branch and the lines left as they are (19 Dec 2026)

Status: DRAFT on branch `claude/project-thread-wfi8aw`. Nothing is merged, tagged, released or published. DJ ruled the reference period of the home on 19 Dec 2026 (13:35 UTC, decision card): 80 years, as drafted. He kept the wider telecom band the same day (13:58 UTC, decision card). Nothing is merged until he says so. An independent check in a separate session (branch and inputs only, not this reasoning) re-ran the model from the raw inputs and got the same figures as section 1; its small corrections to these notes and the README are applied.
Scope: the open lines of brief 027 (items A1 to A5) and the README line on the energy row. No figure was fitted to a target. A line with no source for a change is left as it is and listed as UNVERIFIED.

## 1. Result

The v0.3.1 run was reproduced first from the raw inputs on this machine (EXIOBASE 3.8.2 `IOT_2011_pxp.zip`, MD5 da353441b542bec95f6c29ecabae79e7; `Kbar_exio_v3_8_2_2011_cfc_pxp.mat`, MD5 0fdfe2f4c28a0effbf6d143f94ca79a6; Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, pyyaml 6.0.5). It gave 12,151.355385 kWh, 11,448.7 to 13,687.7 and `check_release.py` PASSED against `out_1210/` to 1e-9. The stored outputs were made with slightly older library versions (numpy 2.5.3, pandas 3.0.5, pyyaml 6.0.3), so the match also shows that the version difference does not move the figures.

| Figure, kWh per person per year | v0.3.1 | v0.3.2 draft | Change |
|---|---|---|---|
| Decent living, central | 12,151.355385 | 11,869.861275 | −281.494 |
| Recipes alone | 7,738.425002 | 7,607.175002 | −131.250 |
| 5 % / median / 95 %, 20,000 draws | 11,448.7 / 12,502.6 / 13,687.7 | 11,195.7 / 12,215.7 / 13,355.9 | −253.1 / −286.9 / −331.9 |
| Mean ± standard deviation | 12,526.1 ± 678.9 | 12,237.7 ± 652.2 | −288.3 |
| Survival floor, central | 8,902.1 | 8,620.6 | −281.5 |
| Survival floor, 5 to 95 % | 8,343.0 to 10,171.1 | 8,094.0 to 9,822.0 | |
| What the decent living adds beyond the floor | 3,249.2 | 3,249.2 | 0 |

Two lines move at the central value, both of them dwelling lines:

| Line | Recipe v0.3.1 → v0.3.2 | Whole chain v0.3.1 → v0.3.2 | 5 to 95 % of the line v0.3.1 → v0.3.2 |
|---|---|---|---|
| C_01 the home's structure and envelope | 462.32 → 328.69 | 991.55 → 704.95 (−286.60) | 698.2 to 1,420.4 → 498.5 to 1,011.1 |
| C_03 envelope extras of the reference dwelling | 30.23 → 32.61 | 64.83 → 69.94 (+5.11) | 33.5 to 95.1 → 36.0 to 102.5 |

Every other line has the same central value to 1e-9 in the 59-line table. The total moves by −281.494, which is the sum of the two rows above. The range was run once with the telecom band off (dwelling change alone): 11,201.1 to 13,349.8, mean 12,233.0, floor 8,100.0 to 9,827.1. Those outputs are not stored; to reproduce them, take out the `band["CM_01"][1]` line of `basket_intervals.py` and re-run. The telecom band adds a further −5.4 at 5 % and +6.1 at 95 %, which is inside the sampling error of a 20,000-draw percentile (about ±10 kWh at this spread). The shared random stream also shifts when one band changes, so lines whose bands did not change show differences of about 1 kWh at their 5 % and 95 %.

The stored outputs of the draft are in `out_1219/`. `UBE_REF=out_1219 bash model/fullchain/run.sh` checks a run against them. On this branch a plain `run.sh` gives 11,869.86 and its default check against `out_1210/` fails, as it should.

## 2. What changed

1. **Reference period of the home, 50 to 80 years (`matrix_dk/stage3_dwelling.py`; ruled 80 years by DJ, section 3).** The matrix stages 3 to 4 were rebuilt at 80 years and stage 5 and the rest re-run. `UBE_DWELLING_PERIOD=<years>` reruns another period; `tools/period_scenarios.py` gives the central figure for other periods in about two minutes. The script's convention text calls the 50 years the BR18 cut-off; the source read for the 50-year cut-off is the Realdania report below, and BR18 itself was not opened.
2. **Telecom network CM_01, upper end of the recipe band (`worldtable/basket_intervals.py`; kept by DJ, section 4).** The central value is unchanged (334.03 kWh whole chain).
3. **README, line 62.** The README named the "Energy Inputs from Nature" row (about 152,700 billion kWh). The code reads "Energy Carrier Net Total" in `capital.py` line 30, `dk_world_link.py` line 11 and `money_test.py` line 43 (about 149,400 billion kWh, energy counted where it is used; the 1 Dec step-2 note lists it under that name). Both rows are loaded by `prep_money.py`. The net total drives the chain; the "Energy Carrier Supply: Total" row is read once, in `dk_world_link.py` line 60, for the energy content of five imported fuels behind their upstream tails. The README now says both. The spectral radius 0.861 belongs to the matrix with capital and was left. Whether the Origin axis of the sovereignty index should use the net total or the nature row is a separate question for that design.
4. **`tools/check_release.py` and `run.sh`** take a stored folder (default `out_1210`), so a v0.3.2 run can be checked against `out_1219`.

## 3. Reference period of the home (lines C_01 and C_03): ruled 80 years by DJ, 19 Dec 2026

The recipe is a stock of Danish material inventories (SBi 2017:08, Bilag 1) with replacements by service life, spread over a reference period. Replacements = ceil(period / life) − 1, so the first build of a long-lived part is charged in full to the period, with no credit for the years it stands after the period.

What the sources say about the period:

| Source | What it says | Grade |
|---|---|---|
| Realdania By & Byg, Life cycle assessment for historic buildings (June 2022), p. 21 or 22 (two readings differ by a page) | An interviewee in the report says the LCAs count a building over 50 years, "you have to make the cutoff somewhere", and buildings are not usually torn down after 50 years. The 50 years is a cut-off convention. | read in the published text, not the full report |
| Birgisdottir and Rasmussen (2019), IOP Conf. Ser.: Earth Environ. Sci. 290, 012039, p. 3 or 4 (two readings differ by a page) | "The recommended reference study period in building LCA in Denmark is from 80 to 120 years depending on building type." | read in the published text |
| SBi 2017:08 (the inventory source of the recipe) | uses 120 years | stated in the model's own script header |
| BUILD note 2025 on demolition 2012 to 2023 (Jensen, Kragh and Jensen) | About 2.2 million m² demolished a year; about 60 % of the demolished area was built after 1960. This note gives no average or median demolition age. | read in the published text |
| Jensen et al. (2022), BUILD/AAU, "Nedrivning af enfamiliehuse" | "Den gennemsnitlige levetid for de nedrevne huse er 85 år": the single-family houses demolished 2010 to 2021 and replaced by a new house were 85 years old on average. Only houses that were torn down, so it is the age at demolition of that group, not the life of the stock. | read by the independent check through a web extraction; not read in full here |

Central whole-chain figures for each choice (C_01 and C_03 together, rule M factor 2.1447). For each period the two dwelling stages were run again and solved with the stage-5 material energies (aluminium 33.91 kWh per kg, polyethylene 18.96), with the recipes rounded to 0.01 kWh as the chain reads them. This reproduces the stored recipes of both the 50-year and the 80-year runs exactly. `tools/period_scenarios.py` makes the table.

| Period | C_01 recipe | C_03 recipe | Decent living, central | Change vs v0.3.1 |
|---|---|---|---|---|
| 50 years (v0.3.0 and v0.3.1) | 462.32 | 30.23 | 12,151.4 | 0 |
| 80 years (this draft, ruled) | 328.69 | 32.61 | 11,869.9 | −281.5 |
| 100 years | 284.24 | 28.16 | 11,765.0 | −386.4 |
| 120 years | 242.51 | 29.88 | 11,679.2 | −472.2 |
| Each material over its own service life, no period | 242.35 | 28.16 | 11,675.1 | −476.2 |

Findings behind the table:
- With each material charged over its own service life the structure's recipe is 242.35 kWh a person; at 120 years it is 242.51. The steady state of the stock sits at the 120-year end of the Danish range.
- 80 years is the low end of the Danish recommended range. Of that range it leaves the most energy in the home: 11,869.9 against 11,679.2 at 120 years.
- The ceiling in the replacement count makes the result jump with the period for parts whose life does not divide it. The C_03 recipe is 30.23 (50 years), 32.61 (80), 28.16 (100) and 29.88 (120). The rise from 50 to 80 comes from this: a 50-year duct counts a second full installation inside 80 years, and 25-year units count four installations in 80 years, 0.05 a year against 0.04. The effect on the total is +5.1 kWh.
- Only the 80-year case has a full 20,000-draw range. A rerun at 100 or 120 years takes about 20 minutes (stage 4 alone is about 19 minutes).
- The v5 band on C_01 (0.602 to 1.739 of the recipe) is a band on the material energy per m², left as it was. The period is a stated choice and is held at its central value in the draws. It is not listed under `conventions` in the interval output, where the three scope choices of 10 Dec are; listing it needs a re-run.

## 4. Telecom network CM_01: wider band kept by DJ, 19 Dec 2026

- Central 30 kWh of operating electricity stays. Two independent routes agree to 1 % (the Danish national energy account, 30.2, and a Swedish operator inventory, 30.0).
- The operators' own European figure is higher. Lundén, Malmodin, Bergmark and Lövehagen (2022), Sustainability 14(5), 2637, ETNO members in Europe 2018, Table 8, overhead included: 28 kWh per mobile subscription and 65 per fixed line. With one fixed line shared by 2.13 persons (assumed) that is 28 + 65 ÷ 2.13 = 58.5 kWh a person, 1.95 times the recipe. The paper's source table reads the same.
- Grade: one source, the operators' own European figures, read in full at Table 8. The sharing of a fixed line by 2.13 persons is ASSUMED (the model's household size).
- The upper bound of the recipe band was 1.383. It is now 1.951. The 5 to 95 % of the whole line moves from 264.6 to 440.2 to 268.3 to 444.8 kWh. The line barely moves because the recipe is 45.4 of its 334 kWh. The other 286.5 kWh is the purchases-and-capital tail counted from household spending on the telecom industry, and the operators' data cannot test it.
- Scenario, not applied to the central value: 58.5 kWh of electricity is 88.5 kWh primary, 43.1 more than the recipe's 45.4. The draws scale the whole recipe part of the line (47.58 kWh, the recipe with the carrier chain on it), so at the new upper bound the line is 47.58 × 1.951 + 286.45 = 379.3, +45.2.
- The operators' European figure covers networks, offices, shops and data centres. Whether it overlaps part of the tail is not settled. UNVERIFIED.
- Danish operator electricity could not be obtained: the TDC NET annual reports give broadband subscriptions (1,086 thousand and 978 thousand in the two reports read) and energy intensity per petabyte but no total electricity or per-subscription figure, the Telia Denmark report redirects to its new owner, and the competition authority's 2024 report has no subscription counts.

## 5. Lines examined and left as they are

| Item | Line | Finding | Scenario, not applied | Grade |
|---|---|---|---|---|
| A1 rubbish | HY_07 214.94 (recipe 49.17, tail 165.07) | The model's own money route gives 285.4 kWh for refuse and wastewater together (household spending on industry 37390 times its purchases and capital per krone). The ratio route gives 288.4 (tails of HY_07 165.07 and W_02 123.34). The two routes agree. The "about 50" of the red team and the blind recalculation is a physical process route (0.532 t × 97.2 kWh per t, 52 kWh) that leaves out the purchases and capital, so it is not like for like with a whole-chain figure. No source for collection or sorting energy per tonne, for incineration heat or electricity per tonne, or for household refuse fees was readable. The split of the one industry between refuse and wastewater follows the recipe energy; a split by household spending (COICOP refuse against sewerage) would not change the sum. That split was not sourced. | HY_07 at its recipe alone: −165.77 (214.94 → 49.17). Same for W_02: −125.14. Both: −290.9 (−2.45 % of 11,869.9) | UNVERIFIED (physical route); the money route is the model's own |
| A2 home life | C_01, C_03 | Changed, section 3. | | see section 3 |
| A3 grain | F_01 271.89 (quantity 90 kg a year) | 90 kg a year is the decent-living quantity of the project taxonomy (80 to 100 kg dry equivalent). The Danish guideline is a different quantity: 90 g of whole grain a day (raised from 75 g in June 2024), counted in raw weight, which is 32.9 kg a year of whole grain only. Danes eat about 82 g of whole grain a day (Kost, Kræft, Helbred 2015 to 2019, reported in a 2024 press release). No Danish guideline for total grain was found. The quantity is not contradicted and is not changed. The model takes 77.7 % of the grain as eaten in bread and 0.65 kg of flour per kg of bread (ASSUMED), so 1.195 kg of bread per kg of the grain mix carries the bakery energy. Whether the grain quantity and the bread share are consistent with measured intake was not checked against a source. | Each 10 kg a year less grain: −30.2 kWh | the quantity is normative; intake side UNVERIFIED |
| A4 telecom | CM_01 | Changed (band only), section 4. | | |
| A5 cold storage | A_03 91.01 (57.38 kWh a person of electricity; band 1.0 to 1.481) | The band is one-sided: low = central. Central is 122.2 kWh a household a year from Millward-Hopkins et al. (2020) Table 2 over 2.13 persons; the high end is the European Commission's 181 kWh for the average fridge-freezer sold in 2020 over 2.13 persons (84.98). No source was found for a lower value. A Danish consumer-advice site (Bolius, method not stated; the page date read as 6 Feb 2024 in one fetch and 16 Nov 2023 in another) gives 232 kWh a year for a "Kølefryseskab 200/100 liter", one combined fridge-freezer, under five years old, and 313 over five years. | A_03 at 232 kWh a household: whole chain 91.01 → 172.7 (+81.7) | Bolius UNVERIFIED; band unchanged |
| A5 router | CM_02 45.99 (band 1.0 to 1.797) | One-sided. Central 29 kWh a person. High is 111 kWh a year for a Swedish home (Malmodin and colleagues, Ericsson, 2023) over 2.13 persons (52.1). No router wattage was readable from the EU label pages. No source for a lower value. | | UNVERIFIED low side; band unchanged |

## 6. What this run does not show

Source of the figures in sections 1 and 3: `out_1219/` (this draft) and `out_1210/` (v0.3.1), the dwelling-only range in section 1 from a second interval run with the telecom line switched off (not stored), and the period table from `tools/period_scenarios.py`.


- That the 80-year choice is the right central value. It is a convention inside a sourced range, ruled by DJ on 19 Dec 2026.
- That the telecom tail (286.5 kWh), the waste and wastewater tail (288.4 kWh) or provisional healthcare (1,855 kWh) are right. They are counts from household spending and the world table cannot test them.
- Ranges for periods other than 80 years.
- The sovereignty-index design: a separate piece of work, not touched.

## 7. Reproduction

```
bash model/fullchain/run.sh <out folder>                       # on main (v0.3.1 matrix stages): gives 12,151.355385; on this branch it gives 11,869.86
# v0.3.2 matrix stages 3 to 4 are rebuilt in matrix_dk/stage3 (about 20 minutes, 19 of them in stage 4), then:
cp model/fullchain/matrix_dk/stage3/system_full.yaml model/fullchain/matrix_dk/stage3/system_full_stage4.yaml   # stage 5 starts again from this copy
UBE_REF=out_1219 bash model/fullchain/run.sh <out folder>      # 2 min 44 s after the inputs; CHECK PASSED against out_1219
python3 model/fullchain/tools/period_scenarios.py              # period table of section 3, about 2 minutes
```
The stage-5 script keeps the first stage-4 copy it finds and always starts from it, so a rebuilt stage 4 needs that copy replaced, as in the second line above. Without it, stage 5 starts from the old 50-year file.

## 8. What goes out of date if this is merged

- The Home need: 1,393.7 → 1,112.2 kWh whole chain (table of needs in `model/fullchain/README.md`).
- Every table and figure that quotes 12,151 or 11,449 to 13,688: the README tables, the default of `run.sh`'s check (`UBE_REF`), the AGENTS.md table in the project files, the site pages, and any paper or white-paper text that quotes them.
- `matrix_dk/stage3/basket_breakdown.md` already shows the old "Home: structure 466" (it was not regenerated before this change either).
