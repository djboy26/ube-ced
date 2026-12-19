"""Stage 3, first good: the home's structure (model v5 line C_01) as a recipe.

    python3 stage3_dwelling.py <model v5 dir> <out dir>      (needs build_stage1.py beside it and ube-ced installed)

Recipe = Danish material inventories of three real or typical dwellings x energy per kg of each material.
Inventory: Birgisdottir & Madsen (2017) Bygningers indlejrede energi og miljoepaavirkninger, SBi 2017:08, Bilag 1, pp. 47-53
           (https://vbn.aau.dk/ws/portalfiles/portal/682589838/SBi_2017-08.pdf): mass and service life of every material.
Energy per kg: University of Bath Inventory of Carbon and Energy, as printed in Hammond & Jones (2008) Proc. ICE Energy 161(2), Table 2,
           and ICE summary rows; cradle to gate or site, calorific value of timber excluded, fossil feedstock included.
Reference period 80 years since v0.3.2 (19 Dec 2026; 50 years in v0.3.0 and v0.3.1). 50 years is the Danish building regulation's cut-off for the
climate declaration (BR18) and model v5's choice; it is a convention, not a service life: the LCAbyg paper (Birgisdottir and Rasmussen 2019, IOP
Conf. Ser. 290, 012039, p. 3) gives "from 80 to 120 years depending on building type" as the recommended reference study period for building LCA in
Denmark, and the source report of the inventory below used 120 years. 80 is the low end of that range, so it is the side that keeps more energy
in the home. Replacements = ceil(period / life) - 1. To rerun another period: UBE_DWELLING_PERIOD=<years> (the scenarios 50, 100, 120 in the notes).
Not inside: transport to site, the building site itself, demolition and waste treatment.
Nothing here is fitted to a target.
"""
import math, os, sys, json
from pathlib import Path
import yaml
from build_stage1 import build, ACCESSED

SBI = dict(citation="Birgisdottir & Madsen (2017) Bygningers indlejrede energi og miljoepaavirkninger, SBi 2017:08, Bilag 1 "
                    "(https://vbn.aau.dk/ws/portalfiles/portal/682589838/SBi_2017-08.pdf)", year=2017, locator="pp. 47-53, material tables", accessed=ACCESSED)
HJ = dict(citation="Hammond & Jones (2008) Embodied energy and carbon in construction materials, Proc. ICE Energy 161(2):87-98 "
                   "(https://core.ac.uk/download/161909861.pdf)", year=2008, locator="Table 2, p. 93", accessed=ACCESSED)
ICE = dict(citation="University of Bath, Inventory of Carbon and Energy, summary table row (v1.5 beta / v1.6a)", year=2008,
           locator="summary table; row text seen in search results on 2026-11-28, full table not read back", accessed=ACCESSED)

