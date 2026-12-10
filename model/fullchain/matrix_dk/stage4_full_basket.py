"""Whole basket, first solve: every remaining model v5 line is carried into the matrix with its label.

    python3 stage4_full_basket.py <model v5 dir> <out dir>      (run after the stage 3 scripts; reads the furthest of <out dir>/system_stage3d.yaml, 3c, 3b)

A line that already has a recipe or a measured route in the matrix keeps it. Every other floor line of model v5 is carried:
  - its electricity (kWh at the socket, read off v5's own grid columns: (Fossil - DK) / 0.9) is linked to the matrix's Electricity,
    so it follows the matrix's own factor and the page switch;
  - the rest of its value enters as one sum, exactly as v5 has it, with v5's band and v5's status.
A carried line is NOT a recipe. It is a placeholder that keeps the basket whole until its recipe replaces it. Nothing here is fitted to a target.
"""
import csv, io, json, sys
from pathlib import Path
import yaml
from build_stage1 import ACCESSED, V5REPO

RECIPE = {"C_01": "recipe", "C_03": "recipe", "C_02": "kept sum behind a tick (DJ ruling A, 28 Nov)", "HC_02": "input-output, provisional",
          **{i: "recipe" for i in ("F_07", "F_08", "F_09", "F_11", "F_12", "F_13", "F_16", "F_17", "F_18", "F_01", "F_03", "F_05", "F_23", "F_21", "F_04", "T_01", "HY_01")}}
NAMES = {"H": "heat", "A": "home electricity", "V": "home electricity", "CM": "communication", "W": "water", "TR": "transport", "F": "food",
         "C": "home", "T": "clothing and bedding", "HY": "hygiene and waste", "HC": "healthcare"}

