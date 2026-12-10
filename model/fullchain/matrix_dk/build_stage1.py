"""Stage 1 of the Denmark matrix model: the shared energy system plus the 18 metered basket lines.

Writes one system file per convention set for the ube-ced core (v0.2.0):
    python3 build_stage1.py <model v5 dir> <out dir>

Every number is a record with a status and a source.
Electricity and district heat: Energistyrelsen, Energistatistik 2024, 2023 column (TJ). The earlier edition
(Energistatistik 2023, 200 % rule) is kept as the variant "chp200".
Then: python3 analyse_stage1.py <model v5 dir> <out dir>   (run from this folder, with ube-ced installed)
Basket-line quantities: carried from model v5 (basket_denmark_v5.csv) with their bands.
Nothing here is fitted to a target.
"""
import csv, io, json, sys
from pathlib import Path
import yaml

ACCESSED = "2026-11-28"
V5REPO = "github.com/djboy26/ube-ced, main 8ccad95, model/wave4/ube_model_v5"

# Two official editions of the Danish energy statistic describe the year 2023.
# ES2024 (published 2025) is the current one: fuel in combined heat and power split by a 125 % heat efficiency,
# 2023 column revised. ES2023 (published 2024) used a 200 % heat efficiency.
EDITIONS = {
  "ES2024": dict(
    cite="Energistyrelsen, Energistatistik 2024, 2023 column (https://ens.dk/media/7426/download)", rule="125 %",
    pages=dict(el_balance="p. 21, Tabel 4", el_fuel="p. 23, Tabel 5", dh_balance="p. 25, Tabel 7", dh_fuel="p. 27, Tabel 8", rule="p. 26 and p. 53"),
    EL=dict(gross=122648, own_use=3020, net=119629, imports=11280, supply=130909, conversion_use=7735, dist_loss=9229, energy_sector=4278, final=109667),
    EL_FUEL=dict(coal=17700, natural_gas=3602, oil=2185, waste_non_bio=8816, biomass=40526, biogas=2958, bionaturgas=2205,
                 wind=69963, solar=13169, hydro=71),
    DH=dict(gross=133488, net=132921, supply=133035, dist_loss=26607, final=106420),
    DH_FUEL=dict(oil=1274, natural_gas=6251, coal=6655, waste_non_bio=13488, straw=12381, wood=45936, bio_oil=159, waste_bio=9767,
                 biogas=1389, bionaturgas=3826, solar_heat=2623, geothermal=70),
    DH_AMBIENT=2309, DH_EL=7735),
  "ES2023": dict(
    cite="Energistyrelsen, Energistatistik 2023 (https://ens.dk/sites/ens.dk/files/Statistik/energistatistik_2023.pdf)", rule="200 %",
    pages=dict(el_balance="p. 11", el_fuel="p. 13", dh_balance="p. 16", dh_fuel="p. 17", rule="p. 17 and p. 39"),
    EL=dict(gross=121439, own_use=3020, net=118419, imports=11280, supply=129699, conversion_use=8729, dist_loss=6944, energy_sector=4540, final=109486),
    EL_FUEL=dict(coal=20196, natural_gas=4415, oil=2515, waste_non_bio=8516, biomass=57288, biogas=6199, wind=69815, solar=12108, hydro=71),
    DH=dict(gross=134571, net=133893, supply=133893, dist_loss=26801, final=107198),
    DH_FUEL=dict(oil=1106, natural_gas=5684, coal=4159, waste_non_bio=7466, straw=10590, wood=35060, bio_oil=159, waste_bio=9125,
                 biogas=4192, solar_heat=2621, geothermal=70),
    DH_AMBIENT=2231, DH_EL=8729),   # the fuel table's own electricity row (1,607 TJ) leaves out electric boilers; the balance value is used
}
TAG = dict(coal=("stock", "coal"), natural_gas=("stock", "gas"), oil=("stock", "oil"), waste_non_bio=("stock", "waste"),
           biomass=("flow", "biomass"), straw=("flow", "biomass"), wood=("flow", "biomass"), bio_oil=("flow", "biomass"),
           waste_bio=("flow", "biomass"), biogas=("flow", "biogas"), bionaturgas=("flow", "biogas"),
           wind=("flow", "wind"), solar=("flow", "sun"), hydro=("flow", "hydro"), solar_heat=("flow", "sun"), geothermal=("flow", "geothermal"))
