# Release check, v0.3.0 (10 Dec 2026)

This folder, exactly as committed, run from the raw inputs on a clean Linux machine (4 cores, Python 3.13.18,
numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, pyyaml 6.0.3) with `bash model/fullchain/run.sh`.

| Input | Check |
|---|---|
| EXIOBASE 3.8.2 `IOT_2011_pxp.zip` | MD5 da353441b542bec95f6c29ecabae79e7 (the Zenodo value) |
| `Kbar_exio_v3_8_2_2011_cfc_pxp.mat` | MD5 0fdfe2f4c28a0effbf6d143f94ca79a6 |

| Figure | Stored 8 Dec | This release |
|---|---|---|
| Whole chain, kWh per person per year | 12,151.355385 | 12,151.355385 |
| Recipes | 7,738.425002 | 7,738.425002 |
| 5 % / median / 95 % / mean, 20,000 draws | 11,506.7 / 12,695.3 / 14,024.4 / 12,722.2 | the same |
| Draws below the central value | 23.6 % | 23.6 % |
| Survival floor (49 lines), central and 5–95 % | 8,902.1; 8,336.2 to 10,469.1 | the same |
| 59-line table | | identical byte for byte |
| Basket, sensitivity and interval files | | equal to 1e-9 relative (`tools/check_release.py`: PASSED) |
| Matrix stages 1 to 4 rebuilt from source (`run.sh … --with-matrix`, 100,000 draws) | | every stage table identical byte for byte; stage-4 system equal to `stage3/system_full_stage4.yaml` |
| Matrix stage 5 overlay and line breakdown (`matrix_dk/stage3/`) | | identical byte for byte (also run in CI, `tests/test_fullchain.py`) |

What this shows: the published code turns the published inputs into the published figures. It does not show
that the inputs, assumptions and bands are right; those are reviewed in `out_1208/` and `notes/`.
