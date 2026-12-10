# Blind recalculation (step 8), 8 Dec 2026

Saved by the main session from the agent's final reply (the agent could not write files outside its working files). Agent working files: basket.py, pef.py, pef.json, results.json, run_output.txt in this folder.

Total: central about 11,900 (11,885); range 10,200 - 15,100 (groups combined as independent); envelope 8,100 - 18,800 (all lows / all highs).
CHP split: 11,855 with the Danish Energy Agency's 200 % method, 11,916 by energy output. Central factors (mean of the two): electricity 1.48, district heat 1.17.

| Group | Central | Low | High |
|---|---:|---:|---:|
| Food (F_01-F_25) | 2,509 | 1,290 | 4,770 |
| Home (C_01-C_04) | 1,429 | 867 | 2,866 |
| Heat (H_01-H_03) | 1,092 | 836 | 1,410 |
| Home electricity | 386 | 302 | 485 |
| Water and waste | 162 | 88 | 322 |
| Hygiene | 251 | 131 | 481 |
| Clothing | 717 | 438 | 1,026 |
| Transport | 2,435 | 1,878 | 3,360 |
| Communication | 431 | 235 | 734 |
| Healthcare (HC_02) | 2,473 | 1,722 | 3,812 |

Key working (agent's words condensed):
- Food: ifeu 2020 non-renewable energy per kg at checkout x0.95 x1.15 x1.25; F_25 shops and wholesale 450 (2023 retail 10.03 PJ x 0.33, wholesale 13.69 PJ less lorry diesel x 0.15, x1.6). Tomato 9 kWh/kg (mix DK/NL/south).
- Home: IVL 1,100 kWh/m2 x factors x1.4 / 50 yr x 22.96 m2 = 713; C_02 552; C_04 164.
- Heat: district heat 790.7 x 1.17 = 923; heat-pump electricity 143; heat pumps 25.
- Water and waste: water 30, wastewater 79, household waste 52 (0.532 t x 350 MJ/t).
- Hygiene 251 (all ASSUMED). Clothing 717 (Sandin 2019: 425 MJ/kg).
- Transport: bus 1,316; rail 435; car 421 (577 vkm); vehicles 235; bicycle 28.
- Communication: network 207 (Finland 117 kWh/person scaled to 100, x1.48 x1.4); devices 91; phone 62; laptop 70.
- Healthcare: route 1 2,639 (direct 396 kWh primary / carbon share 0.15, Region Hovedstaden 2022); route 2 2,308 (Pichler 2019, 0.71 t CO2 x 0.78 / 0.24 kg CO2/kWh). Mean 2,473.

Least sure: healthcare (no Danish health energy footprint; carbon converted to energy), food multipliers and F_25, home supply-chain factor.

Blindness: no project files or results read; a stale project instruction file (tomato 18, PEF triple, smartphone 62, Pichler placeholder) was loaded into its context automatically; it says it did not use those numbers.

Sources: see the agent's table in the main session log (ifeu 2020, Nguyen 2011, Jensen 2024, Carlsson-Kanyama 2003, Statistics Denmark ENE2HA, JRC 2015, IVL/SBUF 12912, SBi 2020:04, Lenzen 2000, Bontinck 2017, EEB 2017, JRC wash study, Danish Energy Agency Energy Statistics 2023, DANVA 2024, MST 2022, Sandin 2019, Trafikstyrelsen 2023, Movia, DSB 2023, COWI 2023, Green NCAP, Traficom 2021, Ericsson, Fairphone 4 LCA, Prakash 2012, Region Hovedstaden 2022, Pichler 2019, Danske Regioner 2023, Andrieu 2023).
