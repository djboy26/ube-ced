# Firm supply: Denmark's windless weeks

How much wind, sun and storage carries the Danish part of the UBE count through every hour of 37 weather years, and of eleven years of measured output. The result, its tests and its limits are in [NOTE.md](NOTE.md) (22 Dec 2026).

## Files

| File | What it does | Time |
|---|---|---|
| `firmsupply.py` | the hourly model: demand, wind and sun, heat stores, batteries, hydrogen | |
| `reproduce.py` | the design sizes, the hardest weeks, the plant for 10,000 people | 15 s |
| `stress_test.py` | the "What could break it" table, energy used abroad, output at measured yields, unsold surplus | 40 s |
| `measured_test.py` | both fleets on Danish output measured from January 2016 to 11 December 2026 | 25 s |
| `extra_checks.py` | winters, sizing on single years, neighbours' wind, perfect foresight; with `optimise`, the grey line of Figure 1 | 20 s; optimiser about 12 min |
| `v033_check.py` | the store sizes with the demand of model v0.3.3 | 50 s |
| `demand_inputs.py` | reads the demand inputs out of `../fullchain`; needs no download | seconds |
| `fetch_measured.py` | downloads and sums Energinet's measured output and capacity | under a minute, longer if the service asks to wait |
| `draw_figures.py` | the three figures | 15 s |
| `independent_check.py` | a second dispatch program, written by a separate AI session that checked the study | about 6 min |

`demand_inputs_v0.3.2.json` holds the inputs the note was run on, `demand_inputs_v0.3.3.json` those of the current model. `results/` keeps the tables and printouts of the runs, `figures/` the figures. In the tables "reference" is the note's lean fleet, and "full fleet" or "ube_fleet" its larger fleet.

`results/independent_check_printout.txt` is the checking session's own printout. Where its labels speak of "the note's 43" and "author's way", they mean the first version of the note, which was corrected after that check.

## Rerun

```
pip install numpy pandas pyarrow numba scipy matplotlib
export UBE_FIRM_DATA=/path/to/inputs
mkdir run && cd run && python3 ../reproduce.py
```

The tables go to the folder you run from. `reproduce.py` should print a hydrogen store of 1683.399 GWh for the reference fleet and 523.523 GWh for the full fleet.

## Inputs

About 700 MB, not kept here. Put them in the folder that `UBE_FIRM_DATA` names.

| Source | Files | Needed by |
|---|---|---|
| PECD 2021.3, [10.5281/zenodo.7224854](https://doi.org/10.5281/zenodo.7224854) | `PECD-2021.3-country-Onshore-2030.parquet`, `PECD-2021.3-country-Offshore-2030.parquet`, `PECD-2021.3-country-LFSolarPV-2030.parquet`, `PECD-country-demand_national_estimates-2025.parquet` | all runs |
| When2Heat on PECD, [10.5281/zenodo.13962246](https://doi.org/10.5281/zenodo.13962246) | the hourly country files of `spaceHeat_2020` and `airSourceRadiator_2030`, 1982 to 2018, unpacked into `w2h/` | all runs |
| Energinet, Energi Data Service | `eds/measured.csv` and `eds/capacity.csv`, made by `python3 fetch_measured.py $UBE_FIRM_DATA/eds` | `measured_test.py`, `stress_test.py`, `independent_check.py` |
| Open Power System Data, [When2Heat 2023-07-27](https://data.open-power-system-data.org/when2heat/2023-07-27/) | `when2heat.csv`, saved as `eds/w2h.csv` | `measured_test.py`, `independent_check.py` |
| Victoria and Andresen, [10.5281/zenodo.3253876](https://doi.org/10.5281/zenodo.3253876) and [10.5281/zenodo.2613651](https://doi.org/10.5281/zenodo.2613651) | `onshore_wind_1979-2017.csv`, `offshore_wind_1979-2017.csv`, `pv_optimal.csv` | `stress_test.py`, `independent_check.py` |

## Licence

Code MIT. The note, tables and figures CC BY 4.0. The two `demand_inputs_*.json` files come from the whole-chain model, which uses EXIOBASE, so they are CC BY-SA 4.0 (see `LICENSE-DATA.md`).
