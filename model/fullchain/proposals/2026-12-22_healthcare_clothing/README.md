# Proposal, 22 Dec 2026: healthcare (HC_02), clothing (T_01) and bedding (T_02)

**DJ adopted all three on 22 Dec 2026.** They are built into the model as v0.3.3 (`../../notes/UBE_v0.3.3_Changes_2026-12-22.md`). This folder is the record of the proposal as he read it: its scripts patch v0.3.2, so run them on commit 177283f, not on v0.3.3.

| Case | Decent living, central | 5 to 95 % | Survival floor, central | 5 to 95 % |
|---|---|---|---|---|
| v0.3.2, reproduced here | 11,869.9 | 11,195.7 to 13,355.9 | 8,620.6 | 8,094.0 to 9,822.0 |
| Clothing | 11,621.3 | 10,982.5 to 13,085.4 | 8,372.0 | 7,866.4 to 9,553.9 |
| Healthcare | 12,050.6 | 11,373.9 to 13,589.1 | 8,797.9 | 8,266.7 to 10,051.8 |
| Bedding | 11,943.1 | 11,290.5 to 13,437.8 | 8,693.8 | 8,178.5 to 9,910.6 |
| Clothing and healthcare | 11,802.1 | 11,164.7 to 13,319.8 | 8,549.3 | 8,043.2 to 9,790.7 |
| All three | 11,875.3 | 11,241.8 to 13,415.3 | 8,622.5 | 8,130.3 to 9,887.8 |

kWh of primary energy per person per year, 20,000 draws, the released seed.

| File | What it does |
|---|---|
| `run_case.py` | runs the released interval script with the proposed values, alone or together |
| `second_way.py` | recomputes every case from the released draws with a separate random stream (agrees within 0.5 %) |
| `clothing_evidence.py` | every clothing source on one boundary, kWh per kg |
| `healthcare_evidence.py` | scope, services and imported medicines against Eurostat |
| `eurostat_check/` | the calculation behind the Eurostat figures (scripts only) |
| `out/` | results of each case; the draws (9 MB each) are left out and come back with `run_case.py` |

```
python3 -B run_case.py clothing,bedding,healthcare out/clothing_bedding_healthcare     # needs the prepared inputs of model/fullchain/run.sh
python3 -B second_way.py <draws of a v0.3.2 run .npz> out
```

`eurostat_check/`, in a folder with an empty `fig/`: `getfig.sh` once per country code (table naio_10_fcp_ii4, 2023), then `figbuild.py`, `figio.py`, `figcalc.py`, `figen.py`, `clothing_purchases.py`, `national_total.py`. It also needs two Eurostat downloads: env_ac_co2fp for 2023 saved as `co2fp_world23.csv` and env_ac_pefa04 for 2021 to 2023 saved as `pefa04.csv`. Energy outside Europe is CO2 times an energy-to-CO2 ratio, so it is an estimate.