if __name__ == "__main__":
    v5dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    latest = next(p for p in (out / "system_stage3d.yaml", out / "system_stage3c.yaml", out / "system_stage3b.yaml") if p.exists())   # the furthest stage-3 file that has been built
    d = yaml.safe_load(open(latest, encoding="utf-8"))
    P, C, X = d["processes"], d["coefficients"], d["external"]
    have = {p["name"][2:] for p in P if p["name"].startswith("L_")}
    basket = {r["line_id"]: r for r in csv.DictReader(io.open(v5dir / "basket_denmark_v5.csv", encoding="utf-8-sig"))}
    res = {r["id"]: r for r in csv.DictReader(io.open(v5dir / "survival_goods_results_v5.csv", encoding="utf-8-sig")) if r["row_type"] == "LINE"}
    floor = [i for i, r in res.items() if float(r["in_floor_total"] or 0) == 1.0]
    carried = [i for i in floor if i not in have]
    KEEP = {"VERIFIED", "ACCEPTABLE", "DERIVED"}
    for i in carried:
        r, b = res[i], basket[i]
        F, D = float(r["CED_Fossil_2.5_kWh_cap_yr"]), float(r["CED_DK_2023_1.6_kWh_cap_yr"])
        el = max((F - D) / 0.9, 0.0); rest = D - 1.6 * el
        lo = float(b["intensity_low"]) / float(b["intensity"]); hi = float(b["intensity_high"]) / float(b["intensity"])
        st = "DERIVED" if b["status"] in KEEP else "ASSUMED"
        src = dict(citation=f"UBE model v5, survival_goods_results_v5.csv and basket_denmark_v5.csv, line {i}: " + " ".join(b["source"].split())[:160],
                   year=2026, locator=V5REPO, accessed=ACCESSED)
        P.append(dict(name=f"L_{i}", unit="line-year"))
        C.append(dict(input=f"L_{i}", output="PersonYear", unit="line-year/person-year", status="DERIVED", distribution="fixed", value=1.0, source=src,
                      note=f"{b['service']}: once per person-year (carried from model v5, no recipe yet)"))
        if el > 1e-9:
            e = dict(input="Electricity", output=f"L_{i}", unit="kWh/line-year", status=st, value=round(el, 6), low=round(el * min(lo, 1.0), 6), high=round(el * max(hi, 1.0), 6),
                     note=f"CARRIED from model v5 line {i} (v5 status {b['status']}): electricity at the socket implied by v5's grid columns")
            if st != "ASSUMED": e["source"] = src
            C.append(e)
        x = dict(process=f"L_{i}", unit="kWh/line-year", status=st, value=round(rest, 6), low=round(rest * min(lo, 1.0), 6), high=round(rest * max(hi, 1.0), 6),
                 tags=dict(source_class="mixed", carrier="carried_from_v5"),
                 note=f"CARRIED from model v5 line {i} (v5 status {b['status']}): everything except its electricity, as one sum")
        if st != "ASSUMED": x["source"] = src
        X.append(x)
    d["name"] = "Denmark 2023 matrix model :: whole basket, first solve (recipes where built, model v5 carried elsewhere)"
    d["declaration"]["boundary_notes"] += " Whole basket: lines without a recipe are carried from model v5 as labelled sums."
    (out / "system_full.yaml").write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")

    from ube_ced.system import load_system
    from ube_ced.solve import solve
    from ube_ced.propagate import propagate
    s = load_system(out / "system_full.yaml"); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    mc = propagate(s, f, None, draws=100_000, seed=20260907)
    rows, groups, kinds = [], {}, {}
    for i in floor + ["HC_02"]:
        v5v = float(res[i]["CED_DK_2023_1.6_kWh_cap_yr"]); m = eps[f"L_{i}"]
        kind = "carried from v5" if i in carried else RECIPE.get(i, "measured energy route")
        g = NAMES.get(i.split("_")[0], "other")
        rows.append((i, res[i]["name"], v5v, m, kind))
        a = groups.setdefault(g, [0.0, 0.0]); a[0] += v5v; a[1] += m
        k = kinds.setdefault(kind, [0.0, 0.0, 0]); k[0] += v5v; k[1] += m; k[2] += 1
    v5tot = sum(r[2] for r in rows); mtot = sum(r[3] for r in rows)
    with open(out / "full_basket_lines.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["line_id", "name", "v5_kWh", "matrix_kWh", "diff_kWh", "how"])
        for i, n, a, b_, k in rows: w.writerow([i, n, f"{a:.2f}", f"{b_:.2f}", f"{b_ - a:.2f}", k])
    print(f"lines: {len(rows)} (carried {len(carried)}) | v5 {v5tot:.1f} | matrix {mtot:.1f} | diff {mtot - v5tot:+.1f} ({100 * (mtot / v5tot - 1):+.2f} %) | solve {sol.ced:.1f} | gap {sol.reconciliation_gap:.1e}")
    print(f"range p05 {mc['p05']:.0f}  median {mc['median']:.0f}  p95 {mc['p95']:.0f}  (100,000 draws)")
    print("by need:   " + " | ".join(f"{g}: v5 {a:.0f} -> {b_:.0f}" for g, (a, b_) in sorted(groups.items(), key=lambda t: -t[1][1])))
    print("by route:  " + " | ".join(f"{k}: {n} lines, v5 {a:.0f} -> {b_:.0f} ({100 * b_ / mtot:.0f} %)" for k, (a, b_, n) in sorted(kinds.items(), key=lambda t: -t[1][1])))
    print("carried electricity kWh:", round(sum(max((float(res[i]['CED_Fossil_2.5_kWh_cap_yr']) - float(res[i]['CED_DK_2023_1.6_kWh_cap_yr'])) / 0.9, 0) for i in carried), 1),
          "| el factor", round(eps["Electricity"], 4))
    json.dump(dict(v5_total=v5tot, matrix_total=mtot, interval={k: float(mc[k]) for k in ("p05", "median", "p95")}, groups=groups, kinds=kinds,
                   carried=carried), open(out / "full_basket_results.json", "w"), indent=1)
