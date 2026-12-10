# Whole-chain model, Denmark 2023 (state of 8 Dec 2026)

The primary energy a person in Denmark needs in a year for a decent life, counted through every supply
chain behind it: the goods and services themselves, the industries that make and move them, and the
capital those industries wear out. Published in release v0.3.0 of `ube-ced`.

This model replaces model v5 (`../wave4/ube_model_v5/`, 6,761 kWh) as the source of the project's figures.
v5 stays in the repository unchanged: it counts each good's own recipe only, and it is still the core's
conformance target.

## Figures

kWh of primary energy per person per year, Danish 2023 grid, 20,000 draws, seed 20260907.

| | Lines | Central | 5 % | 95 % | Mean ± standard deviation |
|---|---:|---:|---:|---:|---:|
| **Decent living** | 59 | **12,151** | 11,507 | 14,024 | 12,722 ± 770 |
| Survival floor | 49 | 8,902 | 8,336 | 10,469 | 9,367 ± 651 |
| Decent living adds (transport, communication) | 10 | 3,249 | 3,010 | 3,728 | 3,355 ± 218 |
| Recipes alone, before the whole-chain step | 59 | 7,738 | | | |

- **Central** is every input at its most likely value. It sits at the 24th percentile of the draws, because more bands reach up than down.
- **Healthcare is PROVISIONAL** (1,855 kWh, 1,649 to 2,643). It is carried by the health industry's whole chain per krone, not by a recipe.
- 12,151 kWh a year is 33.3 kWh a day.
- The survival floor holds eight needs: food, water, heat and hot water, the home, home electricity (kitchen, light, laundry), clothing and bedding, hygiene and waste, healthcare. Decent living adds getting around, and phone and internet.

### By need

| Need | Recipe | Whole chain | 5 % | 95 % |
|---|---:|---:|---:|---:|
| Food | 1,955 | 2,755 | 2,275 | 3,306 |
| Transport | 1,770 | 2,594 | 2,372 | 2,983 |
| Healthcare (PROVISIONAL) | 818 | 1,855 | 1,649 | 2,643 |
| Home | 694 | 1,394 | 1,087 | 1,849 |
| Heat and hot water | 1,119 | 1,185 | 1,037 | 1,486 |
| Clothing and bedding | 485 | 685 | 504 | 931 |
| Communication | 282 | 656 | 583 | 805 |
| Home electricity | 395 | 414 | 387 | 503 |
| Hygiene and waste | 171 | 398 | 305 | 537 |
| Water | 51 | 217 | 167 | 293 |
| **Total** | **7,738** | **12,151** | | |

All 59 lines with their bands and recipe basis: `out_1208/UBE_Floor_lines_2026-12-08.csv`.

## How it is built

Three layers, each a published method.

1. **Recipes (matrix model, `matrix_dk/`).** 59 lines of a Danish basket, each a quantity times its energy,
   solved as ε = e (I − A)⁻¹ with the core of this repository (`ube_ced`). Stages 1 to 4 build it from
   Statistics Denmark tables, a dwelling heat balance and published life-cycle recipes; stage 5
   (`stage5_sources_1208.py`) overlays the source review of 8 Dec. Every record carries value, low, high,
   unit, status and source (`matrix_dk/stage3/system_full.yaml`, changes in `stage5_changes.csv`).
2. **World table (`worldtable/prep_money.py`, `capital.py`).** EXIOBASE 3.8.2, 2011, product by product,
   with the capital-use matrix for EXIOBASE 3.8.2 (Zenodo 7073276) closed into the inter-industry matrix. Energy is the
   table's "Energy Inputs from Nature". World 549.6 EJ, spectral radius 0.861.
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

`run.sh` ends with `tools/check_release.py`, which compares the run with the stored outputs of 8 Dec
(`out_1208/`) to 1e-9 relative and fails if 12,151, 11,507 or 14,024 does not come out.
`tools/survival_floor.py` prints the survival floor and decent-living split from the same lines and draws.

