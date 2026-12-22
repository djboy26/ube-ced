# Model v0.3.3: corrections from the paper review (22 Dec 2026)

Status: a proposed second part of v0.3.3, not released. The panel review of the journal paper (rev5) raised seven points on the model. Each was checked against the code before anything was changed. **No figure of the basket moves:** decent living stays 11,887.8 kWh a person a year (11,255 to 13,426) and the survival floor 8,635.0 (8,141 to 9,900). What changes is the figure it is compared with, and what is reported beside the range.

## 1. What Danes use now was too high: household energy was counted twice

The comparator (paper eq. A.5) adds the energy households receive, times a primary factor that already holds the carrier's supply, to the whole chain of everything households buy. Their payments for power, district heat, gas and motor fuel (products 19000 and 35000) were still in the second part, and so were firewood, pellets and straw bought to heat homes. Industries' payments for the same carriers were left out correctly.

| kWh per person, 2023 | Before | After |
|---|---:|---:|
| Household energy, whole chain | 13,508 | 13,508 |
| Household purchases | 20,854 | 19,709 |
| of which left out now: energy carriers / firewood, pellets, straw | | 1,072.0 / 72.5 |
| Non-profits | 430 | 430 |
| Government, individual and collective | 6,939 | 6,939 |
| **All consumption** | **41,731** | **40,587** |

- The reviewer was right. The double count is 1,144.5 kWh, 2.7 % of the old figure.
- Second way, as a check: take the supply of household energy from the money paid for it and none of it from the factors. That gives 40,690, 0.3 % away.
- The same correction on released v0.3.2 takes its 41,444 to 40,301.
- Kept in: shops' margins on energy, and waste collection billed with it. No primary factor holds them.
- Two small leftovers, not changed. Pump fuel is counted at the block's 1.114, the basket's own is 1.144 (about +96 kWh). The gas network's own chain is not charged (about +32). Together they would take the central share from 29.3 to 29.2 %.

Code: `worldtable/comparator.py`, used by `basket_sensitivity.py`, `basket_intervals.py` and `basket_scenarios.py`.

## 2. The basket as a share of what Danes use now

The paper divides the basket's range by one fixed Danish figure. Both contain the same uncertain inputs, so the comparator is now computed in every draw.

| 5 to 95 % | Decent living | Survival floor |
|---|---|---|
| Central | 29.3 % | 21.3 % |
| Danish figure held at its central value | 27.7 to 33.1 % | 20.1 to 24.4 % |
| **Both from the same draw** | **27.5 to 32.7 %** | **19.9 to 24.1 %** |

Rounded, decent living is 28 to 33 % either way. The released text says 27 to 32 %. Danish consumption itself runs from 38,122 to 44,116 kWh (median 40,946).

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

The ±25 % is a judgement, and so is independence. Linking the errors of recipes with the same evidence status widens the range by 42 %.

## 4. Scenarios: other contents, other technology

Central values, everything else as published (`basket/basket_scenarios.csv`). Base: 11,888 kWh, 29.3 % of what Danes use now.

| Case | Decent living | Change | Share |
|---|---:|---:|---:|
| Travel of 8,540 km instead of 5,000 | 13,695 | +1,808 | 33.7 % |
| 5,000 km the way Danes travel, 81 % by car | 12,162 to 13,023 | +274 to +1,135 | 30.0 to 32.1 % |
| Education added, all that Denmark provides | 13,353 | +1,465 | 32.9 % |
| Residential care added | 13,311 | +1,423 | 32.8 % |
| Healthcare at half of what Denmark provides | 10,874 | −1,013 | 26.8 % |
| Home of 15.39 m² instead of 19.54 | 11,558 | −330 | 28.5 % |
| Home electricity and cooking as Danes use them now | 13,517 | +1,630 | 33.3 % |
| Hot water as now | 13,818 | +1,930 | 34.0 % |
| Space heating as now | 16,234 | +4,346 | 40.0 % |
| All home energy as now | 19,793 | +7,905 | 48.8 % |
| Electric buses, trains and cars, 2023 electricity | 11,197 | −690 | 27.6 % |
| Electricity from wind and sun, vehicles as now | 11,332 | −556 | 27.9 % |
| Both | 10,464 | −1,424 | 25.8 % |
| Buses at 7.5 passengers instead of 11.1 | 12,548 | +660 | 30.9 % |
| Buses and trains 1.64 times as full | 11,125 | −762 | 27.4 % |

- Healthcare is provisional in every row.
- These are choices, so they stand beside the range and not inside it.
- Homes as they are: Eurostat `nrg_d_hhq`, Denmark 2023, final energy of households by purpose, stored in `worldtable/data/`.
- Car travel has two readings because the model has no line for the upkeep of private cars.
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

The code is right in each case and the paper's text needs the correction.

- Non-food goods take the world table's ratio for every step. The Danish ratio is used for food only.
- τ (the energy supply industry's own chain per kWh sold) is spread over electricity, exports included, district heat and gas: 327.7 PJ. It is charged on electricity and heat and not on gas.
- Freight on imported goods is half by land and half by sea, an assumption. All by land gives −75 kWh, all by sea +77.
- Imports of mining products (06090) are left out of every industry's purchases. Putting them back adds 1.8 kWh to the basket and 34 to the comparator.
- Land transport's purchases leave out sea freight and the vehicles, which have their own line.
- Bedding's shop energy keeps the kWh it had in v0.3.2.

## 7. Tests

`tests/test_fullchain_run.py` copies the scripts to an empty folder and runs the whole chain from the stored Danish block: basket, sensitivity, scenarios, and 2,000 draws twice. The results must equal `out_1222/` to 1e-9, and the draws must agree with the stored range within four standard errors. Other tests put the multipliers back into their own equation, sum the chain step by step as a second solution, check the comparator on a case worked by hand, and check that household payments for energy no longer move it. The block's inputs are stored in `worldtable/dk_stored/` (412 KB), so the tests need no download; `run.sh` rebuilds them from the raw files and compares.

## 8. Places that carry the old comparison

Old: 41,444 kWh and 27 to 32 % (v0.3.2), 41,731 (v0.3.3's first draft). Each changes only when DJ approves.

- The site: calculator page, paper page, the white paper PDF.
- The white paper's master text.
- The journal paper: abstract, sections, eq. A.5, Figure 1, the cover letter.
- Dated notes in this repository keep their figures as records: `UBE_Full_Chain_Basket_First_Figure_2026-12-01.md`, `UBE_Uncertainty_To_Scientific_Standard_2026-12-10.md`, `out_1208/UBE_Floor_Rerun_2026-12-08.md`.
