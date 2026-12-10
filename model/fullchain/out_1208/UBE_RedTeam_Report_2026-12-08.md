# Red team, 8 Dec 2026 (step 9): findings and what was done

The red-team agent was told to write this file and did not; it replied in chat. That reply was lost when the working conversation was compacted. This file is rebuilt from my notes of the reply and from the agent's scripts in this folder (arith.py, grid_test.py, grid_tail.py, sens.py, trade530.py, run_base.py). Item numbers are the agent's. Where my notes kept only the subject of an item, the row says so.

Headline before the fixes 11,846.0 kWh; after them **11,831.2** (−14.8).

## Wrong (fixed)

| # | Finding | Evidence | Fix | Effect (kWh) |
|---|---|---|---|---|
| W1 | The "what the recipe energy rests on" split called every non-ASSUMED record a statistic, so published life-cycle and EU study values were counted as Danish statistics | matrix_dk/explain_basket.py, leaf classifier | records with a published, non-Danish-statistic citation now count as "published" | 0 on the total; split now statistic 35 %, published 17 % |
| W2 | Bakery figure cited to invented authors ("Jensen, Vilchez and others", Oxford) | ORA record and journal page | López-Avilés, Veldhuis, Leach and Yang (2019), Sustainable Production and Consumption 20: 98–116, doi 10.1016/j.spc.2019.05.004 | 0 |
| W3 | HDPE source dated 2011; it is the October 2020 ACC report. Energy is on gross heating value (North American practice), the project's basis is net | ACC 2020 cover; Franklin/ACC 2011 nine-resins report pp. 1-12 to 1-13: LHV = 0.925 × HHV | 73.8 → 68.3 MJ/kg, feedstock 49.5 → 45.8 | small (packaging, film) |
| W4 | Grid switch: rule T spread the transport tail by each line's energy at the case's own factors, so a cleaner grid shifted tail from electric to diesel lines | redteam grid_test.py, grid_tail.py | tail shared by physical amounts (energy at the base factors); option `tail_physical_share` | central 0; fossil case 13,683.7 → 13,649.6, wind and sun 11,286.9 → 11,278.3 |
| W5 | Bakery gas from the Carbon Trust table is on gross calorific value; mixed with net values | DEFRA 2012 factors (0.185 gross, 0.205 net kg CO2/kWh) | gas × 0.902 | F_01 −9.6 |
| W6, W7 | Write-up text contradicted the code notes and outputs (subjects only kept in my notes: rail figure, router and bakery entries) | UBE_Tool_Sources_Batch1 | write-up corrected: rail 7.04 MJ per train-km (not 7.5); bakery split and total restated; router entry checked | 0 |
| W8 | Hitachi HTR412 called a "4-car EMU"; the EPD covers the 4-car hybrid multiple unit (HMU) | EPD S-P-05471 | comment corrected | 0 |
| W9 | Lighting note said the old 75 kWh was "about three times" the reference; it is 4.4 times (75 / 17.1) | stage5_sources_1208.py | note corrected | 0 |
| W10 | Aluminium recycled share used remelted new scrap (5.9 MJ/kg) only; old scrap needs refining (8.5) | European Aluminium 2018, Tables 8-3 and 8-6 | recycled metal 7.2 MJ/kg (mean of the two); band top uses 8.5 | C_01 −1.4, others < 1 |
| W12, W13 | Documentation items (subjects not kept in my notes) | | listed in the open items of the write-up | 0 |

## Debatable choices (go to DJ's ruling sheet)

| # | Choice | Effect (kWh) |
|---|---|---|
| D1 | HY_07 waste collection carried from v5; a per-kg route gives a much smaller figure | up to −166 |
| D2 | Rule T adds the transport industry's tail to car fuel as well as to bus and rail | about 100–165 |
| D3 | Millward-Hopkins' household items assume 4-person households; the model divides by 2.13 (locked decision) | per-person household items higher than M-H's own; public text must say so |
| D4 | C_04 appliance making: trade margin on top of EcoReport figures | part of +76 |
| D5 | Oven not in the appliance recipe (radiant hob only) | small, upward if added |
| D6 | Clothing at about 410 MJ/kg against about 100 MJ/kg in other studies | large, downward if lower |
| D7 | Laundry per person (80 kg a household a year divided by 2.13) | small |
| O2, O4 | Possible double counts: margins on goods vs shop energy (F_25); upkeep in vehicle life-cycle figures vs the transport tail | bounded by the sensitivity rows |
| O5 | F_01 grain counted by bread weight or grain weight | about −60 |

## Checked and fine (from my notes)

| Item | Result |
|---|---|
| Rail making against ESU 2011 | consistent (model 7.04 MJ per train-km, ESU 7.8) |
| Grid switch moves only Danish electricity and heat | yes, after W4 |
| Per-household division by 2.13 | applied once on the lines checked |
