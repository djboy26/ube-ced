"""Central decent-living figure for other reference periods of the home (lines C_01 and C_03), without the 20-minute stage-4 rebuild.

For each period the two dwelling stages (stage3_dwelling.py, stage3_home_extras.py) are run into a temporary folder; the material
energies of that small system are then set to the ones of the stored stage-5 system (matrix_dk/stage3/system_full.yaml, e.g. aluminium
33.91 kWh/kg from European Aluminium 2018), the system is solved, and the change in the two recipes is carried through the whole chain
with rule M of the stored run. The chain reads recipes rounded to 0.01 kWh, so this does too. The stored 80-year recipes are checked first.

    python3 tools/period_scenarios.py [out folder of the 80-year run, default out_1219] [periods, default 50 80 100 120 1200000]

1200000 years stands for "each material over its own service life": ceil(P / life) / P is then 1 / life to better than 1e-6.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import yaml

F = Path(__file__).resolve().parents[1]; REPO = F.parents[1]; M = F / "matrix_dk"
sys.path.insert(0, str(REPO))
from ube_ced.system import load_system
from ube_ced.solve import solve

ref = F / (sys.argv[1] if len(sys.argv) > 1 else "out_1219")
periods = [int(p) for p in sys.argv[2:]] or [50, 80, 100, 120, 1_200_000]
final = yaml.safe_load(open(M / "stage3" / "system_full.yaml", encoding="utf-8"))
ext = {e["process"]: e["value"] for v in final.values() if isinstance(v, list) for e in v if isinstance(e, dict) and "process" in e}
lines = json.load(open(ref / "basket" / "basket_full_chain.json"))["lines"]
base = json.load(open(ref / "intervals" / "basket_intervals.json"))["central_total"]
fac = lines["C_01"]["factor"]; assert abs(lines["C_03"]["factor"] - fac) < 1e-12
r_ref = lines["C_01"]["recipe_kWh"] + lines["C_03"]["recipe_kWh"]


def recipes(period):
    with tempfile.TemporaryDirectory() as t:
        env = dict(os.environ, UBE_DWELLING_PERIOD=str(period), PYTHONPATH=f"{M}{os.pathsep}{REPO}")
        for s in ("stage3_dwelling", "stage3_home_extras"):
            subprocess.run([sys.executable, "-B", f"{s}.py", str(REPO / "model/wave4/ube_model_v5"), t], cwd=M, env=env, check=True, stdout=subprocess.DEVNULL)
        d = yaml.safe_load(open(Path(t) / "system_stage3b.yaml", encoding="utf-8"))
        for v in d.values():
            for e in (v if isinstance(v, list) else []):
                if isinstance(e, dict) and str(e.get("process", "")).startswith("M_") and e["process"] in ext:
                    e["value"] = ext[e["process"]]
        p = Path(t) / "swapped.yaml"; p.write_text(yaml.safe_dump(d, sort_keys=False), encoding="utf-8")
        s = load_system(p); sol = solve(s, s.unit_demand("PersonYear", 1.0))
        eps = dict(zip(s.processes, map(float, sol.epsilon)))
        return round(eps["L_C_01"], 2), round(eps["L_C_03"], 2)


c1, c3 = recipes(int(os.environ.get("UBE_DWELLING_PERIOD", "80")))
assert (c1, c3) == (lines["C_01"]["recipe_kWh"], lines["C_03"]["recipe_kWh"]), (c1, c3, "stored recipes not reproduced")
print(f"stored run {ref.name}: central {base:.6f}, C_01 {c1:.2f}, C_03 {c3:.2f}, rule M factor {fac:.4f} (reproduced)")
print("period, years | C_01 recipe | C_03 recipe | decent living, central | change vs stored run")
for P in periods:
    a, b = recipes(P)
    tot = base + fac * (a + b - r_ref)
    print(f"{P:>13} | {a:11.2f} | {b:11.2f} | {tot:22.1f} | {tot - base:+.1f}")
