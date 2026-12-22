#!/usr/bin/env bash
# Whole-chain model, Denmark 2023 (state of 8 Dec 2026): full run from the raw inputs.
# Inputs not in the repository (see README.md, "Inputs"): EXIOBASE 3.8.2 IOT_2011_pxp unpacked to
# worldtable/data/exio382/IOT_2011_pxp/, and the capital-use matrix at worldtable/data/capital/ (or UBE_KBAR=<path>).
# Usage: bash run.sh [out folder] [--with-matrix]     (--with-matrix also rebuilds matrix stages 1-4, about 15 minutes)
set -euo pipefail
F="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$F/../.." && pwd)"; V5="$REPO/model/wave4/ube_model_v5"
OUT="${1:-$F/out_run}"; mkdir -p "$OUT/logs"; L="$OUT/logs"
echo "1/5 world arrays (EXIOBASE 3.8.2, money table, capital)"
mkdir -p "$F/worldtable/npy_m"
( cd "$F/worldtable" && python3 -I prep_money.py > "$L/prep_money.log" && python3 -I money_test.py > "$L/money_test.log" && python3 -I capital.py > "$L/capital.log" )
cd "$F/matrix_dk"
if [[ "${2:-}" == "--with-matrix" ]]; then
  echo "2/5 matrix model stages 1-4 (rebuilds into rerun_stage1/, rerun_stage3/)"
  PYTHONPATH="$F/matrix_dk:$REPO" python3 -B build_stage1.py "$V5" rerun_stage1 > "$L/m_stage1.log"
  for s in stage3_dwelling stage3_home_extras stage3_food_animal_sea stage3_plants_and_goods stage4_full_basket; do
    PYTHONPATH="$F/matrix_dk:$REPO" python3 -B $s.py "$V5" rerun_stage3 > "$L/m_$s.log"; done
else echo "2/5 matrix stages 1-4 skipped (stored in matrix_dk/stage3/system_full_stage4.yaml)"; fi
echo "3/5 matrix stage 5: source overlay of 8 and 22 Dec, line breakdown"
PYTHONPATH="$F/matrix_dk:$REPO" python3 -B stage5_sources_1208.py stage3 > "$L/m_stage5.log"
PYTHONPATH="$F/matrix_dk:$REPO" python3 -B explain_basket.py stage3 > "$L/m_explain.log"
echo "4/5 Danish block, whole-chain basket, sensitivity"
bash "$F/worldtable/run_all.sh" "$OUT/basket" > "$L/run_all.log"
echo "5/5 20,000 draws (seed 20260907), every draw kept"
python3 -I "$F/tools/keep_draws.py" "$OUT/intervals" 20000 "$OUT/draws_20000_seed20260907.npz" > "$L/intervals.log"
python3 -I "$F/tools/interval_variants.py" "$OUT/intervals" 20000 | tee "$L/variants.log"      # width of the range against two of its assumptions (22 Dec 2026)
python3 -I "$F/tools/survival_floor.py" "$OUT/basket/basket_full_chain_lines.csv" "$OUT/draws_20000_seed20260907.npz" | tee "$OUT/survival_floor.txt"
python3 -I "$F/tools/check_release.py" "$OUT" "${UBE_REF:-out_1222}"      # v0.3.3 (out_1222); the v0.3.2 tag checks out_1219, the v0.3.1 tag out_1210
