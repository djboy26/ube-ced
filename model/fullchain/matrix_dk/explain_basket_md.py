"""Turn the breakdown of explain_basket.py into plain-word tables (markdown) and show what one unit of each energy carrier is made of.

    python3 explain_basket_md.py <out dir>      (reads basket_breakdown_*.csv and system_full.yaml; writes basket_breakdown.md)
"""
import csv, sys, collections
from pathlib import Path
import yaml
from ube_ced.system import load_system
from ube_ced.solve import solve

MARK = {"statistic": "Danish statistic", "published": "Published value", "assumed qty": "Assumed amount on the way", "assumed kWh": "Assumed energy value", "carried": "Carried from v5"}
GOOD = dict(TR_01L="Travel: diesel and petrol", HC_02="Healthcare", H_01="Space heating", T_01="Clothing", C_01="Home: structure", H_02="Hot water", F_25="Food shops and cold chain",
            F_01="Grains and cereals", F_03="Vegetables", TR_01E="Travel: electricity", F_18="Shellfish", F_05="Fruit and berries", A_03="Fridge and freezer", A_01="Cooking", A_04="Laundry",
            TR_02="Vehicles", F_13="Poultry", F_07="Milk", A_02="Lighting", F_16="White fish", H_03="Extra heat for the vulnerable", V_01="Ventilation fans", HY_01="Toilet paper",
            F_23="Nuts and seeds", C_02="Fittings and furnishings", F_04="Fresh tomato", A_05="Other electronics", F_11="Pork", F_17="Oily fish", HY_07="Waste service", F_09="Cheese",
            CM_01="Telecom network", CM_02="Router", F_21="Fats and oils", W_02="Wastewater", F_08="Yoghurt", F_02="Potatoes", C_03="Home: envelope extras", F_12="Beef", CM_05="Laptop in use",
            T_02="Bedding", F_20="Eggs", CM_06="Laptop, making it", TR_04="Bicycle", F_10="Butter and cream", F_06="Legumes", F_15="Farmed salmon and trout", F_22="Sugar",
            F_19="Other fish", HY_05="Laundry detergent", W_01="Water supply", HY_02="Soap", HY_06="Dish detergent", CM_04="Smartphone, making it", CM_03="Smartphone in use",
            HY_03="Shampoo", F_14="Other meat", HY_04="Toothpaste", F_24="Salt and condiments")
PROD = dict(G_Wheat="Wheat", G_Rye="Rye", G_Oats="Oats", G_Rice="Rice", G_Carrot="Carrots", G_Onion="Onions", G_Cabbage="Cabbages", G_Lettuce="Lettuce", G_Broccoli="Cauliflower and broccoli",
            G_RootLeek="Beetroot, celeriac, leeks", TomatoProcessed="Tomato products", G_ApplePear="Apples and pears", G_Banana="Bananas", G_Citrus="Citrus", G_BerryOther="Berries and other fruit",
            G_TreeNut="Tree nuts", G_SeedPeanut="Seeds and peanuts", G_RapeSeed="Rapeseed", CucumberHeated="Cucumbers, heated greenhouse", CucumberSpain="Cucumbers, Spain",
            TomatoFarmHeated="Heated glasshouse", TomatoFarmAlmeria="Greenhouse in Almería", P_Clothing="Making the clothes abroad", MilkAtDairy="Dairy farm", CarcassPig="Pig farm",
            CarcassCattle="Cattle farm", CarcassPoultry="Poultry farm")
SITE = dict(MilkAtDairy="Dairy", CarcassPig="Slaughterhouse", CarcassCattle="Slaughterhouse", CarcassPoultry="Slaughterhouse", P_Grains="Mill and bakery", P_VegOil="Oil press",
            P_Demersal="Filleting and freezing", P_Pelagic="Filleting and freezing", P_Shellfish="Peeling and freezing", P_TomatoHeated="Packhouse and depot", P_TomatoAlmeria="Depot",
            HeatPumpHeat="Heat pump", HomeHeat="Heat network")
MAT = dict(M_pe="plastic", M_board="carton and board", M_steel="steel", M_concrete="concrete", M_timber="timber", M_minwool="mineral wool", M_eps="foam insulation", M_glass="glass",
           M_alu="aluminium", M_equip="equipment", M_brick="brick", M_gypsum="plasterboard")


