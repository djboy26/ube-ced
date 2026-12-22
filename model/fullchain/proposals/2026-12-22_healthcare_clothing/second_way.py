"""Second way to the same ranges (22 Dec 2026): start from v0.3.2's stored draws and change only the lines concerned, with a separate random stream.
Clothing and bedding: LIN x own recipe draw + CON, line by line. Healthcare: each draw's HC_02 plus ws x the slope of decent living in ws, read off two central
runs and scaled with that draw's own factors for 2023 energy use abroad, prices and the medicines' class level.
Usage: python3 -B second_way.py <draws of v0.3.2 .npz> <out folder of run_case.py>"""
import json, pathlib, sys
import numpy as np
WORK = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WORK / "worldtable"))
import basket_full_chain as bf, dk_block as db
z = np.load(sys.argv[1]); out = pathlib.Path(sys.argv[2]); ids = list(z["ids"]); W0 = z["whole"]; n = len(W0); rng = np.random.default_rng(11)
def pert(lo, m, hi): return lo + rng.beta(1 + 4 * (m - lo) / (hi - lo), 1 + 4 * (hi - m) / (hi - lo), n) * (hi - lo)
data = db.load(); tot = lambda ws: {k: r["full_kWh"] for k, r in bf.run(dict(pharma_world_share=ws), data)["lines"].items()}
a, b = tot(0.0), tot(0.15); d = np.array([(b[k] - a[k]) / 0.15 for k in ids])                    # kWh per unit of ws, by line
ck = list(z["chain_keys"]); ch = lambda k: z["chain"][:, ck.index(k)]
m = ch("phi") / .8165 / (ch("Dp_goods") / 1.172) * z["cls"][:, data["codes"].index("21000")]
fl = ~np.isin(z["need"], ["Transport", "Communication"])
def new(clothing, bedding, healthcare):
    W = W0.copy(); c = z["central"].copy(); i, j = ids.index("T_01"), ids.index("T_02"); old = 6000 * .691 / 10.1152 / 3.6
    if clothing: f = 60 / old; W[:, i] = z["LIN"][:, i] * f * pert(35 / 60, 1, old / 60) + z["CON"][:, i]; c[i] = a["T_01"] - (1 - f) * bf.run(None, data)["lines"]["T_01"]["lin_kWh"]
    if bedding:
        r = bf.run(None, data)["lines"]["T_02"]; R = r["parts"]["margin"]; g = 90 / r["recipe_kWh"]; h = (g + R) / (1 + R)
        W[:, j] = z["LIN"][:, j] * h * pert(35 / 60, 1, old / 60); c[j] = r["full_kWh"] * h
    if healthcare: W = W + (pert(0, .15, .45) * m)[:, None] * d[None, :]; c = c + .15 * d
    return W, c
ok = True
for case in sorted(p.parent.name for p in out.glob("*/summary.json")):
    s = json.load(open(out / case / "summary.json")); W, c = new(*(k in case for k in ("clothing", "bedding", "healthcare")))
    for name, S, C in (("decent_living", W.sum(1), c.sum()), ("survival_floor", W[:, fl].sum(1), c[fl].sum())):
        q = np.percentile(S, [5, 50, 95]); r = s[name]; v = [r["central"], r["p05"], r["median"], r["p95"]]; w = [C, *q]
        dif = max(abs(x - y) / y for x, y in zip(w, v)); ok &= dif < 0.005 and abs(C - r["central"]) < 0.5
        print(f"{case:28s} {name:15s} model {v[0]:9.1f} {v[1]:9.1f} {v[2]:9.1f} {v[3]:9.1f} | second way {w[0]:9.1f} {w[1]:9.1f} {w[2]:9.1f} {w[3]:9.1f} | largest gap {100*dif:.2f} %")
print("AGREE within 0.5 %, central values within 0.5 kWh" if ok else "DISAGREE")