COMBUSTIBLE = {"coal", "natural_gas", "oil", "waste_non_bio", "biomass", "straw", "wood", "bio_oil", "waste_bio", "biogas", "bionaturgas"}

# Fuel supply-chain mark-ups: DS/EN 52000-1 Table B.16, the values Energistyrelsen uses in "Bilag 6: 2050-maal"
# (3 Nov 2025, Table 1, https://ens.dk/media/7595/download): fossil 1.1, solid biofuel 1.2, liquid biofuel 1.5, biogas 1.4.
# Waste is not in that table; it is left at 1.0 here (an assumption of this build).
MARKUP = dict(coal=1.1, natural_gas=1.1, oil=1.1, waste_non_bio=1.0, biomass=1.2, straw=1.2, wood=1.2, bio_oil=1.5, waste_bio=1.0,
              biogas=1.4, bionaturgas=1.4)
BIOWASTE_SHARE_OF_EL_BIOMASS = dict(ES2024=2562 / 20480, ES2023=3325 / 21295)   # by electricity output; the fuel split is not published

BAND = 0.02     # +/- 2 % on national statistics. An assumption of this build, written in every note.
COP = 3.5       # model v5 heat_carrier

VARIANTS = {
    # name: (label, options). Fuel supply is counted in every setting unless plant_gate is set (DJ ruling, 28 Nov 2026).
    "base":        ("Denmark 2023, current statistic (125 % rule), wind and sun 1 for 1, fuel supply counted", {}),
    "chp200":      ("Previous edition of the statistic (200 % rule), fuel supply counted", dict(edition="ES2023")),
    "sub25":       ("Wind, sun and hydro counted at 2.5", dict(wind_sun_hydro=2.5)),
    "ambient":     ("Heat that heat pumps take from air and ground counted", dict(ambient=True)),
    "grid_fossil": ("Electricity as if all from fossil plants at 40 %", dict(grid="fossil")),
    "grid_renew":  ("Electricity as if all from wind and sun", dict(grid="renewable")),
    "plant_gate":  ("Plant gate only: fuel supply NOT counted (the first report of 28 Nov)", dict(chain=False)),
    "v5_factors":  ("Model v5's own factors put into the matrix (check)", dict(v5=True, chain=False)),
}
# Healthcare (stage 2): model v5 input-output construction C for industry 86000, io_findings_v5.json, per person-year.
# 782.1539 kWh = fuels + 1.6 x electricity + 1.08 x district heat, with (37.5447, 23.6030, 17.5200) GJ per mDKK.
HC = dict(scale=782.1539 / 94.23118584083286, fuels=37.54469841791812, electricity=23.603024826044468, district_heat=17.52004416781814,
          low=564.7 / 782.1539, high=1684.0 / 782.1539)


def stat(v):
    return dict(value=round(v, 8), low=round(v * (1 - BAND), 8), high=round(v * (1 + BAND), 8))


