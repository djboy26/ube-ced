# UBE matrix model: build plan (28 Nov 2026)

Read this together with `claude/UBE_Tool_Review_Steps_2026-11-28.md`. It CHANGES one ruling recorded there: the route. Stage 1's result is in `claude/UBE_Matrix_Stage1_Denmark_2026-11-28.md`.

Status at the end of 28 Nov: **stage 1 built and solved; stages 2 to 4 not started.** Nothing pushed, deployed or published.

## The ruling (DJ, 28 Nov, later the same day)

- First pick in chat: launch on the reviewed v5, rebuild on the matrix after.
- Then a tap in the doc ("Rebuild on the matrix first"), a question about what the options mean, and the final word in chat: "build the matrix model then, if that is our goal anyway?"
- So the route is now: **rebuild Denmark on the matrix first, then launch.** Claude had recommended the other order and said so; DJ chose with that on the table.
- The public calculator stays on v5 with its "await independent checking" label until the matrix model replaces it (Claude's call, stated to DJ). No patch of v5's range is planned.
- Everything else in the steps file stands: the eight ready tests, the 38-line deep trace, five paired sittings, the 10% threshold.

## DJ's rulings of 28 Nov, evening ("1, GO matrix 2- A+ custom (open to user input) 3- A , 4)- A 5) -B")

| # | Ruling |
|---|---|
| 1 | GO: build the matrix model, stage 1 first (built the same day) |
| 2 | Worked baskets: the four proposed (average resident; adult living alone; family of four, per person; Danish habits) plus a custom basket open to the visitor's own input |
| 3 | Lighting, laundry and clothing move to their published values (at review step 3) |
| 4 | Each of the 13 single sums gets a unit; healthcare and upkeep stay sums behind a tick |
| 5 | Conventions become a switch on the page; the visitor picks |

Sitting 1's three calls are therefore closed.

## What "the matrix model" means here

- The method DJ approved on 29 Oct (artifact "UBE Calculation Method"): a background system for Denmark (shared processes with their loops) plus a foreground recipe per basket good, merged into one system and solved by the core (`ube_ced` v0.2.0 in djboy26/ube-ced: `load_system`, `solve`, `stress`, `propagate`, `battery`, `conform`, `report`).
- Format: one YAML system (`examples/reference_condition/system.yaml` is the pattern): `declaration` (functional unit, place, instant, boundary notes, named conventions), `processes` (name, unit), `coefficients` (input, output, value, low, high, unit, status, source), `external` (kWh entering per unit of a process, with tags). A basket is a second YAML or a process of its own.
- Rule that decides the design: each good's number must come OUT of its recipe. A model that takes v5's line totals and spreads them over steps would reproduce v5 by construction and prove nothing (it would break DJ's no-fitting rule).

## What already exists to build on

| Asset | Where | What it gives | Limit |
|---|---|---|---|
| The core | public repo, `ube_ced/` | Solver, checks, report | `scenario()` cannot switch one tagged source of a process with several external records |
| Stage 1 generator and solver script | project docs `claude/UBE_Matrix_Stage1_build_stage1.py`, `claude/UBE_Matrix_Stage1_analyse_stage1.py` | Denmark's electricity, district heat, heat pumps, pump fuel, shop heat and the 18 metered lines, one system file per convention set | Plant-fuel supply chains and capital goods not inside yet |
| 29 supply-chain trees | laptop: `UBE research\REPORTS\research\outputs\_calculator\10_chains_food.json` (8), `11_chains_home.json` (10), `12_chains_goods.json` (6), `13_chains_extra.json` (5), schema `00_CHAIN_SCHEMA.md`, review `20_review_chains.md` (Physics Validator, 30 Sep) | The structure of each family's chain down to nature sources, with sources cited | They are SHARES of each line's v5 total, so they give the shape of a recipe, never its numbers |
| Tomato | project docs `UBE_Tomato_Tree_Model.md`, `UBE_Tomato_Route_Almeria_Copenhagen.md`; laptop `CALCULATIONS\ube-tomato-source.zip` | A 179-process tree and the audited Almería route (2.55 kWh/kg) | The market-mix 11.33 has no open derivation |
| Danish input-output layer | repo `model/wave4/ube_model_v5/io_model_v5.py`, `_dsdata/` | Healthcare, and economy-wide multipliers | Own solver (`linalg.py`), monetary units; uses electricity 1.6 and district heat 1.08 |
| Model v5 | repo | The comparison target, line by line | Frozen |

## The four stages

| Stage | What gets built | Share of 7,543 | Status |
|---|---|---|---|
| 1 | Denmark's shared energy system and the 18 metered-energy lines (3,832.6 kWh in v5) | 50.8% | **Built 28 Nov: 3,661.8 kWh on the current statistic. See the stage 1 doc** |
| 2 | Healthcare from the national input-output tables as one provisional process (782.2 kWh) | 10.4% | Next. Data in hand |
| 3 | Recipes for the 22 largest remaining goods: C_01, F_05, F_03, F_01, F_07, T_01, TR_02, F_13, F_18, F_04, F_09, F_16, F_23, C_03, C_02, F_11, F_21, F_12, F_08, HY_07, HY_01, F_17 (2,638 kWh). Also the place for plant-fuel supply chains and capital goods | 35.0% | To be sourced good by good; the long stage |
| 4 | The last 18 small goods at database values with their labels (291 kWh). Then one solve, stress, range, conformance against v5 line by line, and the report the calculator reads | 3.8% | Data in hand |

Done when: every line's number comes from its own recipe and each difference from v5 is explained (line by line), the eight ready tests pass, and DJ has seen the work.

How the review walk maps: sitting 1 (the basket) gives the final demand. Sitting 2 (28 Nov) covered steps 4 and 5 (conversion, losses) for the metered lines, with stage 1. Step 3 (energy per unit) becomes the recipes of stage 3. Steps 6 to 8 become the background system, healthcare and the solve. Step 9 is the calculator reading the core's report. Step 11 is the solve and the comparison with v5.

The seven "Method and tool" tasks in Asana (29 Oct) now apply.

## Calls still open

- Which electricity factor the matrix carries for Denmark 2023: the measured pair (electricity 1.42, district heat 1.08; Claude's pick) or v5's locked 1.6. Not blocking. Asked in the Sitting 2 tab.
- The default position of the page switch (Claude set it to the statistic's own counting; DJ can overrule).
- R-85's range (6,841 to 9,890) against the page's (6,670 to 9,940): no longer patched in v5; the matrix model produces its own range.

## Weak spots

- Stage 3 is an estimate of scope, not of time. Twenty-two recipes need published inventories in physical units; food is the hardest part. "Weeks" is untested.
- A process matrix of this size still cuts off services and machinery upstream. The approved method lets a database value stand at the edge once the tiers have converged; where that edge sits has to be declared per good.
- Stage 1 is nearly a tree (self-loops and one cross-link). The matrix earns its keep from stage 3 on.
- Stage 1's statistic values were read from PDFs by an automated reader; a human check of Energistatistik 2024 pages 21, 23, 25 and 27 is owed.

## Tool knowledge

- Staged on 28 Nov from the laptop to `/mnt/user-data/uploads/UBE research/REPORTS/research/outputs/_calculator/`: the chain schema, the review, the four chain files and `basket.json`.
- Counts used above come from `survival_goods_results_v5.csv` (59 headline lines = 58 floor lines + HC_02).
- Claude Doc "UBE tool review: the steps": tabs The plan, Sitting 1, Sitting 2 (tab id cbe50e18-a715, body node 52ce9fca-5e51).
