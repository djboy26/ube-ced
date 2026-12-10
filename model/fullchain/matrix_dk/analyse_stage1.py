"""Solve every stage 1 variant with the ube-ced core and compare with model v5, line by line.
    python3 analyse_stage1.py <model v5 dir> <stage1 dir>
"""
import csv, io, json, sys
from pathlib import Path
import numpy as np
from ube_ced.system import load_system
from ube_ced.solve import solve
from ube_ced.stress import stress
from ube_ced.propagate import propagate

v5dir, d = Path(sys.argv[1]), Path(sys.argv[2])
IDS = "H_01 H_02 H_03 A_01 A_02 A_03 A_04 A_05 V_01 CM_01 CM_02 CM_03 CM_05 W_01 W_02 TR_01E TR_01L F_25".split()
res = {r["id"]: r for r in csv.DictReader(io.open(v5dir / "survival_goods_results_v5.csv", encoding="utf-8-sig")) if r["row_type"] == "LINE"}
V5 = {i: {"fossil": float(res[i]["CED_Fossil_2.5_kWh_cap_yr"]), "dk": float(res[i]["CED_DK_2023_1.6_kWh_cap_yr"]),
          "renew": float(res[i]["CED_Renewable_1.0_kWh_cap_yr"]), "name": res[i]["name"]} for i in IDS}

out = {"variants": {}, "lines": {}}
sols = {}
for p in sorted(d.glob("system_*.yaml")):
    name = p.stem.replace("system_", "")
    s = load_system(p); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {pr: float(e) for pr, e in zip(s.processes, sol.epsilon)}
    sols[name] = (s, f, sol, eps)
    out["variants"][name] = dict(total=sol.ced, electricity=eps["Electricity"], district_heat=eps["DistrictHeat"],
                                 heat_pump_heat=eps["HeatPumpHeat"], home_heat=eps["HomeHeat"], pump_fuel=eps["PumpFuel"],
                                 by_source_class=sol.by_tag.get("source_class", {}), by_carrier=sol.by_tag.get("carrier", {}),
                                 rho=sol.rho, gap=sol.reconciliation_gap, tier_99=sol.tier_99,
                                 lines={i: eps[f"L_{i}"] for i in IDS}, healthcare=eps["L_HC_02"],
                                 metered=sum(eps[f"L_{i}"] for i in IDS))

# ---- check 1: v5 factors in, v5 number out ---------------------------------------------------
v5tot = sum(V5[i]["dk"] for i in IDS); V5HC = float(res["HC_02"]["CED_DK_2023_1.6_kWh_cap_yr"])
chk = out["variants"]["v5_factors"]
out["check_v5_reproduction"] = dict(v5_total=v5tot + V5HC, matrix_with_v5_factors=chk["total"], gap=chk["total"] - v5tot - V5HC, healthcare_gap=chk["healthcare"] - V5HC,
                                    max_line_gap=max(abs(chk["lines"][i] - V5[i]["dk"]) for i in IDS))

# ---- check 2: each system reproduces the national energy total it was built from (TJ) ------------
from build_stage1 import EDITIONS, MARKUP, BIOWASTE_SHARE_OF_EL_BIOMASS
out["check_national_balance_TJ"] = {}; out["v5_pair_vs_statistic_TJ"] = {}
for vname, ed, chain in (("plant_gate", "ES2024", False), ("base", "ES2024", True), ("chp200", "ES2023", True)):
    E = EDITIONS[ed]; v = out["variants"][vname]
    el_non_dh = E["EL"]["supply"] - E["EL"]["dist_loss"] - E["DH_EL"]
    dh_delivered = E["DH"]["net"] * (1 - E["DH"]["dist_loss"] / E["DH"]["supply"])
    model_primary = v["electricity"] * el_non_dh + v["district_heat"] * dh_delivered
    bw = BIOWASTE_SHARE_OF_EL_BIOMASS[ed]
    mk = lambda k, el=False: 1.0 if not chain else ((MARKUP["biomass"] * (1 - bw) + MARKUP["waste_bio"] * bw) if (el and k == "biomass") else MARKUP.get(k, 1.0))
    stat_primary = sum(t * mk(k, True) for k, t in E["EL_FUEL"].items()) + E["EL"]["imports"] + sum(t * mk(k) for k, t in E["DH_FUEL"].items())
    out["check_national_balance_TJ"][vname] = dict(model=model_primary, statistic=stat_primary, gap_pct=100 * (model_primary / stat_primary - 1))
    out["v5_pair_vs_statistic_TJ"][vname] = dict(v5_pair=1.6 * el_non_dh + 1.08 * E["DH"]["final"], statistic=stat_primary)
