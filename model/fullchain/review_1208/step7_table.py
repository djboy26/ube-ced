import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
"""Step 7 line table: recipe, whole chain, rule, 5-95 % band, change since 4 Dec and since the morning-of-8-Dec version, recipe basis."""
import csv, sys
W = WORK
full = {r["line"]: r for r in csv.DictReader(open(f"{W}/out_1208/basket/basket_full_chain_lines.csv"))}
band = {r["line"]: r for r in csv.DictReader(open(f"{W}/out_1208/step7/basket_intervals_lines.csv"))}
brk = {r["line"]: r for r in csv.DictReader(open(f"{W}/matrix_dk/stage3/basket_breakdown_lines.csv"))}
old = {r["line"]: float(r["rerun_kWh"]) for r in csv.DictReader(open(WORK + "/review_1208/UBE_Full_Chain_lines_2026-12-04_rerun.csv")) if r["line"] != "TOTAL"}
prev = {r["line"]: float(r["whole_chain_kWh"]) for r in csv.DictReader(open(f"{W}/out_1208/step7/UBE_Floor_lines_2026-12-08_before_redteam_fixes.csv"))}
cats = ("statistic", "published", "assumed qty", "assumed kWh", "carried")
rows = []
for ln, r in full.items():
    b, k = brk.get(ln), float(r["full_chain_kWh"])
    if ln in {"TR_02", "CM_04", "CM_06", "TR_04", "C_04"}:      # replaced in the whole-chain layer by published life-cycle recipes
        basis = "published (life-cycle study)"
    elif b and float(b["kWh"]) > 0:
        tot = float(b["kWh"]); sh = sorted(((c, 100 * float(b[c]) / tot) for c in cats), key=lambda t: -t[1])
        basis = "; ".join(f"{c} {v:.0f} %" for c, v in sh if v >= 0.5)
    else:
        basis = ""
    bb = band.get(ln, {})
    rows.append([ln, r["need"], r["name"], f"{float(r['recipe_kWh']):.1f}", f"{k:.1f}", f"{float(r['factor']):.3f}", r["rule"],
                 bb.get("p05", ""), bb.get("p95", ""), f"{k - old.get(ln, 0.0):.1f}", f"{k - prev.get(ln, 0.0):.1f}", basis, r["basis"]])
rows.sort(key=lambda x: -float(x[4]))
with open(sys.argv[1], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["line", "need", "name", "recipe_kWh", "whole_chain_kWh", "factor", "rule", "p05", "p95",
                                   "change_since_4_Dec", "change_since_11846_version", "recipe_basis", "how_carried"]); w.writerows(rows)
print("lines", len(rows), "total", round(sum(float(x[4]) for x in rows), 1), "vs 4 Dec", round(sum(float(x[9]) for x in rows), 1), "vs morning", round(sum(float(x[10]) for x in rows), 1))
for x in rows:
    if abs(float(x[10])) >= 0.5: print(f"  {x[0]:8s} {x[2][:40]:40s} {x[4]:>8s} {x[10]:>7s}")
