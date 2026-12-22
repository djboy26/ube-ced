# Compares a run's outputs with the stored outputs (out_1210/: the 8 Dec 2026 model with DJ's uncertainty rulings of 10 Dec, v0.3.1; out_1219/: v0.3.2,
# 19 Dec 2026; out_1222/: v0.3.3, 22 Dec 2026) and the published figures.
# Usage: python3 -I check_release.py <out folder of run.sh> [stored folder, default out_1222]
import csv, json, os, sys

F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = sys.argv[1]; REF = sys.argv[2] if len(sys.argv) > 2 else "out_1222"
REF_B = F + "/" + REF + "/basket/"; REF_I = F + "/" + REF + "/intervals/"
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
                 (REF_B + "basket_sensitivity.json", out + "/basket/basket_sensitivity.json"),
                 (REF_I + "basket_intervals.json", out + "/intervals/basket_intervals.json")):
    walk(json.load(open(ref)), json.load(open(new)), os.path.basename(new))
a = open(REF_B + "basket_full_chain_lines.csv").read(); b = open(out + "/basket/basket_full_chain_lines.csv").read()
if a != b: bad.append("basket_full_chain_lines.csv differs from the stored table")

if os.path.exists(REF_B + "basket_scenarios.json"):      # since 22 Dec 2026
    for ref, new in ((REF_B + "basket_scenarios.json", out + "/basket/basket_scenarios.json"), (REF_I + "interval_variants.json", out + "/intervals/interval_variants.json")):
        walk(json.load(open(ref)), json.load(open(new)), os.path.basename(new))
    import numpy as np      # the block's inputs, just rebuilt from the raw files, against the copy the tests run on
    for f in ("dk_block", "fd", "world_link", "capital_dk"):
        x, y = np.load(f"{F}/worldtable/dk/{f}.npz"), np.load(f"{F}/worldtable/dk_stored/{f}.npz")
        if set(x.files) != set(y.files) or any(not np.allclose(x[k], y[k], rtol=TOL, atol=0) for k in x.files): bad.append(f"dk_stored/{f}.npz differs from the rebuild")
    if json.load(open(F + "/worldtable/dk/dk_meta.json")) != json.load(open(F + "/worldtable/dk_stored/dk_meta.json")): bad.append("dk_stored/dk_meta.json differs from the rebuild")

B = json.load(open(out + "/basket/basket_full_chain.json")); I = json.load(open(out + "/intervals/basket_intervals.json"))
p5, p50, p95, mean = I["totals"]["recipes_and_chain"]
print(f"whole chain {B['total_full']:.6f} kWh/person/yr | recipes {B['total_recipe']:.6f}   (v0.3.2: 11,870 and 7,607)")
print(f"20,000 draws: 5 % {p5:.1f} | median {p50:.1f} | 95 % {p95:.1f} | mean {mean:.1f} | below central {I['central_rank_pct']:.1f} %")
if REF == "out_1210": expect = [(round(B["total_full"]), 12151), (round(p5), 11449), (round(p95), 13688)]      # the published v0.3.1 figures
else:
    RB = json.load(open(REF_B + "basket_full_chain.json")); RI = json.load(open(REF_I + "basket_intervals.json"))["totals"]["recipes_and_chain"]
    expect = [(round(B["total_full"]), round(RB["total_full"])), (round(p5), round(RI[0])), (round(p95), round(RI[2]))]
for got, want in expect:
    if got != want: bad.append(f"published figure {want} not reproduced: {got}")
print("CHECK", f"PASSED: outputs equal the stored outputs ({REF})" if not bad else f"FAILED ({len(bad)})")
for x in bad[:40]: print("  ", x)
sys.exit(1 if bad else 0)
