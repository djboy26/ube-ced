"""Proposal of 22 Dec 2026 (healthcare and clothing). NOT the released model: v0.3.2's files are read, never changed.

Runs worldtable/basket_intervals.py (same seed, 20,000 draws) with the proposed changes, alone or together:
  clothing    recipe of T_01 from 113.9 to 60 kWh per kg of garment; recipe band 35 to 114 kWh per kg (was 0.50 to 1.75 times 113.9)
  bedding     recipe of T_02 (1.5 kg a year) at the same 60 kWh per kg (was 19.5, a value model v5 marks as having no source); its trade part stays as it is in kWh
  healthcare  imported medicines: share carried at the world chemicals figure 0.15, drawn over 0 to 0.45 (was held at 0)
Usage: python3 -B run_case.py <base, or any of clothing,bedding,healthcare joined by commas> <out folder> [draws]
"""
import json, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; WORK = HERE.parents[1]
sys.path.insert(0, str(WORK / "worldtable"))
import basket_full_chain as bf

OLD_KG, NEW_KG, LOW_KG, HIGH_KG = 6000 * 0.691 / 10.1152 / 3.6, 60.0, 35.0, 6000 * 0.691 / 10.1152 / 3.6      # kWh of primary energy per kg of garment
WS = (0.0, 0.15, 0.45)                                                                                        # low, central, high

case, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); n = sys.argv[3] if len(sys.argv) > 3 else "20000"
on = set() if case == "base" else set(case.split(",")); assert on <= {"clothing", "bedding", "healthcare"}
clothing, bedding, healthcare = "clothing" in on, "bedding" in on, "healthcare" in on
BED_KG, BED_OLD = 1.5, bf._basket()[0]["T_02"]["kWh"]; fT = NEW_KG / OLD_KG if clothing else 1.0; fB = BED_KG * NEW_KG / BED_OLD if bedding else 1.0
script = WORK / "worldtable" / "basket_intervals.py"; src = script.read_text()

def swap(old, new):
    global src
    assert src.count(old) == 1, (src.count(old), old); src = src.replace(old, new)

if clothing or bedding:
    run0 = bf.run
    def run(P=None, data=None, opts=None):
        o = dict(opts or {}); o["line_scale"] = {**(o.get("line_scale") or {}), "T_01": fT, "T_02": fB}
        r = run0(P, data, o); b = r["lines"]["T_02"]; R = b["parts"]["margin"]
        for k in ("full_kWh", "lin_kWh"): b[k] *= (1.0 + R / fB) / (1.0 + R)      # bedding's trade part: unchanged in kWh
        return r
    bf.run = run
if clothing:
    swap('band["T_01"][0] = min(band["T_01"][0], 0.50)', f'band["T_01"][:2] = [{LOW_KG / NEW_KG!r}, {HIGH_KG / NEW_KG!r}]')
if bedding:
    swap('band["HC_02"] = [1.0, 1.0, "DERIVED", "none"]', f'band["T_02"][:2] = [{LOW_KG / NEW_KG!r}, {HIGH_KG / NEW_KG!r}]; band["HC_02"] = [1.0, 1.0, "DERIVED", "none"]')
if healthcare:
    bf.db.BASE["pharma_world_share"] = WS[1]
    swap('"pharma_world_share": (0.0, 0.0, 1.0,', f'"pharma_world_share": ({WS[0]}, {WS[1]}, {WS[2]},')
    swap('CONVENTIONS = {"pharma_world_share": 0.0, "sea_share": 0.0}', 'CONVENTIONS = {"sea_share": 0.0}')

out.mkdir(parents=True, exist_ok=True); sys.argv = ["basket_intervals.py", str(out), n]
g = {"__name__": "__main__", "__file__": str(script)}; exec(compile(src, str(script), "exec"), g)

ids, L, W, cen = g["ids"], g["L"], g["CASES"]["recipes_and_chain"], np.asarray(g["cen"])
floor = np.array([L[k]["need"] not in ("Transport", "Communication") for k in ids])
def row(c, s): p = np.percentile(s, [5, 50, 95]); return dict(central=float(c), p05=float(p[0]), median=float(p[1]), p95=float(p[2]), mean=float(s.mean()), sd=float(s.std(ddof=1)))
S = dict(case=case, draws=int(n), seed=g["SEED"], decent_living=row(cen.sum(), W.sum(1)), survival_floor=row(cen[floor].sum(), W[:, floor].sum(1)))
for k in ("HC_02", "T_01", "T_02"): i = ids.index(k); S[k] = {**row(cen[i], W[:, i]), "recipe": float(g["rec0"][i])}
json.dump(S, open(out / "summary.json", "w"), indent=1); np.savez_compressed(out / "draws.npz", ids=np.array(ids), whole=W)
print(json.dumps(S, indent=1))