def label(line, parent, step):
    top = parent == "L_" + line
    if step == "carried_from_v5": return "Everything except its electricity, as one sum"
    if step == "fittings_and_furnishings": return "One assumed sum"
    if step.startswith("M_"):
        m = MAT.get(step, step[2:].replace("_", " "))
        return ("Pack: " + m) if parent.startswith("P_") else m.capitalize()
    if step == "electricity, Danish grid": return "Electricity at the socket" if top else SITE.get(parent, parent) + ": electricity"
    if step == "district heat": return "District heat" if top or parent == "HomeHeat" else SITE.get(parent, parent) + ": district heat"
    if step == "diesel or petrol":
        if top: return "Fuel at the pump"
        if parent.startswith("Landed"): return "Fishing vessel fuel"
        return "Lorry from Spain" if parent in ("CucumberSpain", "P_TomatoAlmeria") else "Lorry fuel"
    if step == "factory fuel": return "Fuels burned along the chain" if top else SITE.get(parent, parent) + ": fuel"
    if step == "shop heating fuel": return "Shop heating fuel"
    if step == "food_processing_abroad": return "Tomato products: canning"
    if step == "mill_fuel_incl_wood_liquor": return "Pulp and tissue mills: fuel"
    if step == "electricity_abroad": return "Electricity abroad"
    return PROD.get(parent, parent)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    L = list(csv.DictReader(open(out / "basket_breakdown_lines.csv", encoding="utf-8")))
    S = list(csv.DictReader(open(out / "basket_breakdown_steps.csv", encoding="utf-8")))
    md = ["| Good | kWh | Danish statistic | Published value | Assumed amount | Assumed energy | Carried |", "|---|---|---|---|---|---|---|"]
    for r in L:
        md.append(f"| {GOOD.get(r['line'], r['name'])} | {float(r['kWh']):,.0f} | " + " | ".join(f"{float(r[k]):.0f}" if float(r[k]) >= 0.5 else "" for k in ("statistic", "published", "assumed qty", "assumed kWh", "carried")) + " |")
    md += ["", "| Good | Step | kWh | Mark |", "|---|---|---|---|"]
    for r in L:
        agg = collections.OrderedDict()
        for x in S:
            if x["line"] != r["line"]: continue
            k = (label(x["line"], x["parent"], x["step"]) if not (x["mark"] == "carried" and x["step"].startswith("electricity")) else "Its electricity, on the Danish grid", x["mark"])
            agg[k] = agg.get(k, 0.0) + float(x["kWh"])
        rows = sorted(agg.items(), key=lambda t: -t[1])
        if float(r["kWh"]) < 30 or len(rows) < 2: continue
        small = sum(v for _, v in rows if v < 1.0); rows = [(k, v) for k, v in rows if v >= 1.0][:9]
        for n, ((lab, m), v) in enumerate(rows):
            md.append(f"| {GOOD.get(r['line'], r['name']) if n == 0 else ''} | {lab} | {v:.0f} | {MARK[m]} |")
        rest = float(r["kWh"]) - sum(v for _, v in rows)
        if rest >= 0.5: md.append(f"| | Smaller steps | {rest:.0f} | |")
    (out / "basket_breakdown.md").write_text("\n".join(md), encoding="utf-8")

    # ---- what one unit of each carrier is made of, and how much of each the basket uses ----
    d = yaml.safe_load(open(out / "system_full.yaml", encoding="utf-8"))
    s = load_system(out / "system_full.yaml"); sol = solve(s, s.unit_demand("PersonYear", 1.0))
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    for p in ("Electricity", "DistrictHeat", "PumpFuel", "ChainFuels", "HomeHeat"):
        loop = sum(c["value"] for c in d["coefficients"] if c["input"] == p and c["output"] == p)
        parts = collections.Counter()
        for x in d["external"]:
            if x["process"] == p: parts[x["tags"].get("carrier", "?")] += x["value"] / (1 - loop)
        for c in d["coefficients"]:
            if c["output"] == p and c["input"] != p: parts["via " + c["input"]] += c["value"] * eps[c["input"]] / (1 - loop)
        print(f"{p}: {eps[p]:.4f} (loss loop {loop:.4f}) = " + ", ".join(f"{k} {v:.3f}" for k, v in parts.most_common()))
    use = collections.Counter(); kwh = collections.Counter()
    for x in S:
        nm = x["step"] if not x["step"].startswith("M_") else "materials"
        kwh[nm] += float(x["kWh"])
    print("basket by final supplier: " + " | ".join(f"{k} {v:.0f}" for k, v in kwh.most_common(16)))
    print("lines in md:", len(md))
