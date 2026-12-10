# The 12,176.8 kWh split by supply-chain layer (4 Dec 2026)

Page: "UBE supply chain layers", https://claude.ai/artifact/LBt7ATP7VUxPUgH8FCUL5q (private until DJ shares it).
Model: full-chain run of 4 Dec 2026 with the approved fixes, ruling B and the published device recipes (12,176.8142 kWh). Nothing in the model was changed; the layers only spread each line's figure.

## What a layer is

- Layer 0: energy used where each thing is used or made. The home's delivered electricity and heat, and the on-site energy of farms, factories, shops, hospitals, the building site, the waterworks, buses and trains.
- Layer 1: their direct suppliers. The power and heat plants behind that energy, materials, services, and the machines and buildings they wear out.
- Each further layer is one more step of suppliers. The layers are the terms of Leontief's series, (I − A)⁻¹ = I + A + A² + A³ + …

## Result, kWh per person per year

| Layer | kWh | Running total | Running share | Chains (links ≥ 1 %) | Industries reached |
|---|---:|---:|---:|---:|---:|
| 0 | 4,376.9 | 4,376.9 | 35.9 % | 636 | 300 |
| 1 | 2,516.4 | 6,893.3 | 56.6 % | 7,537 | 1,095 |
| 2 | 1,600.3 | 8,493.7 | 69.8 % | 81,678 | 2,248 |
| 3 | 1,191.3 | 9,684.9 | 79.5 % | 868,842 | 3,052 |
| 4 | 832.4 | 10,517.3 | 86.4 % | 9.2 million | 3,467 |
| 5 | 566.6 | 11,083.9 | 91.0 % | 99 million | 3,671 |
| 6 | 376.5 | 11,460.4 | 94.1 % | 1.1 billion | 3,771 |
| 7 | 247.5 | 11,707.9 | 96.1 % | 12 billion | 3,804 |
| 8 | 161.8 | 11,869.7 | 97.5 % | 126 billion | 3,828 |
| 9 | 105.6 | 11,975.3 | 98.3 % | 1.4 trillion | 3,839 |
| 10 and below | 201.5 | 12,176.8 | 100.0 % | 15 trillion at layer 10 | 3,845 |

Below layer 6 each layer is about 0.65 of the one above it.

## By need

| Need | Total | Layer 0 | Share at layer 0 | Half within layer | 90 % within layer |
|---|---:|---:|---:|---:|---:|
| Food | 2,815.7 | 855.9 | 30.4 % | 1 | 5 |
| Transport | 2,589.1 | 1,329.2 | 51.3 % | 0 | 5 |
| Healthcare (PROVISIONAL) | 1,534.8 | 274.2 | 17.9 % | 2 | 6 |
| Home | 1,331.1 | 198.4 | 14.9 % | 2 | 6 |
| Heat | 1,184.7 | 887.7 | 74.9 % | 0 | 1 |
| Clothing and bedding | 802.3 | 182.1 | 22.7 % | 2 | 6 |
| Home electricity | 680.8 | 429.3 | 63.1 % | 0 | 1 |
| Communication | 643.5 | 112.2 | 17.4 % | 2 | 6 |
| Hygiene and waste | 377.3 | 74.5 | 19.8 % | 2 | 6 |
| Water | 217.5 | 33.5 | 15.4 % | 2 | 6 |

Heat and home electricity have shallow roots. Healthcare, the home, clothing, communication, water and waste have deep ones: more is used at layer 1 than at layer 0.

## How each line was spread

- Energy carriers: delivered energy at the user (layer 0), the carrier's conversion one layer down, the energy industry's own purchases and capital below that.
- Danish industries: the Danish input-output table 2023 with capital, layer by layer. Imports and steps made abroad: EXIOBASE 3.8.2 (2011) with the capital-use matrix, layer by layer, weighted by Denmark's imports as in dk_world_link.py.
- Recipe figures from life-cycle studies are spread like the chain of the industry the model scales them with (the ratio rule implies this). Capital a source already holds is taken off in proportion to the capital part of that chain (an approximation).
- Shops and car trade at layer 0; wholesale at layer 1 (a choice: it supplies the shop).

## Checks (all from the runs)

- Every line rebuilt from its parts matches the model: largest gap 4.55 × 10⁻¹³ kWh. Total 12,176.8142.
- 40 layers computed; 0.064 kWh lies deeper.
- World classes, 40 layers against the closed-form multipliers: within 9.9 × 10⁻⁵ (the part deeper than 40 layers). Danish block: within 1.8 × 10⁻⁵.
- Chain counts of the ten needs add up to the basket's within 3.8 × 10⁻⁹.
- Model clone untouched (git status empty).

## Weak points

- A heated-greenhouse tomato burns most of its energy on site, but under the ratio rule it is spread like Danish farming's average chain, so it shows less at layer 0 than it uses there. The same holds for every recipe line.
- Chain counts depend on what counts as a link. Layer 5: 99 million with links worth ≥ 1 % of the buyer's output (shown on the page), 948 billion at ≥ 0.1 %, 6.6 × 10²¹ with every non-zero purchase. With every purchase, the chains reach 8,211 industries by layer 2: all but 12 of the 8,223 in the tables that make anything.
- No single chain carries much. The largest single supplier of the hospitals (Danish medicines) carries 100.8 of healthcare's 1,534.8 kWh; the largest single input of the home's construction (Danish glass, cement, concrete and bricks) carries 125.5 of 999.3.

## Files

- Scripts: worldtable/layers/layers.py (layers), counts.py (chains), roots.py (largest single branches), build_page.py and page/template.html (the page).
- Tables: UBE_Full_Chain_layers_by_need_2026-12-04.csv (40 layers by need, chains, industries), UBE_Full_Chain_layers_by_line_2026-12-04.csv (60 lines, layers 0 to 11 and the rest).
