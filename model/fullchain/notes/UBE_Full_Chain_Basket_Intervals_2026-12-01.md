# UBE whole-chain basket for Denmark: uncertainty intervals (1 Dec 2026)

Status: first run of intervals on the whole-chain figures. Nothing is published, pushed or deployed. Model v5 and the matrix model are untouched. Healthcare stays PROVISIONAL.

## 1. What these intervals are

- Each interval is the 5th to 95th percentile of 20,000 Monte Carlo draws, seed 20260907. This is model v5's own convention (modified PERT on low, central, high; 5th to 95th percentile; same seed).
- They are uncertainty intervals. Every uncertain input gets a band, the model is run once per draw, and the spread of the answers is read off. No sample of measurements stands behind them, so they are not confidence intervals in the statistical sense. Model v5 reports the same kind.
- Recipe side: the band model v5 already holds for each line (low, central, high), widened by the line's source status as v5 does, laid in proportion on the matrix model's recipe.
- Chain side: every assumption of the whole-chain step that is a number gets a band (section 5). Those bands are judgement.
- Not drawn, because they are scope or rulings: residential care in or out, public roads, capital in or out, imports at world figures, the rule for sharing combined heat and power.

## 2. Whole basket

| What is drawn | 5th percentile | Median | 95th percentile |
|---|---:|---:|---:|
| **Recipes and chain, lines independent (v5's convention)** | **11,324** | **12,515** | **13,817** |
| Recipes and chain, lines of the same source status move together | 10,855 | 12,446 | 14,383 |
| Chain only (recipes held at their central values) | 11,315 | 12,210 | 13,214 |
| Recipes only (chain held at its central values) | 11,579 | 12,395 | 13,183 |
| Recipes and chain, without the shared method draw | 11,537 | 12,523 | 13,526 |
| Recipe energy alone (matrix model lines under v5's bands, no chain) | 7,450 | 8,063 | 8,640 |

- Central figure: 12,081.6 kWh. It sits at the 28th percentile of the draws. Median 12,515, mean 12,536.
- Reason: most bands reach further up than down (heating calibration 1.0 / 1.5 / 2.5, cooking up to 4.1 times its central value, crustaceans 1 to 2 times, sea freight and medicines only upward). Model v5 shows the same pattern: central 7,543, median 8,074.
- Stability: the two halves of the run give 11,337 to 13,806 and 11,311 to 13,822.

## 3. By need

| Need | Recipes | Recipes, 5th to 95th | Whole chain, central | 5th | Median | 95th | 5th to 95th if same-status lines move together |
|---|---:|---:|---:|---:|---:|---:|---:|
| Food | 2,064 | 1,676 to 2,487 | 3,026 | 2,496 | 3,116 | 3,632 | 2,333 to 3,918 |
| Transport | 1,665 | 1,535 to 1,815 | 2,473 | 2,255 | 2,532 | 2,856 | 2,227 to 2,878 |
| Healthcare | 818 | 818 to 818 | 1,553 | 1,287 | 1,617 | 2,044 | 1,287 to 2,044 |
| Home | 569 | 443 to 773 | 1,237 | 925 | 1,264 | 1,702 | 896 to 1,775 |
| Heat | 1,119 | 981 to 1,400 | 1,194 | 1,044 | 1,245 | 1,497 | 1,039 to 1,498 |
| Clothing and bedding | 570 | 395 to 811 | 843 | 621 | 864 | 1,146 | 628 to 1,156 |
| Home electricity | 649 | 613 to 889 | 685 | 647 | 750 | 938 | 555 to 1,110 |
| Communication | 157 | 143 to 189 | 471 | 401 | 484 | 586 | 399 to 587 |
| Hygiene and waste | 157 | 128 to 192 | 382 | 288 | 391 | 520 | 280 to 529 |
| Water | 51 | 41 to 62 | 218 | 167 | 222 | 294 | 165 to 296 |
| **Whole basket** | **7,818** | **7,450 to 8,640** | **12,082** | **11,324** | **12,515** | **13,817** | **10,855 to 14,383** |

Intervals of the needs do not add up to the interval of the basket: highs and lows of different needs rarely fall in the same draw.

## 4. What moves the total

Share of the total's variance carried by each input, first order (squared correlation of the input with the total; all inputs together give 1.01).

| Input | Share |
|---|---:|
| chain: one shared draw on every tail and ratio: error of the proportional-tail method itself | 36.3 % |
| recipe: food-loss regime (all food lines together) | 16.6 % |
| recipe: C 01 the home's structure and envelope | 8.6 % |
| chain: energy per unit of output abroad, 2023 against 2011 | 6.6 % |
| chain: fit of industry 86000's tail to the basket line | 4.6 % |
| recipe: T 01 clothing | 4.4 % |
| chain: Danish capital consumption and its product mix | 3.9 % |
| recipe: heating calibration factor (H 01, H 03 together) | 2.8 % |
| recipe: TR 01L passenger propulsion liquid fuel component | 2.7 % |
| chain: capital abroad (open 2011 matrix) | 1.4 % |
| chain: level of the world figures, all 69 classes together | 1.3 % |
| recipe: A 01 cooking | 1.1 % |
| chain: bus and rail: fit of land transport's average tail | 0.8 % |
| recipe: HY 07 waste collection and treatment service | 0.6 % |

The largest item is a band set by judgement: one shared draw of 0.75 to 1.25 on every tail and ratio, standing for the error of the proportional-tail method as a whole. Without it the basket's interval is 11,537 to 13,526.

## 5. The bands

### 5a. Recipe side (model v5's convention)

- Band per line: low, central, high from `basket_denmark_v5.csv`, taken relative to the central value. Section 7 lists every band after widening.
- Widening by source status (v5): VERIFIED x1.0, DERIVED x1.0, ACCEPTABLE x1.15, ESTIMATED x1.25, PROVISIONAL x1.5, ASSUMED x1.5, ILLUSTRATIVE x2.0.
- Heating calibration: one draw per run, 1.0 / 1.5 / 2.5, shared by space heating and the vulnerable-group uplift (v5, R-48).
- Food loss: one regime per run out of v5's three (household_only, cascade_central, cascade_high), default cascade_central, applied to each food line by its loss class.
- Clothing: the band's low end is set at 0.50 of the recipe, down from 0.58, because the block's own figure for clothing is half the recipe's per kg. This is the one change to v5's bands.
- Healthcare has no recipe band: the block computes it, so its interval comes from the chain side alone.

### 5b. Chain side (judgement; each drawn as modified PERT)

| Input | Low | Central | High | Basis | Mark |
|---|---:|---:|---:|---|---|
| energy per unit of output abroad, 2023 against 2011 | 0.667 | 0.8165 | 1 | IEA rates; from no gain to twice the gain | published, band assumed |
| price rise of goods imports 2011 to 2023 | 1.1 | 1.172 | 1.3 | Statistics Denmark total; spread for product mix | statistic, band assumed |
| price rise of service imports 2011 to 2023 | 1.25 | 1.372 | 1.5 | Statistics Denmark total; spread for product mix | statistic, band assumed |
| Danish capital consumption and its product mix | 0.75 | 1 | 1.25 | statistic for the total; mix assumed | statistic, band assumed |
| capital abroad (open 2011 matrix) | 0.5 | 1 | 1.25 | for Denmark the matrix gives 666 bn against 489 measured | assumed |
| services and capital of fuel supply, per kWh | 0 | 0.014 | 0.028 | world table; from none to double | assumed |
| electricity primary factor | 1.467 | 1.512 | 1.557 | measured system; +/- 3 % | model, band assumed |
| district heat primary factor | 1.168 | 1.23 | 1.291 | measured system; +/- 5 % | model, band assumed |
| fuel burned by industry, supply factor | 1.05 | 1.1 | 1.2 | EN ISO 52000-1 default 1.1 | assumed |
| energy supply's own chain per kWh sold | 0.7 | 1 | 1.3 | block figure; allocation over carriers assumed | assumed |
| share of imported medicines at the world chemicals figure | 0 | 0 | 0.5 | central: none; up to half | assumed |
| diesel and petrol at the pump | 1.1 | 1.125 | 1.187 | EU standard; world table gives 1.187 | assumed |
| share of land transport's sea-freight purchases that belongs to buses and trains | 0 | 0 | 0.3 | central: none | assumed |
| site energy of house building against the construction average | 0.5 | 1 | 1 | average includes earthworks | assumed |
| home: fit of the construction ratio (on the part above 1) | 0.75 | 1 | 1.25 | one industry for houses, roads, repair | assumed |
| trade margins on non-food goods | 0.6 | 1 | 1.4 | spending-group averages | assumed |
| clothing bought per person per year, kg | 9 | 10.9 | 13.2 | Danish EPA: 10.9 kg clothing, 13.2 kg all textiles | published |
| water sold per person, m3 | 50 | 54.97 | 60 | DANVA 59.43 m3 less 7.5 % loss | published, band assumed |
| food trade: basket's volume against Danish food purchases | 0.7 | 1 | 1.1 | basket 656 kg; Danish purchases not weighed here | assumed |
| bus and rail: fit of land transport's average tail | 0.75 | 1 | 1.25 | cost route gives 0.87 | assumed |
| one shared draw on every tail and ratio: error of the proportional-tail method itself | 0.75 | 1 | 1.25 | errors of one method move together | assumed |
| fit of industry 36000's tail to the basket line | 0.7 | 1 | 1.4 | one average product per industry | assumed |
| fit of industry 37390's tail to the basket line | 0.7 | 1 | 1.4 | one average product per industry | assumed |
| fit of industry 61000's tail to the basket line | 0.7 | 1 | 1.4 | one average product per industry | assumed |
| fit of industry 47000's tail to the basket line | 0.7 | 1 | 1.4 | one average product per industry | assumed |
| fit of industry 46000's tail to the basket line | 0.7 | 1 | 1.4 | one average product per industry | assumed |
| fit of industry 86000's tail to the basket line | 0.7 | 1 | 1.4 | one average product per industry | assumed |
| fit of each goods ratio, on the part above 1 | 0.6 | 1 | 1.5 | one average product per class | assumed |
| level of the world-table figure of each product class | 0.7 | 1 | 1.4 | aggregation and data error of the world table | assumed |

## 6. How far to trust them

- **The chain bands are mine.** They are anchored where evidence exists (the sensitivity table of the first-figure note, the 666 against 489 bn capital check, the cost route for the bus and rail pass). The widths remain judgement, and one of them is the largest driver.
- **The recipe bands were set for model v5's lines.** Where the matrix model rebuilt a recipe (food, home, clothing), the old relative band is carried over. A band fitted to each new recipe would be better.
- **Independence.** With 59 lines drawn independently, errors cancel. If lines of the same source status err together the basket's interval widens from 11,324-13,817 to 10,855-14,383. The truth lies between.
- **PERT has hard ends.** Nothing is drawn below a band's low or above its high. A surprise outside a band is outside the interval.
- **Scope is not in the interval.** Residential care alone would add about 1,400 kWh.
- **Cooking.** Model v5's band for cooking runs to 4.1 times its central value. It lifts the median of home electricity well above the central figure.

## 7. All 59 lines

| Line | Name | Recipes, kWh | Recipes, 5th to 95th | Whole chain, central | 5th | Median | 95th | Recipe band used | v5 status |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| TR_01L | passenger propulsion liquid fuel component | 1,309.5 | 1,181 to 1,451 | 1,950.5 | 1,746 | 1,999 | 2,294 | 0.84 to 1.18 | DERIVED |
| HC_02 | healthcare, PROVISIONAL | 817.9 | 818 to 818 | 1,552.6 | 1,287 | 1,617 | 2,044 | none (block) | DERIVED |
| C_01 | the home's structure and envelope | 465.9 | 342 to 665 | 1,018.5 | 718 | 1,043 | 1,466 | 0.60 to 1.74 | ESTIMATED |
| F_25 | food retail and cold chain | 343.5 | 242 to 406 | 792.4 | 628 | 771 | 925 | 0.71 to 1.21 | DERIVED |
| T_01 | clothing | 540.8 | 366 to 782 | 781.8 | 564 | 802 | 1,081 | 0.50 to 1.75 | PROVISIONAL |
| H_01 | space heating | 579.7 | 450 to 799 | 618.3 | 480 | 644 | 856 | 1.00 to 1.00 | DERIVED |
| H_02 | domestic hot water | 455.6 | 427 to 539 | 485.9 | 455 | 502 | 576 | 0.91 to 1.35 | DERIVED |
| CM_01 | telecommunications network share | 45.4 | 42 to 55 | 329.7 | 261 | 337 | 433 | 0.89 to 1.38 | ACCEPTABLE |
| TR_01E | passenger propulsion electric component | 206.7 | 186 to 229 | 315.9 | 282 | 323 | 370 | 0.84 to 1.18 | DERIVED |
| F_01 | grains and cereals | 222.7 | 159 to 304 | 289.6 | 206 | 294 | 399 | 0.58 to 1.56 | ESTIMATED |
| F_03 | vegetables excluding fresh tomato | 212.3 | 133 to 310 | 286.9 | 179 | 283 | 421 | 0.55 to 1.71 | ESTIMATED |
| F_05 | fruits and berries | 183.8 | 114 to 270 | 248.6 | 153 | 245 | 368 | 0.54 to 1.72 | ESTIMATED |
| F_18 | crustaceans and shellfish | 206.6 | 170 to 353 | 247.2 | 203 | 291 | 426 | 1.00 to 2.50 | ASSUMED |
| HY_07 | waste collection and treatment service | 49.2 | 30 to 72 | 215.2 | 128 | 220 | 341 | 0.40 to 1.75 | PROVISIONAL |
| TR_02 | vehicle manufacture | 124.0 | 93 to 155 | 168.3 | 124 | 167 | 213 | 0.60 to 1.40 | ASSUMED |
| W_02 | wastewater collection and treatment | 36.7 | 28 to 47 | 162.3 | 115 | 165 | 231 | 0.62 to 1.47 | ACCEPTABLE |
| A_03 | cold storage | 148.2 | 121 to 174 | 156.4 | 128 | 156 | 184 | 0.71 to 1.28 | ESTIMATED |
| F_13 | poultry | 117.5 | 71 to 174 | 153.8 | 93 | 151 | 230 | 0.50 to 1.75 | ASSUMED |
| F_07 | drinking milk | 115.9 | 73 to 162 | 151.6 | 95 | 147 | 214 | 0.54 to 1.58 | ASSUMED |
| C_02 | fittings and furnishings | 70.0 | 46 to 100 | 146.3 | 93 | 149 | 217 | 0.46 to 1.71 | ESTIMATED |
| A_01 | cooking | 128.5 | 118 to 364 | 135.7 | 124 | 202 | 384 | 0.85 to 4.90 | ESTIMATED |
| A_04 | laundry | 125.5 | 94 to 141 | 132.5 | 99 | 128 | 149 | 0.55 to 1.18 | ESTIMATED |
| A_02 | artificial lighting | 113.4 | 84 to 143 | 119.7 | 89 | 120 | 151 | 0.58 to 1.42 | ESTIMATED |
| F_16 | demersal fish | 89.4 | 53 to 128 | 107.0 | 64 | 103 | 155 | 0.46 to 1.64 | ASSUMED |
| HY_01 | toilet paper | 72.6 | 50 to 97 | 99.7 | 69 | 101 | 135 | 0.52 to 1.54 | ESTIMATED |
| F_23 | nuts and seeds | 72.1 | 52 to 98 | 97.6 | 69 | 98 | 133 | 0.58 to 1.54 | ESTIMATED |
| F_04 | fresh tomato | 67.7 | 59 to 77 | 91.5 | 78 | 92 | 108 | 0.79 to 1.24 | DERIVED |
| H_03 | vulnerable group plus 2K uplift | 83.7 | 55 to 129 | 89.3 | 58 | 92 | 138 | 0.50 to 1.50 | ILLUSTRATIVE |
| V_01 | ventilation fan electricity | 73.0 | 56 to 90 | 77.0 | 59 | 77 | 95 | 0.62 to 1.38 | ASSUMED |
| F_11 | pork | 57.5 | 36 to 81 | 75.3 | 47 | 73 | 107 | 0.55 to 1.60 | ASSUMED |
| C_03 | envelope extras of the reference dwelling | 33.0 | 18 to 48 | 72.1 | 37 | 70 | 106 | 0.25 to 1.75 | ASSUMED |
| A_05 | other household electronics | 60.5 | 42 to 83 | 63.8 | 44 | 65 | 88 | 0.53 to 1.62 | ESTIMATED |
| F_09 | cheese | 48.6 | 26 to 71 | 63.6 | 34 | 60 | 93 | 0.33 to 1.67 | ASSUMED |
| T_02 | bedding | 29.3 | 11 to 48 | 61.6 | 23 | 61 | 103 | 0.00 to 2.00 | ILLUSTRATIVE |
| F_17 | pelagic fish | 50.7 | 24 to 83 | 60.7 | 29 | 59 | 100 | 0.25 to 2.00 | ASSUMED |
| W_01 | water supply and distribution | 13.8 | 11 to 18 | 55.8 | 45 | 57 | 72 | 0.66 to 1.46 | ACCEPTABLE |
| F_21 | fats and oils | 42.6 | 30 to 58 | 55.7 | 39 | 56 | 77 | 0.55 to 1.55 | ESTIMATED |
| CM_02 | customer premises router | 43.9 | 31 to 69 | 46.3 | 33 | 50 | 73 | 0.59 to 2.04 | PROVISIONAL |
| F_02 | potatoes | 33.8 | 22 to 49 | 45.6 | 30 | 46 | 67 | 0.64 to 1.71 | ESTIMATED |
| F_08 | yoghurt and fermented milk | 33.9 | 20 to 48 | 44.3 | 26 | 43 | 63 | 0.48 to 1.60 | ASSUMED |
| CM_06 | laptop embodied | 24.5 | 19 to 30 | 44.2 | 33 | 44 | 57 | 0.64 to 1.36 | ASSUMED |
| F_12 | beef | 32.1 | 20 to 44 | 42.0 | 26 | 40 | 58 | 0.52 to 1.55 | ASSUMED |
| TR_04 | bicycle | 24.5 | 16 to 41 | 38.3 | 25 | 42 | 66 | 0.50 to 2.25 | ESTIMATED |
| HY_05 | laundry detergent | 15.6 | 11 to 22 | 34.3 | 23 | 35 | 51 | 0.53 to 1.70 | ESTIMATED |
| F_20 | eggs | 25.3 | 17 to 35 | 34.2 | 23 | 34 | 47 | 0.64 to 1.54 | ESTIMATED |
| CM_05 | laptop in use | 31.8 | 22 to 42 | 33.5 | 23 | 34 | 44 | 0.50 to 1.50 | ASSUMED |
| F_10 | butter and cream | 23.2 | 12 to 43 | 30.3 | 16 | 32 | 56 | 0.38 to 2.50 | ASSUMED |
| F_06 | legumes and pulses | 22.2 | 15 to 31 | 30.0 | 21 | 31 | 43 | 0.55 to 1.63 | ESTIMATED |
| F_15 | farmed salmon and trout | 22.1 | 14 to 32 | 26.4 | 17 | 26 | 38 | 0.59 to 1.68 | ASSUMED |
| F_22 | sugar and sweeteners | 19.1 | 14 to 26 | 25.1 | 18 | 25 | 34 | 0.58 to 1.54 | ESTIMATED |
| F_19 | other and processed fish | 16.3 | 9 to 24 | 21.3 | 12 | 21 | 32 | 0.44 to 1.75 | ASSUMED |
| HY_06 | dish detergent | 6.8 | 4 to 10 | 15.0 | 10 | 15 | 22 | 0.46 to 1.71 | ESTIMATED |
| HY_02 | soap and body wash | 7.8 | 5 to 11 | 10.9 | 8 | 11 | 15 | 0.53 to 1.62 | ESTIMATED |
| CM_04 | smartphone embodied | 6.0 | 4 to 9 | 10.8 | 7 | 11 | 16 | 0.48 to 1.75 | PROVISIONAL |
| CM_03 | smartphone in use | 5.9 | 5 to 9 | 6.2 | 5 | 7 | 10 | 0.67 to 1.97 | VERIFIED |
| HY_03 | shampoo | 3.4 | 2 to 5 | 4.7 | 3 | 5 | 7 | 0.46 to 1.89 | ESTIMATED |
| F_14 | other meat and offal | 3.3 | 2 to 4 | 4.3 | 3 | 4 | 6 | 0.50 to 1.50 | ASSUMED |
| HY_04 | toothpaste | 1.4 | 1 to 2 | 1.9 | 1 | 2 | 3 | 0.46 to 1.98 | ESTIMATED |
| F_24 | salt and condiments | 1.2 | 1 to 2 | 1.6 | 1 | 2 | 2 | 0.64 to 1.83 | ESTIMATED |

## 8. Files

- `claude/UBE_Full_Chain_intervals.py`: the Monte Carlo (bands, draws, percentiles, drivers).
- `claude/UBE_Full_Chain_basket.py` and `claude/UBE_Full_Chain_dk_block.py`: updated with neutral switches for the draws. With every switch at its default they return the first figure unchanged, 12,081.6169 kWh, line for line.
- Bands of the recipe side are read from the repository, read only: `model/wave4/ube_model_v5/basket_denmark_v5.csv` and `parameters_denmark_v5.json`.
- First-figure note: `claude/UBE_Full_Chain_Basket_First_Figure_2026-12-01.md`.
