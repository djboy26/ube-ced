"""Stage 3, goods 4 to 12 of 22: milk, yoghurt, cheese, pork, beef, poultry and the three fish lines as recipes.

    python3 stage3_food_animal_sea.py <model v5 dir> <out dir>      (after stage3_home_extras.py; reads system_stage3b.yaml, writes system_stage3c.yaml)

Each good is built from physical steps:
  farm or sea  ->  Danish dairy or slaughterhouse (energy from the national energy accounts, per kg put through)  ->  yield  ->  pack  ->  lorry  ->  shop door
  then model v5's own quantity eaten and model v5's own loss factor (perishable food: 1.40, band 1.10 to 1.55).
Electricity, district heat and fuel used in Denmark are linked to the matrix's own energy system, so they follow the page switch.
The farm stage is a database value at a declared edge (English and Welsh farms, 2006); it does not follow the switch.
Nothing is fitted to model v5.
"""
import csv, io, sys
from pathlib import Path
import yaml
from build_stage1 import ACCESSED, V5REPO

KWH = 1 / 3.6                       # kWh per MJ
DIESEL_KWH_L = 35.9 * KWH           # 43.1 MJ/kg x 0.832 kg/L, the project's own constant (tomato route note)
MILK_KT, MILK_BAND = 5683.0, 0.01   # raw milk weighed in at Danish dairies, 2023, thousand tonnes
CARC_KT, CARC_BAND = 1631.0, 0.05   # carcass weight slaughtered in Denmark, 2023, thousand tonnes
LOSS, LOSS_LO, LOSS_HI = 1.40, 1.10, 1.55

WILLIAMS = "Williams, Audsley & Sandars 2006, Determining the environmental burdens and resource use in the production of agricultural and horticultural commodities, Defra project IS0205 (Cranfield University)"
S_MEAT = dict(citation=WILLIAMS, year=2006, accessed=ACCESSED,
              locator="primary energy per tonne of carcass (beef 28, pig meat 17, poultry meat 12 GJ), read as quoted in UK Parliament written evidence SF 37, publications.parliament.uk/pa/cm201011/cmselect/cmenvaud/writev/food/sf37.htm")
S_MILK = dict(citation=WILLIAMS, year=2006, accessed=ACCESSED,
              locator="2.5 MJ per litre, non-organic (1.6 organic), read from a search excerpt of Defra report SCP007, Table 8; the row label was cut off in the excerpt")
S_FISH = dict(citation="Thrane 2004, Energy consumption in the Danish fishery, J. Industrial Ecology 8:223, as tabulated in FAO Fisheries and Aquaculture Circular 1080 (2015)",
              year=2004, accessed=ACCESSED, locator="https://www.fao.org/3/i5092e/i5092e.pdf Table 12 and text, p. 17; litres per kg caught, year 2000, mass allocation; the automated reader reported the table layout as garbled")
S_ENE = dict(citation="Danmarks Statistik, energy accounts ENE2HA 2023 (as cached in model v5, _dsdata/ene2ha_2023.csv)", year=2023, locator=V5REPO, accessed=ACCESSED)
S_ROUTE = dict(citation="UBE project note, tomato route Almeria to Copenhagen: lorry 0.91 MJ primary per tonne-km with the diesel factor 1.21", year=2026,
               locator="project doc claude/UBE_Tomato_Route_Almeria_Copenhagen.md", accessed=ACCESSED)


def ene(v5dir, code):
    E = {}
    for a, e, _, val in list(csv.reader(io.open(v5dir / "_dsdata" / "ene2ha_2023.csv", encoding="utf-8-sig"), delimiter=";"))[1:]:
        if a == code:
            try: E[e] = float(val)
            except ValueError: pass
    return dict(el=E["EEL"], dh=E["EFJV"], fuel=E["ETOT"] - E["EKONV"] + E.get("EGVG", 0.0), total=E["ETOT"])   # GJ


