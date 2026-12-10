# Whole-chain basket: critical review in seven passes

3 December 2026. Denmark 2023, kWh of primary energy per person per year. Reviewed: the route, the world-table steps, the Danish block, the six basket rules, the first figure of 1 Dec, its sensitivity table and its intervals.

## Bottom line

- The figure moves from **12,081.6** to **11,965.5 kWh** (-116.1, -1.0 %). Three corrections; the largest is a price basis in the capital data.
- The interval, 5th to 95th percentile, runs from **11,229 to 13,668**, median 12,399. On 1 Dec it ran from 11,324 to 13,817, median 12,515.
- No error turned up in the algebra, the product mapping, the spending groups or the sampler. A clean rerun gave the filed figure to six decimals, and a second implementation written from scratch agreed on ten lines to 0.00002 kWh.
- Four findings are choices or gaps worth 60 to 230 kWh each, and a fifth concerns the interval alone. None is inside the central figure. They sit in section 4.
- One documentation error in the 1 Dec sensitivity table is fixed (section 2, row 4).
- Every pass here was made by the same reviewer that built the model. A check by a second party is still owed.

## 1. Before and after

| | 1 Dec, as filed | 3 Dec, corrected | change |
|---|---:|---:|---:|
| Recipes (matrix model) | 7,817.7 | 7,817.7 | 0 |
| Whole chain, central | 12,081.6 | 11,965.5 | -116.1 |
| Whole chain over recipes | 1.545 | 1.531 | |
| Added by the chain | 4,263.9 | 4,147.8 | -116.1 |
| of which capital | 1,603.9 | 1,491.9 | -112.0 |
| 5th percentile | 11,324 | 11,229 | -95.7 |
| Median | 12,515 | 12,399 | -116.2 |
| 95th percentile | 13,817 | 13,668 | -148.5 |
| Central value sits at percentile | 28 | 28 | |
| All low choices together | 10,692.1 | 10,637.1 | |
| All high choices together | 15,014.7 | 14,822.0 | |

## 2. What was wrong, and is corrected

| # | What | Why it was wrong | Effect, kWh |
|---|---|---|---:|
| 1 | Capital worn out by Danish industries was put on products at purchasers' prices | Statistics Denmark values capital consumption with the VAT that cannot be deducted and with the car registration tax. The input-output table's investment columns are at basic prices, without those taxes. A tax is no product and carries no energy. Each asset type is now scaled by its 2023 ratio of the two (table below). Capital put on products falls from 488.8 to 447.4 bn DKK | -107.9 |
| 2 | Bus and rail pass: what the transport industry buys and wears out, per unit of its direct energy | The pass's diesel was counted at the pump figure 1.1252, the industry's fuel at 1.10. The same fuel now has the same basis on both sides of the ratio | -13.4 |
| 3 | Per-krone rule (telecom network, food shops) | Imports of the industry's own class were dropped. Per krone delivered they are an input like any other. For the ratio rules the dropping is right and stays | +5.1 |
| 4 | Sensitivity table of 1 Dec, row 'fuel supply tail doubled' | Filed as +22. The pump-fuel tail was not doubled along with the industry-fuel tail. Doubled together the row reads +44.0, and its mirror row -44.0. The all-high total had been filed as 15,014.7 | documentation |
| | **All four** | | **-116.1** |

Price basis by asset type, 2023 (bn DKK):

| Asset type | Investment column, basic prices | Gross fixed capital formation, purchasers' prices | Ratio | Capital consumption |
|---|---:|---:|---:|---:|
| Dwellings | 112.5 | 139.1 | 0.808 | 87.8 |
| Other buildings | 84.7 | 92.1 | 0.919 | 60.8 |
| Other structures | 69.8 | 73.1 | 0.955 | 48.8 |
| Transport equipment | 38.2 | 49.5 | 0.771 | 49.7 |
| Machinery, ICT, weapons | 96.6 | 101.6 | 0.951 | 89.6 |
| Intellectual property (R&D, software) | 198.0 | 200.2 | 0.989 | 152.2 |
| All six | 599.7 | 655.7 | 0.915 | 488.8 |

