# Model v0.3.3: corrections from the paper review (22 Dec 2026)

Status: a proposed second part of v0.3.3, not released. The panel review of the journal paper (rev5) raised seven points on the model. Each was checked against the code before anything was changed. **No figure of the basket moves:** decent living stays 11,887.8 kWh a person a year (11,255 to 13,426) and the survival floor 8,635.0 (8,141 to 9,900). What changes is the figure it is compared with, and what is reported beside the range.

## 1. What Danes use now was too high: household energy was counted twice

The comparator (paper eq. A.5) adds the energy households receive, times a primary factor that already holds the carrier's supply, to the whole chain of everything households buy. Their payments for power, district heat, gas and motor fuel (products 19000 and 35000) were still in the second part, and so were the other purchases of heat and fuel for the home. Industries' payments for the same carriers were left out correctly.

| kWh per person, 2023 | Before | After |
|---|---:|---:|
| Household energy, whole chain | 13,508 | 13,508 |
| Household purchases | 20,854 | 19,656 |
| Non-profits | 430 | 430 |
| Government, individual and collective | 6,939 | 6,939 |
| **All consumption** | **41,731** | **40,534** |

| Left out now | kWh | Ground |
|---|---:|---|
| Energy carriers (19000, 35000) | 1,072.0 | the model's own rule for industries |
| Firewood, pellets, straw bought as home energy | 72.5 | their heat is in the household fuel account |
| What the waste industry (37390) sells as home energy | 52.9 | INFERRED: heat and power from waste plants |
| **Together** | **1,197.3** | 2.9 % of the old figure |

- The reviewer was right. The third row was found by the independent check. The spending group is "electricity, gas and other fuels" (0450). Refuse collection is group 0440, which holds 15,210 million DKK from the same industry. No source that was opened states what the 2,051 million DKK in 0450 are; Statistics Denmark's detailed supply table would settle it. Kept in, the total would be 40,587.
- Second way, for the part that was wrong. The supply chain of household energy is 1,041 kWh by the primary factors and 1,197 by the money paid. They agree in size and differ by 13 %. The money route's total is 40,690, but everything else in the two totals is the same number, so their closeness tests little.
- The same correction on released v0.3.2 takes its 41,444 to 40,248.
- Kept in: the margins of shops, wholesalers and hauliers on energy. No primary factor holds them.
- Two small leftovers, not changed. Pump fuel is counted at the block's 1.114, the basket's own is 1.144 (about +96 kWh). The gas network's own chain is not charged (about +32). Together they would take the central figure from 29.3 to 29.2 %.

Code: `worldtable/comparator.py`, used by `basket_sensitivity.py`, `basket_intervals.py` and `basket_scenarios.py`.

## 2. The basket as a part of what Danes use now

The paper divides the basket's range by one fixed Danish figure. Both contain the same uncertain inputs, so the comparator is now computed in every draw.

| 5 to 95 % | Decent living | Survival floor |
|---|---|---|
| Central | 29.3 % | 21.3 % |
| Danish figure held at its central value | 27.8 to 33.1 % | 20.1 to 24.4 % |
| **Both from the same draw** | **27.5 to 32.7 %** | **19.9 to 24.1 %** |
| Both drawn, recipe errors linked by evidence status | 26.4 to 33.9 % | |

- The released text says 27 to 32 %. Print 27.5 to 32.7 %. The lower end (27.55) is too close to a rounding line for whole numbers: with the two leftovers of section 1 it would be about 27.46.
- The shared method error of ±25 % belongs to the basket's rules for unlisted purchases, so it reaches the basket only. Danish consumption is also partly counted from money. The independent check let the error reach 25, 50 or 100 % of that part and got 28.0 to 32.2, 28.2 to 31.9 and 27.9 to 32.5 %, so the printed range is slightly wide.
- Danish consumption itself runs from 38,073 to 44,059 kWh (median 40,892). Its correlation with the basket is 0.45.

## 3. How much the range rests on two assumptions

20,000 draws, the same random numbers in every row (`intervals/interval_variants.csv`). The headline does not change.

| Shared method error | Recipe errors | Decent living, 5 to 95 % |
|---|---|---|
| 0 | independent | 11,514 to 13,119 |
| **±25 %** | **independent (headline)** | **11,255 to 13,426** |
| ±50 % | independent | 10,674 to 14,012 |
| ±25 % | linked within each evidence status | 10,808 to 13,900 |
| ±50 % | linked within each evidence status | 10,356 to 14,337 |
| ±25 % | all linked, a bound | 10,082 to 14,861 |

The ±25 % is a judgement, and so is independence. Linking the errors of recipes with the same evidence status widens the range by 42 %; the independent check got 10,797 to 13,869 with its own method. So 11,255 to 13,426 is the model's 5 to 95 % range with the errors of separate lines treated as independent. It is not a 90 % confidence statement about the true value. Two lines with the same evidence grade need not share a source, so the linked case is a stress test to print beside the headline.

## 4. Scenarios: other contents, other technology

Central values, everything else as published (`basket/basket_scenarios.csv`). Base: 11,888 kWh, 29.3 % of the 40,534 that Danes use now.

