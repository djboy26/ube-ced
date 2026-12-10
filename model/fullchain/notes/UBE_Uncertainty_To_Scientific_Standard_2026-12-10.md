# UBE floor: bringing the uncertainty to a scientific standard (10 Dec 2026)

DJ's goal: results acceptable by scientific standards, with uncertainties and sigmas that mean something. Steps 1 to 5 were done first, then (same day) the remaining substeps in step 6, on DJ's word to be forthcoming about all of it in the technical write-ups. All of it is analysis on the 8 Dec model. The model, the headline and the page were not changed. The white paper draft got new text in sections 9 and 19 (see "Written into the paper"). Runs are recorded in Claude Science; variants of the interval script live in the Science machine's scratch folder.

## Rulings waiting for DJ

| # | Question | What the analysis says |
|---|---|---|
| 1 | Which number is the headline: 12,151 (every input at its most likely value) or the mean of the draws | Confirmed in the text on 10 Dec: JCGM 101:2008 takes the mean of the draws as the estimate and their standard deviation as the standard uncertainty (clauses 5.3.1, 5.9.6), and says the Monte Carlo estimate is the better one for non-linear models and skewed inputs (5.11.6). That gives 12,722 ± 770 with all inputs drawn, 12,529 ± 671 with the three choices held |
| 2 | Do the three choices leave the band and become stated conventions with scenarios beside them | They are 18.5 % of the variance and stretch the upper side |
| 3 | Hot water's recipe band (0.94 to 1.18) | Narrower than the scheme's default for an assumed quantity (0.79 to 1.27) |
| 4 | Telecom network line (334 kWh): keep, or rebuild from operator data plus equipment | Whole chain is 7.4 times the operating recipe; outside data cannot confirm it (step 6d) |
| 5 | Proportional rule for goods: keep with a caveat, or build a slope-corrected variant | Measured slope 0.36; correcting needs a price per good (step 6c) |

## Step 1. The method error, measured where the table allows

The assumption in the model: one shared draw of ±25 % on every tail and ratio (37 % of the variance), plus one draw per goods class of 0.6 to 1.5.

**1a. Goods ratios inside the world table** (EXIOBASE 3.8.2, 2011; 11 classes, weights = Danish imports). d = (ratio of one product in one country − 1) / (class ratio − 1).

| Quantity | Measured | Assumed in the model |
|---|---|---|
| 5 % / median / 95 % of d, pooled | 0.37 / 0.96 / 1.73 | 0.71 / 1.01 / 1.36 |
| Standard deviation of d | 0.54 | 0.20 |
| Part of it between products of one class | 0.2 to 0.3 (classes with several products) | |
| Part of it between countries | 0.25 to 0.5 (1.0 for chemicals) | |
| Country (common) share of the variance | 37 % | 23 % |

- A good bought from the average mix of countries sees only the product part, which is about the assumed band. A good from one country sees 2.7 times more.
- Real goods are finer than 200 products, so this is a lower bound.

**1c. Does it matter for the headline?** The 14 goods ratios were drawn from the table's own scatter (the worst case above) in a 20,000-draw run.

| Run | Standard deviation of the total | 5 % to 95 % |
|---|---|---|
| Assumed bands (8 Dec) | 770 | 11,507 – 14,024 |
| Goods ratios from the table's scatter | 785 | 11,460 – 14,036 |

No. The goods ratios add only about 960 kWh and err independently by class. The 37 % sits in the shared draw on the service tails (health, shops, telecom, transport, water, construction), which this test cannot reach.

**Proportionality.** Inside a class, ln(tail per euro) against ln(physical-chain energy per euro) has slope 0.36 (95 % interval 0.20 to 0.52). 1 would be proportional, 0 would be a constant per euro. The tail is closer to constant per euro. The proportional method therefore adds too much to goods that are energy-rich for their class and too little to energy-poor ones. Sized in step 6c.

**1b. Second table for Denmark.** Whole chain with capital per euro of output, Danish 2023 block against the world table's Denmark 2011 (prices moved with the model's own deflators).

| Industry | Block 2023 / world table 2011 |
|---|---|
| Retail | 0.97 |
| Telecom | 0.87 |
| Sewage and waste | 0.81 |
| Construction | 0.81 |
| Wholesale | 0.52 |
| Health | 0.50 |
| Land transport | 0.50 |
| Water | 0.41 |

- Seven service-tail industries: geometric mean 0.62, scatter between industries a factor 1.40. The model's band on one industry's tail is about a factor 1.18.
- All fourteen industries except energy supply: geometric mean 0.78, scatter a factor 1.59 (recomputed cleanly on 10 Dec; energy supply is left out because its world-table products carry the fuels themselves).
- Not a clean test: 12 years apart, health is health plus social work in the world table, deflators are import deflators. It bounds the disagreement from above.
- The same industry differs by a factor 1.2 to 1.7 between eleven similar countries in 2011.

**Verdict on step 1.** The shared draw is supported in kind (a common part exists) and untested in size for services.

## Step 2. Uncertainty by kind

