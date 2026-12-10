# UBE full chain: frozen figure, double-counting audit and blind pass

4 December 2026. Denmark, one person, one year, whole-chain primary energy (kWh). Healthcare PROVISIONAL throughout. Nothing published.

## 1. Frozen figure (DJ's yes to the freeze sheet, re-run once)

**11,920.8 kWh per person per year.** 5th to 95th percentile 11,205 to 13,656; median 12,379.

| Step | kWh | Running total |
|---|---|---|
| Critical review of 3 December | | 11,965.5 |
| A. capital already inside published sources taken off | -54.3 | 11,911.2 |
| B. freight on imported goods | +80.3 | 11,991.4 |
| C. food's share of shop energy only | -194.9 | 11,796.6 |
| D. making of household appliances (new line) | +124.3 | 11,920.8 |

Regression: with A to D switched off the code returns 11,965.47.

## 2. Double counting: what remains

The audit (a fresh agent, read-only) found no double count built into the hybrid's rules. It found six small exact ones, one clash of conventions, and four items the data cannot settle. I re-ran every size below myself.

### 2a. Exact fixes (no judgement needed)

| # | What | kWh |
|---|---|---|
| 1 | Change C took the food share twice. Model v5's 1.4 MJ/kg already held an ASSUMED 60 % food share (Supply Chain Traces 7.1); C multiplied by 45.5 % again. Fix: scale by 45.5/60. | +108.6 |
| 2 | Food shops' energy sits again inside non-food trade margins (retail's average per krone). Fix: non-food shops at their own share. | -19.9 |
| 3 | Change B put import freight on imported water, waste and construction services. Fix: goods only. | -7.0 |
| 4 | Fuel delivery twice: energy supply's land and sea transport sits in its own chain, and the plant fuels' EN 52000-1 mark-ups already cover delivery. Fix: drop it from the chain. | -17.1 |
| 5 | Energy supply's own capital goods counted in its chain per kWh sold and again in users' capital. Fix: take them out of the output. | -7.5 |
| 6 | Hospital food and catering: the basket's diet already feeds every person every day. Fix: drop it from healthcare's first tier. | -26.3 |
| | **All six together** | **+31.1** |

Clean-up candidate: **11,952.0 kWh** (+0.26 %). Item 1 is my error of 4 December: I told DJ the 1.4 MJ/kg gave food all of retail's energy; it gave food an assumed 60 %.

### 2b. Ruling needed: waste burned in Danish power and heat plants

The electricity and heat factors count burned non-renewable waste as fuel (0.0725 per kWh of electricity, 0.1321 per kWh of district heat). The recipes count packaging plastic with its feedstock energy (83.1 MJ/kg). The same oil is counted twice.

| Option | Rule | Effect on the candidate |
|---|---|---|
| A | Waste-fired power and heat carry no waste fuel (the cut-off rule of the LCA sources; the model already gives industrial surplus heat no fuel). Factors 1.512 to 1.440 and 1.230 to 1.098 | -228.9 kWh, total 11,723.1 |
| B | Keep the statistic's factors; packaging polyethylene carries no feedstock (43 of 83.1 MJ/kg) | -81.1 kWh, total 11,870.9 |

### 2c. Open, cannot be settled from the data (each can only lower the figure)

| What | At most | Why open |
|---|---|---|
| Freight on imports also booked in imported transport services (change B) | -159 | Statistics Denmark corrects this in one global row; this table has none. Settle with Eurostat's cif/fob row or by asking Statistics Denmark |
| Capital already inside sources not yet read (v5 lines, material makers, cucumbers, furnishings, nuts) | -187 | sources silent or unread; the low case switch gives -70 |
| Lorry to the shop in food recipes vs wholesale and retail transport in the shops line | -57 | the 300 km haul cannot be split into supplier-paid and shop-paid legs |
| Transport to site in building materials vs construction's own transport | -52 | the material source gives no transport share |
| Telecom: whole industry's electricity on the person (scope, known since v5) | -23 | allocation by subscriber or by value is a choice |

Checked and clear: vehicle making vs repairs in the pass (TR_02 is manufacture only on the evidence), water inside recipes, telecom vs devices, the per-krone rule, healthcare's energy vs household energy, the home vs construction capital, laptop vs other electronics, leased vehicles, furnishings vs appliances.