# material group: (MJ/kg, low, high, status, source, tag, note)
COEF = {
 "concrete":  (0.95, 0.76, 2.0, "DATABASE", HJ, "stock", "concrete general 1:2:4; high = precast 2.0; low = -20 % assumed"),
 "steel":     (24.4, 9.5, 35.3, "DATABASE", HJ, "stock", "steel general, 42.3 % recycled; low = secondary 9.5, high = primary 35.3"),
 "brick":     (3.0, 2.0, 4.0, "DATABASE", HJ, "stock", "bricks general; band assumed"),
 "mortar":    (1.4, 1.0, 1.8, "DATABASE", HJ, "stock", "mortar 1:3; band assumed"),
 "aac":       (3.5, 2.6, 4.4, "DATABASE", HJ, "stock", "autoclaved aerated blocks; band assumed"),
 "glass":     (15.0, 12.0, 23.5, "DATABASE", HJ, "stock", "glass general; high = toughened 23.5"),
 "timber":    (7.4, 5.5, 9.3, "DATABASE", HJ, "mixed", "sawn softwood; includes about 4.2 MJ of bio-energy; the wood's own heat value is not counted"),
 "plywood":   (15.0, 11.0, 19.0, "DATABASE", HJ, "mixed", "plywood; band assumed"),
 "minwool":   (16.6, 12.5, 21.0, "DATABASE", ICE, "stock", "mineral wool 16.6"),
 "eps":       (88.6, 75.0, 110.0, "DATABASE", ICE, "stock", "expanded polystyrene 88.6, of which 46.2 is the plastic's own feedstock energy"),
 "gypsum":    (6.75, 5.0, 8.5, "DATABASE", ICE, "stock", "plasterboard 6.75"),
 "laminate":  (11.0, 9.5, 15.0, "ASSUMED", None, "mixed", "laminate floor; MDF value (Hammond & Jones Table 2) used as a stand-in"),
 "cembonded": (5.5, 3.5, 9.5, "ASSUMED", None, "stock", "cement-bonded particleboard; own estimate from 70 % cement, 30 % wood"),
 "gravel":    (0.083, 0.05, 0.25, "ASSUMED", None, "stock", "ICE aggregate value as recalled, not read back"),
 "claytile":  (6.5, 4.5, 8.5, "ASSUMED", None, "stock", "ICE clay tile value as recalled, not read back"),
 "ceramic":   (12.0, 6.0, 18.0, "ASSUMED", None, "stock", "ICE ceramic tile value as recalled, not read back"),
 "adhesive":  (1.4, 1.0, 5.0, "ASSUMED", None, "stock", "tile adhesive; mortar value used as a stand-in"),
 "alu":       (155.0, 30.0, 220.0, "ASSUMED", None, "stock", "ICE aluminium general (33 % recycled) as recalled, not read back"),
 "paint":     (70.0, 50.0, 100.0, "ASSUMED", None, "stock", "ICE paint general as recalled, not read back"),
 "pe":        (83.1, 55.0, 100.0, "ASSUMED", None, "stock", "ICE polyethylene general (incl. feedstock) as recalled, not read back"),
 "bitumen":   (51.0, 42.0, 60.0, "ASSUMED", None, "stock", "ICE bitumen (incl. feedstock) as recalled, not read back"),
 "rubber":    (91.0, 40.0, 120.0, "ASSUMED", None, "stock", "ICE rubber as recalled, not read back"),
 "cellulose": (2.1, 0.94, 3.3, "ASSUMED", None, "mixed", "ICE cellulose insulation range as recalled, not read back"),
 "equip":     (24.4, 9.5, 60.0, "ASSUMED", None, "stock", "pumps, tanks, ventilation units by weight; steel value used as a stand-in"),
}
T = lambda s: [(g, float(k), int(l)) for g, k, l in (r.split() for r in s.strip().splitlines())]
# (material group, kg, service life in years); every row of the source tables, in order
BUILDINGS = {
 "Detached": dict(label="Parcel mur: typical new one-storey brick house, 150 m2", area=150.0, share=0.21, rows=T("""
concrete 21840 120
aac 1963.52 120
eps 166.40 120
concrete 32880 120
steel 548 120
eps 887.07 120
gravel 73980 120
aac 4248 120
minwool 460.69 120
brick 15066 120
mortar 3168 60
paint 90 15
gypsum 2040 60
timber 349.14 60
minwool 118.12 60
aac 1482 60
timber 1348.95 120
minwool 1504.50 120
claytile 5100 60
pe 63.92 120
rubber 34 60
timber 210 40
alu 45 40
glass 720 20
ceramic 350 30
adhesive 122.5 30
laminate 650 30
timber 823.5 120
equip 5 30
eps 0.77 30
equip 2.47 30
equip 85 30
eps 6.40 30
pe 285 40
equip 43 30""")),
 "Flats": dict(label="Etage-tung: heavy block, 3 storeys and basement, 1,400 m2", area=1400.0, share=0.55, rows=T("""
concrete 96000 120
steel 480 120
concrete 78958.08 120
steel 10692.24 120
pe 44.48 120
eps 1901.98 120
concrete 235488 120
minwool 4170.10 120
concrete 113495.04 120
steel 19211.40 120
minwool 4328.72 120
brick 79801.20 120
mortar 15763.20 60
paint 372 15
paint 621 15
gypsum 15816.80 60
steel 911.79 60
minwool 915.86 60
concrete 273168 120
steel 35511.84 120
concrete 98697.60 120
steel 13365.30 120
concrete 296121.60 120
steel 40099.80 120
timber 4606.37 120
timber 2181.97 60
claytile 114.58 60
minwool 5018.39 120
timber 1703.10 40
alu 364.95 40
glass 5839.20 20
laminate 6344.65 30
ceramic 3254 30
adhesive 1138.90 30
minwool 5661.53 30""")),
 "Terraced": dict(label="Etage-trae: six timber terraces with 40 dwellings, built, 4,000 m2", area=4000.0, share=0.24, rows=T("""
concrete 429600 120
aac 29640 120
pe 127.85 120
plywood 10618.30 120
timber 1771.62 120
concrete 354600 120
eps 6560.10 120
cellulose 2216.25 120
timber 25308.90 30
alu 278.44 60
timber 28288.80 60
pe 239.72 60
cellulose 21574.80 60
plywood 19878.32 60
gypsum 18440 60
timber 17298.30 60
aac 21622 60
ceramic 11380 30
adhesive 2162.20 30
pe 286.73 120
laminate 14358.50 120
minwool 2725.35 120
timber 165935.66 120
concrete 422537.52 120
cembonded 45163 120
steel 2603 50
steel 905 50
steel 7903 120
timber 54487 120
bitumen 11234.40 40
plywood 15981.84 120
timber 86269.32 120
pe 94.22 120
cembonded 37046.34 120
minwool 16960.32 120
minwool 5232.15 120
timber 816.05 40
glass 17180 20
ceramic 596 30
adhesive 113.24 30
laminate 6402.50 30
timber 17.35 30
laminate 14358.50 30
equip 98.80 30
equip 1720 30""")),
}
PERIOD = int(os.environ.get("UBE_DWELLING_PERIOD", "80"))       # years; 50 up to v0.3.1
REPORT_120 = {"Flats": 13.9, "Terraced": 20.8}     # the report's own PEtot, kWh/m2/yr over 120 years (its Table 8), for a cross-check