| Case | Decent living | Change | Share |
|---|---:|---:|---:|
| Travel of 8,540 km instead of 5,000 | 13,695 | +1,808 | 33.8 % |
| 5,000 km the way Danes travel, 81 % by car | 12,162 to 13,023 | +274 to +1,135 | 30.0 to 32.1 % |
| Education added, all that Denmark provides | 13,353 | +1,465 | 32.9 % |
| Residential care added | 13,311 | +1,423 | 32.8 % |
| Healthcare at half of what Denmark provides | 10,874 | −1,013 | 26.8 % |
| Home of 15.39 m² instead of 19.54 | 11,558 | −330 | 28.5 % |
| Home electricity and cooking as Danes use them now | 13,517 | +1,630 | 33.3 % |
| Hot water as now | 13,818 | +1,930 | 34.1 % |
| Space heating as now | 16,234 | +4,346 | 40.0 % |
| All home energy as now | 19,793 | +7,905 | 48.8 % |
| Electric buses, trains and cars, 2023 electricity | 11,197 | −690 | 27.6 % |
| Electricity from wind and sun, vehicles as now | 11,332 | −556 | 29.1 % |
| Both | 10,464 | −1,424 | 26.9 % |
| Buses at 7.5 passengers instead of 11.1 | 12,548 | +660 | 31.0 % |
| Buses and trains 1.64 times as full | 11,125 | −762 | 27.4 % |

- Healthcare is provisional in every row.
- These are choices, so they stand beside the range and not inside it.
- Homes as they are: Eurostat `nrg_d_hhq`, Denmark 2023, final energy of households by purpose, stored in `worldtable/data/`.
- In the two rows with wind and sun, what Danes use now is put on the same electricity and heat (38,913 kWh). Danes' own vehicles are not made electric in any row.
- Car travel has two readings because the model has no line for the upkeep of private cars. If the upkeep already in the basket's 750 km by car is taken out as well, the low reading is 12,122 (independent check).
- The electric case takes the electricity figure of the project's working paper (541 kWh). It leaves out the extra energy of making batteries.
- 1.64 is the basket's 4,000 km of public transport for everyone over what Danish buses and trains carried in 2023.

## 5. Where the travel lines come from

The working paper behind TR_01L (1,163.8 kWh of fuel) and TR_01E (136.7 kWh of electricity) is not in this repository, so a reader could not trace them. `worldtable/transport_trace.py` rebuilds both from the two travel patterns stored in `parameters_denmark_v5.json` and Statistics Denmark's traffic tables. It is a reconstruction, not the original paper.

| | Rebuilt | Outside figure |
|---|---|---|
| Diesel bus | 37.6 litres per 100 km | 38 (33 to 45), the blind check of 8 Dec |
| Car | 2.25 MJ of fuel per km, biofuel included | 2.09 MJ of fossil fuel, from 154 g CO2 per km (COWI for DSB, 2023) |
| Rail, electric part | 40 % (from the line's own note) | 38 %, DSB annual report 2023 |

## 6. Where the paper's appendix and the code differ

The code is as intended in each case and the paper's text needs the addition. Effects are cases in `basket/basket_sensitivity.json`, each with the convention set the other way, kWh per person.

| In the code | Set the other way | Basket | Danes now |
|---|---|---:|---:|
| Non-food goods take the world table's ratio for every step; the Danish ratio is for food only | | | |
| τ, the energy supply industry's own chain per kWh sold, is spread over electricity (exports included), district heat and gas, 327.7 PJ, and charged on electricity and heat only | | | |
| Freight on imported goods is half by land, half by sea (ASSUMED) | all land / all sea | −75.3 / +77.4 | −769 / +769 |
| Imported water, waste and construction services carry no freight | they do | +7.0 | +41.6 |
| Imports of mining products (06090) are left out of industries' purchases | kept, energy industries excepted | +2.0 | +36.1 |
| τ leaves out transport bought to bring fuel to the plants | kept | +15.6 | +54.2 |
| τ leaves out 3,969 million DKK of capital goods the industry makes itself | kept | +6.5 | +22.6 |
| Shops that sell no food use less energy than the retail average | average | +21.2 | 0 |
| Bus and rail fuel is put on the industries' fuel factor before the supply chain is added | not | +13.8 | 0 |
| Land transport's purchases leave out sea freight, and the vehicles, which have their own line | sea freight kept | +860 | 0 |
| Bedding's shop energy keeps the kWh it had in v0.3.2 | | | |

An earlier draft of this note gave +1.8 and +34 for the mining products. They came from a side calculation that was not stored; +2.0 and +36.1 are the figures.

## 7. Tests

`tests/test_fullchain_run.py` copies the scripts to an empty folder and runs the whole chain from the stored Danish block: basket, sensitivity, scenarios, and 2,000 draws twice. The results must equal `out_1222/` to 1e-9, and the draws must agree with the stored range within four standard errors. Other tests put the multipliers back into their own equation, sum the chain step by step as a second solution, check the comparator on a case worked by hand, and check that household payments for energy no longer move it. The block's inputs are stored in `worldtable/dk_stored/` (412 KB), so the tests need no download; `run.sh` rebuilds them from the raw files and compares.

## 8. Places that carry the old comparison

Old: 41,444 kWh and 27 to 32 % (v0.3.2), 41,731 (v0.3.3's first draft). New: 40,534 kWh and 27.5 to 32.7 %. Each changes only when DJ approves.

- The site: calculator page, paper page, the white paper PDF.
- The white paper's master text.
- The journal paper: abstract, sections, eq. A.5, Figure 1, the cover letter.
- Dated notes in this repository keep their figures as records: `UBE_Full_Chain_Basket_First_Figure_2026-12-01.md`, `UBE_Uncertainty_To_Scientific_Standard_2026-12-10.md`, `out_1208/UBE_Floor_Rerun_2026-12-08.md`.

## 9. Independent check

A separate session rebuilt commit 3bd3a67 from the raw files, derived the double count on its own and recomputed the scenarios: the numbers passed, and the note failed on seven points of source and wording. All seven are applied here. The largest change is the 52.9 kWh of section 1.
