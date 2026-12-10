# UBE full chain: re-run of 4 December (approved fixes, ruling B, published recipes)

Denmark, one person, one year, whole-chain primary energy (kWh). Healthcare PROVISIONAL throughout. Nothing published.

## 1. The figure

**12,176.8 kWh per person per year.** 5th to 95th percentile 11,446 to 13,913; median 12,640; mean 12,658. The central sits at percentile 26.6. Without the one shared draw on the method: 11,690 to 13,628.

| Step | kWh | Total |
|---|---|---|
| Frozen on 4 December | | 11,920.8 |
| Six double counts of the audit (DJ: approved) | +31.1 | 11,952.0 |
| Ruling B: packaging polyethylene without its feedstock (DJ: B) | -81.1 | 11,870.9 |
| Vehicle making, phone and laptop from published life-cycle studies (DJ: yes) | +305.9 | **12,176.8** |

Regression: with every change of today switched off the code returns 11,920.8287. The repository clone is untouched.

| Need | Frozen 4 Dec | Re-run | Change | 5th to 95th |
|---|---|---|---|---|
| Food | 2,791.1 | 2,815.7 | +24.5 | 2,316 to 3,383 |
| Transport | 2,457.3 | 2,589.1 | +131.8 | 2,372 to 2,981 |
| Healthcare | 1,565.8 | 1,534.8 | -31.0 | 1,278 to 2,032 |
| Home | 1,338.0 | 1,331.1 | -6.8 | 1,036 to 1,792 |
| Heat | 1,193.9 | 1,184.7 | -9.2 | 1,036 to 1,487 |
| Clothing and bedding | 814.3 | 802.3 | -11.9 | 587 to 1,089 |
| Home electricity | 685.3 | 680.8 | -4.4 | 641 to 933 |
| Communication | 475.3 | 643.5 | +168.2 | 567 to 791 |
| Hygiene and waste | 381.5 | 377.3 | -4.2 | 286 to 513 |
| Water | 218.4 | 217.5 | -1.0 | 167 to 294 |

## 2. The re-sourced recipes

| Line | Recipe before | Recipe now | Whole chain before | Whole chain now | 5th to 95th now |
|---|---|---|---|---|---|
| TR_02 making the vehicles for 5,000 pkm | 124.0 | 226.4 | 168.3 | 303.3 | 252 to 368 |
| CM_04 making the phone | 6.0 | 48.0 | 10.5 | 81.7 | 58 to 118 |
| CM_06 making the laptop | 24.5 | 95.9 | 43.1 | 142.3 | 108 to 200 |

### Vehicles (the basket's travel: 750 pkm car, 2161 pkm bus, 1839 pkm rail)

| Mode | Making one vehicle | Source | Life | Passengers | MJ per pkm (low to high) |
|---|---|---|---|---|---|
| Car | 85.6 GJ | Mercedes-Benz A 180 d, 360-degree environmental check (2018, verified by TUV SUD): 403 GJ over 160,000 km, operation 70 %, less fuel supply at the EU pump factor 1.1252 | 254,000 km | 1.49 | 0.226 (0.178 to 0.314) |
| Bus | 1,979 GJ | Volvo 7900 Electric EPD (S-P-11237, 2023): 2,383 GJ for the electric bus; diesel at 0.819 of it, the ratio of the two buses' making in Nordelof and others 2019; 6.2 % electric fleet | 800,000 km | 11.1 | 0.223 (0.150 to 0.330) |
| Rail | 188 MJ per kg of train | Hitachi Rail HTR412 EPD (S-P-05471, 2022): 30.5 TJ for a 162 t four-car train; Danish train of 150 t ASSUMED | 4.00 million km ASSUMED | 79.0 per train-km | 0.089 (0.044 to 0.139) |

Model v5 carried 0.053 to 0.095 MJ per pkm for the bus and 0.042 to 0.069 for rail, "from memory of the LCA literature". The published bus figure is 2 to 4 times v5's; car and rail land near v5's ranges.

### Phone and laptop