def build(v5dir: Path, name: str):
    label, opt = VARIANTS[name]
    ed_name = opt.get("edition", "ES2024"); ED = EDITIONS[ed_name]
    EL, EL_FUEL, DH, DH_FUEL = ED["EL"], ED["EL_FUEL"], ED["DH"], ED["DH_FUEL"]
    es = lambda key, what="": dict(citation=ED["cite"], year=2023, locator=(ED["pages"][key] + (", " + what if what else "")), accessed=ACCESSED)
    wsh = opt.get("wind_sun_hydro", 1.0); ambient = opt.get("ambient", False); up = opt.get("fuel_upstream", 0.0)
    grid = opt.get("grid", "dk2023"); v5 = opt.get("v5", False); chain = opt.get("chain", True)
    def mark(k, electricity=False):
        if not chain or k not in MARKUP: return 1.0
        if electricity and k == "biomass":
            bw = BIOWASTE_SHARE_OF_EL_BIOMASS[ed_name]; return MARKUP["biomass"] * (1 - bw) + MARKUP["waste_bio"] * bw
        return MARKUP[k]
    P, C, X = [], [], []
    proc = lambda n, u: P.append(dict(name=n, unit=u))
    for n, u in (("PersonYear", "person-year"), ("Electricity", "kWh"), ("DistrictHeat", "kWh_th"),
                 ("HeatPumpHeat", "kWh_th"), ("HomeHeat", "kWh_th"), ("PumpFuel", "kWh_fuel"), ("ShopHeat", "kWh_heat"), ("ChainFuels", "kWh_fuel")):
        proc(n, u)
    rule = f"fuel split between power and heat by the statistic's {ED['rule']} heat rule"

    # ---------------- Electricity: one kWh supplied to the Danish grid -------------------------
    if v5:
        X.append(dict(process="Electricity", unit="kWh/kWh", status="ASSUMED", distribution="fixed", value=1.6,
                      tags=dict(source_class="mixed", carrier="grid_v5"),
                      note="model v5 pef_reference 1.6 per delivered kWh, no loss loop (check variant only)"))
    else:
        C.append(dict(input="Electricity", output="Electricity", unit="kWh/kWh", status="DATABASE", source=es("el_balance", "Distributionstab m.m."),
                      note=f"grid losses: {EL['dist_loss']:,} TJ lost of {EL['supply']:,} TJ supplied ({100 * EL['dist_loss'] / EL['supply']:.2f} %); band +/-2 % assumed",
                      **stat(EL["dist_loss"] / EL["supply"])))
        if grid == "dk2023":
            for k, tj in EL_FUEL.items():
                f = wsh if k in ("wind", "solar", "hydro") else ((1.0 + up if k in COMBUSTIBLE else 1.0) * mark(k, True))
                conv = (f"counted {f:g} for 1" if k in ("wind", "solar", "hydro") else rule + (f"; plus {up:.0%} assumed for the fuel's own supply chain" if up else "") + (f"; times {mark(k, True):.3f} for the fuel's supply chain (EN 52000-1 B.16)" if chain else ""))
                X.append(dict(process="Electricity", unit="kWh/kWh", status="DATABASE", source=es("el_fuel"),
                              tags=dict(source_class=TAG[k][0], carrier=TAG[k][1]),
                              note=f"{k}: {tj:,} TJ over {EL['supply']:,} TJ supplied; {conv}; band +/-2 % assumed", **stat(f * tj / EL["supply"])))
            X.append(dict(process="Electricity", unit="kWh/kWh", status="DATABASE", source=es("el_balance", "Nettoelimport"),
                          tags=dict(source_class="import", carrier="imported_electricity"),
                          note=f"net imports {EL['imports']:,} TJ over {EL['supply']:,} TJ supplied, counted 1 for 1 as the statistic does; band +/-2 % assumed",
                          **stat(EL["imports"] / EL["supply"])))
        elif grid == "fossil":
            X.append(dict(process="Electricity", unit="kWh/kWh", status="ASSUMED", tags=dict(source_class="stock", carrier="fossil"),
                          note="every kWh from a fossil plant at 40 % (band 45 % to 35 %); the project's 'Fossil 2.5', applied at the plant" + ("; times 1.1 for fuel supply" if chain else ""),
                          value=round(2.5 * (1.1 if chain else 1.0), 6), low=round((1.1 if chain else 1.0) / 0.45, 6), high=round((1.1 if chain else 1.0) / 0.35, 6)))
        elif grid == "renewable":
            X.append(dict(process="Electricity", unit="kWh/kWh", status="ASSUMED", distribution="fixed", tags=dict(source_class="flow", carrier="wind_and_sun"),
                          note="every kWh from wind or sun, counted 1 for 1; the project's 'Renewable 1.0', applied at the plant", value=1.0))

    # ---------------- District heat: one kWh of net production fed to the heat network ----------
    if v5:
        X.append(dict(process="DistrictHeat", unit="kWh/kWh_th", status="ASSUMED", distribution="fixed", value=1.08,
                      tags=dict(source_class="mixed", carrier="district_heat_v5"),
                      note="model v5 district_heat_factor 1.08 per delivered kWh, no loss loop, no electricity input (check variant only)"))
    else:
        C.append(dict(input="DistrictHeat", output="DistrictHeat", unit="kWh_th/kWh_th", status="DATABASE", source=es("dh_balance", "Distributionstab"),
                      note=f"pipe losses: {DH['dist_loss']:,} TJ lost of {DH['supply']:,} TJ supplied ({100 * DH['dist_loss'] / DH['supply']:.2f} %); band +/-2 % assumed",
                      **stat(DH["dist_loss"] / DH["supply"])))
        C.append(dict(input="Electricity", output="DistrictHeat", unit="kWh/kWh_th", status="DATABASE",
                      source=es("el_balance", "Forbrug ved konvertering") if ed_name == "ES2023" else es("dh_fuel", "El (elpatroner, varmepumper, overskudsvarme, solvarmeanlaeg)"),
                      note=(f"electricity used to make district heat (electric boilers, large heat pumps): {ED['DH_EL']:,} TJ over {DH['net']:,} TJ net production; band +/-2 % assumed"
                            + ("; this edition's fuel table lists 1,607 TJ, which leaves out electric boilers" if ed_name == "ES2023" else "")),
                      **stat(ED["DH_EL"] / DH["net"])))
        for k, tj in DH_FUEL.items():
            f = (1.0 + up if k in COMBUSTIBLE else 1.0) * mark(k)
            X.append(dict(process="DistrictHeat", unit="kWh/kWh_th", status="DATABASE", source=es("dh_fuel"),
                          tags=dict(source_class=TAG[k][0], carrier=TAG[k][1]),
                          note=f"{k}: {tj:,} TJ over {DH['net']:,} TJ net production; {rule}; surplus heat carries no fuel"
                               + (f"; plus {up:.0%} assumed for the fuel's own supply chain" if up else "") + (f"; times {mark(k):.2f} for the fuel's supply chain (EN 52000-1 B.16)" if chain else "") + "; band +/-2 % assumed", **stat(f * tj / DH["net"])))
        if ambient:
            X.append(dict(process="DistrictHeat", unit="kWh/kWh_th", status="DATABASE", source=es("dh_fuel", "Omgivelsesvarme (varmepumper)"),
                          tags=dict(source_class="flow", carrier="ambient_heat"),
                          note=f"heat taken from the surroundings by large heat pumps, {ED['DH_AMBIENT']:,} TJ; band +/-2 % assumed", **stat(ED["DH_AMBIENT"] / DH["net"])))

    # ---------------- Heat pump in the home, and the home heat mix (model v5 parameters) --------
    C.append(dict(input="Electricity", output="HeatPumpHeat", unit="kWh/kWh_th", status="ASSUMED",
                  note="1 / COP 3.5 (model v5 heat_carrier); band COP 4.0 to 3.0", value=round(1 / COP, 8), low=0.25, high=round(1 / 3.0, 8)))
    if ambient:
        X.append(dict(process="HeatPumpHeat", unit="kWh/kWh_th", status="ASSUMED", tags=dict(source_class="flow", carrier="ambient_heat"),
                      note="1 - 1/COP: the heat a home heat pump takes from air or ground", value=round(1 - 1 / COP, 8), low=round(1 - 1 / 3.0, 8), high=0.75))
    C.append(dict(input="DistrictHeat", output="HomeHeat", unit="kWh_th/kWh_th", status="ASSUMED",
                  distribution="fixed", note="70 % of the floor's home heat from district heat (model v5 heat_carrier); a share, held fixed so the two add to one", value=0.7))
    C.append(dict(input="HeatPumpHeat", output="HomeHeat", unit="kWh_th/kWh_th", status="ASSUMED",
                  distribution="fixed", note="30 % from heat pumps (model v5 heat_carrier); a share, held fixed", value=0.3))

    # ---------------- Fuel at the pump (DJ ruling of 26 Oct 2026: Danish pump mix) ---------------
    X.append(dict(process="PumpFuel", unit="kWh/kWh_fuel", status="ASSUMED", tags=dict(source_class="stock", carrier="oil"),
                  note="fossil part of the fuel's own energy. Blend 6.8 % biofuel by volume is the tax-table category (Energistatistik 2023, p. 59), "
                       "6.3 % by energy with the statistic's heating values; not a measured 2023 share; a share, held fixed", distribution="fixed", value=0.937))
    X.append(dict(process="PumpFuel", unit="kWh/kWh_fuel", status="ASSUMED", tags=dict(source_class="flow", carrier="biofuel"),
                  note="biofuel part of the fuel's own energy; same caveat; a share, held fixed", distribution="fixed", value=0.063))
    if v5:      # the check of model v5's own factors keeps v5's assumed well-to-tank 1.18
        X.append(dict(process="PumpFuel", unit="kWh/kWh_fuel", status="ASSUMED", tags=dict(source_class="stock", carrier="oil_upstream"),
                      note="extraction, refining and delivery: model v5 well-to-tank 1.18 (1.12 to 1.25), never re-sourced; kept only in this check of v5's own factors",
                      value=0.18, low=0.12, high=0.25))
    else:       # DJ ruling of 28 Nov 2026: the European standard's default supply factors, on the pump blend
        sup = 0.937 * (MARKUP.get("oil", 1.1) - 1.0) + 0.063 * (MARKUP.get("bio_oil", 1.5) - 1.0)      # 0.0937 + 0.0315 = 0.1252
        X.append(dict(process="PumpFuel", unit="kWh/kWh_fuel", status="DATABASE", tags=dict(source_class="stock", carrier="oil_upstream"),
                      source=dict(citation="DS/EN ISO 52000-1, Table B.16, default factors for the supply of fuels, as used by Energistyrelsen in 'Bilag 6: 2050-maal' (2025)",
                                  year=2025, locator="fossil fuel 1.1 for 1, liquid biofuel 1.5 for 1", accessed=ACCESSED),
                      note="supply of the fuel (extraction, refining, delivery): European standard defaults on the pump blend, 0.937 x 0.1 + 0.063 x 0.5 = 0.1252, "
                           "so 1.125 for 1 at the pump. DJ ruling of 28 Nov 2026; replaces model v5's assumed 1.18. High end 0.21 is the EU refinery figure in the project's tomato route note",
                      value=round(sup, 6), low=0.10, high=0.21))
    X.append(dict(process="ShopHeat", unit="kWh/kWh_heat", status="ASSUMED", tags=dict(source_class="stock", carrier="gas_and_heat"),
                  note="model v5 non_electric_delivered_to_primary_factor 1.1 (1.05 to 1.2)", value=1.1, low=1.05, high=1.2))

    # ---------------- The 18 metered basket lines, quantities from model v5 ----------------------
    basket = {x["line_id"]: x for x in csv.DictReader(io.open(v5dir / "basket_denmark_v5.csv", encoding="utf-8-sig"))}
    food_mass = json.load(open(v5dir / "food_findings_v5.json"))["central"]["food_mass_kg_cap_yr"]
    KEEP = {"VERIFIED", "ACCEPTABLE", "DERIVED"}
    seen = set()

    def line(lid, carrier, qty, unit_in, lf=None, hf=None, extra=""):
        b = basket[lid]; pname = f"L_{lid}"
        if pname not in seen:
            seen.add(pname); proc(pname, "line-year")
            C.append(dict(input=pname, output="PersonYear", unit="line-year/person-year", status="DERIVED", distribution="fixed", value=1.0,
                          source=dict(citation="UBE model v5, basket_denmark_v5.csv", year=2026, locator=V5REPO, accessed=ACCESSED),
                          note=f"{b['service']}: once per person-year"))
        lf = float(b["intensity_low"]) / float(b["intensity"]) if lf is None else lf
        hf = float(b["intensity_high"]) / float(b["intensity"]) if hf is None else hf
        st = "DERIVED" if b["status"] in KEEP else "ASSUMED"
        r = dict(input=carrier, output=pname, unit=f"{unit_in}/line-year", status=st, value=round(qty, 6),
                 low=round(qty * min(lf, 1.0), 6), high=round(qty * max(hf, 1.0), 6),
                 note=(f"model v5 line {lid} ({b['service']}), v5 status {b['status']}. " + extra).strip())
        if st != "ASSUMED":
            r["source"] = dict(citation="UBE model v5, basket_denmark_v5.csv, line " + lid + ": " + " ".join(b["source"].split())[:200],
                               year=2026, locator=V5REPO, accessed=ACCESSED)
        C.append(r)

    q = lambda lid: float(basket[lid]["quantity"]); i = lambda lid: float(basket[lid]["intensity"])
    line("H_01", "HomeHeat", q("H_01"), "kWh_th", lf=1.0 / 1.5, hf=2.5 / 1.5,
         extra="Band is the R-48 calibration range (1.0, 1.5, 2.5), shared with H_03.")
    line("H_02", "HomeHeat", q("H_02"), "kWh_th")
    line("H_03", "HomeHeat", q("H_03"), "kWh_th", lf=0.75 / 1.5, hf=1.25 * 2.5 / 1.5,
         extra="Band is the share of qualifying dwellings (0.3 to 0.5) times the R-48 calibration range.")
    for lid in ("A_01", "A_02", "A_03", "A_04", "A_05", "CM_01", "CM_02", "CM_03", "CM_05", "TR_01E"):
        line(lid, "Electricity", q(lid), "kWh")
    line("V_01", "Electricity", q("V_01") * i("V_01"), "kWh", extra="22.96 m2 x 2.10 kWh/m2 of fan electricity.")
    line("W_01", "Electricity", q("W_01") * i("W_01"), "kWh", extra="18.3 m3 x 0.5 kWh/m3.")
    line("W_02", "Electricity", q("W_02") * i("W_02"), "kWh", extra="18 m3 x 1.35 kWh/m3.")
    line("TR_01L", "PumpFuel", q("TR_01L"), "kWh_fuel")
    shop = food_mass * 1.25 * i("F_25")
    line("F_25", "Electricity", shop * 0.6, "kWh", extra=f"Food eaten {food_mass:.1f} kg x 1.25 shelf loss x 0.389 kWh/kg, 60 % electric (assumed in v5).")
    line("F_25", "ShopHeat", shop * 0.4, "kWh_heat", extra="The other 40 %.")

    # ---------------- Stage 2: healthcare as one provisional process -----------------------------
    hsrc = dict(citation="UBE model v5, io_findings_v5.json, carrier_composition C, industry 86000 (Danmarks Statistik NAIO1F + ENE2HA 2023, domestic-technology closure)",
                year=2026, locator=V5REPO, accessed=ACCESSED)
    proc("L_HC_02", "line-year")
    C.append(dict(input="L_HC_02", output="PersonYear", unit="line-year/person-year", status="DERIVED", distribution="fixed", value=1.0, source=hsrc,
                  note="healthcare, PROVISIONAL: once per person-year"))
    for carrier, key, unit_in, what in (("Electricity", "electricity", "kWh", "electricity delivered along healthcare's whole chain"),
                                        ("DistrictHeat", "district_heat", "kWh_th", "district heat delivered along the chain"),
                                        ("ChainFuels", "fuels", "kWh_fuel", "fuels burned along the chain, by all industries")):
        v = HC[key] * HC["scale"]
        C.append(dict(input=carrier, output="L_HC_02", unit=f"{unit_in}/line-year", status="DERIVED", source=hsrc, value=round(v, 6),
                      low=round(v * HC["low"], 6), high=round(v * HC["high"], 6),
                      note=f"PROVISIONAL. {what}; band is v5's low (domestic-only closure) to high (with residential care)"))
    X.append(dict(process="ChainFuels", unit="kWh/kWh_fuel", status="DERIVED", distribution="fixed", value=1.0, source=hsrc,
                  tags=dict(source_class="stock", carrier="chain_fuels"), note="fuels as burned, counted at their own energy; the fuel mix is not split here"))
    if chain:
        X.append(dict(process="ChainFuels", unit="kWh/kWh_fuel", status="ASSUMED", value=0.1, low=0.0, high=0.2,
                      tags=dict(source_class="stock", carrier="chain_fuel_supply"),
                      note="supply of those fuels: EN 52000-1 fossil default 1.1 applied to the whole mix, because the mix is not split; model v5 counts 1.0"))

    decl = dict(
        functional_unit=dict(process="PersonYear", quantity=1, unit="person-year"),
        place="Denmark", instant="calendar year 2023, annual mean",
        boundary_notes=("Stage 1 of the Denmark matrix model. Inside: electricity, district heat, home heat pumps, fuel at the pump, shop heat, "
                        "the 18 basket lines that are metered energy, and healthcare. Energy enters at the power and heat plants (fuel, wind, sun, hydro), "
                        "at the border (imported electricity) and at the pump. " + ("Plant fuels carry the EN 52000-1 default mark-ups for their supply; traced chains are not inside yet. " if chain else "The supply of plant fuels is NOT counted in this variant. ") + "Not inside yet: "
                        "capital goods (plants, grids, vehicles), electricity used by the energy sector itself, and all other goods. Healthcare is inside as one provisional process (stage 2)."),
        conventions=[
            dict(name="variant", value=label, reason="one file per convention set; the page switch reads these"),
            dict(name="aggregation_over_time", value="annual mean", reason="a stated simplification; the core's reference condition is an instant"),
            dict(name="attribution_frame", value="average", reason="national averages from the energy statistic"),
            dict(name="external_energy_tagging", value="source_class: stock | flow | import; carrier by fuel", reason="so the result splits by source"),
            dict(name="wind_sun_hydro", value=f"{wsh:g} for 1", reason="1 for 1 is the statistic's own counting; 2.5 is the fossil-equivalent counting"),
            dict(name="imported_electricity", value="1 for 1", reason="the statistic's counting; the exporting countries' plants are not traced"),
            dict(name="chp_fuel_split", value=ED["rule"] + " heat rule", reason="the split this edition of the statistic uses for combined heat and power, applied to power and heat alike so the national fuel total is kept"),
            dict(name="statistic_edition", value=ED["cite"], reason="Energistatistik 2024 revised the 2023 column and moved from the 200 % to the 125 % rule"),
            dict(name="ambient_heat", value="counted" if ambient else "not counted", reason="heat a heat pump takes from air or ground; model v5 does not count it"),
            dict(name="fuel_upstream_basis", value="local pump mix", reason="DJ rulings of 26 Oct 2026 (Danish pump mix) and 28 Nov 2026 (supply by the EN ISO 52000-1 defaults, 1.125 for 1; the v5 check keeps 1.18)"),
            dict(name="losses", value="grid and pipe losses inside as loops; food losses only in the shop line (x1.25)", reason="as model v5, but measured"),
            dict(name="capital_goods", value="excluded in stage 1", reason="open convention; enters with stage 3"),
            dict(name="food_energy_content", value="not applicable in stage 1", reason="no food goods in this stage"),
        ])
    return dict(name=f"Denmark 2023 matrix model, stage 1 :: {name}", declaration=decl, processes=P, coefficients=C, external=X,
                correlation_groups=dict(space_heat_calibration_R48=["HomeHeat->L_H_01", "HomeHeat->L_H_03"],
                                        healthcare_scope=["Electricity->L_HC_02", "DistrictHeat->L_HC_02", "ChainFuels->L_HC_02"]))


if __name__ == "__main__":
    v5dir, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for name in VARIANTS:
        d = build(v5dir, name)
        (out / f"system_{name}.yaml").write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")
        print(name, "processes", len(d["processes"]), "coefficients", len(d["coefficients"]), "external", len(d["external"]))
