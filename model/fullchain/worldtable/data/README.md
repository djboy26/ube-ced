# Inputs not held in this repository

Fetch both from Zenodo and put them here before `bash ../../run.sh`.

| Input | Zenodo record | Licence | File | MD5 | Put at |
|---|---|---|---|---|---|
| EXIOBASE 3.8.2, monetary IOT 2011, product by product | [10.5281/zenodo.5589597](https://doi.org/10.5281/zenodo.5589597) | CC BY-SA 4.0 | `IOT_2011_pxp.zip` (735,815,690 bytes) | `da353441b542bec95f6c29ecabae79e7` | unzip into `exio382/` so that `exio382/IOT_2011_pxp/Z.txt` exists (A.txt is not needed) |
| Capital use matrix for EXIOBASE 3.8.2 | [10.5281/zenodo.7073276](https://doi.org/10.5281/zenodo.7073276) | CC BY 4.0 | `Kbar_exio_v3_8_2_2011_cfc_pxp.mat` (19,698,116 bytes) | `0fdfe2f4c28a0effbf6d143f94ca79a6` | `capital/` (or set `UBE_KBAR=<path>`) |

Statistics Denmark tables are already in the repository under `model/wave4/ube_model_v5/_dsdata/`.
