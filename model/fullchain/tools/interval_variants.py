import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
# How far the 5 to 95 % range depends on two assumptions: the width of the shared method draw (0, 25, 50 %) and whether recipe errors are independent.
# Reviewer point R3-M1 (22 Dec 2026). Reads the main run, runs the other two widths side by side on the same random numbers, writes one table.
# Usage: python3 -I interval_variants.py <intervals folder of the main run> [draws]
import csv, json, subprocess, sys, tempfile
main = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else "20000"
runs = {0.25: json.load(open(main + "/basket_intervals.json"))}
with tempfile.TemporaryDirectory() as t:
    ps = {}
    for w in (0.0, 0.5):
        o = f"{t}/{w}"; ps[w] = (o, subprocess.Popen([sys.executable, "-I", WORK + "/worldtable/basket_intervals.py", o, n, f"method={w}"], stdout=subprocess.DEVNULL))
    for w, (o, p) in ps.items():
        if p.wait() != 0: sys.exit(f"variant {w} failed")
        runs[w] = json.load(open(o + "/basket_intervals.json"))
RECIPES = dict(recipes_and_chain="independent", recipes_and_chain_status_correlated="linked within each evidence status", recipes_and_chain_all_recipes_correlated="all linked (a bound)")
rows = []
for w in (0.0, 0.25, 0.5):
    r = runs[w]; assert r["draws"] == runs[0.25]["draws"] == int(n)
    for c, name in RECIPES.items():
        d, f = r["totals"][c], r["survival_floor"][c]
        rows.append(dict(method_half_width=w, recipe_errors=name, headline=(w == 0.25 and c == "recipes_and_chain"), decent_living=dict(zip(("p05", "median", "p95", "mean"), d)), survival_floor=dict(zip(("p05", "median", "p95", "mean"), f))))
share = {str(w): runs[w]["share_of_danish_consumption_pct"] for w in runs}
json.dump(dict(draws=int(n), rows=rows, share_of_danish_consumption_pct=share), open(main + "/interval_variants.json", "w"), indent=1)
with open(main + "/interval_variants.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["shared_method_half_width", "recipe_errors", "decent_living_p05", "median", "p95", "survival_floor_p05", "median", "p95", "headline"])
    for r in rows: w.writerow([r["method_half_width"], r["recipe_errors"]] + [f"{r[k][q]:.1f}" for k in ("decent_living", "survival_floor") for q in ("p05", "median", "p95")] + ["yes" if r["headline"] else ""])
for r in rows: print(f"method +/-{100*r['method_half_width']:.0f} %, recipe errors {r['recipe_errors']:<36} {r['decent_living']['p05']:7.0f} to {r['decent_living']['p95']:7.0f}   floor {r['survival_floor']['p05']:6.0f} to {r['survival_floor']['p95']:6.0f}" + ("   <- headline" if r["headline"] else ""))
