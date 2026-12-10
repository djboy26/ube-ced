"""Stage 3, the last goods: grains, vegetables, fruit, nuts, fats and oils, tomato, clothing and toilet paper as recipes.

    python3 stage3_plants_and_goods.py <model v5 dir> <out dir>      (after stage3_food_animal_sea.py; reads system_stage3c.yaml, writes system_stage3d.yaml)

Vehicles and the waste service are NOT built here: no physical inventory could be read for them. They stay carried from model v5.

Plant foods: each group is a mix of products; each product takes a published energy per kg delivered to a Scandinavian port
(Gonzalez et al. 2011), then mill, bakery, press, pack and lorry where they apply, then model v5's quantity eaten and loss factor.
DJ's ruling of 28 Nov 2026 asks for the mix Danes eat today from the national dietary survey. The survey's public reports give
group totals only, so each mix below states where it comes from. Nothing is fitted to model v5.
"""
import csv, io, sys
from pathlib import Path
import yaml
from build_stage1 import V5REPO

ACC = "2026-11-29"
KWH = 1 / 3.6
DIESEL_KWH_L = 35.9 * KWH
LORRY = 0.91 / 1.21 * KWH / 1000                    # kWh of diesel per kg per km (project tomato route note)
LOSS = dict(perishable=(1.40, 1.10, 1.55), storable=(1.15, 1.05, 1.25))   # model v5 food_loss_regimes: central, household only, high

GONZ = dict(citation="Gonzalez, Frostell & Carlsson-Kanyama 2011, Protein efficiency per unit energy and per unit greenhouse gas emissions, Food Policy 36:562, Table 1: energy use for 1 kg of food delivered to the port of Gothenburg",
            year=2011, accessed=ACC, locator="https://www.worldeggorganisation.com/app/uploads/2012/02/Gonzalez-2011.pdf ; the paper does not say whether the energy is primary or delivered; wholesale packaging excluded")
DSTVEG = dict(citation="Danmarks Statistik 2004, Forbrug af groentsager pr. indbygger 2003 (Nyt fra Danmarks Statistik)", year=2003, locator="https://www.dst.dk/nytudg/3961", accessed=ACC)
DANSDA = dict(citation="DTU Foedevareinstituttet 2026, Danskernes kostvaner 2021-2024, Hovedresultater", year=2024, accessed=ACC,
              locator="https://www.food.dtu.dk/-/media/institutter/foedevareinstituttet/publikationer/pub-2026/Danskernes-Kostvaner-2021-2024.pdf ; bread 145 g/day adults (Tabel 4.13); butter and blends about one third of fat intake (section 4.6)")
NUTS = dict(citation="Marvinney & Kendall 2021, Int. J. Life Cycle Assessment (California almonds: 18.05 MJ per kg kernel, range 3.68 to 36.5) and UC Davis 2017, Energy analysis of walnut production in California (13 MJ per kg)",
            year=2021, locator="https://link.springer.com/10.1007/s11367-021-01891-4 ; both read from search excerpts", accessed=ACC)
RAPE = dict(citation="Williams, Audsley & Sandars 2006, Defra IS0205: oilseed rape 5.32 GJ primary per tonne of seed, as tabulated in Woods et al. 2010, Phil. Trans. R. Soc. B 365:2991", year=2006,
            locator="read from a search excerpt of the 2010 paper; the page itself failed to load", accessed="2026-11-28")
ROUTE = dict(citation="UBE project note, Tomato route CED: Almeria to Copenhagen (23 Oct 2026), with its own sources (Sustainability 2021 13:2552; Defra 2009; FAO 2011)", year=2026,
             locator="project doc claude/UBE_Tomato_Route_Almeria_Copenhagen.md", accessed=ACC)
EUPH = dict(citation="EUPHOROS deliverable (Torrellas et al.): tomato CED at the farm gate, Almeria unheated 3.1 GJ/t; Netherlands Venlo glasshouse with CHP 31 GJ/t (energy allocation) or 12 GJ/t (credit for electricity sold)", year=2012,
            locator="edepot.wur.nl/159905, as read in the project's verification note of 1 Nov 2026", accessed=ACC)
