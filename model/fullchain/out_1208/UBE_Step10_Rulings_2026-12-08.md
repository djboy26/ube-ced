# Step 10 ruling sheet (8 Dec 2026, evening)

Headline after the red-team fixes: **11,831.2 kWh** per person per year (was 11,846.0). Range 11,092–13,500.

## Step 8: blind recalculation against the model

The blind agent built the basket from the plain-words spec with its own sources and never saw the model.

| Need | Model | Blind | Gap | Main reason |
|---|---:|---:|---:|---|
| Food | 2,755 | 2,509 | −246 | shops F_25: 704 vs 450 (assumed basket share × 1.6); other food lines agree (2,050 vs 2,059) |
| Transport | 2,594 | 2,435 | −159 | vehicles 345 vs 263; car and bus routes differ |
| Healthcare | 1,535 | 2,473 | +938 | model counts health services only (medical goods, 320, left out); blind converts carbon to energy |
| Home | 1,394 | 1,429 | +35 | |
| Heat | 1,185 | 1,092 | −93 | district-heat factor 1.23 vs 1.17 |
| Clothing and bedding | 685 | 717 | +32 | both near 425 MJ/kg (Sandin 2019) |
| Communication | 656 | 431 | −225 | network 334 (Danish telecom industry, whole chain) vs 207 (Finnish network electricity scaled) |
| Home electricity | 414 | 386 | −28 | factor 1.51 vs 1.48 |
| Water, waste, hygiene | 615 | 413 | −202 | waste 215 vs 52 (blind: process energy only) |
| **Total** | **11,831** | **11,885** | **+54 (0.5 %)** | |

- Test passed: gap far under 10 %.
- The close total is partly luck. Group gaps run 5–60 % and cancel each other (healthcare up, food, communication and waste down). The blind check confirms the scale, not each line.

## Step 9: red team

All 10 "wrong" items fixed (`redteam_1208/report.md`). Headline −14.8 kWh. Debatable choices below.

## Decisions for DJ

| # | Item | kWh | Options | Recommendation |
|---|---|---|---|---|
| R1 | Source swaps as one batch: fridge-freezer 98 → 57.4; laptop electricity 21 → 28.7; bicycle recipe; cooking band top 350 → 174; aluminium 121.7 MJ/kg (122.1 after red-team W10); polyethylene 68.3 MJ/kg net; shellfish yields; toilet paper 9.7 kg (weak); bus making kept (ESU route −60 not taken); clothing kept at 4.0 kg × ~410 MJ/kg (blind confirms) | net about −80 | all yes / item by item | all yes |
| R2 | Appliance making C_04 | 199.2 | A recipe (EU ecodesign studies), money route 123 as band low; B money route 123 (assumed 50 % share); C recipe without the whole-chain uplift 131 | A |
| R3 | Healthcare (PROVISIONAL) | 1,535 → 1,855 | A add medical goods bought outside the health industry (households' medicines, aids, glasses; the state's medicine subsidies): +320; B services only, band top widened to 2,500; C take the blind's 2,470 | A |
| R4 | Car fuel carries the land-transport industry's tail (red team D2) | about 100–170 | A keep: stands in for car upkeep (repairs, tyres, insurance), counted nowhere else; B drop it | A |

## Information, no ruling needed

| Item | Note |
|---|---|
| Household size | Millward-Hopkins' per-household items assume larger households; the model divides by 2.13 (locked). Public text must say so |
| Waste HY_07 (215) | Red team and blind both point lower (to about 50). Stays for v1, flagged; in list A for the next version |
| Grain weight (O5) | 90 kg from the v5 taxonomy: grain or bread weight unknown; up to −60. List A |
| Shops F_25, telecom network CM_01 | Blind lower by 254 and 127; model's figures come from Danish statistics; the blind's from an assumed basket share (shops) and Finnish network data (telecom). Kept |
| Possible double counts (O2, O4) | margins vs shop energy, upkeep inside vehicle studies vs transport tail: bounded by the sensitivity rows (−306, −88) |

## DJ's rulings (8 Dec 2026, evening)

| # | Ruling | Effect |
|---|---|---|
| R1 | Source swaps approved as one batch | already in the model |
| R2 | Appliance making by the recipe (199.2); money route (123.1) is the band's low end | band 149–256 |
| R3 | Medical goods bought outside the health industry added to healthcare (still PROVISIONAL); band covers all imported medicines at the world chemicals figure | +320.1; healthcare 1,854.9 (1,649–2,643) |
| R4 | Car fuel keeps the land-transport tail, as a stand-in for car upkeep | no change |

Headline after the rulings: **12,151.4 kWh** (5–95 % 11,507–14,024). Blind recalculation 11,885 (−2.2 %).