b = out["variants"]["base"]

# ---- line by line: v5 vs matrix base -----------------------------------------------------------
for i in IDS:
    out["lines"][i] = dict(name=V5[i]["name"], v5=V5[i]["dk"], matrix=b["lines"][i], diff=b["lines"][i] - V5[i]["dk"],
                           diff_pct=100 * (b["lines"][i] / V5[i]["dk"] - 1),
                           fossil_v5=V5[i]["fossil"], fossil_matrix=out["variants"]["grid_fossil"]["lines"][i],
                           renew_v5=V5[i]["renew"], renew_matrix=out["variants"]["grid_renew"]["lines"][i])
out["totals"] = dict(v5_metered=v5tot, v5_healthcare=V5HC, matrix_metered=b["metered"], matrix_healthcare=b["healthcare"], matrix_base=b["total"], v5_fossil=sum(V5[i]["fossil"] for i in IDS), v5_renew=sum(V5[i]["renew"] for i in IDS))

# ---- uncertainty and assumptions on the base ---------------------------------------------------
s, f, sol, eps = sols["base"]
mc = propagate(s, f, None, draws=100_000, seed=20260907)
out["base_interval"] = {k: float(mc[k]) for k in ("p05", "median", "p95", "mean")} | dict(draws=mc["draws"], rejected=mc["rejected"], seed=20260907)
st = stress(s, f)
out["base_stress_top"] = [dict(key=r["key"], value=r["value"], unit=r["unit"], swing=r["swing"], swing_pct=r["swing_pct"]) for r in st[:12]]
Lf = sol.L @ f
by_status = {}
for x in s.external:
    by_status[x.status.value] = by_status.get(x.status.value, 0.0) + float(x.value * Lf[s.index(x.process)])
out["base_external_by_status"] = by_status
out["base_record_counts"] = {st_: sum(1 for r in s.records if r.status.value == st_) + sum(1 for x in s.external if x.status.value == st_)
                             for st_ in ("MEASURED", "DATABASE", "DERIVED", "ASSUMED")}
(d / "stage1_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

with open(d / "stage1_lines.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["line_id", "name", "v5_DK2023_kWh", "matrix_base_kWh", "diff_kWh", "diff_pct"] + [f"matrix_{n}_kWh" for n in out["variants"]])
    for i in IDS:
        L = out["lines"][i]
        w.writerow([i, L["name"], f"{L['v5']:.4f}", f"{L['matrix']:.4f}", f"{L['diff']:.4f}", f"{L['diff_pct']:.2f}"] + [f"{out['variants'][n]['lines'][i]:.4f}" for n in out["variants"]])

pr = lambda *a: print(*a)
pr("CHECK v5 reproduction:", json.dumps(out["check_v5_reproduction"]))
pr("CHECK national balance TJ:", json.dumps(out["check_national_balance_TJ"]))
pr("v5 factor pair vs statistic TJ:", json.dumps(out["v5_pair_vs_statistic_TJ"]))
pr("\nvariant           metered  health   elec   distheat  homeheat  pumpfuel  gap")
for n, v in out["variants"].items():
    pr(f"{n:16s} {v['metered']:8.2f} {v['healthcare']:7.2f} {v['electricity']:6.4f} {v['district_heat']:8.4f} {v['home_heat']:8.4f} {v['pump_fuel']:8.4f} {v['gap']:.1e}")
pr("\nline     v5       matrix   diff    %")
for i in IDS:
    L = out["lines"][i]; pr(f"{i:7s} {L['v5']:8.2f} {L['matrix']:8.2f} {L['diff']:7.2f} {L['diff_pct']:6.2f}")
pr("totals", json.dumps(out["totals"]))
pr("base by source class", json.dumps(b["by_source_class"])); pr("base by carrier", json.dumps(b["by_carrier"]))
pr("interval", json.dumps(out["base_interval"])); pr("by status", json.dumps(by_status), json.dumps(out["base_record_counts"]))
for r in out["base_stress_top"]:
    pr(f"  {r['key'][:70]:70s} {r['value']:10.4f} swing {r['swing']:8.1f} ({r['swing_pct']:.1f} %)")
