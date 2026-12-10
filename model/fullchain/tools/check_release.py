# Compares a run's outputs with the stored outputs of 8 Dec 2026 (out_1208/) and the published figures.
# Usage: python3 -I check_release.py <out folder of run.sh>
import csv, json, os, sys

F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = sys.argv[1]
REF_B = F + "/out_1208/basket/"; REF_I = F + "/out_1208/step7/"
TOL = 1e-9   # relative; the 10 Dec rerun on a second machine agreed to 1e-13
bad = []

def walk(a, b, path=""):
    if isinstance(a, dict):
        if set(a) != set(b): bad.append(f"{path}: keys differ"); return
        for k in a: walk(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list):
        if len(a) != len(b): bad.append(f"{path}: lengths differ"); return
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{path}[{i}]")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > TOL * max(1.0, abs(a), abs(b)): bad.append(f"{path}: {a} vs {b}")
    elif a != b: bad.append(f"{path}: {a!r} vs {b!r}")

for ref, new in ((REF_B + "basket_full_chain.json", out + "/basket/basket_full_chain.json"),
                 (REF_B + "basket_sensitivity.json" if os.path.exists(REF_B + "basket_sensitivity.json") else REF_I + "basket_sensitivity.json",
                  out + "/basket/basket_sensitivity.json"),
                 (REF_I + "basket_intervals.json", out + "/intervals/basket_intervals.json")):
    walk(json.load(open(ref)), json.load(open(new)), os.path.basename(new))
a = open(REF_B + "basket_full_chain_lines.csv").read(); b = open(out + "/basket/basket_full_chain_lines.csv").read()
if a != b: bad.append("basket_full_chain_lines.csv differs from the stored table")

B = json.load(open(out + "/basket/basket_full_chain.json")); I = json.load(open(out + "/intervals/basket_intervals.json"))
p5, p50, p95, mean = I["totals"]["recipes_and_chain"]
print(f"whole chain {B['total_full']:.6f} kWh/person/yr (published 12,151) | recipes {B['total_recipe']:.6f} (7,738)")
print(f"20,000 draws: 5 % {p5:.1f} | median {p50:.1f} | 95 % {p95:.1f} | mean {mean:.1f} | below central {I['central_rank_pct']:.1f} %")
expect = [(round(B["total_full"]), 12151), (round(p5), 11507), (round(p95), 14024)]
for got, want in expect:
    if got != want: bad.append(f"published figure {want} not reproduced: {got}")
print("CHECK", "PASSED: outputs equal the stored 8 Dec outputs" if not bad else f"FAILED ({len(bad)})")
for x in bad[:40]: print("  ", x)
sys.exit(1 if bad else 0)
