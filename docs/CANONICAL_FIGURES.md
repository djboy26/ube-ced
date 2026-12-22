# Universal Basic Energy: canonical figures and corrections

**The authoritative reference for every number this programme publishes.** Supersedes any figure appearing in earlier UBE documents. Updated 22 Dec 2026 to model v0.3.3, the whole-supply-chain model of 8 Dec 2026 with DJ's rulings of 10, 19 and 22 Dec (59 lines, Leontief input-output with capital, 20,000 Monte Carlo draws). The model is released in this repository at `model/fullchain/` (v0.3.3); `bash model/fullchain/run.sh` rebuilds every figure below from the raw inputs except where a row says otherwise.

## The figures, in one place

**State the range first.** DJ's ruling of 10 Dec 2026: public statements lead with the 5–95 % range, not a single number. The central point (every input at its most likely value) is given beside it and is the figure the reproduction check uses.

| Quantity | Value | Basis |
|---|---|---|
| Danish decent living | **11,242 to 13,416 kWh per person per year** (5–95 %); central point 11,875, 32.5 kWh a day | Primary energy, whole supply chain, Danish 2023 technology. The UBE energy share is sized to this figure |
| Danish survival floor | **8,130 to 9,887 kWh per person per year** (5–95 %); central point 8,623 | Eight needs: food, water, heat and hot water, the home, kitchen/light/laundry, clothes and bedding, hygiene and waste, healthcare |
| Decent living adds | 2,985 to 3,667 kWh (5–95 %; central point 3,253; getting around 2,595; phone and internet 658) | Same model |
| Stated conventions, as scenarios | bus and rail keep all sea freight 12,736; food loss household-only 11,459 or cascade high 12,098 | Held at central and kept out of the range (ruling of 10 Dec 2026). Imported medicines left this list in v0.3.3: they are drawn, 0.15 (0 to 0.45) of the way from Danish-made to world chemicals. The two ends give 11,695 and 12,851 |
| Largest needs | food 2,757 (23.2 %), getting around 2,595 (21.9 %), healthcare 2,027 (17.1 %, provisional) | Share of 11,875 |
| Space heating and hot water | 1,185 kWh (10.0 % of 11,875) | Same model |
| Danish tomato, average kilo eaten in Denmark | about 10.4 kWh per kilogram (8.6 to 12.4) | Whole chain of line F_04 (82.6 kWh a person a year, band 67.8 to 97.8) over the fresh tomato eaten per person (about 7.9 kg); per route 3.40 (Almería) and 15.31 (heated Danish glasshouse). The division and the per-route figures are not scripted in `model/fullchain/` |
| Danish households unable to heat, 2023 | 6.9 per cent overall, 14.1 per cent of the poorest | Eurostat EU-SILC |

Healthcare is a provisional figure and must be caveated wherever it is cited. The ranges carry the uncertainty rulings of 10 Dec 2026 (`model/fullchain/out_1210/RULINGS_2026-12-10.md`) and DJ's rulings of 19 Dec 2026: the home's materials over a reference period of 80 years, and the telecom band up to the operators' own figure (`model/fullchain/notes/UBE_v0.3.2_Changes_2026-12-19.md`), and his ruling of 22 Dec 2026 on clothing, bedding and imported medicines (`model/fullchain/notes/UBE_v0.3.3_Changes_2026-12-22.md`).

**Figures of v0.3.2 superseded (22 Dec 2026):** decent living 11,196 to 13,356 (central point 11,870) and survival floor 8,094 to 9,822 (central point 8,621) are replaced by 11,242 to 13,416 (11,875) and 8,130 to 9,887 (8,623). Clothing falls from 627 to 378 kWh, bedding rises from 58 to 132 and healthcare from 1,855 to 2,027. The total hardly moves because the three nearly cancel; they were set one by one from their own evidence.

**Figures of v0.3.1 superseded (19 Dec 2026):** decent living 11,449 to 13,688 (central point 12,151) and survival floor 8,343 to 10,171 (central point 8,902) are replaced by 11,196 to 13,356 (11,870) and 8,094 to 9,822 (8,621). The home's materials were spread over 50 years, a cut-off convention; Danish building life cycle assessment recommends 80 to 120 years, and v0.3.2 uses 80.

**Ranges of 8 Dec 2026 superseded:** decent living 11,507 to 14,024 and survival floor 8,336 to 10,469 are replaced by 11,449 to 13,688 and 8,343 to 10,171.

Not recomputed on the whole-chain model, and so not current: the Tamil Nadu comparison (about 60 per cent of Denmark's, model v5) and the implied housing retrofit (127 to 286 billion euros).

## Corrections to previously circulated figures

This programme has published figures that were wrong. They are stated here rather than quietly replaced.

**Headline floor: 6,500 to 9,400 kWh, and model v5's 6,761 and 7,543 kWh, are superseded.** The whole-chain model gives 11,242 to 13,416 kWh for decent living and 8,130 to 9,887 for the survival floor (v0.3.3). The 10,700 to 12,000 range used in outreach in November 2026 is superseded by the same figures.

**Tomato: about 11 kWh/kg is superseded by about 10.4 kWh/kg** for the average kilo eaten in Denmark, on the whole-chain model.

**Largest term: "mobility and communication, 31.8 per cent" is superseded.** On the current model, getting around and phone and internet together are 3,253 kWh, 27.4 per cent of 11,875.

**Tomato: 4.77 kWh/kg and 18 kWh/kg are both withdrawn.** The first was delivered energy for open-field production; the second was greenhouse heating alone at the farm gate, which is the same error pointing the other way. The traced figure, delivered to a person in Denmark, is about 11 kWh/kg.

**Headline floor: 11,953 kWh per person per year is withdrawn.** It could not be reproduced from the model said to have produced it. Superseded by the interval of 6,500 to 9,400.

**Two document identifiers previously cited were wrong**, resolving to unrelated papers on anaerobic digestion and on grain irrigation in China. Both are retracted.


---

*Every figure carries a status in the programme's evidence dossier: LOCKED, VERIFIED, ACCEPTABLE, PROVISIONAL, ILLUSTRATIVE or REJECTED. Only a small fraction of the floor is independently VERIFIED, and the dossier says which.*