Source: Statistics Denmark, table NABK69, P.51g and P.51c, total economy, current prices, read 3 Dec 2026 (https://api.statbank.dk/v1/tableinfo/NABK69?lang=en); investment columns from the input-output table NAIO1F.

## 3. The seven passes

| Pass | Tested | Outcome |
|---|---|---|
| 1. Rerun and number audit | Everything rebuilt from stored inputs; a second implementation solved by a power series; filed numbers against their result files | Arrays identical. 59 lines identical. Total 12081.616919 both times. Second implementation within 0.00002 kWh on ten lines; the water line differs by 0.005 kWh from a rounded input file. One filed sensitivity row wrong (section 2, row 4) |
| 2. Data and price basis | Capital data, spending groups, 200 world products against 69 Danish classes, the world table's energy account, world figures for known materials | Price basis of capital wrong, corrected. Spending groups hold what the rules assume (food group 102.6 bn DKK at basic prices, of which trade 38.0). No mapping error. Energy account closes: 537.8 EJ used against 549.6 EJ taken from nature. Materials check mixed (section 4, row 8) |
| 3. Algebra and double counting | Carrier chains against the primary factors, own-class purchases, fuel conventions, overlap between rules | No double count. The energy-supply industry's own use is 0.45 PJ of fuel and 1.74 PJ of electricity, so plant fuel and heat-plant electricity are not counted twice. Two small inconsistencies, corrected (section 2, rows 2 and 3) |
| 4. What each recipe already holds | Every energy entry and coefficient of the matrix model read with its source note; the goods rule split into what it adds | On 2,646.7 kWh of goods recipes the rule adds 280.3 for services and carrier chains and 443.2 for capital (state of 1 Dec). Up to 155 of the capital may be counted twice (section 4, row 3) |
| 5. Assumptions | Sensitivities that were missing on 1 Dec | Four new rows (section 4, rows 1 to 4) |
| 6. Outside benchmarks | Healthcare against a published carbon footprint; construction against the literature on process and hybrid inventories | Same order of size on both. Healthcare depends on scope (section 5) |
| 7. Intervals | The sampler; split-half stability; the matrix model's own bands against the bands taken from model v5 | Sampler reproduces mean, spread and peak of the PERT rule. Two halves of the run give 11,239 to 13,663 and 11,216 to 13,675. The bands agree; the two rules in the project do not (section 4, row 5) |

## 4. Findings that are choices or gaps

None of these is inside the central figure. Sizes are changes of the corrected basket.

| # | Finding | Size, kWh | Verdict |
|---|---|---:|---|
| 1 | Food shops (line F_25). The direct energy gives food all of retail's energy by weight sold. With its carrier chain that is 357.4 kWh. By food's share of retail margins it would be 130.0 | -227.4 | New. The filed figure is likely nearer the truth, since food shops run refrigeration and spending understates them. That is an engineering judgement with no data behind it yet |
| 2 | Intellectual property as capital. 152.2 of 488.8 bn DKK of capital consumption is R&D and software. Whether worn-out research belongs in the energy to survive is a convention | -215.2 | New. A ruling for DJ |
| 3 | Capital counted twice on steps taken from life-cycle studies. Clothing, farm-gate animal products, greenhouse crops and tree nuts come from studies that may already count machinery and buildings. The goods rule adds capital on top | -154.7 | New. Upper bound. The sources were not read back for their boundaries |
| 4 | Freight to the Danish border. Imported goods are valued with their freight, and that part is carried at the good's energy per krone. At transport's figure, half land and half sea | +62.9 at 4 % of value, +126.7 at 8 % | New. Leans low. The share is assumed |
| 5 | Two uncertainty rules live in the project. Model v5 uses PERT, the matrix core uses a triangle. On the matrix model's own bands the recipe basket has median 8,468 under the triangle and 8,137 under PERT. The central 7,817.7 sits at percentile 2.4 and 13.3 | interval only | New. A ruling for DJ; my pick is PERT (section 6) |
| 6 | One ratio per line. Every step of a goods line gets the ratio of its class. Some sources are narrower than the class's physical chain (toilet paper: mill energy only), some wider (row 3) | not sized | Known in kind since 1 Dec; now traceable line by line in the matrix model's source notes |
| 7 | Fittings and furnishings (C_02) is a sum of 70 kWh with no list behind it. The rule adds 75.4 on top | small | Already known (ruling of 28 Nov) |
| 8 | World figures per tonne. Steel 20 to 23 GJ per tonne, basic plastics 68 to 71, bricks 3.6 to 4.0, coal power 2.0 to 2.1 units lost per unit made: all near the engineering values in the recipes. Wheat 4.4 to 5.2 against 2.0 in the Swedish recipe source. Aluminium, glass, paper and cement come out high per tonne, because the physical table counts fewer products than the money group | none | Checked for five; not decidable for four |

## 5. Already known, unchanged in kind (sizes on the corrected basket)

| Open point | Size, kWh |
|---|---:|
| Healthcare with residential care and social work added | +1,384.5 |
| Sea freight bought by land transport kept in the pass | +859.5 |
| Imported medicines at the world chemicals figure | +615.9 |
| No efficiency gain abroad since 2011 | +533.0 |
| Efficiency gain abroad twice as large | -429.8 |
| Services by the ratio rule only | +487.5 |
| Capital abroad left out | -648.9 |
| Imports made the Danish way (model v5's rule) | -1,256.1 |
| Capital left out everywhere | -1,491.9 |

Not sized, as before: the world table is from 2011; the dwelling recipe against Danish housing as bought; clothing at 541 kWh; the making of household appliances sits in no line; share-alike terms on tables derived from the open world table.

Healthcare against an outside figure:

- Health Care Without Harm (2019), Appendix A, lists Denmark at 0.78 t CO2e per person, 6.3 % of the national footprint (https://global.noharm.org/media/4366/download?inline=1).
- The world table itself gives 57.3 g CO2 per MJ of primary energy in 2011. At that rate 780 kg is 3,783 kWh. That reading is on the high side, because the 780 kg holds other gases too.
- The basket's line is 1,525.7 kWh. With residential care and social work it is 2,910.2. If the report counts health and social work as one sector, 2,910.2 is the like-for-like figure. Its sector definition could not be read.
- For scale: [Pichler 2019](https://doi.org/10.1088/1748-9326/ab19e1) (not read in full) gives an average of 0.6 t CO2 per person across OECD countries, China and India in 2014.

Construction against the literature: the home's materials recipe holds 46 % of the construction industry's whole chain, so 54 % lies outside the recipe. Crawford, Bontinck and Stephan put the cut of process-based inventories at up to 80 % against hybrid ones (conference paper, not read in full; https://research.dial.uclouvain.be/bitstreams/5bb29dbf-5239-4faf-92b1-285e4cd2a108/download).

## 6. Intervals

| Run (20,000 draws, seed 20260907) | 5th | Median | 95th |
|---|---:|---:|---:|
| Recipes and chain together | 11,229 | 12,399 | 13,668 |
| Same, without the shared method draw | 11,437 | 12,409 | 13,398 |
| Chain bands only | 11,224 | 12,097 | 13,071 |
| Recipe bands only | 11,466 | 12,277 | 13,059 |
| Recipes and chain, bands of one status moving together | 10,761 | 12,330 | 14,244 |

Recipe side on three treatments:

| Bands | Rule | 5th | Median | 95th |
|---|---|---:|---:|---:|
| Model v5's, line by line (used for the interval) | PERT | 7,450 | 8,063 | 8,640 |
| Matrix model's own, record by record | PERT | 7,685 | 8,137 | 8,665 |
| Matrix model's own, record by record | Triangle (the matrix core's rule) | 7,919 | 8,468 | 9,110 |

- Under one rule the two sets of bands agree: medians 74 kWh apart, upper ends 25 apart. The lower end differs by 235, because model v5 widens weak lines and carries the food-loss regimes.
- The rule matters more than the bands. A triangle gives the low, likely and high value equal weight in the mean. PERT gives the likely value four times the weight of each end. Several bands are lopsided (cooking 85 kWh, band 75 to 350), and the triangle lifts the median of the recipe basket by 331 kWh.
- My pick is PERT for the whole project. The central value then sits at percentile 13 of the recipe side and 28 of the whole chain, which is what lopsided bands produce. The matrix core would need a new release for that, and a release needs DJ's word.
- Not inside the interval: the scope of healthcare, and the findings of section 4. Those findings fit inside what the shared method draw allows (25 % either way on 4,148 kWh of added energy).

Largest drivers of the spread: one shared draw on every tail and ratio: error of the proportional-tail method itself 36.0 %; food-loss regime (all food lines together) 17.0 %; C_01 the home's structure and envelope 8.7 %; energy per unit of output abroad, 2023 against 2011 6.4 %; fit of industry 86000's tail to the basket line 4.6 %; T_01 clothing 4.5 %.

## 7. Corrected figures by need

| Need | Recipes | Whole chain, 1 Dec | Whole chain, corrected | 5th | Median | 95th |
|---|---:|---:|---:|---:|---:|---:|
| Food | 2,063.5 | 3,026.5 | 3,002.0 | 2,476 | 3,091 | 3,601 |
| Transport | 1,664.7 | 2,473.0 | 2,433.7 | 2,228 | 2,497 | 2,811 |
| Healthcare | 817.9 | 1,552.6 | 1,525.7 | 1,267 | 1,590 | 2,007 |
| Home | 568.9 | 1,236.9 | 1,228.3 | 919 | 1,256 | 1,690 |
| Heat | 1,119.0 | 1,193.6 | 1,191.7 | 1,042 | 1,243 | 1,495 |
| Clothing and bedding | 570.1 | 843.4 | 841.0 | 618 | 861 | 1,144 |
| Home electricity | 649.1 | 685.1 | 684.2 | 646 | 749 | 937 |
| Communication | 157.3 | 470.6 | 468.9 | 400 | 483 | 584 |
| Hygiene and waste | 156.8 | 381.8 | 376.6 | 285 | 386 | 511 |
| Water | 50.6 | 218.1 | 213.2 | 163 | 217 | 287 |
| **Basket** | **7,817.7** | **12,081.6** | **11,965.5** | **11,229** | **12,399** | **13,668** |

Ten largest lines:

| Line | What | Recipe | 1 Dec | Corrected | 5th to 95th |
|---|---|---:|---:|---:|---:|
| TR_01L | passenger propulsion liquid fuel component | 1,309.5 | 1,950.5 | 1,915.1 | 1,722 to 2,253 |
| HC_02 | healthcare, PROVISIONAL | 817.9 | 1,552.6 | 1,525.7 | 1,267 to 2,007 |
| C_01 | the home's structure and envelope | 465.9 | 1,018.5 | 1,011.4 | 713 to 1,455 |
| F_25 | food retail and cold chain | 343.5 | 792.4 | 783.6 | 622 to 914 |
| T_01 | clothing | 540.8 | 781.8 | 779.8 | 562 to 1,079 |
| H_01 | space heating | 579.7 | 618.3 | 617.4 | 479 to 854 |
| H_02 | domestic hot water | 455.6 | 485.9 | 485.2 | 454 to 575 |
| CM_01 | telecommunications network share | 45.4 | 329.7 | 328.3 | 260 to 431 |
| TR_01E | passenger propulsion electric component | 206.7 | 315.9 | 312.1 | 279 to 365 |
| F_01 | grains and cereals | 222.7 | 289.6 | 288.4 | 205 to 397 |

All 59 lines are in `UBE_Full_Chain_review_lines_2026-12-03.csv`. Healthcare stays PROVISIONAL.

## 8. Checked and holds

- A clean rerun from stored inputs reproduces all four data arrays and all 59 lines exactly.
- A second implementation, written fresh and solved by a power series (23 and 30 steps), agrees on ten lines to 0.00002 kWh.
- All 200 world products sit in the right Danish class; the service flags are right.
- The seven spending groups used for trade margins hold the goods the rules assume.
- The carrier rule has no stray default: the only step outside the four carriers is the carried part of the waste line, which gets no carrier chain.
- The energy-supply industry's own chain per kWh sold is 0.0819 after the correction (0.0840 before): direct energy 0.0100, Danish inputs 0.0246, imported inputs 0.0148, capital 0.0325.
- The world table's energy account closes within 2.1 %, and conversion losses sit in electricity generation (19.7 % of all net energy use), where they belong.
- The sampler reproduces the PERT mean, spread and peak on four test bands; two halves of the run agree within 22 kWh at the 5th percentile and 13 at the 95th.
- Model v5's healthcare multiplier (94.23 GJ per million DKK, 782.2 kWh) is still reproduced by the rebuilt arrays.
- The frozen repository is untouched (empty git status).

## 9. Still owed

- A check by a second party. Nobody outside was contacted.
- Reading back the life-cycle sources of section 4, row 3 for their boundaries (review step 3).
- A measured split of retail's energy between food shops and other shops (section 4, row 1).
- The share of freight in import values, from trade statistics (section 4, row 4).

## 10. Rulings this review adds to DJ's list

| Question | Choices | My pick |
|---|---|---|
| One uncertainty rule for the project | PERT (model v5) or triangle (matrix core) | PERT |
| Research and software as capital | in (11,965.5) or out (11,750.2) | in: the national accounts count it, and capital then follows one rule |
| Food shops' direct energy | by weight (11,965.5) or by spending (11,738.0) | by weight until a measured split is found |

Open from before and unchanged: headline as central or median, which interval to quote, scope of healthcare, efficiency gain abroad, share-alike.

## Files

- Corrected scripts: `dk_capital.py` (price basis), `dk_block.py` (freight switch), `basket_full_chain.py` (two fixes, three review switches). Sensitivity and interval scripts unchanged.
- The state of 1 Dec is kept whole in `archive_v1_2026-12-01/`.

Coverage: the Danish row of the Health Care Without Harm report came to me as an automatic summary of the PDF, and its column order was inferred, so check the row in the report before reusing it. Pichler 2019 and the conference paper by Crawford and colleagues were read as abstract and search excerpt only.
