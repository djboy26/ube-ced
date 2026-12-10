"""Stage 3, goods 2 and 3: the envelope extras (model v5 line C_03) and fittings and furnishings (C_02).

    python3 stage3_home_extras.py <model v5 dir> <out dir>     (run after stage3_dwelling.py; reads <out dir>/system_stage3a.yaml)

C_03 in model v5 is an assumed 0.6 GJ/m2 over 50 years for "insulation, triple glazing, the heat-recovery unit and ducts, solar shading".
The three homes of the structure recipe are low-energy class 2015 buildings, so their insulation is already inside line C_01.
What they lack against the project's reference dwelling is counted here, item by item:
  third pane of glass   - window areas and the weight per pane come from the same inventory (SBi 2017:08, Bilag 1); glass energy from Hammond & Jones (2008)
  heat-recovery unit    - missing only in the flats; 43 kg per unit as in the other two homes; one per dwelling; ASSUMED
  ventilation ducts     - in none of the three inventories; 1.5 kg of galvanised steel per m2, ASSUMED; service life 50 years (BUILD 2021:32)
  solar shading         - 1.5 kg of aluminium per m2 of window, ASSUMED; service life 25 years, ASSUMED
C_02: building upkeep (replacements) is now inside C_01, so C_02 is fittings and furnishings only. No list of items exists in the project.
It is carried as model v5's sum of 70 kWh, ASSUMED, pending DJ's ruling on the list. Nothing here is fitted to a target.
"""
import csv, math, sys, json
from pathlib import Path
import yaml
from build_stage1 import ACCESSED
from stage3_dwelling import BUILDINGS, PERIOD, SBI

WINDOW_M2 = {"Detached": 36.0, "Flats": 291.96, "Terraced": 859.0}      # SBi 2017:08 Bilag 1, "Energirude (2-lags)", m2
KG_PER_PANE = 10.0            # the inventory gives 20 kg per m2 for two panes (720 kg for 36 m2)
GLASS_LIFE, UNIT_KG, UNIT_LIFE, DUCT_KG_M2, DUCT_LIFE, SHADE_KG_M2_WINDOW, SHADE_LIFE = 20, 43.0, 25, 1.5, 50, 1.5, 25
HOUSEHOLD = 2.13              # model v5 occupancy divisor

