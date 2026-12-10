# World-table route, step 1: does the physical world table add up? (1 Dec 2026)

Follows `claude/UBE_Full_Chain_Route_and_World_Tables_2026-12-01.md`. DJ's instruction: "focus on step 1, now, and let us see if the table adds up then". Nothing pushed or published. Model v5 and the matrix model untouched.

Table tested: EXIOBASE Hybrid v3.3.18, year 2011, product-by-product input-output table (Zenodo 7244919, CC BY 4.0). 48 regions x 164 products = 7,872 rows. Script: `claude/UBE_World_Table_step1_closure.py` (run: `python3 -I world_table_step1.py <hybrid folder> <out folder>`, about 90 s; writes `step1_results.json`). Re-run from a clean start before this note was written; the numbers below are from that run.

## Verdict

- As a ledger it adds up. With every final use counted, the Leontief inverse returns world production to 1e-10 %.
- As a way of assigning energy to products it leaks. Fuel followed from the mine through purchases reaches a user for 87 to 99 % of each fossil carrier; 9 to 16 % ends in a stock-change column.
- Denmark's own energy rows are weak (electricity 23 % short).
- Decision by Claude (technical, told to DJ): step 2 waits. Next is the same test on the money table (EXIOBASE 3.8.2), whose energy account is in TJ at the point of use.

## How the table is built (from its guide, v2)

- Flows are in dry matter; mining products in metal content. Fuels have dry-matter factor 1.
- The input-output table uses the by-product technology assumption (Stone method): by-products are negative cells (43,706 of them).
- Final demand has six columns per region: households, non-profits, government, gross fixed capital formation, changes in inventories, changes in valuables. A separate file gives stock-to-waste demand.
- Units per region: 80 products in tonnes, 33 in tonnes (service), 14 in TJ, 37 in Meuro.

## A. Row balance (production = uses by activities + final demand + stock-to-waste)

| Rows | Sum of absolute gaps, % of production |
|---|---|
| Money (Meuro) | 0.006 |
| Goods (tonnes) | 0.86 |
| Energy (TJ) | 2.48 |
| Waste treatment (tonnes, service) | 41.5 |

The published files do not close by themselves; a closing item (production minus all recorded uses) is needed. Waste treatment demand arises through the waste accounts, not through these files.

## B. Leontief identity

- Upper bound on the spectral radius of A: 0.715 (power iteration on |A|). Below 1, so every loop converges.
- Production missed when (I - A)^-1 is applied to final uses:

| Final uses counted | Goods | Energy | Money |
|---|---|---|---|
| Recorded final demand | 6.31 % | 4.91 % | 0.42 % |
| Plus stock-to-waste | 2.13 % | 4.30 % | 0.18 % |
| Plus the closing item | 4e-11 % | 1e-10 % | 1e-10 % |

## C. Where each primary carrier ends up (world, % of what activities take from nature)

| Carrier | World total | Users | Stock changes | Old stock (recycling credit) | Closing item |
|---|---|---|---|---|---|
| Crude oil | 3,704.1 Mt | 90.95 | 15.87 | -1.26 | -5.56 |
| Natural gas liquids | 346.2 Mt | 88.70 | 10.27 | 0.71 | 0.32 |
| Natural gas | 2,592.7 Mt | 86.99 | 9.09 | 1.82 | 2.11 |
| Coal and lignite | 7,467.4 Mt | 98.69 | 11.16 | -7.87 | -1.97 |
| Peat | 32.9 Mt | 111.43 | 5.96 | -5.68 | -11.70 |
| Nuclear heat | 27.3 EJ | 94.28 | 1.70 | -1.79 | 5.81 |
| Hydro electricity | 11.4 EJ | 97.32 | 2.22 | -2.90 | 3.37 |
| Wind electricity | 1.5 EJ | 96.10 | 1.58 | -1.31 | 3.63 |
| Sun, tide, geothermal electricity | 0.5 EJ | 95.52 | 1.62 | -0.61 | 3.47 |
| Fossil CO2 from activities | 28,865.5 Mt | 104.65 | 2.79 | -6.29 | -1.15 |

- Users = households, non-profits, government, investment, valuables. Each row sums to 100.0000.
- The CO2 account is recorded where fuel is burned; only 2.8 % of it lands in stock changes. The fuel accounts are recorded at the mine and follow purchases; 9 to 16 % lands in stock changes. The gap is fuel that no activity is recorded as buying.
- Refined petroleum: output 4,740.3 Mt; activities 3,449.2; households 876.2; stock changes 489.5 (10.3 %). Coal: output 7,495.6 Mt; activities 6,817.1; households 142.1; stock changes 614.4 (8.2 %).
- Fossil CO2 emitted directly by final users: 4,026.2 Mt (so 32,892 Mt in all).