| Line | Per unit | Source | Life | Per person |
|---|---|---|---|---|
| Phone | 518 MJ (472 to 761) | Fairphone 5 LCA (Fraunhofer IZM 2024): fossil resource use 385 MJ production + 40 MJ transport; non-fossil share of 18 % ASSUMED; high end a phone as heavy as Sony's Z5 (Ercan and others) | 3 years (2 to 5) | one |
| Laptop | 3,675 MJ (3,010 to 4,340) | Deng, Babbitt and Williams 2011, hybrid life-cycle study of a laptop (supply chain inside, so the model adds only capital and trade) | 5 years (3 to 7), Oko-Institut 2012 | one per household of 2.13 |

Model v5 carried the phone at 110 MJ of final energy over 5 years, and the laptop at a figure whose source gives a 10-year life.

## 3. Blind pass, the two groups that moved

| Group | Model frozen | Model now | Blind checker | Verdict |
|---|---|---|---|---|
| Making phone and laptop | 54 | 224 | 205 (80 to 435) | agrees now (was x0.26) |
| Making the pass's vehicles, bus and rail only | 168 incl. car | 239 (car adds 64) | 78 (49 to 143) | gap wider: the checker took 0.8 to 1.2 TJ a bus against the EPD's 2.0 to 2.4, and a 21 % bus share against Statistics Denmark's 54 % |

## 4. Sensitivity rows for today's changes

| Case | kWh |
|---|---|
| Re-sourcing undone (v5's figures) | -305.9 |
| Six double counts kept | -29.2 |
| Ruling B undone | +81.1 |
| Ruling A instead of B | -144.0 |
| All low choices together / all high | 10,798 / 15,081 |

## 5. What stays open

- Deng and others 2011, the laptop's source, was read only in its abstract (not read in full); 3,010 to 4,340 MJ is its published range. The paper is behind a paywall.
- The diesel bus is the electric bus EPD scaled by the ratio of the two buses' making in Nordelof and others 2019; no diesel city-bus EPD could be opened (Solaris and MAN EPDs are listed but their files were not reachable).
- Rail rests on one EPD and two ASSUMED Danish fleet figures (train mass, lifetime km); the range covers 0.044 to 0.139 MJ per pkm.
- The phone's 18 % non-fossil share is ASSUMED.
- Not re-sourced yet: making household appliances (C_04, an ASSUMED half of Danish purchases) and the bicycle (TR_04, taxonomy estimate).
- Ruling B covers packaging polyethylene in the food lines and toilet paper; building plastics (EPS, bitumen, polyethylene in C_01) keep their feedstock, as they are not this year's waste.
- Step 12 is still open: the blind pass sat 22 % below the model on 14 groups before today; red team and outside person to come.

Sources: [Nordelof 2019](https://doi.org/10.1016/j.trd.2019.08.019); [Deng 2011](https://doi.org/10.1016/j.jclepro.2011.03.004) (not read in full); Volvo 7900 Electric EPD S-P-11237 (https://api.environdec.com/api/v1/EPDLibrary/Files/cf7d56a2-390d-49ea-52d5-08dbd569605a/Data); Hitachi Rail HTR412 EPD S-P-05471 (https://api.environdec.com/api/v1/EPDLibrary/Files/e0941e44-2243-44b6-029f-08da0ca8bd08/Data); Mercedes-Benz A-Class environmental check 2018 (https://group.mercedes-benz.com/documents/sustainability/product/mercedes-benz-environmental-check-mb-a-class.pdf); Fairphone 5 LCA, Fraunhofer IZM 2024 (https://www.fairphone.com/wp-content/uploads/2024/06/Fairphone5_LCA_Report_2024.pdf); Ercan and others, LCA of a smartphone (https://www.ericsson.com/4ac666/assets/local/reports-papers/research-papers/life-cycle-assessment-of-a-smartphone.pdf); Oko-Institut, Timely replacement of a notebook, UBA Texte 45/2012 (https://www.oeko.de/oekodoc/1584/2012-440-en.pdf).

Coverage: except where marked, the studies came to me as an automatic summary of their full text, not the text itself; the train EPD's table rows were checked twice. Check an exact number against the source before reusing it.
