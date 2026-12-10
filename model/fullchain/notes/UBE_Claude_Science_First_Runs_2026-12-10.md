# Claude Science on UBE: first recorded runs (10 Dec 2026)


## Headline of the day

The 8 Dec model was run again, unchanged, on another machine from the raw data. It reproduces itself.

| Figure | Stored 8 Dec | Rerun 10 Dec |
|---|---|---|
| Whole chain, kWh per person per year | 12,151.355385 | 12,151.355385 (gap 3e-11) |
| Recipes | 7,738.425002 | 7,738.425002 |
| 59-line table | | identical byte for byte |
| 5 %, median, 95 % of 20,000 draws | 11,506.7 / 12,695.3 / 14,024.4 | the same; every number of the interval file equal to 1e-13 |
| Matrix stages 1 to 4, rebuilt in a scratch folder | | system files identical byte for byte |
| 8 Dec overlay and step breakdown | | identical byte for byte |
| World arrays rebuilt from the raw table | | inputs bit-identical, multipliers equal to 1e-12 |
| Danish block | | arrays equal to 4e-18; two text files differ in the last decimals only (1e-13) |
| Sensitivity table | | equal to 1e-13 |

Limit of this result: it shows the model is reproducible. It does not show its inputs are right; the same sources, assumptions and bands went in.

## 1. Where the model lives now

- Before today the 8 Dec model existed only in the cloud workspace of the chat "Tool review steps and decisions".
- Now on the laptop, `projects\UBE research\CALCULATIONS\model_workspace_2026-12-10\`:
  - `model_workspace_2026-12-10.zip` (the model, 2,135 files; large arrays left out, they rebuild in about a minute)
  - `MANIFEST.txt`
  - `UBE_model_rerun_2026-12-10.zip` (RERUN.md with the commands and the figures that must come out, the wrapper, the logs, the rerun outputs, all 20,000 draws by line, the result tables)
- Not pushed to the public repo. That waits for the final paper (ruling of 9 Dec).

## 2. What the draws say (measured, 20,000 draws, seed 20260907)

| Quantity | Value |
|---|---|
| Sum of the 59 line variances over the variance of the total | 41.2 % |
| Lines moving together | 58.8 % |
| Mean correlation between two lines | 0.066 (0.085 weighted by spread) |
| Mean correlation between two needs | 0.120 |
| Share of draws below the central value | 23.6 % |
| Standard deviation of the total | 769.5 kWh; skewness 0.20 |

Share of the total's variance by need (own spread plus co-movement, adds to 100): healthcare 27.7, food 25.8, home 14.1, transport 13.6, clothing and bedding 4.9, communication 4.6, heat 3.4, hygiene and waste 3.4, water 2.2, home electricity 0.3.

- Healthcare, communication, transport and water move together (correlations 0.30 to 0.40): they are the lines carried by an industry's tail, which the one shared method draw scales together.
- Heat and home electricity are almost uncorrelated with everything else (0.00 to 0.02).
- The morning's approximation from the printed table (41.1 % and 0.085) was right to the decimal.

## 3. The two lines whose central sits below their own 5 % bound: explained

- Cold storage (A_03) and the home router (CM_02). 4.45 % and 2.96 % of draws fall below the central value.
- Cause, read in `stage5_changes.csv`: both recipe bands start at the central value (cold storage 57.38 with low 57.38; router 29 with low 29, DJ's ruling of 8 Dec). A draw can only raise them. The small downside is the electricity factor's ±3 %.
- By design for the router. For cold storage it is a modelling choice that has not been ruled on: the published reference serves as both the central and the low end.

## 4. Audit of the 59-line floor table (`UBE_Floor_lines_2026-12-08.csv`)

| Check | Result |
|---|---|
| Sum of whole-chain lines | 12,151.0 against the headline 12,151.4 (lines are rounded to 0.1) |
| Sum of recipe lines | 7,738.5 against 7,738.4 |
| Printed factor against whole chain / recipe, 59 lines | 0 mismatches beyond rounding |
| Ten need totals against the by-need table | all within 0.5 kWh |
| Same value appearing in two places (0.1 kWh) | 13 found, 12.7 expected by chance: no copy pattern |

## 5. World table closure, rerun from the raw files (EXIOBASE 3.8.2, 2011, product by product)

MD5 of the joined zip da353441b542bec95f6c29ecabae79e7, the value recorded on 1 Dec as matching Zenodo. Code written fresh for this check.

| Figure | 1 Dec record | Rerun 10 Dec |
|---|---|---|
| World energy taken from nature | 549.6 EJ | 549.6 EJ |
| World energy where it is used | 537.8 EJ | 537.8 EJ |
| Denmark without ships | 789.4 PJ | 789.4 PJ |
| World output | 105.8 trillion EUR | 105.78 |
| Leontief identity | exact | world gap −2.3e-11 % |
| Spectral radius | 0.861 | 0.8608 |
| Capital used up, world | 8.90 trillion EUR | 8.90 |
| Capital goods bought inside the using region | 93.9 % | 93.9 % |

## 6. Practical notes for the next run

- The cloud machine is enough: world arrays 1 minute, Danish block and basket 15 seconds, 20,000 draws 70 seconds. Only matrix stage 4 is slow (100,000 draws, 15 minutes) and it is not needed for the headline.
- Zenodo is not reachable from the cloud machine (network rule); data comes from the laptop copy.
- The scripts carry the path `/home/claude/work` inside. A link to the unpacked folder is enough.
- The cloud machine starts Python with PYTHONSAFEPATH set; the matrix scripts then need their own folder on PYTHONPATH.
- The Claude Science service on the laptop has not started; on Windows it would be a virtual machine that reads attached files only.

## 7. Still open

- Cold storage: rule whether the published reference is the low end of its band or its middle.
- Claude Science export of today: `ube-whole-chain-rerun-2026-12-10` (front page with 18 numbers checked against the cells that printed them, notebook, log). Sent in the chat of 10 Dec.

## Files sent in the chat of 10 Dec

`UBE_floor_lines_audit_2026-12-10.csv`, `UBE_world_table_closure_rerun_2026-12-10.json`, `UBE_whole_chain_rerun_lines_2026-12-10.csv`, `UBE_draws_by_line_2026-12-10.csv`, `UBE_draws_correlation_between_needs_2026-12-10.csv`, `UBE_model_rerun_2026-12-10.zip`, the Claude Science export zip and its README.