## D. World totals against IEA, 2011

Reference: IEA Key World Energy Statistics 2013 (2011 data): TPES 13,113 Mtoe = 549.0 EJ; shares oil 31.5 %, natural gas 21.3 %, nuclear 5.1 %, hydro 2.3 %, biofuels and waste 10.0 %, other 1.0 %, coal and peat the remaining 28.8 %; electricity generation 22,126 TWh. KWES 2012: natural gas production 3,388 bcm.

| Item | Table | IEA | Difference |
|---|---|---|---|
| Oil (crude at 42.3, NGL at 44.2 GJ/t) | 172.0 EJ | 172.9 EJ | -0.5 % |
| Nuclear heat | 27.3 EJ | 28.0 EJ | -2.6 % |
| Hydro | 11.4 EJ | 12.6 EJ | -9.8 % |
| Electricity (table: principal 20,057 + by-product 814 TWh, net of plant use; IEA gross) | 20,872 TWh | 22,126 TWh | -5.7 % |
| Coal and peat | 7,500.4 Mt | 158.1 EJ | equal at 21.1 GJ/t |
| Natural gas | 2,592.7 Mt | 116.9 EJ; 3,388 bcm | equal at 45.1 GJ/t; 0.765 kg/m3 |
| Biofuels and waste | not readable | 54.9 EJ | biomass enters as CO2 from air, not as an energy resource |

Coal and gas are NOT independent checks: the heating value is inferred from IEA's total. The values are plausible. Heating values are assumptions of the script (IPCC defaults), not data of the table.

## E. Denmark, 2011

Reference: Danish Energy Agency: wind 9,774 GWh, net production 33,382 GWh, crude oil 470 PJ, natural gas 247 PJ, observed energy consumption 792 PJ.

| Item | Table | Statistic | Difference |
|---|---|---|---|
| Wind electricity | 9,314 GWh | 9,774 GWh | -4.7 % |
| Electricity (17,367 principal + 8,326 by-product of heat supply) | 25,693 GWh | 33,382 GWh net | -23.0 % |
| Crude oil | 10.94 Mt = 470.4 PJ at 43.0 GJ/t | 470 PJ | 0.1 % |
| Natural gas | 5.51 Mt | 247 PJ | equal at 44.8 GJ/t |
| District heat | 105.2 PJ | not checked | |

- Footprint of Danish final demand (fossil at the heating values above, nuclear heat, hydro, wind, sun): 1,444 PJ; 1,003 PJ without the stock-change column. Territorial observed consumption 792 PJ. A third of the footprint sits in stock changes.
- 6.33 Mt of coal (from Indonesia, Russia, Latin America, South Africa) is booked straight into Danish stock changes. Danish coal power in the table is 15.9 PJ.

## Spot checks of multipliers (whole chain)

- Coal per TJ of coal electricity: DE 214.7 t, CN 140.7, US 130.2, DK 117.0, PL 198.9, IN 198.2. Lignite-heavy countries are high, as they should be.
- Crude oil per tonne of refined petroleum: DE 0.985, US 0.938, DK 1.083, CN 1.028.
- Natural gas per TJ of gas electricity: DE 45.8 t, US 40.9, DK 49.6, GB 47.8 (46 t = 48 % efficiency at 45 GJ/t).
- Danish wind electricity carries 0.22 t coal, 1.07 t oil, 0.25 t gas per TJ (operation only; the turbine is investment, outside A).

## What this means for the route

1. Energy must be counted where it is used, not at the mine. Source to test: the energy accounts of EXIOBASE 3.8.2 (TJ, IEA-based, net energy by type), in `IOT_2011_pxp.zip` on the laptop.
2. Denmark's energy rows get replaced by the measured 2023 system from the matrix model's stage 1, as planned.
3. Biomass energy needs its own account.
4. Capital goods are still outside A in this table (investment is a final-demand column); the capital matrix belongs to the money table.
5. nxsut 3.0 has no energy account; it only refreshes electricity to 2023.

## Weak points of this note

- Year 2011.
- "Real stock changes are far smaller than 9 to 16 %" is Claude's judgement; no outside figure was read for it.
- IEA shares were read from search excerpts of KWES 2013, not from the booklet itself.
- The 736 MB money-table zip is above the folder link's default 400 MB per file; it has to be unpacked or split on the laptop first.

## Files

- Workspace: `/home/claude/work/worldtable/` (`world_table_step1.py`, `out/step1_results.json`, arrays in `npy/`).
- Laptop data: `C:\Users\soura\projects\UBE research\CALCULATIONS\world_tables\`.