## 3. Blind pass

Two fresh agents, given only functional units and the whole-chain convention, estimated 14 groups (80 % of the basket) and two factors from open sources.

| Group | Model (frozen) | Blind: central (low to high) | Verdict | Reason for a gap |
|---|---|---|---|---|
| Food production, 24 lines | 2,193 | 2,150 (1,950 to 2,850) | agrees |  |
| Healthcare (PROVISIONAL) | 1,566 | 1,260 (1,060 to 1,730) | inside the range |  |
| Bus and rail pass: energy and its chain | 1,550 | 1,420 (1,150 to 1,790) | inside the range |  |
| Bus and rail pass: operators' other purchases and capital | 701 | 245 (180 to 400) | gap, model x2.86 | model: land transport's average purchases per kWh of its fuel (the per-krone route gives 620 at 2.5 DKK/pkm); checker: DSB and bus-contract accounts at EU-only multipliers |
| Dwelling: structure and envelope | 1,071 | 660 (340 to 1,450) | inside the range | life: model 50 years, checker 80 (the checker gets 975 at 50 years) |
| Clothing | 754 | 270 (160 to 420) | gap, model x2.79 | source: model 410 MJ/kg (Mistra, Sandin and others), checker 180 MJ/kg (Ecobalyse, global input-output); shop share 130 vs 35 |
| Food shops and wholesale | 598 | 310 (250 to 420) | gap, model x1.93 | model's purchases and wholesale (435) follow what Danes actually spend on food; checker gave the basket 65 % of it; the C fix raises the model to 706 |
| Telecom network | 336 | 390 (340 to 515) | gap, model x0.86 | scope: checker 175 for households only, 390 for all domestic users |
| Household waste | 216 | 142 (76 to 266) | inside the range |  |
| Making the pass's vehicles | 168 | 78 (49 to 143) | gap, model x2.16 | model's recipe is v5's, 'from memory of the LCA literature'; bus-heavy pass |
| Wastewater | 163 | 82 (63 to 114) | gap, model x1.98 | both model routes agree (ratio 378, spending 372 for wastewater and waste); checker's multipliers are EU-only |
| Making appliances | 124 | 190 (100 to 390) | inside the range | model's 50 % share is ASSUMED |
| Water supply | 56 | 37 (28 to 59) | inside the range |  |
| Making phone and laptop | 54 | 205 (80 to 435) | gap, model x0.26 | model LOW: v5 notes its phone source is final energy, unconverted (110 MJ a phone); laptop life 4 years against the source's 10 |
| Electricity, primary per kWh at the socket | 1.596 | 1.62 (1.35 to 1.95) | agrees | |
| District heat, primary per kWh at the radiator | 1.314 | 1.23 (0.95 to 1.55) | inside the range | |
| **Sum of the 14 groups** | **9,549** | **7,439** | **blind -22 %** | |

Reading:
- 7 of 14 groups agree or land inside the blind range; both factors do. Telecom sits just under the blind low (336 against 340).
- The model is **too low** on phone and laptop. Its own v5 notes flag the source.
- The model is high on five groups (pass operators' tail, clothing, shops, vehicles, wastewater). Two causes recur: the checker's service multipliers count energy used inside the EU plus a flat 12 % for the rest (its own words), so its tails run low; and three choices a red team will push on: the dwelling's 50-year life, the clothing source, and the shops line following what Danes actually spend on food.
- Not fully blind: both checkers saw the old project instructions (phone 62 kWh/yr, electricity 1.6) loaded into their context. They say they did not use them. Treat the phone and electricity agreement as weaker evidence.

## 4. What stays open

- Rulings above (2b), and DJ's yes to the six fixes (2a). One re-run of figure, sensitivity and interval follows.
- Re-source two recipes the blind pass flags and the model's own notes already doubt: phone and laptop making, vehicle making.
- The shops line's scope: its purchases and wholesale (435 kWh) follow Danes' actual food spending, not the basket's; the calculator page must scale this part with the visitor's diet.
- Step 12 is not passed: over the compared groups the blind total sits 22 % below the model. Red team and an outside person still to come.

Coverage: the blind figures are the two checkers' own reports; I re-ran none of their arithmetic and read none of their sources. The audit read the Statistics Denmark texts and the Hammond and Jones boundary through automatic summaries.
