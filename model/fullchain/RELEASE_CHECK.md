# Release check, v0.3.1 (10 Dec 2026)

v0.3.1 applies DJ's uncertainty rulings of 10 Dec (`out_1210/RULINGS_2026-12-10.md`). The central figures do not move; the
bands do. Run from the raw inputs on a clean Linux machine (4 cores, Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5,
pyyaml 6.0.3) with `bash model/fullchain/run.sh`, wall time 2 min 9 s.

| Input | Check |
|---|---|
| EXIOBASE 3.8.2 `IOT_2011_pxp.zip` | MD5 da353441b542bec95f6c29ecabae79e7 (the Zenodo value) |
| `Kbar_exio_v3_8_2_2011_cfc_pxp.mat` | MD5 0fdfe2f4c28a0effbf6d143f94ca79a6 |

| Figure | v0.3.0 | v0.3.1 |
|---|---|---|
| Whole chain, kWh per person per year | 12,151.355385 | 12,151.355385 |
| Recipes | 7,738.425002 | 7,738.425002 |
| 5 % / median / 95 % / mean, 20,000 draws | 11,506.7 / 12,695.3 / 14,024.4 / 12,722.2 | 11,448.7 / 12,502.6 / 13,687.7 / 12,526.1 |
| Draws below the central value | 23.6 % | 30.3 % |
| Survival floor (49 lines), central and 5–95 % | 8,902.1; 8,336.2 to 10,469.1 | 8,902.1; 8,343.0 to 10,171.1 |
| Halves of the run, 5–95 % | | 11,457 to 13,692 and 11,437 to 13,678 |
| 59-line table | | identical to v0.3.0 byte for byte |
| Sensitivity file (one-at-a-time scenarios, all low 10,726.8, all high 15,780.0) | | equal to v0.3.0 to 1e-9 |
| Basket and interval files | | equal to `out_1210/` to 1e-9 relative (`tools/check_release.py`: PASSED) |

What changed in the draws: imported medicines, buses' share of sea freight and the food-loss regime are held at central as
stated conventions (scenarios in `out_1210/intervals/basket_intervals.json`, key `conventions`); hot water's band is the
pedigree default ×/÷1.27. Pass `choices_drawn` as the third argument to `worldtable/basket_intervals.py` to draw the
choices again as in v0.3.0.

What this shows: the published code turns the published inputs into the published figures. It does not show that the
inputs, assumptions and bands are right; those are reviewed in `out_1208/`, `out_1210/` and `notes/`.

The v0.3.0 check (matrix stages 1 to 5 rebuilt byte for byte) still holds: v0.3.1 changes nothing upstream of the intervals.
