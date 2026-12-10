import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
"""Every ASSUMED input of the matrix model, swung to its low and high one at a time; effect on each basket line's recipe, carried to the whole chain
with that line's factor from the 4 Dec re-run. Usage: python3 -B assumed_inventory.py <out.csv>"""
import sys, csv, copy, yaml, tempfile, os
sys.path.insert(0, REPO + "/src"); sys.path.insert(0, REPO)
from ube_ced.system import load_system
from ube_ced.solve import solve
SYS = WORK + "/matrix_dk/stage3/system_full.yaml"
RERUN = WORK + "/out_1208/basket/basket_full_chain_lines.csv"   # batch 1 of 8 Dec 2026
REPLACED = {"TR_02", "CM_04", "CM_06", "TR_04"}  # recipes replaced by published life-cycle studies (4 Dec; TR_04 on 8 Dec)
fac = {}
for r in csv.DictReader(open(RERUN)):
    rec, full = float(r["recipe_kWh"]), float(r["full_chain_kWh"])
    fac[r["line"]] = full / rec if rec > 0 else 0.0
d0 = yaml.safe_load(open(SYS, encoding="utf-8"))
def lines_of(d):
    p = os.path.join(tempfile.gettempdir(), "sys_tmp.yaml"); open(p, "w", encoding="utf-8").write(yaml.safe_dump(d, sort_keys=False, allow_unicode=True))
    s = load_system(p); sol = solve(s, s.unit_demand("PersonYear", 1.0))
    eps = dict(zip(s.processes, sol.epsilon)); return {k[2:]: float(v) for k, v in eps.items() if k.startswith("L_")}
base = lines_of(d0)
def whole(L): return sum(v * fac.get(k, 1.0) for k, v in L.items() if k not in REPLACED)
B = whole(base)
rows = []
for kind in ("coefficients", "external"):
    for i, e in enumerate(d0[kind]):
        if e.get("status") != "ASSUMED" or e.get("low") is None or e.get("high") is None: continue
        res = {}
        for side in ("low", "high"):
            d = copy.deepcopy(d0); d[kind][i]["value"] = e[side]; res[side] = whole(lines_of(d)) - B
        who = e.get("output") or e.get("process"); what = e.get("input", e.get("tags", {}).get("carrier", ""))
        rows.append(dict(kind=kind, input=what, process=who, value=e["value"], low=e["low"], high=e["high"], d_low=res["low"], d_high=res["high"],
                         swing=max(abs(res["low"]), abs(res["high"])), note=" ".join(str(e.get("note", "")).split())[:220]))
fixed = [e for k in ("coefficients", "external") for e in d0[k] if e.get("status") == "ASSUMED" and (e.get("low") is None or e.get("high") is None)]
rows.sort(key=lambda r: -r["swing"])
with open(sys.argv[1], "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); [w.writerow(r) for r in rows]
print(f"whole-chain basket from recipes (replaced lines excluded): {B:.1f}; assumed inputs with a band: {len(rows)}; assumed and fixed: {len(fixed)}")
for r in rows[:40]: print(f"{r['swing']:7.1f}  {r['d_low']:+7.1f} {r['d_high']:+7.1f}  {r['process'][:22]:<22} {str(r['input'])[:16]:<16} {r['note'][:110]}")
inside = [e for k in ("coefficients", "external") for e in d0[k] if e.get("status") != "ASSUMED" and "ASSUMED" in str(e.get("note", ""))]
with open(sys.argv[1].replace(".csv", "_inside_derived.csv"), "w", newline="") as f:      # red team W1 (8 Dec 2026): assumed parts inside records marked DERIVED
    w = csv.writer(f); w.writerow(["process", "input", "status", "value", "note"])
    for e in inside: w.writerow([e.get("output") or e.get("process"), e.get("input", ""), e.get("status"), e.get("value"), " ".join(str(e.get("note", "")).split())[:300]])
print(f"records marked DERIVED or DATABASE that hold an ASSUMED part: {len(inside)}")
print("fixed (no band):"); [print("   ", e.get("output") or e.get("process"), e.get("input", ""), " ".join(str(e.get("note",""))[:120].split())) for e in fixed]
