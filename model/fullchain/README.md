# Whole-chain model, Denmark 2023 (v0.3.2, 19 Dec 2026)

The primary energy a person in Denmark needs in a year for a decent life, counted through every supply
chain behind it: the goods and services themselves, the industries that make and move them, and the
capital those industries wear out. Published in release v0.3.0 of `ube-ced`; v0.3.1 adds DJ's uncertainty
rulings of 10 Dec 2026 (`out_1210/RULINGS_2026-12-10.md`), which change the ranges and leave every central value as it was.
v0.3.2 (merged 19 Dec 2026, not yet released) carries two rulings of DJ's of 19 Dec 2026: the home's materials are spread
over a reference period of 80 years instead of 50, and the top of the telecom network's band reaches the operators' own figure
(`notes/UBE_v0.3.2_Changes_2026-12-19.md`, outputs in `out_1219/`). The released figures stay v0.3.1's (12,151; 11,449 to 13,688)
until v0.3.2 is released.

This model replaces model v5 (`../wave4/ube_model_v5/`, 6,761 kWh) as the source of the project's figures.
v5 stays in the repository unchanged: it counts each good's own recipe only, and it is still the core's
conformance target.

## Figures

kWh of primary energy per person per year, Danish 2023 grid, 20,000 draws, seed 20260907, with the rulings of 10 Dec and 19 Dec (v0.3.2, `out_1219/`).

| | Lines | 5–95 % range | Central point | Mean ± standard deviation |
|---|---:|---|---:|---:|
| **Decent living** | 59 | **11,196 to 13,356** | 11,870 | 12,238 ± 652 |
| Survival floor | 49 | **8,094 to 9,822** | 8,621 | 8,925 ± 524 |
| Decent living adds (transport, communication) | 10 | 2,985 to 3,671 | 3,249 | 3,312 ± 208 |
| Recipes alone, before the whole-chain step | 59 | | 7,607 | |

