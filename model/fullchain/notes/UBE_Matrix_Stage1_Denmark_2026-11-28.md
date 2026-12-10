# UBE matrix model, stage 1: Denmark's energy system (built 28 Nov 2026, corrected the same day)

Read with `claude/UBE_Matrix_Model_Build_Plan_2026-11-28.md` (the four stages) and `claude/UBE_Tool_Review_Steps_2026-11-28.md` (the review steps). The live write-up for DJ is the "Sitting 2" tab of the Claude Doc "UBE tool review: the steps" (https://claude.ai/artifact/2LdgRieHBJkNduXdXJMxso).

Nothing was pushed, deployed or published. Model v5 is untouched (frozen). The public repo clone was not modified.

## CORRECTION (read first)

Claude's first report of this stage said model v5's factor pair (electricity 1.6, district heat 1.08) counted some fuel twice, "7.6 % too much", and recommended replacing 1.6 by a "measured" 1.42. **That was wrong.** It compared v5's factors, which include the energy to produce and deliver plant fuels, with a plant-gate count that leaves it out. Found when DJ asked where 1.6 comes from. Where the build plan doc still words the open call as "1.42 and 1.08 or 1.6", this doc supersedes it.

### Where "Denmark 2023 = 1.6" comes from

- Source: Energistyrelsen, "Bilag 6: 2050-maal" (3 Nov 2025, https://ens.dk/media/7595/download), an annex to Denmark's draft National Building Renovation Plan (8 Dec 2025, table 13: electricity 1.60 = 0.04 non-renewable + 1.55 renewable; district heat 1.05 = 0.19 + 0.86).
- The series (table 2 of the annex): electricity 1.68 (2020), **1.60 (2025)**, 1.36 (2030), 1.20 (2035) ... 1.11 (2050); district heat 1.12 (2020), 1.05 (2025), 0.87 (2030) ... So 1.6 is the 2025 value; 2023 by straight-line interpolation is 1.632. District heat at 2023 is 1.078, the project's 1.08.
- What the agency counts: the actual Danish energy system of each year, grid losses included, plus the "indirect energy costs" of producing and delivering fuels by the DS/EN 52000-1 table B.16 defaults: fossil fuels 1.1, solid biofuel 1.2, liquid biofuel 1.5, biogas 1.4. The annex does not state the combined-heat-and-power split, how wind and sun are counted, or how imports are treated.
- Not regulatory: the building code (BR18) uses electricity 1.9 and district heat 0.85. The plan says table 13 "does not reflect politically decided values".
- In the project: recorded in the first phase as "Danish-2023, 1.6 (Energistyrelsen)"; the Wave 1 audit found it is the 2025 value; DJ kept the value LOCKED as policy baseline with the citation corrected (Sourcing Register C-5 and D-3; LOCKED_FACTS). District heat 1.08 was adopted in CED Framework Spec v3 from the same series, read at 2023, so that the pair sits on one method.
- Known mismatch that remains: electricity uses the 2025 reading (1.60), district heat the 2023 reading (1.08). On one year the pair would be 1.63 and 1.08; the 18 lines would be 3,861 instead of 3,833 (+0.7 %).

### Like-for-like result (fuel supply counted)

| Case | Electricity at socket | District heat at radiator | 18 metered lines, kWh/person/yr | Denmark 2023 total, PJ |
|---|---|---|---|---|
| Model v5 | 1.600 | 1.080 | 3,832.6 | 297.2 |
| Agency series read at 2023 | 1.632 | 1.078 | 3,860.9 | 300.7 |
| Matrix `chain`: current statistic (125 % rule) + EN 52000-1 mark-ups | 1.512 | 1.230 | 3,868.9 | 303.0 |
| Matrix `chain200`: earlier edition (200 % rule) + mark-ups | 1.688 | 0.999 | 3,850.8 | 299.5 |
| Matrix `base`: plant gate, no fuel supply (first report) | 1.417 | 1.079 | 3,661.8 | 276.3 |

- On one boundary the matrix and v5 agree within 1 % on the basket (v5 is 0.5 to 0.9 % lower) and within about 2 % on the national total.
- The 171 kWh "gap" of the first report was the fuel supply energy, not an error in v5.
- Per line the splitting rule still matters: with mark-ups, heat lines are +10.9 % against v5 on the 125 % rule and -5.5 % on the 200 % rule; electric lines -5.5 % and +5.5 %. The totals differ by 18 kWh (0.5 %). Relevant for a custom basket that is heat-heavy or electricity-heavy.
- Mark-ups are standard defaults, not traced chains; waste is left at 1.0 (Claude's assumption; the table has no waste row). Tracing each fuel's chain is stage 3.

## DJ's rulings that started this (chat, 28 Nov, evening)

"1, GO matrix 2- A+ custom (open to user input) 3- A , 4)- A 5) -B"

| # | Ruling |
|---|---|
| 1 | Build the matrix model, stage 1 first |
| 2 | Worked baskets on the page: the four proposed (average resident; adult living alone; family of four, per person; Danish habits) PLUS a custom basket open to the visitor's own input |
| 3 | Lighting, laundry and clothing move to their published values (at review step 3; about 150 kWh less together) |
| 4 | Each of the 13 single-sum lines gets a unit a visitor can change; healthcare and upkeep stay sums behind a tick |
| 5 | Conventions become a SWITCH ON THE PAGE; the visitor picks |

The steps doc's route row ("launch on v5, rebuild after") is superseded: the route is matrix first.

## What was built

- Generator `claude/UBE_Matrix_Stage1_build_stage1.py` (includes the `chain` variants): one system YAML per convention set for the core (`ube_ced` v0.2.0). Solver script `claude/UBE_Matrix_Stage1_analyse_stage1.py`. Run: `pip install -e ".[test]"` in a clone of djboy26/ube-ced, then `python3 build_stage1.py <repo>/model/wave4/ube_model_v5 stage1 && python3 analyse_stage1.py <same> stage1`.
- 25 processes, 43 coefficient records, 27 external-energy records in the plant-gate file. Processes: PersonYear, Electricity, DistrictHeat, HeatPumpHeat, HomeHeat, PumpFuel, ShopHeat, and one per basket line.
- Loops: grid losses (0.0705), pipe losses (0.2000), electricity used to make district heat (0.0582 kWh per kWh_th).
- Quantities of the 18 metered lines are v5's, unchanged. Shares that must add to one (70/30 heat mix, fuel blend) are held fixed.
- Core facts learned: a record's `source` must be a mapping (citation, year, locator, accessed); coefficient unit must be "<input unit>/<output unit>"; correlation group keys are "Input->Output"; `scenario()` keys external overrides by process only, so it cannot change one tagged source of a process with several external records (its docstring says it can). Worked round with one generated file per setting. A core fix is a new release and needs DJ's word.

## Data (Energistyrelsen, Energistatistik 2024, 2023 column, TJ; https://ens.dk/media/7426/download)

| Table | Values used |
|---|---|
| Electricity balance (Tabel 4, p. 21) | gross 122,648; own use 3,020; net 119,629; net import 11,280; supply 130,909; used in conversion 7,735; distribution losses 9,229; energy sector 4,278; final 109,667 |
| Fuel for electricity (Tabel 5, p. 23), 125 % rule | total 161,195: coal 17,700; gas 3,602; oil 2,185; waste non-bio 8,816; biomass 40,526; biogas 2,958; bionaturgas 2,205; wind 69,963; solar 13,169; hydro 71 |
| District heat balance (Tabel 7, p. 25) | gross 133,488; net 132,921; supply 133,035; distribution loss 26,607; final 106,420 |
| Fuel for district heat (Tabel 8, p. 27), 125 % rule | total 113,865: oil 1,274; gas 6,251; coal 6,655; electricity 7,735; waste non-bio 13,488; straw 12,381; wood 45,936; bio-oil 159; bio waste 9,767; biogas 1,389; bionaturgas 3,826; solar 2,623; geothermal 70; ambient heat 2,309 |

- Energistyrelsen moved from the 200 % to the 125 % heat rule from Energistatistik 2024 on, revising 2022 and 2023 (note of 11 Dec 2025, https://ens.dk/media/7427/download). The earlier edition (Energistatistik 2023) is kept as the 200 % variants; its district-heat fuel table lists electricity as 1,607 TJ, which leaves out electric boilers.
- LOCKED_FACTS' "0.62 plant-gate / 0.78 delivered" heat values are old-rule and rest on that incomplete row.
- The statistic's numbers were read from the PDFs by an automated reader. Four table totals add up. A human check of pages 21, 23, 25, 27 is owed.

## Plant-gate settings (for the page switch; add fuel supply before use)

| Variant | Electricity | District heat | Home heat | 18 lines |
|---|---|---|---|---|
| `base` (125 % rule, wind and sun 1 for 1) | 1.4174 | 1.0794 | 0.8771 | 3,661.83 |
| `chp200` (200 % rule) | 1.5674 | 0.8769 | 0.7482 | 3,641.59 |
| `sub25` (wind, sun, hydro at 2.5) | 2.4431 | 1.1540 | 1.0172 | 4,677.93 |
| `ambient` (heat pumps' ambient heat counted) | 1.4174 | 1.1011 | 1.1066 | 3,921.11 |
| `grid_fossil` (all fossil at 40 %, at the plant) | 2.6896 | 1.1720 | 1.0509 | 4,922.11 |
| `grid_renew` (all wind and sun, at the plant) | 1.0758 | 1.0546 | 0.8304 | 3,323.42 |

The switch settings have not yet been re-run with fuel supply counted; only `chain` and `chain200` have.

## Checks (all passed)

- v5's factors put into the matrix give 3,832.6252 against v5's 3,832.6252.
- Each edition's plant-gate system reproduces that edition's national total: 276,294 TJ and 272,635 TJ.
- Core battery 13 of 13. Inversion against tier series: gap 6e-11.

## Findings that stand

- Grid losses 7.05 %: an all-wind-and-sun grid costs 1.076 at the socket, where v5's renewable column uses 1.000 (v5's notes already flag 1.0 as no physical floor).
- The agency's rule change, and the stale old-rule heat values in LOCKED_FACTS.
- 1.6 is a 2025 reading paired with a 2023 heat reading (already known in the project; worth +0.7 % on the 18 lines).
- The combined-heat-and-power rule moves single lines by up to 11 % and the basket by 0.5 %.
- Still assumed (carried from v5): pump-fuel upstream 0.18; COP 3.5; 70/30 heat mix; shop heat 1.1; 60 % electric in shops; biofuel 6.3 % by energy.
- Not inside yet: traced fuel chains (mark-ups stand in); capital goods; imports traced abroad (8.6 % of supply, counted 1 for 1); energy-sector electricity.

Withdrawn: "v5's pair is not on one rule / 7.6 % too much"; the indication "start figure about 7,251 (-3.9 %)"; the A/B call between 1.42 and 1.6.

## Open with DJ (small)

- Which pair the matrix carries: its own computed pair with fuel supply counted (1.51 and 1.23 on the current rule; Claude's pick, since every fuel stays visible and the switch works on real records) or the agency's series as given (1.63 and 1.08 at 2023). The basket differs by under 1 % either way. Not blocking.
- Default position of the page switch (Claude: the statistic's own counting).

## For the page (rulings 2 and 5)

Each of the 18 lines is a quantity times one of four intensities (electricity, home heat, pump fuel, shop heat). The page needs four numbers per switch setting; a custom basket needs no solver in the browser.

## Next

Re-run the switch settings with fuel supply counted. Then stage 2: healthcare from the national input-output tables as one provisional process.