DSTPROD = dict(citation="Danmarks Statistik 2026, Produktion af frugt og groent 2025: tomatoes in greenhouses 8,636 tonnes (preliminary)", year=2025, locator="https://www.dst.dk/nyt/58046", accessed=ACC)
MISTRA = dict(citation="Sandin, Roos, Spak, Zamani & Peters 2019, Environmental assessment of Swedish clothing consumption, Mistra Future Fashion report 2019:05", year=2019, accessed=ACC,
              locator="https://web-test.research.chalmers.se/publication/514322/file/514322_Fulltext.pdf ; Table 4.1 (6,000 MJ primary energy per person per year), Figure 4.14 (phase shares), Table 2.2 (101,152 tonnes)")
ECOL = dict(citation="EU Ecolabel criteria for tissue paper and tissue products, Annex, Table 3: reference values for fuel and electricity", year=2019, accessed=ACC,
            locator="https://susproc.jrc.ec.europa.eu/product-bureau/sites/default/files/contentype/product_group_documents/1581684000/Tissue%20Annex_Final.pdf")

if __name__ == "__main__":
    v5dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    d = yaml.safe_load(open(out / "system_stage3c.yaml", encoding="utf-8"))
    P, C, X = d["processes"], d["coefficients"], d["external"]
    basket = {r["line_id"]: r for r in csv.DictReader(io.open(v5dir / "basket_denmark_v5.csv", encoding="utf-8-sig"))}
    G = d["correlation_groups"]

    def proc(n, u="kg"): P.append(dict(name=n, unit=u))
    def co(i, o, unit, v, lo=None, hi=None, status="ASSUMED", source=None, note="", fixed=False):
        r = dict(input=i, output=o, unit=unit, status=status, value=round(v, 6), note=note)
        if fixed: r["distribution"] = "fixed"
        else: r["low"], r["high"] = round(v if lo is None else lo, 6), round(v if hi is None else hi, 6)
        if status != "ASSUMED": r["source"] = source
        C.append(r)
    def ext(p, mj, lo, hi, status, source, carrier, note):
        r = dict(process=p, unit="kWh/kg", status=status, value=round(mj * KWH, 6), low=round(lo * KWH, 6), high=round(hi * KWH, 6), tags=dict(source_class="mixed", carrier=carrier), note=note)
        if status != "ASSUMED": r["source"] = source
        X.append(r)
    def product(name, mj, lo, hi, note, status="DATABASE", source=GONZ, carrier="food_delivered_to_scandinavia"):
        proc(name); ext(name, mj, lo, hi, status, source, carrier, f"{mj:g} MJ per kg ({lo:g} to {hi:g}): {note}")
    def mix(target, parts, status, source, note):
        assert abs(sum(s for _, s in parts) - 1.0) < 1e-6, target
        for g, s in parts: co(g, target, "kg/kg", s, status=status, source=source, fixed=True, note=f"share of the mix, held fixed: {note}")
    def pack_and_lorry(p, mat, kg, what, km=300):
        co(mat, p, "kg/kg", kg, kg * 0.5, kg * 2, note=f"packaging, ASSUMED: {what}")
        co("PumpFuel", p, "kWh_fuel/kg", LORRY * km, LORRY * km / 3, LORRY * km * 2, note=f"lorry to the shop: {km} km ASSUMED, 0.75 MJ of diesel per tonne-km (project tomato route note)")
    def line(lid, p, regime):
        q = float(basket[lid]["quantity"]); f, lo, hi = LOSS[regime]
        s = dict(citation=f"UBE model v5, basket_denmark_v5.csv, line {lid}: quantity eaten and the {regime} loss factor", year=2026, locator=V5REPO, accessed=ACC)
        proc(f"L_{lid}", "line-year")
        co(f"L_{lid}", "PersonYear", "line-year/person-year", 1.0, status="DERIVED", source=s, fixed=True, note=f"{basket[lid]['service']}: once per person-year")
        co(p, f"L_{lid}", "kg/line-year", q * f, q * lo, q * hi, status="DERIVED", source=s, note=f"{q:.2f} kg eaten x loss factor {f} (v5 regimes {lo} to {hi})")
        G.setdefault(f"food_loss_{regime}", []).append(f"{p}->L_{lid}")

    # ================= grains and cereals (F_01) ===================================================================
    product("G_Wheat", 2.0, 1.7, 2.9, "wheat, Sweden (UK 2.9; Brentrup 1.7)")
    product("G_Rye", 2.1, 1.5, 2.7, "rye, Sweden")
    product("G_Oats", 2.9, 2.0, 3.8, "oats, Sweden")
    product("G_Rice", 7.4, 6.6, 9.6, "rice, Japan 7.4 (USA 6.6 and 9.6)")
    proc("P_Grains")
    mix("P_Grains", (("G_Wheat", 0.44), ("G_Rye", 0.39), ("G_Oats", 0.12), ("G_Rice", 0.05)), "ASSUMED", None,
        "by dry grain. Built from bread 145 g/day (survey 2021-2024), rye and wheat bread about equal and rice 16, pasta 15 g/day as eaten (DTU report of 2013 on 2005-2008 data), "
        "oats 15 g/day ASSUMED, 0.65 kg flour per kg bread ASSUMED. The survey itself publishes no such split")
    BREAD = 0.777 / 0.65                       # kg of bread per kg of the grain mix: 78 % of the grain is eaten as bread
    co("Electricity", "P_Grains", "kWh/kg", 0.07 + BREAD * 0.8 * 0.4, 0.05 + BREAD * 0.5 * 0.4, 0.10 + BREAD * 1.4 * 0.4,
       note="milling 0.07 kWh per kg (0.05 to 0.10) and 40 % of the bakery's 0.8 kWh per kg of bread (0.5 to 1.4); all ASSUMED. 1.2 kg of bread per kg of the grain mix")
    co("ChainFuels", "P_Grains", "kWh_fuel/kg", BREAD * 0.8 * 0.6, BREAD * 0.5 * 0.6, BREAD * 1.4 * 0.6, note="60 % of the bakery's 0.8 kWh per kg of bread, as oven fuel; ASSUMED. The weakest input of the grain line")
    G["bakery_energy"] = ["Electricity->P_Grains", "ChainFuels->P_Grains"]
    pack_and_lorry("P_Grains", "M_board", 0.02, "20 g of bag or carton per kg"); line("F_01", "P_Grains", "storable")

    # ================= vegetables other than fresh tomato (F_03) ===================================================
    product("G_Carrot", 0.97, 0.97, 1.7, "carrots, Sweden (Switzerland 1.7)")
    product("G_Onion", 1.0, 0.7, 1.3, "onions, Sweden")
    product("G_Cabbage", 1.1, 0.8, 1.4, "white cabbage, Sweden; used for all cabbages")
    product("G_Lettuce", 1.35, 1.3, 3.9, "lettuce, Sweden 1.4 and Holland 1.3 (USA 3.9)")
    product("G_Broccoli", 3.6, 2.5, 4.7, "broccoli, Sweden; used for cauliflower and broccoli")
    product("G_RootLeek", 1.1, 0.8, 1.4, "beetroot, Sweden; used for beetroot, celeriac and leeks")
    proc("TomatoProcessed")
    ext("TomatoProcessed", 3.0, 3.0, 3.7, "DATABASE", GONZ, "food_delivered_to_scandinavia", "open-field tomatoes, Spain 3.0 MJ per kg fresh (USA 3.7)")
    ext("TomatoProcessed", 1.5, 0.5, 3.0, "ASSUMED", None, "food_processing_abroad", "canning and concentrating, 1.5 MJ per kg of fresh tomato (0.5 to 3), ASSUMED")
    proc("CucumberHeated"); ext("CucumberHeated", 35.0, 20.0, 41.0, "DATABASE", GONZ, "heated_greenhouse", "cucumbers in heated greenhouses, Sweden: 35 MJ per kg with oil, 41 with electricity; low end 20 ASSUMED for gas and combined heat and power")
    proc("CucumberSpain"); ext("CucumberSpain", 3.0, 2.0, 4.1, "ASSUMED", None, "unheated_greenhouse", "unheated greenhouse in Spain: the Almeria tomato farm value used as a stand-in, ASSUMED")
    co("PumpFuel", "CucumberSpain", "kWh_fuel/kg", 1236.1 / 20330 * DIESEL_KWH_L, 0.8 * 1236.1 / 20330 * DIESEL_KWH_L, 1.2 * 1236.1 / 20330 * DIESEL_KWH_L, status="DERIVED", source=ROUTE,
       note="long haul from Almeria: 1,236 litres per trip over 20.33 t of load (2,900 km, cooling and empty running included)")
    proc("Cucumber")
    mix("Cucumber", (("CucumberHeated", 0.675), ("CucumberSpain", 0.325)), "ASSUMED", None,
        "about 35 % of cucumbers eaten are Danish, all from heated greenhouses (production 14,962 t against 7.0 kg per person in 2003, Danmarks Statistik); half of the imports ASSUMED heated (Dutch), half unheated (Spanish)")
    proc("P_Vegetables")
    mix("P_Vegetables", (("TomatoProcessed", 21.6 / 72.5), ("G_Carrot", 11.8 / 72.5), ("G_Onion", 9.4 / 72.5), ("G_Lettuce", 7.8 / 72.5), ("Cucumber", 7.0 / 72.5),
                         ("G_Cabbage", 7.9 / 72.5), ("G_Broccoli", 3.0 / 72.5), ("G_RootLeek", 4.0 / 72.5)), "DERIVED", DSTVEG,
        "kg per person in 2003: tomato products 21.6 (29.1 less 7.5 fresh), carrots 11.8, onions 9.4, lettuce 7.8, cucumbers 7.0, cabbages 7.9, cauliflower and broccoli 3.0, beetroot, celeriac and leeks 4.0. "
        "The statistic lists a selection of vegetables (72.5 kg); peppers, peas, mushrooms and frozen mixes are not in it")
    pack_and_lorry("P_Vegetables", "M_pe", 0.01, "10 g of plastic per kg"); line("F_03", "P_Vegetables", "perishable")

    # ================= fruit and berries (F_05) ====================================================================
    product("G_ApplePear", 2.3, 0.63, 6.1, "apples, European Union 2.3 (Sweden 0.63, New Zealand 6.1); used for apples and pears")
    product("G_Citrus", 3.7, 2.6, 4.8, "oranges shipped from the USA; used for all citrus")
    product("G_BerryOther", 4.0, 2.8, 5.4, "strawberries 2.8 to 5.4 and cherries 3.0 to 5.0; midpoint used for berries, grapes, stone fruit and other fruit")
    product("G_Banana", 4.0, 3.0, 6.0, "bananas are not in the source table: farm, cooled sea freight of about 9,000 km and ripening, ASSUMED", status="ASSUMED", source=None)
    proc("P_Fruit")
    mix("P_Fruit", (("G_ApplePear", 0.30), ("G_Banana", 0.25), ("G_Citrus", 0.20), ("G_BerryOther", 0.25)), "ASSUMED", None,
        "ASSUMED: neither dietary survey report splits fruit by type")
    pack_and_lorry("P_Fruit", "M_pe", 0.01, "10 g of plastic per kg"); line("F_05", "P_Fruit", "perishable")

    # ================= nuts and seeds (F_23) =======================================================================
    product("G_TreeNut", 17.5, 5.7, 38.5, "almond kernels 18.05 and walnuts 13 at the Californian farm, mean 15.5, plus 2 MJ per kg of sea freight ASSUMED", source=NUTS, carrier="food_farm_gate_plus_freight")
    product("G_SeedPeanut", 6.8, 4.0, 12.0, "seeds and peanuts: an oilseed farm value (5.3) plus 1.5 for freight, ASSUMED", status="ASSUMED", source=None)
    proc("P_Nuts")
    mix("P_Nuts", (("G_TreeNut", 0.5), ("G_SeedPeanut", 0.5)), "ASSUMED", None, "half tree nuts, half seeds and peanuts, ASSUMED: no Danish split was found")
    pack_and_lorry("P_Nuts", "M_pe", 0.02, "20 g of plastic per kg"); line("F_23", "P_Nuts", "storable")

    # ================= fats and oils (F_21) ========================================================================
    product("G_RapeSeed", 5.32, 3.7, 6.9, "oilseed rape at the English farm gate, per kg of seed", source=RAPE, carrier="farm_gate_primary_energy")
    proc("P_VegOil")
    co("G_RapeSeed", "P_VegOil", "kg/kg", 1.0, 1.0, 1 / 0.42, note="kg of seed charged per kg of oil, ASSUMED: shared by weight with the meal (1.0); the high end charges all the seed to the oil at a 42 % yield")
    co("Electricity", "P_VegOil", "kWh/kg", 0.15, 0.05, 0.30, note="pressing and refining, ASSUMED")
    co("ChainFuels", "P_VegOil", "kWh_fuel/kg", 0.30, 0.10, 0.60, note="pressing and refining heat, ASSUMED")
    proc("P_Butter")
    co("MilkAtDairy", "P_Butter", "kg/kg", 0.84 / 0.13, 0.84 / 0.13, 20.0, note="kg of raw milk charged per kg of butter, ASSUMED: shared by dry matter (butter 84 %, raw milk 13 %); the high end charges all 20 kg of milk")
    proc("P_Fats")
    mix("P_Fats", (("P_Butter", 1 / 3), ("P_VegOil", 2 / 3)), "DERIVED", DANSDA, "butter and blends are about one third of the fat eaten (survey 2021-2024); the rest is taken as rapeseed oil and margarine")
    pack_and_lorry("P_Fats", "M_pe", 0.02, "20 g of plastic per kg"); line("F_21", "P_Fats", "storable")

    # ================= fresh tomato (F_04): two routes and the market mix ==========================================
    F_HARV, F_DIST = 1 / (0.90 * 0.95), 1 / 0.90          # kg harvested, and kg reaching the shop, per kg sold (route note: 5 % lost after harvest, 10 % in distribution)
    proc("TomatoFarmAlmeria"); ext("TomatoFarmAlmeria", 3.0, 2.0, 4.1, "DATABASE", EUPH, "unheated_greenhouse", "unheated greenhouse, Almeria, per kg harvested (the route note's value; the deliverable reads 3.1)")
    proc("TomatoFarmHeated"); ext("TomatoFarmHeated", 31.0, 12.0, 49.0, "DATABASE", EUPH, "heated_greenhouse",
                                  "heated glasshouse, Netherlands, per kg harvested; used for Danish and Dutch tomatoes alike. Low end credits the electricity the grower sells; high end 49 is Gonzalez et al. 2011")
    for p, farm, km_fuel, el, note_l in (("P_TomatoAlmeria", "TomatoFarmAlmeria", (1236.1 / 20330 + 40 * 0.569 / 15000) * DIESEL_KWH_L, 0.03, "reefer lorry Almeria to Koege (1,236 litres per 20.33 t) and 40 km to the shop"),
                                         ("P_TomatoHeated", "TomatoFarmHeated", LORRY * 150, 0.06, "150 km by lorry ASSUMED (a Danish grower; a Dutch one is about 800 km)")):
        proc(p)
        co(farm, p, "kg/kg", F_HARV, 1 / (0.95 * 0.97), 1 / (0.85 * 0.93), status="DERIVED", source=ROUTE, note="kg harvested per kg sold: 5 % lost after harvest and 10 % in distribution (FAO 2011)")
        co("M_board", p, "kg/kg", 0.0683 * F_DIST, 0.064 * F_DIST, 0.0683 * F_DIST * 1.2, status="DERIVED", source=ROUTE, note="single-use box: 0.478 kg per 7.0 kg of tomatoes")
        co("PumpFuel", p, "kWh_fuel/kg", km_fuel * F_DIST, km_fuel * F_DIST * 0.6, km_fuel * F_DIST * (1.3 if p.endswith("Almeria") else 5.5), status="DERIVED", source=ROUTE, note=note_l + ". The route note's 10 % adder for building lorries and roads is left out")
        co("Electricity", p, "kWh/kg", el * F_DIST, el * F_DIST / 3, el * F_DIST * 2, note="depot 0.03 kWh per kg" + ("" if p.endswith("Almeria") else " and packhouse 0.03") + ", ASSUMED (route note estimates)")
    X.append(dict(process="P_TomatoAlmeria", unit="kWh/kg", status="ASSUMED", value=round(0.03 * 1.9 * F_DIST, 6), low=round(0.02 * 1.9 * F_DIST, 6), high=round(0.05 * 1.9 * F_DIST, 6),
                  tags=dict(source_class="mixed", carrier="electricity_abroad"), note="Spanish packhouse, 0.03 kWh of electricity per kg at the EU default factor 1.9 (route note estimate)"))
    proc("P_Tomato")
    HEATED = 8636 / (7.9 * 5.96e6 / 1000) + 0.5 * (1 - 8636 / (7.9 * 5.96e6 / 1000))
    mix("P_Tomato", (("P_TomatoHeated", HEATED), ("P_TomatoAlmeria", 1 - HEATED)), "ASSUMED", None,
        f"market mix, {HEATED:.0%} heated: Danish growers 8,636 t (2025) over 47.1 kt eaten is 18 %; half of the imports ASSUMED heated (Dutch), half unheated (Spanish). "
        "The either-or of DJ's ruling sets this share to 1 (local) or 0 (imported)")
    s04 = dict(citation="UBE model v5, basket_denmark_v5.csv, line F_04: 7.9 kg eaten; v5 counts a 1.40 loss cascade inside its own figure", year=2026, locator=V5REPO, accessed=ACC)
    proc("L_F_04", "line-year")
    co("L_F_04", "PersonYear", "line-year/person-year", 1.0, status="DERIVED", source=s04, fixed=True, note="fresh tomato: once per person-year")
    q4 = float(basket["F_04"]["quantity"])
    co("P_Tomato", "L_F_04", "kg/line-year", q4 * 1.40 / F_HARV, q4 * 1.05, q4 * 1.55 / F_HARV, status="DERIVED", source=s04,
       note=f"{q4} kg eaten x 1.40 whole loss cascade / {F_HARV:.3f} already counted before the sale = kg bought per kg eaten {1.40 / F_HARV:.3f}")

    # ================= clothing (T_01) =============================================================================
    MJ_KG = 6000 * 0.691 / (101152e3 / 10.0e6)                 # production share of the primary energy per person, over kg bought per person
    proc("P_Clothing")
    ext("P_Clothing", MJ_KG, 250.0, 500.0, "DATABASE", MISTRA, "clothing_production_abroad",
        "making 1 kg of clothing, fibre to finished garment, primary energy with renewables: Swedish consumption 6,000 MJ per person per year, 69.1 % of it in production, "
        "over 10.1 kg per person (101,152 t; a population of 10.0 million is implied by the report's own totals). Fibre mix 49 % cotton, 30 % polyester. "
        "One line of the reading was inconsistent (600 million MJ for the nation against 6,000 per person). Band 250 to 500 ASSUMED")
    sT = dict(citation="UBE model v5, basket_denmark_v5.csv, line T_01: 4.75 kg of clothing per person per year", year=2026, locator=V5REPO, accessed=ACC)
    proc("L_T_01", "line-year")
    co("L_T_01", "PersonYear", "line-year/person-year", 1.0, status="DERIVED", source=sT, fixed=True, note="clothing: once per person-year")
    co("P_Clothing", "L_T_01", "kg/line-year", float(basket["T_01"]["quantity"]), status="DERIVED", source=sT, fixed=True, note="v5 quantity, held fixed; Swedes buy about 10 kg a year")

    # ================= toilet paper (HY_01) ========================================================================
    proc("P_Tissue")
    fuel = 1750 + 0.5 * 4650 + 0.5 * 2700; el = 900 + 0.5 * 750 + 0.5 * 900            # kWh per tonne of tissue
    X.append(dict(process="P_Tissue", unit="kWh/kg", status="DATABASE", source=ECOL, value=round(fuel / 1000, 6), low=round((1750 + 2700) / 1000, 6), high=round((1750 + 4650) / 1000, 6),
                  tags=dict(source_class="mixed", carrier="mill_fuel_incl_wood_liquor"),
                  note="fuel at the tissue machine (1,750 kWh per tonne) and at the pulp mill (dried market pulp: chemical 4,650, recovered fibre 2,700), half and half ASSUMED; 1 tonne of pulp per tonne of tissue ASSUMED. Reference values of the EU Ecolabel, wood-derived liquor included, counted at its own energy"))
    X.append(dict(process="P_Tissue", unit="kWh/kg", status="DATABASE", source=ECOL, value=round(el / 1000 * 1.9, 6), low=round(el / 1000 * 1.0, 6), high=round(el / 1000 * 2.5, 6),
                  tags=dict(source_class="mixed", carrier="electricity_abroad"),
                  note=f"electricity at the tissue machine (900 kWh per tonne) and the pulp mill (750 or 900): {el / 1000:.3f} kWh per kg, counted at the EU default factor 1.9 because the mills are abroad (ASSUMED factor; band 1.0 to 2.5)"))
    pack_and_lorry("P_Tissue", "M_pe", 0.01, "10 g of plastic wrap per kg", km=600)
    proc("L_HY_01", "line-year")
    sH = dict(citation="UBE model v5, basket_denmark_v5.csv, line HY_01 (a single sum of 49 kWh, no quantity)", year=2026, locator=V5REPO, accessed=ACC)
    co("L_HY_01", "PersonYear", "line-year/person-year", 1.0, status="DERIVED", source=sH, fixed=True, note="toilet paper: once per person-year")
    co("P_Tissue", "L_HY_01", "kg/line-year", 8.0, 5.0, 12.0, note="8 kg of toilet paper per person per year (5 to 12), ASSUMED: model v5 holds no quantity for this line and none was read")

    d["name"] = "Denmark 2023 matrix model :: stage 3d (home, dairy, meat, fish, plant foods, tomato, clothing, toilet paper as recipes)"
    (out / "system_stage3d.yaml").write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")

    from ube_ced.system import load_system
    from ube_ced.solve import solve
    s = load_system(out / "system_stage3d.yaml"); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    res = {r["id"]: r for r in csv.DictReader(io.open(v5dir / "survival_goods_results_v5.csv", encoding="utf-8-sig")) if r["row_type"] == "LINE"}
    print("per kg, kWh: " + " | ".join(f"{p[2:]} {eps[p]:.2f}" for p in ("P_Grains", "P_Vegetables", "Cucumber", "P_Fruit", "P_Nuts", "P_Fats", "P_Butter", "P_VegOil", "P_Tomato", "P_TomatoHeated", "P_TomatoAlmeria", "P_Clothing", "P_Tissue")))
    tv = tm = 0.0
    for lid in ("F_01", "F_03", "F_05", "F_23", "F_21", "F_04", "T_01", "HY_01"):
        a = float(res[lid]["CED_DK_2023_1.6_kWh_cap_yr"]); b = eps[f"L_{lid}"]; tv += a; tm += b
        print(f"  {lid} {basket[lid]['service'][:34]:34s} v5 {a:7.1f}  recipe {b:7.1f}  {b - a:+7.1f}")
    kg4 = q4 * 1.40 / F_HARV
    print(f"  eight goods: v5 {tv:.1f}  recipe {tm:.1f}  {tm - tv:+.1f} | tomato either-or: all heated {kg4 * eps['P_TomatoHeated']:.1f}, all Almeria {kg4 * eps['P_TomatoAlmeria']:.1f} (mix {HEATED:.3f} heated) | clothing MJ/kg {MJ_KG:.1f} | gap {sol.reconciliation_gap:.1e}")