### Reproduction record

| Run | Machine | Result |
|---|---|---|
| 8 Dec 2026 | cloud workspace | 12,151.355385 (the stored outputs) |
| 10 Dec 2026 | second machine, from raw data | 12,151.355385; line table byte for byte; draws to 1e-13 |
| 10 Dec 2026 | this release's code, from raw data | see `RELEASE_CHECK.md` |

## Inputs and provenance

| Input | Where | Licence |
|---|---|---|
| EXIOBASE 3.8.2 IOT 2011 pxp | Zenodo 5589597, not in the repository | CC BY-SA 4.0 |
| Capital use, EXIOBASE 3.8.2 | Zenodo 7073276, not in the repository | CC BY 4.0 |
| Statistics Denmark: NAIO1F, ENE2MU1N, ENE2MU2N, ENE2HA, ENE3H, FAM55N, FOLK1A | `../wave4/ube_model_v5/_dsdata/` with fetch log | Statistics Denmark open data, attribution |
| Recipe values from published studies | cited per record in `matrix_dk/stage3/system_full.yaml`, `stage5_changes.csv`, `worldtable/lca_recipes.py` | values cited, texts not redistributed |

What the recipe energy rests on (7,738 kWh): Danish statistic or standard default 34 %; assumed quantity,
share or yield 34 %; published value 17 %; published life-cycle study 7 %; assumed energy value 5 %;
carried from model v5 4 %. Inventory of every assumed input: `review_1208/assumed_inventory_after_rulings.csv`.

## Uncertainty

- Every recipe record and every chain input has a low and a high; draws are PERT (rulings of 4 Dec).
- One shared draw of ±25 % carries the error of the proportional-tail method itself: 37 % of the variance.
- By kind: method 45.4 %, parameters 35.4 %, choices of scope 18.5 %, interactions 0.6 %.
- Statistics in the JCGM 101:2008 form: mean 12,722 ± 770 (6.0 %), 95 % interval 11,295 to 14,312; with the
  three scope choices held at central 12,529 ± 671. Monte Carlo error on the interval ends 8 to 15 kWh.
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
| Headline as central (12,151) or as JCGM mean (12,722) | DJ ruled 12,151 on 10 Dec; the mean is reported beside it |
| Scope choices inside the band or as scenarios; hot-water band; telecom network line (334); proportional rule for goods | open (uncertainty rulings 2 to 5) |
| Cold-storage band starts at its central value | not ruled |
| Waste service HY_07 (215) | blind and red team both point near 50; kept, flagged |
| World table is 2011 | Danish block is 2023; ratio 2023/2011 is a band input (9 % of variance) |

## Folders

| Folder | What |
|---|---|
| `matrix_dk/` | recipe model, stages 1 to 5, with stored stage tables |
| `worldtable/` | world table, Danish block, whole-chain basket, intervals, sensitivity |
| `out_1208/` | stored outputs of 8 Dec, the step-7 rerun note, ruling sheets, red-team and blind reports |
| `review_1208/` | inventory of assumed inputs |
| `blind_1208/` | the blind recalculation, its spec and code |
| `notes/` | dated working notes, 28 Nov to 10 Dec 2026, kept as written (figures in early notes are superseded) |
| `tools/` | run wrapper that keeps every draw, survival-floor split, release check |

Scripts keep their working form; the only edit for publication is that paths are found relative to this
folder (one header line per script).

## Licence

Code MIT. Documents CC BY 4.0. Results derived from EXIOBASE (`out_1208/`, `matrix_dk/stage*/`,
`review_1208/`, `blind_1208/` tables, and anything `run.sh` writes) are adaptations of a CC BY-SA 4.0
database and are released under **CC BY-SA 4.0**. Attribution: Stadler et al. (2018), EXIOBASE 3, Journal of
Industrial Ecology 22(3):502–515; the EXIOBASE 3.8.2 capital-use matrix (Zenodo 7073276); Statistics Denmark.