- **The range is the headline** (DJ's ruling of 10 Dec 2026). The central point is kept for reproduction: `run.sh` checks it to 1e-9.

- **Central point** is every input at its most likely value. It sits near the 30th percentile of the draws (29.5), because more bands reach up than down.
- **Stated conventions, held at central** (ruling 2): imported medicines made the Danish way; no sea freight in bus and rail; the central food-loss regime. As scenarios: medicines at the world chemicals figure 13,026; bus and rail keep all sea freight 12,730; food loss household-only 11,454, cascade high 12,093.
- **Least supported line:** the telecom network (334 kWh), whole chain 7.4 times its operating recipe, not confirmed by outside data (ruling 4). Since v0.3.2 the top of its band reaches the operators' European 58.5 kWh a person (Lundén et al. 2022); the central value is unchanged.
- **Proportional rule for goods:** measured slope 0.36, not 1; sized at −486 to +537 kWh on the 962 kWh it adds, not corrected (ruling 5).
- **Healthcare is PROVISIONAL** (1,545 to 2,314 kWh, central point 1,855). It is carried by the health industry's whole chain per krone, not by a recipe.
- 11,870 kWh a year is 32.5 kWh a day.
- The home's materials are spread over 80 years (ruling of 19 Dec 2026); 100 and 120 years give 11,765 and 11,679 (`tools/period_scenarios.py`).
- The survival floor holds eight needs: food, water, heat and hot water, the home, home electricity (kitchen, light, laundry), clothing and bedding, hygiene and waste, healthcare. Decent living adds getting around, and phone and internet.

### By need

| Need | Recipe | Whole chain | 5 % | 95 % |
|---|---:|---:|---:|---:|
| Food | 1,955 | 2,755 | 2,587 | 3,159 |
| Transport | 1,770 | 2,594 | 2,346 | 2,922 |
| Healthcare (PROVISIONAL) | 818 | 1,855 | 1,545 | 2,314 |
| Heat and hot water | 1,119 | 1,185 | 996 | 1,492 |
| Home | 562 | 1,112 | 883 | 1,447 |
| Clothing and bedding | 485 | 685 | 502 | 930 |
| Communication | 282 | 656 | 585 | 807 |
| Home electricity | 395 | 414 | 388 | 503 |
| Hygiene and waste | 171 | 398 | 303 | 535 |
| Water | 51 | 217 | 166 | 292 |
| **Total** | **7,607** | **11,870** | | |

All 59 lines with their ranges: `out_1219/intervals/basket_intervals_lines.csv` (v0.3.1: `out_1210/`; recipe basis per line: `out_1208/UBE_Floor_lines_2026-12-08.csv`, whose ranges are those of 8 Dec).

## How it is built

Three layers, each a published method.

1. **Recipes (matrix model, `matrix_dk/`).** 59 lines of a Danish basket, each a quantity times its energy,
   solved as ε = e (I − A)⁻¹ with the core of this repository (`ube_ced`). Stages 1 to 4 build it from
   Statistics Denmark tables, a dwelling heat balance and published life-cycle recipes; stage 5
   (`stage5_sources_1208.py`) overlays the source review of 8 Dec. Every record carries value, low, high,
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
bash model/fullchain/run.sh                     # about 3 minutes: world arrays, Danish block, basket, 20,000 draws
bash model/fullchain/run.sh out_run --with-matrix   # also rebuilds matrix stages 1-4 (about 15 more minutes)
```

`run.sh` ends with `tools/check_release.py`, which compares the run with the stored outputs (`out_1219/`, v0.3.2)
to 1e-9 relative and fails if their rounded central, 5 % and 95 % (11,870, 11,196 and 13,356) do not come out. A checkout of the
v0.3.1 tag reproduces 12,151, 11,449 and 13,688 against `out_1210/` with a plain `run.sh`. `out_1208/` keeps the outputs of 8 Dec,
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

## Inputs and provenance

| Input | Where | Licence |
|---|---|---|
| EXIOBASE 3.8.2 IOT 2011 pxp | Zenodo 5589597, not in the repository | CC BY-SA 4.0 |
| Capital use, EXIOBASE 3.8.2 | Zenodo 7073276, not in the repository | CC BY 4.0 |
| Statistics Denmark: NAIO1F, ENE2MU1N, ENE2MU2N, ENE2HA, ENE3H, FAM55N, FOLK1A | `../wave4/ube_model_v5/_dsdata/` with fetch log | Statistics Denmark open data, attribution |
| Recipe values from published studies | cited per record in `matrix_dk/stage3/system_full.yaml`, `stage5_changes.csv`, `worldtable/lca_recipes.py` | values cited, texts not redistributed |

What the recipe energy rests on (the 7,738 kWh of v0.3.1; v0.3.2 has 131 kWh less in the home's materials): Danish statistic or standard default 34 %; assumed quantity,
share or yield 34 %; published value 17 %; published life-cycle study 7 %; assumed energy value 5 %;
carried from model v5 4 %. Inventory of every assumed input: `review_1208/assumed_inventory_after_rulings.csv`.

## Uncertainty

- Every recipe record and every chain input has a low and a high; draws are PERT (rulings of 4 Dec).
- One shared draw of ±25 % carries the error of the proportional-tail method itself: 46 % of the variance.
- Three choices of scope are held as stated conventions and reported as scenarios (ruling 2); before that they were 18.5 % of the variance.
- Statistics in the JCGM 101:2008 form: mean 12,238 ± 652 (5.3 %). The headline stays the central value (ruling 1).
  Monte Carlo error on the interval ends 8 to 15 kWh; the two halves of the run agree within 20 kWh.
- Full treatment, its tests and its limits: `notes/UBE_Uncertainty_To_Scientific_Standard_2026-12-10.md`.

## Checks done

| Check | Result |
|---|---|
| Blind recalculation from a plain-words spec, own sources (8 Dec) | 11,885 kWh, −2.2 % from 12,151; groups differ 5 to 60 % and partly cancel (`out_1208/UBE_Blind_Recalculation_2026-12-08.md`, `blind_1208/`) |
| Red team, 10 items found wrong, all fixed (8 Dec) | −14.8 kWh (`out_1208/UBE_RedTeam_Report_2026-12-08.md`) |
| World table closure rerun from raw files (10 Dec) | every figure of 1 Dec reproduced |
| Level against Millward-Hopkins et al. 2020 | 2.4 times their best-technology final-energy minimum, close to their less-advanced, higher-demand case |

## Open, and stated as open

| Item | Effect |
|---|---|
| Healthcare by the health industry's chain per krone | PROVISIONAL; residential care would add 1,385 kWh |
| Telecom network line (334) | kept, least supported line; band top at the operators' European figure since v0.3.2; rebuild from Danish operator data in a later version |
| Proportional rule for goods (slope 0.36) | kept, sized, not corrected |
| Cold-storage band starts at its central value | not ruled |
| Waste service HY_07 (215) | blind and red team both point near 50, a physical route without purchases and capital; the model's own money route gives 285 for waste and wastewater together against 288 by ratios; kept, flagged |
| Home reference period (80 years, ruled 19 Dec) | 50 years gives 12,151, 100 gives 11,765, 120 gives 11,679; ranges only for 80 |
| World table is 2011 | Danish block is 2023; ratio 2023/2011 is a band input (9 % of variance) |

## Folders

| Folder | What |
|---|---|
| `matrix_dk/` | recipe model, stages 1 to 5, with stored stage tables |
| `worldtable/` | world table, Danish block, whole-chain basket, intervals, sensitivity |
| `out_1219/` | stored outputs of v0.3.2 (current): home over 80 years, telecom band |
| `out_1210/` | stored outputs of v0.3.1, with the uncertainty rulings of 10 Dec, and the rulings record |
| `out_1208/` | stored outputs of 8 Dec, the step-7 rerun note, ruling sheets, red-team and blind reports |
| `review_1208/` | inventory of assumed inputs |
| `blind_1208/` | the blind recalculation, its spec and code |
| `notes/` | dated working notes, 28 Nov to 19 Dec 2026, kept as written (figures in early notes are superseded) |
| `tools/` | run wrapper that keeps every draw, survival-floor split, release check, period scenarios of the home |

Scripts keep their working form; the only edit for publication is that paths are found relative to this
folder (one header line per script).

## Licence

Code MIT. Documents CC BY 4.0. Results derived from EXIOBASE (`out_1219/`, `out_1210/`, `out_1208/`, `matrix_dk/stage*/`,
`review_1208/`, `blind_1208/` tables, and anything `run.sh` writes) are adaptations of a CC BY-SA 4.0
database and are released under **CC BY-SA 4.0**. Attribution: Stadler et al. (2018), EXIOBASE 3, Journal of
Industrial Ecology 22(3):502–515; the EXIOBASE 3.8.2 capital-use matrix (Zenodo 7073276); Statistics Denmark.
