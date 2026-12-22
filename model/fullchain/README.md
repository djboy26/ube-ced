# Whole-chain model, Denmark 2023 (v0.3.3, 22 Dec 2026)

The primary energy a person in Denmark needs in a year for a decent life, counted through every supply
chain behind it: the goods and services themselves, the industries that make and move them, and the
capital those industries wear out. Published in release v0.3.0 of `ube-ced`; v0.3.1 adds DJ's uncertainty
rulings of 10 Dec 2026 (`out_1210/RULINGS_2026-12-10.md`), which change the ranges and leave every central value as it was.
v0.3.2 (released 19 Dec 2026) carries two rulings of DJ's of 19 Dec 2026: the home's materials are spread
over a reference period of 80 years instead of 50, and the top of the telecom network's band reaches the operators' own figure
(`notes/UBE_v0.3.2_Changes_2026-12-19.md`, outputs in `out_1219/`).
v0.3.3 carries DJ's ruling of 22 Dec 2026 on three inputs: clothing at 60 kWh per kg of garment instead of 113.9, bedding at the same
60 instead of 19.5, and imported medicines at 0.15 of the way from Danish-made to world chemicals instead of 0
(`notes/UBE_v0.3.3_Changes_2026-12-22.md`, outputs in `out_1222/`). The released figures stay v0.3.2's (11,870; 11,196 to 13,356)
until v0.3.3 is released.
Corrections from the paper review of 22 Dec 2026 (`notes/UBE_v0.3.3_Paper_Review_Fixes_2026-12-22.md`) change no figure of the basket. They correct
what it is compared with: Danes use 40,534 kWh a person today, not 41,731, because household energy had been counted twice.

This model replaces model v5 (`../wave4/ube_model_v5/`, 6,761 kWh) as the source of the project's figures.
v5 stays in the repository unchanged: it counts each good's own recipe only, and it is still the core's
conformance target.

## Figures

kWh of primary energy per person per year, Danish 2023 grid, 20,000 draws, seed 20260907, with the rulings of 10, 19 and 22 Dec (v0.3.3, `out_1222/`).

| | Lines | 5–95 % range | Central point | Mean ± standard deviation |
|---|---:|---|---:|---:|
| **Decent living** | 59 | **11,255 to 13,426** | 11,888 | 12,300 ± 663 |
| Survival floor | 49 | **8,141 to 9,900** | 8,635 | 8,985 ± 536 |
| Decent living adds (transport, communication) | 10 | 2,985 to 3,667 | 3,253 | 3,315 ± 207 |
| Recipes alone, before the whole-chain step | 59 | | 7,452 | |