if __name__ == "__main__":
    v5dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    d = yaml.safe_load(open(out / "system_stage3b.yaml", encoding="utf-8"))
    P, C, X = d["processes"], d["coefficients"], d["external"]
    basket = {r["line_id"]: r for r in csv.DictReader(io.open(v5dir / "basket_denmark_v5.csv", encoding="utf-8-sig"))}

    def proc(n, u="kg"): P.append(dict(name=n, unit=u))
    def co(i, o, unit, v, lo=None, hi=None, status="ASSUMED", source=None, note="", fixed=False):
        r = dict(input=i, output=o, unit=unit, status=status, value=round(v, 6), note=note)
        if fixed: r["distribution"] = "fixed"
        else: r["low"], r["high"] = round(lo if lo is not None else v, 6), round(hi if hi is not None else v, 6)
        if status != "ASSUMED": r["source"] = source
        C.append(r)
    def ext(p, v, lo, hi, status, source, carrier, note):
        r = dict(process=p, unit="kWh/kg", status=status, value=round(v, 6), low=round(lo, 6), high=round(hi, 6), tags=dict(source_class="mixed", carrier=carrier), note=note)
        if status != "ASSUMED": r["source"] = source
        X.append(r)

    # ---------- shared small steps -------------------------------------------------------------------------
    proc("M_board")
    ext("M_board", 17 * KWH, 12 * KWH, 25 * KWH, "ASSUMED", None, "material_board", "carton and corrugated board, 17 MJ/kg (12 recycled to 25 virgin): the project's tomato route value, original source not read back")
    LORRY = 0.91 / 1.21 * KWH / 1000          # kWh of diesel per kg per km
    def pack_and_lorry(p, mat, kg, what):
        co(mat, p, "kg/kg", kg, kg * 0.5, kg * 2, note=f"packaging, ASSUMED: {what}")
        co("PumpFuel", p, "kWh_fuel/kg", LORRY * 300, LORRY * 100, LORRY * 600, note="lorry to the shop: 300 km ASSUMED (100 to 600), 0.75 MJ of diesel per tonne-km incl. cooling and empty running (project tomato route note)")
    def line(lid, p):
        q = float(basket[lid]["quantity"]); s = dict(citation=f"UBE model v5, basket_denmark_v5.csv, line {lid}: quantity eaten (ruling R-64) and the perishable loss factor", year=2026, locator=V5REPO, accessed=ACCESSED)
        proc(f"L_{lid}", "line-year")
        co(f"L_{lid}", "PersonYear", "line-year/person-year", 1.0, status="DERIVED", source=s, fixed=True, note=f"{basket[lid]['service']}: once per person-year")
        co(p, f"L_{lid}", "kg/line-year", q * LOSS, q * LOSS_LO, q * LOSS_HI, status="DERIVED", source=s, note=f"{q:.2f} kg eaten x loss factor {LOSS} (v5 regimes {LOSS_LO} to {LOSS_HI})")
        return f"{p}->L_{lid}"
    loss_group = []

    # ---------- dairy ---------------------------------------------------------------------------------------
    dairy = ene(v5dir, "V100030"); kg = MILK_KT * 1e6
    proc("MilkAtDairy")
    ext("MilkAtDairy", 2.5 / 1.03 * KWH, 1.6 / 1.03 * KWH, 3.5 / 1.03 * KWH, "DATABASE", S_MILK, "farm_gate_primary_energy",
        "raw milk at the farm gate: 2.5 MJ primary per litre, 1.03 kg per litre. English and Welsh farms, 2006, not Danish. Low = organic 1.6; high 3.5 assumed")
    dgroup = []
    for car, key, unit in (("Electricity", "el", "kWh"), ("DistrictHeat", "dh", "kWh_th"), ("ChainFuels", "fuel", "kWh_fuel")):
        v = dairy[key] / 3.6e-3 / kg
        co(car, "MilkAtDairy", f"{unit}/kg", v, v / (1 + MILK_BAND), v / (1 - MILK_BAND), status="DERIVED", source=S_ENE,
           note=f"Danish dairies 2023: {dairy[key] / 1e3:,.0f} TJ over {MILK_KT:,.0f} thousand tonnes of raw milk weighed in (Danmarks Statistik quarterly releases read for three quarters, 4,241.5; the year as used earlier in the project)")
        dgroup.append(f"{car}->MilkAtDairy")
    for lid, p, eq, lo, hi, mat, pk, what in (
            ("F_07", "P_Milk", 0.815, 0.80, 1.00, "M_board", 0.030, "30 g of carton per kg"),
            ("F_08", "P_Yoghurt", 1.00, 0.95, 1.20, "M_board", 0.030, "30 g of carton per kg"),
            ("F_09", "P_Cheese", 4.38, 4.38, 10.0, "M_pe", 0.010, "10 g of plastic film per kg")):
        proc(p)
        co("MilkAtDairy", p, "kg/kg", eq, lo, hi, note="kg of raw milk charged per kg of product, ASSUMED: shared by dry matter (raw milk 13.0 %, semi-skimmed milk 10.6 %, cheese 57 %), "
           "the dairy sector's own rule; the high end charges all the milk that goes in (cheese: 10 kg) and gives whey and cream nothing")
        pack_and_lorry(p, mat, pk, what); loss_group.append(line(lid, p))

    # ---------- meat ----------------------------------------------------------------------------------------
    meat = ene(v5dir, "V100010"); kg = CARC_KT * 1e6
    sgroup = []
    for lid, p, carc, gj, yld in (("F_11", "P_Pork", "CarcassPig", 17.0, 0.70), ("F_12", "P_Beef", "CarcassCattle", 28.0, 0.70), ("F_13", "P_Poultry", "CarcassPoultry", 12.0, 0.75)):
        proc(carc)
        ext(carc, gj * KWH, gj * KWH * 0.65, gj * KWH * 1.35, "DATABASE", S_MEAT, "farm_gate_primary_energy",
            f"animal at the farm gate: {gj:.0f} GJ primary per tonne of carcass. English and Welsh farms, 2006, not Danish. Band 35 % either way (covers the organic variants)")
        for car, key, unit in (("Electricity", "el", "kWh"), ("DistrictHeat", "dh", "kWh_th"), ("ChainFuels", "fuel", "kWh_fuel")):
            v = meat[key] / 3.6e-3 / kg
            co(car, carc, f"{unit}/kg", v, v / (1 + CARC_BAND), v / (1 - CARC_BAND), status="DERIVED", source=S_ENE,
               note=f"Danish meat industry 2023: {meat[key] / 1e3:,.0f} TJ over {CARC_KT:,.0f} thousand tonnes of carcass (the tonnage as used earlier in the project, not read back on 28 Nov; one average for all species)")
            sgroup.append(f"{car}->{carc}")
        proc(p)
        co(carc, p, "kg/kg", 1 / yld, 1.0, 1 / 0.60, note=f"kg of carcass per kg of meat sold, ASSUMED: yield {yld:.2f} with bones, fat and offal carrying nothing; low end 1.0 shares by weight")
        pack_and_lorry(p, "M_pe", 0.030, "30 g of plastic tray and film per kg"); loss_group.append(line(lid, p))

    # ---------- fish ----------------------------------------------------------------------------------------
    for name, lit, lo, hi, note in (
            ("LandedDemersal", 0.515, 0.36, 0.97, "cod 0.47 and flatfish 0.56 litres per kg caught, half and half (the half and half is ASSUMED); band = the other two allocation rules"),
            ("LandedPelagic", 0.12, 0.06, 0.18, "herring 0.18 and mackerel 0.06 litres per kg caught, half and half (ASSUMED)"),
            ("LandedCrustacean", 0.78, 0.54, 1.22, "shrimp 1.02 and deep-water prawn 0.54 litres per kg caught, half and half (ASSUMED); Norway lobster (1.16 to 6.05) left out"),
            ("LandedMussel", 0.01, 0.01, 0.08, "mussels 0.01 litres per kg caught, shells included")):
        proc(name)
        co("PumpFuel", name, "kWh_fuel/kg", lit * DIESEL_KWH_L, lo * DIESEL_KWH_L, hi * DIESEL_KWH_L, status="DERIVED", source=S_FISH,
           note=f"vessel fuel, Danish fishery, year 2000: {note}. 35.9 MJ per litre. Fuel supply as for road diesel")
    for lid, p, parts in (
            ("F_16", "P_Demersal", (("LandedDemersal", 1 / 0.40, 1 / 0.50, 1 / 0.325, "fillet yield 0.40 of the landed fish (0.325 to 0.50), ASSUMED; 0.325 is the source's own figure for flatfish"),)),
            ("F_17", "P_Pelagic", (("LandedPelagic", 1 / 0.50, 1 / 0.65, 1 / 0.45, "fillet yield 0.50 (0.45 to 0.65), ASSUMED"),)),
            ("F_18", "P_Shellfish", (("LandedCrustacean", 0.8 / 0.33, 0.5 / 0.40, 1.0 / 0.25, "80 % shrimp and prawn by eaten weight (50 to 100 %), peeled yield 0.33 (0.25 to 0.40); both ASSUMED. The weakest input of the fish lines"),
                                     ("LandedMussel", 0.2 / 0.25, 0.0, 0.5 / 0.18, "20 % mussels by eaten weight (0 to 50 %), meat yield 0.25; both ASSUMED")))):
        proc(p)
        for inp, v, lo, hi, note in parts: co(inp, p, "kg/kg", v, lo, hi, note=f"kg landed per kg eaten: {note}")
        co("Electricity", p, "kWh/kg", 0.5, 0.2, 1.0, note="filleting, chilling and freezing, ASSUMED 0.5 kWh per kg (0.2 to 1.0); the fish industry's statistic mixes in fishmeal plants and is not used")
        pack_and_lorry(p, "M_pe", 0.030, "30 g of plastic per kg"); loss_group.append(line(lid, p))

    g = d.setdefault("correlation_groups", {})
    g["dairy_throughput"] = dgroup; g["slaughter_throughput"] = sgroup; g["food_loss_perishable"] = loss_group
    d["name"] = "Denmark 2023 matrix model :: stage 3c (home, dairy, meat, fish as recipes)"
    (out / "system_stage3c.yaml").write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")

    from ube_ced.system import load_system
    from ube_ced.solve import solve
    s = load_system(out / "system_stage3c.yaml"); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    res = {r["id"]: r for r in csv.DictReader(io.open(v5dir / "survival_goods_results_v5.csv", encoding="utf-8-sig")) if r["row_type"] == "LINE"}
    print("per kg at the shop door, kWh: " + " | ".join(f"{p[2:]} {eps[p]:.2f}" for p in s.processes if p.startswith("P_")))
    print("steps, kWh/kg: " + " | ".join(f"{p} {eps[p]:.3f}" for p in ("MilkAtDairy", "CarcassPig", "CarcassCattle", "CarcassPoultry", "LandedDemersal", "LandedPelagic", "LandedCrustacean", "LandedMussel", "M_board", "M_pe")))
    tv = tm = 0.0
    for lid in ("F_07", "F_08", "F_09", "F_11", "F_12", "F_13", "F_16", "F_17", "F_18"):
        a = float(res[lid]["CED_DK_2023_1.6_kWh_cap_yr"]); b = eps[f"L_{lid}"]; tv += a; tm += b
        print(f"  {lid} {basket[lid]['service'][:28]:28s} v5 {a:7.1f}  recipe {b:7.1f}  {b - a:+7.1f}  | v5 {float(basket[lid]['intensity']):5.2f} kWh/kg")
    print(f"  nine goods: v5 {tv:.1f}  recipe {tm:.1f}  {tm - tv:+.1f} | whole system so far {sol.ced:.1f} | gap {sol.reconciliation_gap:.1e}")
