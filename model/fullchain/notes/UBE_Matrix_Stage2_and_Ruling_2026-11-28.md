# UBE matrix model: DJ's ruling on the factor pair, the re-run, and stage 2 (28 Nov 2026, late)

Read after `claude/UBE_Matrix_Stage1_Denmark_2026-11-28.md`. This doc SUPERSEDES that doc's sections "Open with DJ" and "Next", its plant-gate switch table as the default, and the status line and open calls of `claude/UBE_Matrix_Model_Build_Plan_2026-11-28.md`.

Status: **stages 1 and 2 built and solved. Stage 3 (recipes for the 22 largest remaining goods) is next. Nothing pushed, deployed or published. Model v5 untouched.**

## DJ's ruling (chat, 28 Nov)

"1) its own computed pair 2) basket 1% differ is fine, go ahead"

- The matrix carries its OWN computed pair for electricity and district heat, with fuel supply counted (not the agency's series as given, not v5's 1.6).
- A difference of about 1 % on the basket against model v5 is accepted.
- The default of the page switch remains Claude's pick (the statistic's own counting: wind and sun 1 for 1, current 125 % rule). DJ has not objected.

## What changed in the generator (`claude/UBE_Matrix_Stage1_build_stage1.py`)

- Fuel supply is counted in every setting: each burned plant fuel is multiplied by the DS/EN 52000-1 table B.16 default the Danish Energy Agency uses (fossil 1.1, solid biofuel 1.2, liquid biofuel 1.5, biogas 1.4; waste 1.0 is Claude's assumption). The variant `plant_gate` keeps the first report's count without it.
- Healthcare is inside as ONE provisional process `L_HC_02` (stage 2). Quantities per person-year from model v5's input-output construction C for industry 86000 (io_findings_v5.json): electricity 195.9 kWh delivered, district heat 145.4 kWh delivered, fuels burned along the chain 311.6 kWh. The matrix applies its own factors. The chain fuels carry an ASSUMED 10 % for their supply (the fuel mix is not split); v5 counts them at 1.0. Band: v5's low (564.7) to high with residential care (1,684), one shared draw.
- Left as v5 has it: fuel at the pump 1.18 (assumed), shop heat 1.1, COP 3.5, 70/30 heat mix.

## Results (kWh primary per person per year)

| | Model v5 | Matrix default | Difference |
|---|---|---|---|
| 18 metered lines | 3,832.6 | 3,868.9 | +36.3 (+0.9 %) |
| Healthcare, provisional | 782.2 | 817.8 | +35.7 (+4.6 %) |
| Together (61 % of v5's start figure 7,543) | 4,614.8 | 4,686.7 | +72.0 (+1.6 %) |

- Default factors: electricity 1.512 at the socket, district heat 1.230 at the radiator, home heat 0.990, pump fuel 1.18.
- Healthcare's parts in the matrix: fuels 311.6 + 31.2 supply (assumed) + electricity 296.2 + district heat 178.8. Without the assumed supply record: 786.7.
- Line by line against v5: heat lines +10.9 %, electric lines -5.5 %, shops -3.8 %, pump fuel 0.
- Range (100,000 draws, triangular, seed 20260907): 4,678 to 5,763, median 5,170. The central 4,687 sits at the low end because healthcare's upper bound is a wider scope (with residential care), carried from v5. Not like for like with v5's range.

| Switch setting | Electricity | 18 lines | Healthcare | Together |
|---|---|---|---|---|
| Default `base` | 1.512 | 3,868.9 | 817.8 | 4,686.7 |
| `chp200` earlier rule (200 %) | 1.688 | 3,850.8 | 818.8 | 4,669.7 |
| `ambient` heat pumps' ambient heat counted | 1.512 | 4,128.2 | 821.0 | 4,949.2 |
| `sub25` wind, sun, hydro at 2.5 | 2.538 | 4,885.0 | 1,029.6 | 5,914.6 |
| `grid_fossil` all fossil at 40 %, fuel supply x1.1 | 2.959 | 5,302.0 | 1,116.6 | 6,418.5 |
| `grid_renew` all wind and sun | 1.076 | 3,436.8 | 727.8 | 4,164.6 |
| `plant_gate` no fuel supply | 1.417 | 3,661.8 | 746.3 | 4,408.1 |
| Model v5 (triple for the same scope: 5,630.9 / 4,614.8 / 3,937.4) | 1.600 | 3,832.6 | 782.2 | 4,614.8 |

## Checks (all passed)

- v5's factors put into the matrix give 4,614.7791 against v5's 4,614.7791 (healthcare gap 0.0).
- National totals reproduced: plant gate 276,294 TJ; with fuel supply 303,046 TJ (current edition) and 299,477 TJ (earlier edition). v5's pair on the same deliveries: 297,246 TJ.
- Core battery 13 of 13 on the default file.

## Open items (none blocking)

- Fuel at the pump: v5's assumed 1.18 kept. EN 52000-1 defaults would give 1.125 (-64 kWh on public-transport fuel); the project's tomato route doc has a sourced refinery figure of 1.21 (+35 kWh). A call for the conversion sitting.
- Healthcare: fuel mix not split, so its fuel supply is an assumed 10 %; the lopsided range comes from the "with residential care" upper bound.
- Mark-ups stand in for traced fuel chains until stage 3.
- A human check of Energistatistik 2024 pages 21, 23, 25, 27 is still owed.
- The core's `scenario()` gap (cannot switch one tagged source); a fix is a release and needs DJ's word.

## Where DJ reads it

Claude Doc "UBE tool review: the steps", tab "Sitting 2": section "Where it stands" at the top; the first report and its correction are kept below as history.
