# Stored inputs of the Danish block

A copy of what `run_all.sh` rebuilds into `worldtable/dk/` from the raw files, kept so that the whole chain can be run and tested without downloading EXIOBASE (736 MB).

| File | What | From |
|---|---|---|
| `dk_block.npz`, `dk_meta.json`, `fd.npz` | Danish input-output table, energy use and final demand, 2023 | Statistics Denmark (`model/wave4/ube_model_v5/_dsdata/`, NAIO1F, ENE2HA, ENE3H) |
| `capital_dk.npz` | capital used by each Danish industry, by product | Statistics Denmark (NABK69, investment mix) |
| `world_link.npz` | energy per unit of import, 69 product classes by three chain definitions | EXIOBASE 3.8.2 and its capital-use matrix |

`tools/check_release.py` compares a fresh rebuild with these files. To run from them: copy this folder to `worldtable/dk/`, then start at `basket_full_chain.py`.
Licences: Statistics Denmark open data with attribution; `world_link.npz` is derived from EXIOBASE and is CC BY-SA 4.0 (see `LICENSE-DATA.md`).