| Kind | Inputs | Share of variance |
|---|---|---|
| Method: fit of averages to the basket's goods | 28 | 45.4 % |
| Parameter: quantities that can be looked up or measured | 144 | 35.4 % |
| Choice: scope and convention | 4 | 18.5 % |
| Inputs multiplying each other | | 0.6 % |

Choices: imported medicines at the world chemicals figure (0 to 1), buses' share of sea-freight purchases (0 to 0.3), food-loss regime (three regimes; means of the total 12,358 / 12,769 / 13,030).

Choices as scenarios (one at a time, from the model's sensitivity table): medicines at the world figure 13,309; buses keep sea freight 13,012; healthcare with residential care 13,558; capital left out 10,578; imports made the Danish way 10,808.

## Step 3. Reporting statistics (kWh per person per year; Monte Carlo error from 20 batches)

| | All inputs drawn | Choices held at central |
|---|---|---|
| Mean | 12,722 ± 5 | 12,529 ± 5 |
| Median | 12,695 | 12,503 |
| Standard deviation (standard uncertainty) | 770 (6.0 %) | 671 (5.4 %) |
| 68 % interval | 11,942 – 13,490 | 11,853 – 13,209 |
| 95 % interval, equal tails | 11,295 – 14,312 | 11,291 – 13,910 |
| 95 % interval, shortest (added 10 Dec) | 11,259 – 14,256 | 11,267 – 13,877 |
| Where 12,151 sits | 24th percentile | 30th percentile |

- Monte Carlo error on the interval ends is 8 to 15 kWh. 20,000 draws are enough.
- 12,151 sits low even with the choices fixed, because many bands reach further up than down.
- The shortest interval differs from the equal-tails one by 20 to 56 kWh. The skew is too small for the choice of interval to matter.

## Step 4. Recipe bands against a standard scheme (first pass)

Scheme: ecoinvent's pedigree matrix (data quality guideline v3, Tables 10.3 and 10.5). Scores assigned from the model's own source labels, not from a reading of each source. All five rows of Table 10.5 and the basic uncertainty of 0.0006 were checked on 10 Dec against the table as reproduced in Weidema's 2011 ecoinvent slides; the technological row entered from memory (0, 0.0006, 0.008, 0.04, 0.12) was right, so nothing was rerun.

| Source label | Pedigree spread, 5 to 95 % |
|---|---|
| Danish statistic | ×/÷ 1.06 |
| Published value | ×/÷ 1.12 |
| Published life-cycle study | ×/÷ 1.21 |
| Assumed quantity | ×/÷ 1.27 |
| Carried from v5 | ×/÷ 1.52 |
| Assumed energy value | ×/÷ 1.67 |

- 38 of 57 lines (4,808 kWh) have a band wider than the scheme. Median ratio 1.37.
- 19 lines (1,533 kWh) are narrower: hot water (456 kWh) clearly, food shops, vehicle making, tomato, router and twelve small carried lines slightly.
- Healthcare and space heating have no recipe band of their own.
- The recipe side is cautious by this yardstick. The weak side is the chain.

## Step 5. Level against independent numbers

| Number | Value | Basis |
|---|---|---|
| UBE floor | 43.7 GJ | primary, whole chain, Denmark 2023 technology |
| Same, as final energy (Denmark's 2023 ratio 696/591) | about 37 GJ | crude conversion |
| Millward-Hopkins 2020, decent living energy | 15.3 GJ (13.0 to 18.4 by country) | final, best technology of 2050 |
| Same, higher demand and less advanced technology | about 40 GJ | final |
| Model, all Danish consumption | 149 GJ | same method, 2023 |
| Danish Energy Agency, gross energy consumption per person 2023 | 117 GJ | territorial |

- The floor is 2.4 times the best-technology minimum and close to the paper's less-advanced, higher-demand case. Same order, difference in the expected direction.
- Shares agree where they should: food 23 % here against about 20 % there, mobility 21 % against about 20 %. Shelter is 25 % here against about 10 % there (cold climate, today's buildings).
- Source: [Millward-Hopkins et al. 2020](https://doi.org/10.1016/j.gloenvcha.2020.102168) (read as an automatic summary of the full text; the category figures are approximate readings of its figures).

## Step 6. Remaining substeps (10 Dec, second pass)

**6a. The two items taken from memory.** Both confirmed (rulings row 1; step 4). Nothing depending on them changed.

**6b. The structural error, from the model's own alternative rules.** Four rules have a second defensible form in the model's sensitivity table.

| Rule swapped | Change of the total, kWh |
|---|---|
| Services by the ratio rule only | +501 |
| Clothing trade by embodied energy, not by kilograms | +122 |
| Bus and rail tail by cost of the pass (2.5 DKK per passenger-km, assumed) | −81 |
| Appliances by the money route (assumed share) | −76 |
| Root sum of squares | 528 |
| Shared method draw, contribution to the standard deviation | 469 |

- The ±25 % band is of the size of the disagreement between the model's own rules. That supports its order of magnitude. It does not demonstrate it.
- The swaps are lopsided. The largest one is upward and alone exceeds one standard deviation of the shared draw.

**6c. The proportional rule, sized.** The rule adds 962 kWh across 37 goods lines. With slope 0.36, a good holding r times its class's physical energy per euro should get r^(0.36−1) of the addition made.

| r (basket good against its class) | 0.5 | 0.75 | 1.5 | 2 | 3 |
|---|---|---|---|---|---|
| Change of the 962 kWh if every good sat there | +537 | +194 | −220 | −345 | −486 |

- Clothing, the one line checked: 113.9 kWh per kg at 167 DKK per kg gives 21.4 MJ per EUR(2011) against 11.9 for its class, r = 1.8. The rule adds 94 kWh; the slope gives 64 (−30).
- The per-class band of 0.6 to 1.5 covers one good with r between 0.53 and 2.22. It draws classes independently, so it does not cover a basket that leans one way.
- Not corrected. Correcting needs a price per good for all 37 lines.

**6d. Service chains against outside studies.**

| Part | Model | Outside study | Reading |
|---|---|---|---|
| Health care's share of the national total | 4.5 % of all Danish consumption's energy; 7.9 % with residential care and social work | 6.4 % of Denmark's CO2 footprint, 2014 (0.71 t CO2 per person), Eora, long-term care facilities and investment included: [Pichler et al. 2019](https://doi.org/10.1088/1748-9326/ab19e1) | Scope lies between the model's two. Consistent, loose (CO2 against energy) |
| Bus and rail pass, whole chain with vehicle making over energy at the vehicle | 1.96 (electricity as delivered), 1.86 (electricity as primary). Bus alone 1.66 before vehicle making | Road modes +63 %, rail +155 % over operation, US systems: [Chester and Horvath 2009](https://doi.org/10.1088/1748-9326/4/2/024008). Mixed by the pass's shares (89 % bus, 11 % rail): 1.73 | Model 8 to 13 % above |
| Telecom network | Operating recipe 45 kWh primary = 30 kWh electricity; whole chain 334 kWh (286 of it the service tail) | 17 kWh per mobile subscription, 62 per fixed line, European operators 2018, operation only: [Lundén et al. 2022](https://doi.org/10.3390/su14052637) (not read in full; figures from the authors' research brief). One mobile each and one fixed line per 2.13 persons (assumed) = 46 kWh electricity = 70 kWh primary | Recipe one third below operators' data. Whole chain 4.8 times the operators' figure, which leaves out equipment, buildings and bought services. Not confirmed |
| All Danish consumption over territorial energy | 1.27 (149 / 117 GJ, 2023) | Ten most developed of 44 countries average 1.185 in 2011, five world tables: [Akizu-Gardoki et al. 2021](https://doi.org/10.1016/j.jclepro.2020.123827) (not read in full) | Same direction. Denmark's own value not seen |

- None contradicts the count; none confirms it tightly.
- Telecom is the least supported service line (334 kWh, 2.7 % of the floor).
- Our World in Data's consumption-based energy series uses EXIOBASE 3.8.2, the same table as the model, so it is no independent check.

Coverage: the studies and JCGM 101 were read as automatic summaries of their full text (JCGM 101: the first 100,000 of 245,000 characters, which hold clause 5; clause 7.6 was not reached). Chester and Horvath's values per mode are in a figure that could not be read. Rodrigues et al. 2018 ([doi](https://doi.org/10.1021/acs.est.8b00632), not read in full) was used only for the order of country-level footprint uncertainty.

## Written into the paper (10 Dec)

White paper v2 draft (Claude Doc), new text only, no existing sentence changed:

- Section 9, after "What is assumed": run again from scratch; which figure a measurement standard reports (table); three kinds of uncertainty (table); the lines err together; the method error tested where it can be; the proportional rule for goods; recipe ranges against a standard scheme; service chains against outside studies (table); how the sources were read.
- Section 19, five rows added to "Known items for the next version of the count": which figure leads; shared method error on service chains; proportional rule for goods; telecom network; ranges of hot water, cold storage and the router.
- The headline stays 12,151 and the range 11,507 to 14,024, pending ruling 1.

## What this adds up to

- Done to standard: reproducible; Monte Carlo propagation; estimator, standard uncertainty and coverage intervals with their numerical error; kinds of uncertainty separated; recipe bands checked against a published scheme; the standards themselves re-read.
- Bounded, not settled: the shared method error on service chains (order supported by the model's own alternatives and a second table); the proportional rule (sized, not corrected).
- Not supported from outside: the telecom network's whole chain.
- Still the project's own: everything, until the outside check.

## Files (sent in the chat of 10 Dec)

`UBE_method_error_goods_ratio_by_class_2026-12-10.csv`, `UBE_cross_table_whole_chain_intensity_2026-12-10.csv`, `UBE_reporting_statistics_2026-12-10.csv`, `UBE_pedigree_first_pass_by_line_2026-12-10.csv`, `UBE_remaining_checks_2026-12-10.csv` (step 6).
