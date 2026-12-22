#!/usr/bin/env bash
# Clean run of the whole-chain basket from the stored inputs. Needs: the money world-table arrays (npy_m, made by
# prep_money.py and capital.py), the capital-use matrix, and the matrix model's stage3 tables.
set -euo pipefail
W="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$W/../../.." && pwd)"; V5="$REPO/model/wave4/ube_model_v5"; OUT=${1:-$W/out_basket}
rm -rf "$W/dk"; mkdir -p "$W/dk" "$OUT"
( cd "$V5" && python3 -B "$W/dk_extract.py" )
cd "$W"
python3 -I dk_final_demand.py | head -2
W="$W" python3 -I - <<'PY'
import json, os
json.dump({}, open(os.environ["W"] + "/dk/world_refs.json", "w"))
PY
python3 -I dk_world_link.py | grep -E "fuel |done|physical-only"
python3 -I dk_capital.py | head -2
python3 -I dk_block.py | head -5
python3 -I basket_full_chain.py "$OUT" | head -18
python3 -I basket_sensitivity.py "$OUT"
python3 -I basket_scenarios.py "$OUT"