if __name__ == "__main__":
    v5dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    d = yaml.safe_load(open(out / "system_stage3a.yaml", encoding="utf-8"))
    P, C, X = d["processes"], d["coefficients"], d["external"]
    b5 = {r["line_id"]: r for r in csv.DictReader(open(v5dir / "basket_denmark_v5.csv", encoding="utf-8-sig"))}
    area = float(b5["C_03"]["quantity"])
    n = lambda life: math.ceil(PERIOD / life)

    ratio = sum(BUILDINGS[k]["share"] * WINDOW_M2[k] / BUILDINGS[k]["area"] for k in BUILDINGS)          # m2 of window per m2 of floor, reference mix
    glass = ratio * KG_PER_PANE * n(GLASS_LIFE) / PERIOD
    unit = BUILDINGS["Flats"]["share"] * UNIT_KG / (HOUSEHOLD * area) * n(UNIT_LIFE) / PERIOD
    duct = DUCT_KG_M2 * n(DUCT_LIFE) / PERIOD
    shade = ratio * SHADE_KG_M2_WINDOW * n(SHADE_LIFE) / PERIOD

    P.append(dict(name="EnvelopeExtras", unit="m2-year"))
    C.append(dict(input="M_glass", output="EnvelopeExtras", unit="kg/m2-year", status="DATABASE", source=SBI, value=round(glass, 8),
                  low=round(glass * 0.8, 8), high=round(glass * 1.3, 8),
                  note=f"third pane: {ratio:.3f} m2 of window per m2 of floor (reference mix) x 10 kg x {n(GLASS_LIFE)} panes in {PERIOD} years; heavier frames not counted"))
    C.append(dict(input="M_equip", output="EnvelopeExtras", unit="kg/m2-year", status="ASSUMED", value=round(unit, 8), low=round(unit * 0.5, 8), high=round(unit * 2, 8),
                  note="heat-recovery unit for the flats only (the other two homes have one in line C_01): 43 kg, one per dwelling of 2.13 people, 25-year life"))
    C.append(dict(input="M_steel", output="EnvelopeExtras", unit="kg/m2-year", status="ASSUMED", value=round(duct, 8), low=round(duct * 0.5, 8), high=round(duct * 2, 8),
                  note="ventilation ducts, 1.5 kg of galvanised steel per m2 of floor (0.8 to 3), no source; 50-year life"))
    C.append(dict(input="M_alu", output="EnvelopeExtras", unit="kg/m2-year", status="ASSUMED", value=round(shade, 8), low=0.0, high=round(shade * 2, 8),
                  note="solar shading, 1.5 kg of aluminium per m2 of window, no source; 25-year life"))
    v5src = lambda lid: dict(citation="UBE model v5, basket_denmark_v5.csv", year=2026, locator="line " + lid, accessed=ACCESSED)
    P.append(dict(name="L_C_03", unit="line-year"))
    C.append(dict(input="L_C_03", output="PersonYear", unit="line-year/person-year", status="DERIVED", distribution="fixed", value=1.0, source=v5src("C_03"),
                  note="envelope extras of the reference dwelling: once per person-year"))
    C.append(dict(input="EnvelopeExtras", output="L_C_03", unit="m2-year/line-year", status="DERIVED", source=v5src("C_03"), value=round(area, 6),
                  low=round(area * 0.936, 6), high=round(area * 1.064, 6), note="m2 of gross floor area per person"))

    c2 = float(b5["C_02"]["intensity"]); lo = float(b5["C_02"]["intensity_low"]); hi = float(b5["C_02"]["intensity_high"])
    P.append(dict(name="L_C_02", unit="line-year"))
    C.append(dict(input="L_C_02", output="PersonYear", unit="line-year/person-year", status="DERIVED", distribution="fixed", value=1.0, source=v5src("C_02"),
                  note="fittings and furnishings: once per person-year"))
    X.append(dict(process="L_C_02", unit="kWh/line-year", status="ASSUMED", value=c2, low=min(lo, c2), high=max(hi, c2),
                  tags=dict(source_class="stock", carrier="fittings_and_furnishings"),
                  note="model v5's sum for 'maintenance, fittings and furnishings', no list behind it. Building upkeep is now inside line C_01, "
                       "so this stands for fittings and furnishings only. A sum behind a tick (DJ ruling 4 of 28 Nov); the list is DJ's call"))
    d["name"] = "Denmark 2023 matrix model, stages 1 to 3b :: base + home recipes"
    (out / "system_stage3b.yaml").write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")

    from ube_ced.system import load_system
    from ube_ced.solve import solve
    s = load_system(out / "system_stage3b.yaml"); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    parts = {"third pane": glass * eps["M_glass"], "heat-recovery units, flats": unit * eps["M_equip"], "ducts": duct * eps["M_steel"], "shading": shade * eps["M_alu"]}
    print("envelope extras, kWh per person-year:", {k: round(v * area, 1) for k, v in parts.items()}, "| window per floor m2:", round(ratio, 4))
    first = sum(BUILDINGS[k]["share"] * sum(kg * eps[f"M_{g}"] for g, kg, _ in BUILDINGS[k]["rows"]) / BUILDINGS[k]["area"] / PERIOD for k in BUILDINGS) * area
    print(f"C_01 structure {eps['L_C_01']:.1f} (first build {first:.1f}, replacements {eps['L_C_01'] - first:.1f}; v5 520.5) | "
          f"C_03 extras {eps['L_C_03']:.1f} (v5 76.5) | C_02 {eps['L_C_02']:.1f} (v5 70.0) | home goods {eps['L_C_01'] + eps['L_C_03'] + eps['L_C_02']:.1f} (v5 667.0)")
    print(f"whole system: {sol.ced:.1f} kWh; gap {sol.reconciliation_gap:.1e}")
    json.dump(dict(C_01=eps["L_C_01"], C_01_first_build=first, C_03=eps["L_C_03"], C_03_parts={k: v * area for k, v in parts.items()}, C_02=eps["L_C_02"], total=sol.ced),
              open(out / "stage3b_results.json", "w"), indent=1)