def flows(b, period):
    """kg of each material group per m2 and year, replacements included."""
    out = {}
    for g, kg, life in b["rows"]:
        out[g] = out.get(g, 0.0) + kg * math.ceil(period / life) / b["area"] / period
    return out


def kwh_m2_yr(b, period, pick=lambda g: True):
    return sum(v * COEF[g][0] / 3.6 for g, v in flows(b, period).items() if pick(g))


if __name__ == "__main__":
    v5dir, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    res = {}
    print("building     kg/m2  kWh/m2/yr@period  of which first build  assumed-coefficient share  kWh/m2/yr@120  report@120")
    for n, b in BUILDINGS.items():
        mass = sum(kg for _, kg, _ in b["rows"]) / b["area"]
        e50 = kwh_m2_yr(b, PERIOD); first = sum(kg * COEF[g][0] / 3.6 for g, kg, _ in b["rows"]) / b["area"] / PERIOD
        assumed = kwh_m2_yr(b, PERIOD, lambda g: COEF[g][3] == "ASSUMED") / e50
        e120 = kwh_m2_yr(b, 120)
        res[n] = dict(mass=mass, e50=e50, first=first, assumed=assumed, e120=e120, report120=REPORT_120.get(n))
        top = sorted(((v * COEF[g][0] / 3.6, g) for g, v in flows(b, PERIOD).items()), reverse=True)[:6]
        print(f"{n:10s} {mass:7.0f} {e50:10.2f} {first:14.2f} {100 * assumed:18.1f} % {e120:14.2f} {str(REPORT_120.get(n)):>10s}   top: "
              + ", ".join(f"{g} {x:.1f}" for x, g in top))
    mix50 = sum(BUILDINGS[n]["share"] * res[n]["e50"] for n in res)
    print(f"reference period {PERIOD} years; reference mix (21 % detached, 24 % terraced, 55 % flats): {mix50:.2f} kWh/m2/yr; model v5 uses 22.67 (over 50 years)")

    # ---- into the matrix: materials -> building types -> Dwelling -> line C_01 ----------------------------------
    d = build(v5dir, "base")
    P, C, X = d["processes"], d["coefficients"], d["external"]
    for g, (mj, lo, hi, st, src, tag, note) in COEF.items():
        P.append(dict(name=f"M_{g}", unit="kg"))
        r = dict(process=f"M_{g}", unit="kWh/kg", status=st, value=round(mj / 3.6, 6), low=round(lo / 3.6, 6), high=round(hi / 3.6, 6),
                 tags=dict(source_class="stock" if tag == "stock" else "mixed", carrier=f"material_{g}"), note=f"{mj} MJ/kg: {note}")
        if src: r["source"] = src
        X.append(r)
    P.append(dict(name="Dwelling", unit="m2-year"))
    for n, b in BUILDINGS.items():
        P.append(dict(name=f"Dwelling{n}", unit="m2-year"))
        C.append(dict(input=f"Dwelling{n}", output="Dwelling", unit="m2-year/m2-year", status="ASSUMED", distribution="fixed", value=b["share"],
                      note=f"share of {n.lower()} homes in the reference mix (DJ ruling R-49); a share, held fixed. Case: {b['label']}"))
        for g, v in flows(b, PERIOD).items():
            C.append(dict(input=f"M_{g}", output=f"Dwelling{n}", unit="kg/m2-year", status="DATABASE", source=SBI, value=round(v, 8),
                          low=round(v * 0.85, 8), high=round(v * 1.15, 8),
                          note=f"{g} per m2 and year over {PERIOD} years, replacements by service life included; band +/-15 % assumed"))
    b5 = {r["line_id"]: r for r in __import__("csv").DictReader(open(v5dir / "basket_denmark_v5.csv", encoding="utf-8-sig"))}
    area = float(b5["C_01"]["quantity"])
    P.append(dict(name="L_C_01", unit="line-year"))
    C.append(dict(input="L_C_01", output="PersonYear", unit="line-year/person-year", status="DERIVED", distribution="fixed", value=1.0,
                  source=dict(citation="UBE model v5, basket_denmark_v5.csv", year=2026, locator="line C_01", accessed=ACCESSED),
                  note="the home's structure and envelope: once per person-year"))
    C.append(dict(input="Dwelling", output="L_C_01", unit="m2-year/line-year", status="DERIVED", value=round(area, 6), low=round(area * 0.936, 6), high=round(area * 1.064, 6),
                  source=dict(citation="UBE model v5, basket_denmark_v5.csv, line C_01: gross floor area per person (R-32 schedule x net-to-gross 1.175)",
                              year=2026, locator="line C_01", accessed=ACCESSED), note="m2 of gross floor area per person; band = net-to-gross 1.10 to 1.25"))
    d["name"] = "Denmark 2023 matrix model, stages 1 to 3a :: base + dwelling recipe"
    d["declaration"]["conventions"] += [
        dict(name="dwelling_reference_period", value=f"{PERIOD} years", reason="80 years since v0.3.2: the low end of the 80 to 120 years recommended for Danish building life cycle assessment (Birgisdottir and Rasmussen 2019, p. 3); 50 years (v5, BR18 cut-off) is a regulatory convention; the source report used 120"),
        dict(name="timber_heat_value", value="not counted", reason="the wood's own stored energy is left out, as the materials database does"),
        dict(name="dwelling_boundary", value="materials to factory gate or site, with replacements", reason="site work, transport, demolition and waste are not inside yet")]
    (out / "system_stage3a.yaml").write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")

    from ube_ced.system import load_system
    from ube_ced.solve import solve
    from ube_ced.propagate import propagate
    s = load_system(out / "system_stage3a.yaml"); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    mc = propagate(s, f, None, draws=20_000, seed=20260907)
    v5 = 520.5
    print(f"line C_01: matrix {eps['L_C_01']:.1f} kWh per person-year (v5 {v5}); per m2-year {eps['Dwelling']:.2f}; "
          f"detached {eps['DwellingDetached']:.2f}, terraced {eps['DwellingTerraced']:.2f}, flats {eps['DwellingFlats']:.2f}")
    print(f"whole system now: {sol.ced:.1f} kWh; interval {mc['p05']:.0f} to {mc['p95']:.0f}; gap {sol.reconciliation_gap:.1e}")
    json.dump(dict(buildings=res, mix50=mix50, C_01=eps["L_C_01"], per_m2=eps["Dwelling"], total=sol.ced), open(out / "stage3a_results.json", "w"), indent=1)