- **The range is the headline** (DJ's ruling of 10 Dec 2026). The central point is kept for reproduction: `run.sh` checks it to 1e-9.

- **Central point** is every input at its most likely value. It sits near the 28th percentile of the draws, because more bands reach up than down.
- **Stated conventions, held at central** (ruling 2): no sea freight in bus and rail; the central food-loss regime. As scenarios: bus and rail keep all sea freight 12,748; food loss household-only 11,471, cascade high 12,111.
- **Imported medicines** are drawn since v0.3.3 (0.15, band 0 to 0.45, between Danish-made and world chemicals). The two ends give 11,707 and 12,863.
- **Least supported line:** the telecom network (336 kWh), whole chain 7.4 times its operating recipe, not confirmed by outside data (ruling 4). Since v0.3.2 the top of its band reaches the operators' European 58.5 kWh a person (Lundén et al. 2022); the central value is unchanged.
- **Proportional rule for goods:** measured slope 0.36, not 1; sized at −486 to +537 kWh on the 962 kWh it added in v0.3.1, not corrected (ruling 5).
- **Healthcare is PROVISIONAL** (1,692 to 2,582 kWh, central point 2,027). It is carried by the health industry's whole chain per krone, not by a recipe.
- 11,888 kWh a year is 32.6 kWh a day.
- **Against what Danes use now** (40,534 kWh, counted the same way): 29.3 %, 5–95 % range 27.5 to 32.7 % with both sides drawn together; survival floor 21.3 %, 19.9 to 24.1 %.
- **Other contents and electric travel**, each as one case beside the result: `out_1222/basket/basket_scenarios.csv`.
- The home's materials are spread over 80 years (ruling of 19 Dec 2026); 100 and 120 years give 11,783 and 11,697 (`tools/period_scenarios.py`).
- The survival floor holds eight needs: food, water, heat and hot water, the home, home electricity (kitchen, light, laundry), clothing and bedding, hygiene and waste, healthcare. Decent living adds getting around, and phone and internet.

### By need

| Need | Recipe | Whole chain | 5 % | 95 % |
|---|---:|---:|---:|---:|
| Food | 1,955 | 2,757 | 2,589 | 3,165 |
| Transport | 1,770 | 2,595 | 2,346 | 2,919 |
| Healthcare (PROVISIONAL) | 818 | 2,027 | 1,692 | 2,582 |
| Heat and hot water | 1,119 | 1,185 | 998 | 1,498 |
| Home | 562 | 1,113 | 885 | 1,438 |
| Clothing and bedding | 330 | 522 | 431 | 696 |
| Communication | 282 | 658 | 587 | 808 |
| Home electricity | 395 | 414 | 387 | 503 |
| Hygiene and waste | 171 | 398 | 303 | 537 |
| Water | 51 | 218 | 167 | 292 |
| **Total** | **7,452** | **11,888** | | |

All 59 lines with their ranges: `out_1222/intervals/basket_intervals_lines.csv` (v0.3.2: `out_1219/`; v0.3.1: `out_1210/`; recipe basis per line: `out_1208/UBE_Floor_lines_2026-12-08.csv`, whose ranges are those of 8 Dec).

## How it is built

Three layers, each a published method.

1. **Recipes (matrix model, `matrix_dk/`).** 59 lines of a Danish basket, each a quantity times its energy,
   solved as ε = e (I − A)⁻¹ with the core of this repository (`ube_ced`). Stages 1 to 4 build it from
   Statistics Denmark tables, a dwelling heat balance and published life-cycle recipes; stage 5
   (`stage5_sources_1208.py`) overlays the source review of 8 Dec and the clothing and bedding values of 22 Dec. Every record carries value, low, high,
   unit, status and source (`matrix_dk/stage3/system_full.yaml`, changes in `stage5_changes.csv`).
2. **World table (`worldtable/prep_money.py`, `capital.py`).** EXIOBASE 3.8.2, 2011, product by product,
   with the capital-use matrix for EXIOBASE 3.8.2 (Zenodo 7073276) closed into the inter-industry matrix. Energy is the
   table's "Energy Carrier Net Total" (energy counted where it is used), world 537.8 EJ (about 149,400 billion kWh); the "Energy Inputs from Nature" row (549.6 EJ)
   is loaded but not used for the chain. The "Energy Carrier Supply: Total" row is read once, for the energy content of five imported fuels
   behind their upstream tails (`dk_world_link.py` line 60). Spectral radius 0.861.
3. **Danish block and whole chain (`worldtable/dk_*.py`, `basket_full_chain.py`).** Statistics Denmark's
   2023 input-output table (69 industries) with Danish energy accounts, linked to the world table for
   imports, with capital. Each line receives the chain its recipe leaves out, by one of seven declared
   rules (column `rule` of the line table): the carrier's own chain, an industry's purchases and capital
   per unit of its direct energy, a goods class ratio, or the whole chain per krone for services.

The rules, their alternatives and the size of each alternative are in `notes/UBE_Full_Chain_Route_and_World_Tables_2026-12-01.md`,
`notes/UBE_Full_Chain_Critical_Review_2026-12-03.md` and the sensitivity table (`out_1208/step7/basket_sensitivity.json`).

## Run it

Python 3.10 or later with numpy, scipy, pandas and pyyaml (the stored outputs were made with Python 3.13.18,
numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, pyyaml 6.0.3). About 4 GB of memory and 4 GB of disk.

```bash
pip install -e ".[test]" scipy pandas          # from the repository root
# fetch the two inputs, see worldtable/data/README.md
bash model/fullchain/run.sh                     # about 5 minutes: world arrays, Danish block, basket, 20,000 draws three times
bash model/fullchain/run.sh out_run --with-matrix   # also rebuilds matrix stages 1-4 (about 15 more minutes)
```

`run.sh` ends with `tools/check_release.py`, which compares the run with the stored outputs (`out_1222/`, v0.3.3)
to 1e-9 relative and fails if their rounded central, 5 % and 95 % (11,888, 11,255 and 13,426) do not come out. A checkout of the
v0.3.2 tag reproduces 11,870, 11,196 and 13,356 against `out_1219/`, and one of the v0.3.1 tag reproduces 12,151, 11,449 and 13,688 against `out_1210/` with a plain `run.sh`. `out_1208/` keeps the outputs of 8 Dec,
before the rulings.
`tools/survival_floor.py` prints the survival floor and decent-living split from the same lines and draws.

### Reproduction record

| Run | Machine | Result |
|---|---|---|
| 8 Dec 2026 | cloud workspace | 12,151.355385 (the stored outputs) |
| 10 Dec 2026 | second machine, from raw data | 12,151.355385; line table byte for byte; draws to 1e-13 |
| 10 Dec 2026 | v0.3.0 code, from raw data | identical to 8 Dec (`RELEASE_CHECK.md`) |
| 10 Dec 2026 | v0.3.1 code with the rulings, from raw data | 12,151.355385; 11,449 to 13,688 (`RELEASE_CHECK.md`) |
| 19 Dec 2026 | cloud workspace, v0.3.1 then v0.3.2 from raw data | 12,151.355385 against `out_1210/`; then 11,869.861275, 11,195.7 to 13,355.9 (`out_1219/`) |
| 19 Dec 2026 | independent check in a separate session, v0.3.2 from raw data | 11,869.861275; PASSED against `out_1219/` (`notes/UBE_v0.3.2_Changes_2026-12-19.md`) |
| 22 Dec 2026 | cloud workspace, v0.3.2 then v0.3.3 from raw data | 11,869.861275 against `out_1219/`; then the first draft of v0.3.3, 11,875.305394, 11,241.8 to 13,415.6, run twice |
| 22 Dec 2026 | independent check in a separate session, first draft of v0.3.3 from raw data | 11,875.305394; PASSED |
| 22 Dec 2026 | cloud workspace, v0.3.3 with the ruling on clothing's capital | 11,887.775630, 11,255.2 to 13,425.9 (`out_1222/`), run twice |
| 22 Dec 2026 | independent check in a separate session, the same version from raw data | 11,887.775630; PASSED against `out_1222/` (`notes/UBE_v0.3.3_Changes_2026-12-22.md`) |
| 22 Dec 2026 | cloud workspace, with the corrections from the paper review, from raw data | 11,887.775630, 11,255.2 to 13,425.9, unchanged; Danish consumption 40,533.9 |

## Inputs and provenance

| Input | Where | Licence |
|---|---|---|
| EXIOBASE 3.8.2 IOT 2011 pxp | Zenodo 5589597, not in the repository | CC BY-SA 4.0 |
| Capital use, EXIOBASE 3.8.2 | Zenodo 7073276, not in the repository | CC BY 4.0 |
| Eurostat nrg_d_hhq, Denmark 2023 (scenarios only) | `worldtable/data/eurostat_nrg_d_hhq_DK_2023.json` | Eurostat, reuse with attribution |
| Statistics Denmark: NAIO1F, ENE2MU1N, ENE2MU2N, ENE2HA, ENE3H, FAM55N, FOLK1A | `../wave4/ube_model_v5/_dsdata/` with fetch log | Statistics Denmark open data, attribution |
| Recipe values from published studies | cited per record in `matrix_dk/stage3/system_full.yaml`, `stage5_changes.csv`, `worldtable/lca_recipes.py` | values cited, texts not redistributed |

What the recipe energy rests on (the 7,738 kWh of v0.3.1; v0.3.2 has 131 kWh less in the home's materials; v0.3.3 has 215 less in clothing and 61 more in bedding): Danish statistic or standard default 34 %; assumed quantity,
share or yield 34 %; published value 17 %; published life-cycle study 7 %; assumed energy value 5 %;
carried from model v5 4 %. Inventory of every assumed input: `review_1208/assumed_inventory_after_rulings.csv`.

## Uncertainty

- Every recipe record and every chain input has a low and a high; draws are PERT (rulings of 4 Dec).
- One shared draw of ±25 % carries the error of the proportional-tail method itself: 46 % of the variance (45 % in v0.3.3).
- Three choices of scope are taken out of the draws by ruling 2, when they were 18.5 % of the variance. Two are still held and reported as scenarios; imported medicines are drawn again since v0.3.3 (2.4 % of the variance).
- Statistics in the JCGM 101:2008 form: mean 12,300 ± 663 (5.4 %). The headline stays the central value (ruling 1).
  Monte Carlo error on the interval ends 8 to 15 kWh; the two halves of the run agree within 32 kWh at the interval ends (v0.3.3).
- What the range is: the model's 5–95 % range with the errors of separate lines treated as independent, not a 90 % confidence statement about the true value.
- Two assumptions carry much of the width: the ±25 % and the independence of recipe errors. With ±0 the range is 11,514 to 13,119, with ±50 % 10,674 to 14,012, with recipe errors linked by evidence status 10,808 to 13,900 (`out_1222/intervals/interval_variants.csv`).
- Full treatment, its tests and its limits: `notes/UBE_Uncertainty_To_Scientific_Standard_2026-12-10.md`.

## Checks done

| Check | Result |
|---|---|
| Blind recalculation from a plain-words spec, own sources (8 Dec) | 11,885 kWh, −2.2 % from 12,151; groups differ 5 to 60 % and partly cancel (`out_1208/UBE_Blind_Recalculation_2026-12-08.md`, `blind_1208/`) |
| Whole chain run from start to finish on the stored Danish block, on every push (`tests/test_fullchain_run.py`) | equal to `out_1222/` to 1e-9 |
| Red team, 10 items found wrong, all fixed (8 Dec) | −14.8 kWh (`out_1208/UBE_RedTeam_Report_2026-12-08.md`) |
| World table closure rerun from raw files (10 Dec) | every figure of 1 Dec reproduced |
| Level against Millward-Hopkins et al. 2020 | 2.4 times their best-technology final-energy minimum, close to their less-advanced, higher-demand case |

## Open, and stated as open

| Item | Effect |
|---|---|
| Healthcare by the health industry's chain per krone | PROVISIONAL; residential care would add 1,423 kWh |
| Telecom network line (336) | kept, least supported line; band top at the operators' European figure since v0.3.2; rebuild from Danish operator data in a later version |
| Proportional rule for goods (slope 0.36) | kept, sized, not corrected |
| Cold-storage band starts at its central value | not ruled |
| Waste service HY_07 (216) | blind and red team both point near 50, a physical route without purchases and capital; the model's own money route gives 286 for waste and wastewater together against 289 by ratios; kept, flagged |
| Home reference period (80 years, ruled 19 Dec) | 50 years gives 12,170, 100 gives 11,783, 120 gives 11,697; ranges only for 80 |
| Capital taken off clothing's recipe | dropped in v0.3.3 (ruled 22 Dec): no source of the new recipe states that it counts capital, and one rests on databases that may include some. At most 12.5 kWh could be counted twice |
| Clothing's high end (113.9 kWh per kg) | one report, about 1.5 times a step build from the same group; the process behind the gap is unresolved |
| World table is 2011 | Danish block is 2023; ratio 2023/2011 is a band input (9 % of variance) |

## Folders

| Folder | What |
|---|---|
| `matrix_dk/` | recipe model, stages 1 to 5, with stored stage tables |
| `worldtable/` | world table, Danish block, whole-chain basket, intervals, sensitivity, scenarios, what Danes use now (`comparator.py`), the travel lines' derivation (`transport_trace.py`); `dk_stored/` keeps the block's inputs |
| `out_1222/` | stored outputs of v0.3.3 (current): clothing, bedding, imported medicines |
| `out_1219/` | stored outputs of v0.3.2: home over 80 years, telecom band |
| `proposals/` | the proposal of 22 Dec 2026 behind v0.3.3, with its evidence and scripts |
| `out_1210/` | stored outputs of v0.3.1, with the uncertainty rulings of 10 Dec, and the rulings record |
| `out_1208/` | stored outputs of 8 Dec, the step-7 rerun note, ruling sheets, red-team and blind reports |
| `review_1208/` | inventory of assumed inputs |
| `blind_1208/` | the blind recalculation, its spec and code |
| `notes/` | dated working notes, 28 Nov to 22 Dec 2026, kept as written (figures in early notes are superseded) |
| `tools/` | run wrapper that keeps every draw, range under other assumptions, survival-floor split, release check, period scenarios of the home |

Scripts keep their working form; the only edit for publication is that paths are found relative to this
folder (one header line per script).

## Licence

Code MIT. Documents CC BY 4.0. Results derived from EXIOBASE (`out_1222/`, `out_1219/`, `worldtable/dk_stored/world_link.npz`, `proposals/*/out/`, `out_1210/`, `out_1208/`, `matrix_dk/stage*/`,
`review_1208/`, `blind_1208/` tables, and anything `run.sh` writes) are adaptations of a CC BY-SA 4.0
database and are released under **CC BY-SA 4.0**. Attribution: Stadler et al. (2018), EXIOBASE 3, Journal of
Industrial Ecology 22(3):502–515; the EXIOBASE 3.8.2 capital-use matrix (Zenodo 7073276); Statistics Denmark.
