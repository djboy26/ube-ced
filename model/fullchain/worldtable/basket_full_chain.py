import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# The 59 basket lines carried from their recipe energy to the whole chain.
# Recipe energy (matrix model, Denmark 2023) is kept line by line. What the recipes leave out is added from the Danish block:
# the supply chain of the energy carriers, the services every industry buys, the capital every industry wears out, the trade that brings goods to the shop.
# Usage: python3 -I basket_full_chain.py <out folder>        (reads the matrix model's step file and the arrays under dk/)
import csv, json, sys
import numpy as np
sys.path.insert(0, WORK + "/worldtable")
import dk_block as db
import lca_recipes as lca

D = WORK + "/worldtable/dk/"
STEPS = WORK + "/matrix_dk/stage3/basket_breakdown_steps.csv"
LINES = WORK + "/matrix_dk/stage3/basket_breakdown_lines.csv"
PUMP = 1.1252            # primary kWh per kWh of diesel or petrol at the pump (EU standard figure, DJ's ruling)
TAIL_PUMP = 0.019        # services and capital of motor-fuel supply per kWh of fuel (world table, gas/diesel oil)
WATER_SOLD_M3_PER_PERSON = 59.43 * (1 - 0.075)   # DANVA: 59.43 m3 per person per year through the waterworks (2021), less 7.5 % pipe loss (2024)
WATER_BASKET_M3 = 18.3
PASS_PKM = 5000.0        # the bus and rail pass (ruling R-6 / R-74)
GJ = 3.6e-3              # GJ per kWh
CLOTHING_BASKET_KG = 4.0       # basket line T_01: Millward-Hopkins 2020 Table 2 (DJ's ruling of 28 Nov 2026 drops the unsourced Nordic premium of 0.75 kg)
CLOTHING_ACTUAL_KG = 10.9      # new clothing bought per person per year, Danish households (Danish EPA, Mapping of textile flows in Denmark, 2018: 13.2 kg textiles of which 2.3 kg household textiles)
# ---- freeze of 4 Dec 2026 (DJ's yes to sheet UBE_Full_Chain_Freeze_Sheet_2026-12-04)
# C: food shops' share of retail's energy. Statistics Denmark, Erhvervenes energiforbrug 2004, handel og service (TJ): food shops 3,663; department stores and
#    hypermarkets 1,587 (half taken as food, ASSUMED); clothing shops 946; other retail 3,591. Model v5's figure gave food all of retail's energy.
FOOD_SHARE_OF_RETAIL_ENERGY = (3663.0 + 0.5 * 1587.0) / (3663.0 + 1587.0 + 946.0 + 3591.0)
# D: the basket's household appliances as a share of what Danish households buy (spending group ACP0530). ASSUMED. Kept as a check and a switch only:
#    since batch 1 of 8 Dec 2026 line C_04 is a published recipe (lca_recipes.py), see run(opts appliances='share') for the old rule.
APPLIANCE_SHARE = 0.5
# ---- clean-up sheet of 4 Dec 2026 (double-counting audit and blind pass), approved by DJ; the switches in run() set each item back
# C was taken twice: model v5's 1.4 MJ/kg for the shops already holds an ASSUMED 55-65 % food share of retail's energy (Supply Chain Traces sec 7.1, central 60 %).
#    The measured share replaces the assumed one: the recipe is scaled by FOOD_SHARE_OF_RETAIL_ENERGY / TRACE_FOOD_SHARE, not by the share itself.
TRACE_FOOD_SHARE = 0.60
HOSPITAL_FOOD_ROWS = ("01000", "03000", "10120", "55560")   # food and catering bought by the health industry: the basket's diet already feeds every person every day
FUEL_DELIVERY = ("49000", "50000")                          # land and sea transport bought by energy supply (gas transit, coal and biomass shipping)
CAPITAL_FORMATION = ("ABI5110", "ABI5121", "ABI5122", "ABI5131", "ABI5134", "ABI5150", "ABI5170")
# DJ's ruling B (4 Dec 2026): the heat and power factors keep the statistic's burned waste as fuel, so the packaging polyethylene that is burned within the year
#    carries no feedstock energy. 8 Dec 2026: the recipe's polyethylene is the ACC resin inventory (Franklin Associates, October 2020), 73.8 MJ/kg of which
#    49.5 MJ/kg is material feedstock (pp. 17-18), on gross heating value; times 0.925 to net (red team W3): 68.3 and 45.8. The feedstock is taken off
#    (was 43 of a recalled 83.1). Building plastics keep theirs.
PE_FEEDSTOCK_MJ_KG, PE_RECIPE_MJ_KG = 49.5 * 0.925, 73.8 * 0.925
PACKAGING_PE_LINES = ("HY_01",)                              # besides the food lines
# A: steps whose published source already counts capital: (step label, lines or None for all, which capital is inside, class whose split is used)
SOURCE_CAPITAL = [("farm_gate_primary_energy", None, "own", "01000"),               # Williams, Audsley and Sandars: farm machinery and farm buildings are inside
                  ("heated_greenhouse", ("F_04",), "all", "01000"),                  # EUPHOROS: greenhouse structure, equipment and background plant are inside
                  ("unheated_greenhouse", None, "all_abroad", "01000"),              # EUPHOROS, Almeria (the cucumber line uses the same value as a stand-in)
                  ("clothing_production_abroad", None, "upstream_abroad", "13150")]  # read from Sandin and others: the background database carries plant and equipment; the mills' own machines are out. Off since v0.3.3 (DJ's ruling of 22 Dec 2026): no source of the new recipe states that it counts capital. clothing_source_capital=True puts it back

# line -> (rule, Danish class, spending group for the trade margin or None)
FOOD = {"F_01": "10120", "F_02": "01000", "F_03": "01000", "F_04": "01000", "F_05": "01000", "F_06": "01000", "F_07": "10120", "F_08": "10120", "F_09": "10120",
        "F_10": "10120", "F_11": "10120", "F_12": "10120", "F_13": "10120", "F_14": "10120", "F_15": "03000", "F_16": "03000", "F_17": "03000", "F_18": "03000",
        "F_19": "10120", "F_20": "01000", "F_21": "10120", "F_22": "10120", "F_23": "01000", "F_24": "10120"}
GOODS = {"T_01": ("13150", "ACP0310"), "T_02": ("13150", "ACP0520"), "HY_01": ("17000", "ACP1310"), "HY_02": ("20000", "ACP1310"), "HY_03": ("20000", "ACP1310"),
         "HY_04": ("20000", "ACP1310"), "HY_05": ("20000", "ACP0560"), "HY_06": ("20000", "ACP0560"), "CM_04": ("26000", "ACP0810"), "CM_06": ("26000", "ACP0810"),
         "TR_04": ("30000", "ACP0710"), "C_02": ("31320", "ACP0510"), "TR_02": ("29000", None),
         "C_04": ("27000", "ACP0530")}      # C_04: electrical equipment (NACE 27, domestic appliances 27.5); batch 1 of 8 Dec 2026
# v0.3.3 (22 Dec 2026): bedding's recipe went from 29.27 to 90 kWh because its energy per kg was too low, not because more is bought. The shops' part was set
# as a margin on the old recipe, so it stays at that many kWh; quantities typed on the page still scale it.
BEDDING_TRADE_RECIPE_KWH = 29.27
# DJ's ruling of 8 Dec 2026: lines outside the floor, computed so the page can offer them as add-ons (A_05: no row in Millward-Hopkins Table 2)
ADDONS = ("A_05",)
ENERGY_LINES = ["A_01", "A_02", "A_03", "A_04", "A_05", "V_01", "CM_02", "CM_03", "CM_05", "H_01", "H_02", "H_03"]
ABROAD = ("delivered_to_scandinavia", "farm_gate_plus_freight", "unheated_greenhouse", "processing_abroad", "electricity_abroad", "production_abroad")
MATERIAL_ROWS = ["06090", "16000", "17000", "20000", "22000", "23000", "24000", "25000", "27000", "28000", "31320"]
TRADE = ["45000", "46000", "47000"]


def read_basket():
    lines = {r["line"]: dict(need=r["need"], name=r["name"], kWh=float(r["kWh"])) for r in csv.DictReader(open(LINES))}
    steps = {}
    for r in csv.DictReader(open(STEPS)): steps.setdefault(r["line"], []).append((r["step"], float(r["kWh"]), r["parent"]))
    for k in lines: assert abs(sum(s[1] for s in steps[k]) - lines[k]["kWh"]) < 0.06, k
    return lines, steps


_CACHE = {}
def _basket():
    if "basket" not in _CACHE: _CACHE["basket"] = read_basket()
    return _CACHE["basket"]
def _fd():
    if "fd" not in _CACHE:
        z = np.load(D + "fd.npz"); _CACHE["fd"] = {k: z[k] for k in z.files}
    return _CACHE["fd"]


def net_chain(B, c, drop=(), drop_capital=()):
    """Whole chain of industry c per unit delivered outside the industry, less the listed first-tier parts (GJ per mDKK), and its direct part."""
    rows = db.first_tier(B, "K", c); own = {c} | set(drop)
    keep = sum(r[3] for r in rows if not (r[1] in ("dom", "imp") and r[2] in own) and not (r[1] in ("capdom", "capimp") and r[2] in drop_capital))
    return keep, rows[0][3]


def run(P=None, data=None, opts=None):
    o = dict(service_method="mixed", margins=True, transport_drop_sea=True, pump_upstream=PUMP, clothing_margin="mass", health_with_care=False, transport_method="ratio", cost_per_pkm=2.5, site_energy_scale=1.0,
             same_basis_pass_tail=True, own_class_imports_in_spend=True, capital_inside_steps=(), f25_direct_scale=FOOD_SHARE_OF_RETAIL_ENERGY,
             source_capital=1.0, appliances="lca",     # "lca": published recipe (batch 1, 8 Dec 2026); "share": the frozen rule D; False: no line
             # clean-up sheet of 4 Dec 2026, approved by DJ (+31.1), and his ruling B on burned waste; the frozen 11,920.83 had the opposite of each
             f25_trace_share=TRACE_FOOD_SHARE, nonfood_retail=True, hospital_food=False, tau_fuel_delivery=False, tau_capital_output=False, freight_goods_only=True,
             pe_feedstock=False, addons_in_floor=False, clothing_source_capital=False, line_scale=None, tail_physical_share=True, health_goods=True,   # health_goods: DJ ruling R3, 8 Dec 2026    # line_scale: {line: factor} on its recipe (the page's typed quantities; 8 Dec 2026)
             lca_devices=True); o.update(opts or {})    # DJ's request of 4 Dec 2026: vehicle making, phone and laptop from published life-cycle studies (lca_recipes.py)
    # multipliers for the uncertainty run; every one is neutral unless given
    u = dict(tail={}, ratio={}, constr=1.0, margin=1.0, clothing_kg=CLOTHING_ACTUAL_KG, water_sold=WATER_SOLD_M3_PER_PERSON, food_trade=1.0, sea_share=None, appliance_share=APPLIANCE_SHARE); u.update(o.get("u") or {})
    ut = lambda c: u["tail"].get(c, 1.0); ur = lambda key: u["ratio"].get(key, 1.0)
    data = data or db.load(); fd = _fd(); ci0 = {c: k for k, c in enumerate(data["codes"])}; P = dict(P or {})
    if o["freight_goods_only"]: P["freight_goods_only"] = True
    if not o["tau_fuel_delivery"]: P["tau_drop_transport"] = FUEL_DELIVERY
    if not o["tau_capital_output"]: P["tau_capital_out"] = float(sum(fd[g + "__dom"][ci0["35000"]] for g in CAPITAL_FORMATION))
    if not o["hospital_food"]:
        data = dict(data); data["Zd"] = np.array(data["Zd"], dtype=float).copy(); data["Zi"] = np.array(data["Zi"], dtype=float).copy()
        for c in HOSPITAL_FOOD_ROWS: data["Zd"][ci0[c], ci0["86000"]] = 0.0; data["Zi"][ci0[c], ci0["86000"]] = 0.0
    B = db.build(P, data); ci = B["ci"]; codes = B["codes"]; x = B["x"]; pop = B["pop"]; V = B["var"]; PP = B["P"]
    mK, mP, miK, miP = V["K"]["m"], V["P"]["m"], V["K"]["mi"], V["P"]["mi"]; ddP = V["P"]["dd"]; tau = V["K"]["tau"]; tf = V["K"]["tail_fuel"]
    wl = data["mimp"]; lines0, steps0 = _basket()
    LS = o["line_scale"] or {}
    if LS:
        steps0 = {ln: [(s, k * LS.get(ln, 1.0), p) for s, k, p in v] for ln, v in steps0.items()}
        lines0 = {ln: dict(r, kWh=r["kWh"] * LS.get(ln, 1.0)) for ln, r in lines0.items()}
    # the recipes hold primary energy at the central factors; when a factor is drawn anew its steps move with it
    relE = PP["fE"] / db.BASE["fE"]; relH = PP["fH"] / db.BASE["fH"]; relF = PP["fF"] / db.BASE["fF"]
    def rel(step): return relE if step.startswith("electricity, Danish grid") else relH if step == "district heat" else relF if (step != "diesel or petrol" and "fuel" in step) else 1.0
    pe = lambda ln, s: (1.0 - PE_FEEDSTOCK_MJ_KG / PE_RECIPE_MJ_KG) if (s == "M_pe" and not o["pe_feedstock"] and (ln in FOOD or ln in PACKAGING_PE_LINES)) else 1.0
    steps_c = {ln: [(s, k * pe(ln, s), p) for s, k, p in v] for ln, v in steps0.items()}          # central recipe after ruling B
    steps = {ln: [(s, k * rel(s), p) for s, k, p in v] for ln, v in steps_c.items()}
    sm = lambda st: sum(k for _, k, _ in st)
    lines = {ln: dict(r, kWh0=r["kWh"] * sm(steps_c[ln]) / sm(steps0[ln]), kWh=r["kWh"] * sm(steps[ln]) / sm(steps0[ln])) for ln, r in lines0.items()}
    SC = list(SOURCE_CAPITAL)
    if o["lca_devices"]:
        new_steps, _ = lca.lines(); SC += lca.SOURCE_CAPITAL
        for ln, st in new_steps.items():
            if ln == "C_04" and o["appliances"] != "lca": continue
            base = lines.get(ln, dict(need="Home", name="household appliances, making (cooker, fridge-freezer, washing machine)"))
            st = [(s_, k * LS.get(ln, 1.0), p_) for s_, k, p_ in st]
            steps[ln] = st; lines[ln] = dict(base, kWh=sum(k for _, k, _ in st), kWh0=sum(k for _, k, _ in st))
    cE = (PP["fE"] + tau) / PP["fE"]; cH = (PP["fH"] + tau) / PP["fH"]; cF = (PP["fF"] + tf) / PP["fF"]
    cP = (o["pump_upstream"] + TAIL_PUMP * tf / db.BASE["tail_fuel"]) / PUMP

    def carrier(step):
        if step.startswith("electricity, Danish grid"): return cE
        if step == "district heat": return cH
        if step == "diesel or petrol": return cP
        if "fuel" in step: return cF
        return cE if "carried" not in step else 1.0

    U_dk = {c: (mK[ci[c]] / mP[ci[c]] if mP[ci[c]] > 0 else 1.0) for c in codes}        # whole chain with capital over physical chain, Danish industry
    wcol = 2 if (PP["world_capital"] and PP["capital"]) else 1
    U_w = {c: wl[ci[c], wcol] / wl[ci[c], 0] for c in codes}                             # same ratio for the class made abroad (world table)
    # trade margins: energy of the shops and wholesalers per unit of energy embodied in the goods of a spending group (Danish household purchases 2023)
    goods_rows = [k for k, c in enumerate(codes) if c < "35000" and c not in db.ENERGY and c != "33000"]
    # clean-up sheet: non-food goods pass through non-food shops, whose own energy per krone is below retail's average (food shops: 45.5 % of retail's energy, a smaller share of its output)
    k47 = ci["47000"]; food_out = float(fd["ACP0113__dom"][k47] + fd["ACP0120__dom"][k47]) / x[k47]
    nonfood_direct = (1.0 - FOOD_SHARE_OF_RETAIL_ENERGY) / (1.0 - food_out) if o["nonfood_retail"] else 1.0
    mKt = mK.copy(); mKt[k47] = mK[k47] - (1.0 - nonfood_direct) * V["K"]["dd"][k47]
    def trade(group):
        """Energy of the trade serving a spending group (GJ) and energy embodied in its goods at the factory gate (GJ), Danish households 2023."""
        dom, imp = fd[group + "__dom"], fd[group + "__imp"]
        return float(sum(dom[ci[c]] * mKt[ci[c]] for c in TRADE)), float(sum(dom[k] * mK[k] + imp[k] * miK[k] for k in goods_rows))
    def margin(group):
        if not o["margins"] or group is None: return 0.0
        t, g = trade(group); return t / g if g > 0 else 0.0

    res = {}
    def put(line, full, rule, basis, parts=None, const=0.0):
        r = lines[line]; res[line] = dict(line=line, need=r["need"], name=r["name"], recipe_kWh=r["kWh0"], full_kWh=float(full), added_kWh=float(full - r["kWh0"]),
                                           factor=float(full / r["kWh0"]) if r["kWh0"] else 0.0, rule=rule, basis=basis, parts=parts or {}, const_kWh=float(const))

    # ---- E: energy the household buys itself -> add the carriers' own supply chain
    for ln in ENERGY_LINES:
        full = sum(k * carrier(s) for s, k, _ in steps[ln]); put(ln, full, "E", "energy carrier's own chain added")

    # ---- T: the bus and rail pass -> carriers' chain + what the land-transport industry buys and wears out per unit of its own fuel and power
    sea = u["sea_share"] if u["sea_share"] is not None else (0.0 if o["transport_drop_sea"] else 1.0)
    N49d, d49 = net_chain(B, "49000", drop=("50000",), drop_capital=("29000", "30000")); N49k, _ = net_chain(B, "49000", drop=(), drop_capital=("29000", "30000"))
    N49 = N49d + sea * (N49k - N49d)
    # red team W4 (8 Dec 2026): the tail is shared among the industry's energy by physical amounts, i.e. with electricity and heat at the base factors,
    # so a grid case or a drawn factor moves the tail only through what the industry buys, not through the weight of its own electricity.
    P0 = dict(PP, fE=db.BASE["fE"], fH=db.BASE["fH"]); same = abs(PP["fE"] - db.BASE["fE"]) < 1e-12 and abs(PP["fH"] - db.BASE["fH"]) < 1e-12
    dd49_0 = ddP[ci["49000"]] if (same or not o["tail_physical_share"]) else db.build(P0, data)["var"]["P"]["dd"][ci["49000"]]
    rho49 = (N49 - d49) / dd49_0 * ut("49000")
    if o["transport_method"] == "spend":      # tail per krone of land transport, times an assumed cost of the pass
        ktot = lines["TR_01L"]["kWh"] + lines["TR_01E"]["kWh"]; rho49 = (N49 - d49) / (1.0 - B["Ad"][ci["49000"], ci["49000"]]) * PASS_PKM * o["cost_per_pkm"] / 1e6 / GJ / ktot * ut("49000")
    for ln in ("TR_01L", "TR_01E"):
        k = lines[ln]["kWh"]; c = cP if ln == "TR_01L" else cE
        # review of 3 Dec 2026: the tail is per unit of the industry's direct energy, where fuel is counted at fF; the pass's fuel is counted at the pump figure, so it is brought to the same basis first
        k0 = lines[ln]["kWh0"] if o["tail_physical_share"] else k                               # the line's energy at the base factors
        kb = k0 * PP["fF"] / PUMP if (ln == "TR_01L" and o["transport_method"] != "spend" and o["same_basis_pass_tail"]) else k0
        put(ln, k * c + kb * rho49, "T", "carrier's chain + land transport's purchases and capital per unit of its direct energy", dict(carrier=k * (c - 1), service_tail=kb * rho49))

    # ---- services with an operating-energy recipe
    def service(ln, cls, method, hh_mDKK=None, extra=0.0, scale=1.0):
        k = lines[ln]["kWh"]; N, dK = net_chain(B, cls); direct_full = sum(kk * carrier(s) for s, kk, _ in steps[ln]) * ((o["f25_direct_scale"] / (o["f25_trace_share"] or 1.0)) if ln == "F_25" else 1.0)
        if method == "ratio": tail = k * (N - dK) / ddP[ci[cls]] * ut(cls); basis = f"industry {cls}: purchases and capital per unit of direct energy"; const = 0.0
        else:
            # review of 3 Dec 2026: per krone delivered, imports of the industry's own class are an input like any other (the net-chain rule drops them, which is right only for the ratio rules)
            own_imp = miK[ci[cls]] * B["Am"][ci[cls], ci[cls]] if o["own_class_imports_in_spend"] else 0.0
            tail = (N - dK + own_imp) / (1.0 - B["Ad"][ci[cls], ci[cls]]) * hh_mDKK / pop / GJ * ut(cls) * scale; basis = f"industry {cls}: purchases and capital per krone delivered, times household spending"; const = tail + extra
        put(ln, direct_full + tail + extra, "S", basis, dict(carrier=direct_full - k, service_tail=tail, extra=extra), const=const)
    sm = o["service_method"]
    # water: tail per cubic metre from the water industry's totals (homogeneous product)
    N36, d36 = net_chain(B, "36000"); k = lines["W_01"]["kWh"]; dfull = sum(kk * carrier(s) for s, kk, _ in steps["W_01"])
    if sm == "ratio": tail = k * (N36 - d36) / ddP[ci["36000"]] * ut("36000")
    else: tail = (N36 - d36) * x[ci["36000"]] / (u["water_sold"] * pop) * WATER_BASKET_M3 / GJ * ut("36000")
    put("W_01", dfull + tail, "S", "water industry's purchases and capital per cubic metre sold" if sm != "ratio" else "industry 36000 ratio", dict(carrier=dfull - k, service_tail=tail), const=0.0 if sm == "ratio" else tail)
    service("W_02", "37390", "ratio"); service("HY_07", "37390", "ratio")
    hh61 = float(fd["ACPT__dom"][ci["61000"]]); service("CM_01", "61000", "ratio" if sm == "ratio" else "spend", hh61)
    hh47 = float(fd["ACP0113__dom"][ci["47000"]]); hh46 = float(fd["ACP0113__dom"][ci["46000"]]); whole = mK[ci["46000"]] * hh46 / pop / GJ * ut("46000") * u["food_trade"]; N47b, d47b = net_chain(B, "47000")
    service("F_25", "47000", "ratio" if sm == "ratio" else "spend", hh47, extra=0.0 if sm == "ratio" else whole, scale=u["food_trade"])

    # ---- H: healthcare, the whole final demand for the health industry's services
    y86 = float(fd["ACO__dom"][ci["86000"]] + fd["ACPT__dom"][ci["86000"]] + fd["ANPISH__dom"][ci["86000"]])
    y87 = float(fd["ACO__dom"][ci["87880"]] + fd["ACPT__dom"][ci["87880"]] + fd["ANPISH__dom"][ci["87880"]]); care = mK[ci["87880"]] * y87 / pop / GJ
    d86 = V["K"]["dd"][ci["86000"]]; hc = (d86 + (mK[ci["86000"]] - d86) * ut("86000")) * y86 / pop / GJ + (care if o["health_with_care"] else 0.0)
    # blind check of 8 Dec 2026: medical goods bought outside the health industry (households' medicines, aids and glasses, ACP0610; the state's medicine
    # subsidies, its purchases of class 21000 and the pharmacies' margin 47000) were not in HC_02. Option health_goods adds them, whole chain, per person.
    # imported medicines follow the block's own rule (dk_block: share ws at the world chemicals figure, the rest as made by the Danish pharmaceutical industry)
    dK = V["K"]["dd"]; wc = lambda i: dK[i] + (mK[i] - dK[i]) * ut(codes[i])
    ws = PP["pharma_world_share"]; k21 = ci["21000"]
    miH = miK.copy(); miH[k21] = ws * miK[k21] + (1.0 - ws) * wc(k21)
    hg = (sum(fd["ACP0610__dom"][i] * wc(i) for i in range(len(codes))) + float(fd["ACP0610__imp"] @ miH)
          + sum(fd["ACO__dom"][ci[c]] * wc(ci[c]) + fd["ACO__imp"][ci[c]] * miH[ci[c]] for c in ("21000", "47000"))) / pop / GJ
    hc = hc + (hg if o["health_goods"] else 0.0)
    put("HC_02", hc, "H", "whole chain of the health industry per krone, times all final demand for it" + (", plus medical goods bought outside it" if o["health_goods"] else "")
        + " (PROVISIONAL)", dict(care_not_included=care, health_goods=hg if o["health_goods"] else 0.0, health_goods_not_included=0.0 if o["health_goods"] else hg), const=hc)

    # ---- G: goods with a physical recipe -> producing class's whole chain over its physical chain; trade margin where the basket has no shop line
    # sensitivity (review of 3 Dec 2026): steps whose source is a life-cycle study that may already count machinery and buildings get the ratio without capital
    inside = lambda s: any(a in s for a in o["capital_inside_steps"])
    UF_dk = {c: (V["F"]["m"][ci[c]] / mP[ci[c]] if mP[ci[c]] > 0 else 1.0) for c in codes}; UF_w = {c: wl[ci[c], 1] / wl[ci[c], 0] for c in codes}
    # freeze of 4 Dec 2026, change A: capital that a step's published source already counts is taken off again, valued as the physical chain of the capital goods concerned.
    # "own" = the industry's own machines and buildings; "all" = those and its suppliers' plant; "upstream" = its suppliers' plant only. The Danish block's split is used, also abroad.
    goods_mask = np.array([(not db.is_service(c)) and c not in db.ENERGY for c in codes]); mF = V["F"]["m"]; Kdd, Kmd = B["Kdd"], B["Kmd"]
    def cap_split(c):
        j = ci[c]; oK = float(mK @ Kdd[:, j] + miK @ Kmd[:, j]); oP = float((mP * goods_mask) @ Kdd[:, j] + (miP * goods_mask) @ Kmd[:, j]); cK = float(mK[j] - mF[j])
        if (not PP["capital"]) or oK <= 0 or cK <= 0 or mP[j] <= 0: return dict(own=0.0, all=0.0, all_abroad=0.0, upstream_abroad=0.0)
        pi = oP / oK; cKw = float((wl[j, 2] - wl[j, 1]) / wl[j, 0]) if wcol == 2 else 0.0
        return dict(own=oP / mP[j], all=cK / mP[j] * pi, all_abroad=cKw * pi, upstream_abroad=cKw * max(1.0 - oK / cK, 0.0) * pi)
    cs = {c: cap_split(c) for c in {r[3] for r in SC}}
    def inside_source(ln, s):
        for lab, only, kind, c in SC:
            if lab == "clothing_production_abroad" and not o["clothing_source_capital"]: continue
            if s == lab and (only is None or ln in only): return o["source_capital"] * cs[c][kind]
        return 0.0
    for ln, cls in FOOD.items():
        Uw = 1.0 + (U_w[cls] - 1.0) * ur("w:" + cls); Ud = 1.0 + (U_dk[cls] - 1.0) * ur("dk:" + cls)
        UwN = 1.0 + (UF_w[cls] - 1.0) * ur("w:" + cls); UdN = 1.0 + (UF_dk[cls] - 1.0) * ur("dk:" + cls)
        full = sum(k * (((UwN if inside(s) else Uw) if any(a in s for a in ABROAD) else (UdN if inside(s) else Ud)) - inside_source(ln, s)) for s, k, _ in steps[ln])
        put(ln, full, "G", f"class {cls}: whole chain with capital over physical chain (Danish for Danish steps, world for steps abroad); shops are line F_25")
    for ln, (cls, grp) in GOODS.items():
        if ln not in lines: continue
        Uw = 1.0 + (U_w[cls] - 1.0) * ur("w:" + cls); R = margin(grp) * u["margin"]; goods = lines[ln]["kWh"] * Uw
        if o["lca_devices"] and ln in lca.HYBRID:      # a hybrid source already holds the supply chain; the world table adds its capital part only
            capw = float(wl[ci[cls], 2] / wl[ci[cls], 1]) if wcol == 2 else 1.0
            put(ln, lines[ln]["kWh"] * capw * (1 + R), "GH", f"hybrid life-cycle figure (supply chain inside); capital part of class {cls} made abroad; trade margin of {grp}", dict(U=capw, margin=R)); continue
        if o["capital_inside_steps"]: UwN = 1.0 + (UF_w[cls] - 1.0) * ur("w:" + cls); goods = sum(k * (UwN if inside(s) else Uw) for s, k, _ in steps[ln])
        goods -= sum(k * inside_source(ln, s) for s, k, _ in steps[ln])
        if ln == "T_01" and o["margins"] and o["clothing_margin"] == "mass":     # clothing: the trade serves kilograms, and the recipe's kWh per kg is far above the table's
            tr = trade(grp)[0] / pop / GJ * CLOTHING_BASKET_KG / u["clothing_kg"] * u["margin"]
            put(ln, goods + tr, "G", f"class {cls} made abroad: whole chain over physical chain; Danish clothing trade per kg bought", dict(U=U_w[cls], trade_kWh=tr), const=tr); continue
        if ln == "T_02":
            tr = R * Uw * BEDDING_TRADE_RECIPE_KWH * LS.get(ln, 1.0)      # const: in the draws the shops' part does not follow the recipe either
            put(ln, goods + tr, "G", f"class {cls} made abroad: whole chain over physical chain; trade margin of {grp} on the recipe of v0.3.2",
                dict(U=U_w[cls], margin=R, trade_kWh=tr), const=tr); continue
        put(ln, goods * (1 + R), "G", f"class {cls} made abroad: whole chain over physical chain" + (f"; trade margin of {grp}" if grp else ""), dict(U=U_w[cls], margin=R))

    # ---- M: the home's materials -> the construction industry's whole chain over its materials part
    j = ci["41430"]; mat = sum(mP[ci[c]] * V["P"]["A1"][ci[c], j] + miP[ci[c]] * V["P"]["A2"][ci[c], j] for c in MATERIAL_ROWS)
    N41, d41 = net_chain(B, "41430"); Uc = (N41 - (1.0 - o["site_energy_scale"]) * d41) / mat; Uc = 1.0 + (Uc - 1.0) * u["constr"]
    for ln in ("C_01", "C_03"): put(ln, lines[ln]["kWh"] * Uc, "M", "construction industry's whole chain over the materials it buys", dict(U=Uc))

    # ---- D (freeze of 4 Dec 2026): the making of household appliances, a share of what Danish households buy in spending group ACP0530, whole chain with trade and repair
    dA, iA = fd["ACP0530__dom"], fd["ACP0530__imp"]; danes_appl = float((dA * mKt).sum() + (iA * miK).sum()) / pop / GJ
    if o["appliances"] == "share" or o["appliances"] is True:
        val = danes_appl * u["appliance_share"]
        res["C_04"] = dict(line="C_04", need="Home", name="household appliances, making (share of the Danish purchase, ASSUMED)", recipe_kWh=0.0, full_kWh=val, added_kWh=val, factor=0.0, rule="D",
                           basis="Danish households' purchases of appliances, whole chain with trade, times the basket's share", parts=dict(danish_purchase_kWh=danes_appl, share=u["appliance_share"]), const_kWh=val)
    assert set(lines) <= set(res) and set(res) - set(lines) <= {"C_04"}, (set(lines) ^ set(res))
    addons = {} if o["addons_in_floor"] else {k: res.pop(k) for k in ADDONS if k in res}
    for ln, r in res.items(): r["lin_kWh"] = r["full_kWh"] - r["const_kWh"]      # the part that moves in proportion to the line's recipe
    tot_r = sum(r["recipe_kWh"] for r in res.values()); tot_f = sum(r["full_kWh"] for r in res.values())
    needs = {}
    for r in res.values():
        n = needs.setdefault(r["need"], [0.0, 0.0]); n[0] += r["recipe_kWh"]; n[1] += r["full_kWh"]
    hh37 = float(fd["ACPT__dom"][ci["37390"]]); N37, d37 = net_chain(B, "37390")
    meta = dict(hh37=hh37, wastewater_and_waste_by_spending=(N37 - d37) * hh37 / pop / GJ, care_kWh=care, trade_clothing_kWh_actual=trade("ACP0310")[0] / pop / GJ, goods_clothing_kWh_actual=trade("ACP0310")[1] / pop / GJ,
                trade_food_kWh=(N47b - d47b) * hh47 / pop / GJ, wholesale_food_kWh=whole, appliances_danish_purchase_kWh=danes_appl, food_share_of_retail_energy=o["f25_direct_scale"],
                source_capital_fractions={f"{lab}:{kind}": cs[c][kind] for lab, _, kind, c in SC}, tau=tau, cE=cE, cH=cH, cF=cF, cP=cP, rho49=rho49, U_constr=Uc, y86=y86, hh61=hh61, hh47=hh47, hh46=hh46,
                U_dk={c: U_dk[c] for c in ("01000", "03000", "10120")}, U_w={c: U_w[c] for c in ("01000", "03000", "10120", "13150", "17000", "20000", "26000", "29000", "30000", "31320")},
                margins={g: margin(g) for g in ("ACP0310", "ACP0520", "ACP1310", "ACP0560", "ACP0810", "ACP0710", "ACP0510")},
                mK={c: float(mK[ci[c]]) for c in ("36000", "37390", "46000", "47000", "49000", "61000", "86000", "41430", "35000")})
    meta["addons"] = addons
    return dict(lines=res, total_recipe=tot_r, total_full=tot_f, needs=needs, meta=meta, B=B)


# DJ's ruling of 8 Dec 2026: the page's electricity switch is re-derived inside the model. Each case sets the primary energy behind one kWh of
# electricity and of district heat made in Denmark, fuel supply counted (matrix stage 1 variants, stage1_results.json); goods made abroad do not move.
GRID_CASES = {"fossil": ("every kWh from fossil plants at 40 %", 2.958577812721271, 1.3349141637795876),
              "dk2023": ("Denmark 2023 as measured (the headline)", None, None),
              "wind_sun": ("every kWh from wind and sun", 1.0758464773531895, 1.1979632038743955)}
def grid_cases(data=None, opts=None):
    data = data or db.load(); out = {}
    for k, (label, fE, fH) in GRID_CASES.items():
        P = {} if fE is None else dict(fE=fE, fH=fH)
        r = run(P, data, opts); out[k] = dict(label=label, fE=r["B"]["P"]["fE"], fH=r["B"]["P"]["fH"], total_kWh=r["total_full"])
    return out


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else WORK + "/worldtable/out_basket"
    import os; os.makedirs(out, exist_ok=True)
    R = run(); m = R["meta"]
    print(f"basket: recipes {R['total_recipe']:.1f} kWh -> whole chain {R['total_full']:.1f} kWh per person per year (x{R['total_full']/R['total_recipe']:.3f})")
    print(f"carrier chain per kWh sold {m['tau']:.4f} | electricity x{m['cE']:.4f} | district heat x{m['cH']:.4f} | industry fuel x{m['cF']:.4f} | pump fuel x{m['cP']:.4f}")
    print(f"land transport tail per kWh of its direct energy {m['rho49']:.3f} | construction over materials {m['U_constr']:.3f}")
    print("Danish ratios:", {k: round(v, 3) for k, v in m["U_dk"].items()}, "| world ratios:", {k: round(v, 3) for k, v in m["U_w"].items()})
    print("trade margins:", {k: round(v, 3) for k, v in m["margins"].items()})
    print(f"final demand for health services {m['y86']/1e3:.1f} bn DKK | household telecom {m['hh61']/1e3:.1f} bn | retail margin on food {m['hh47']/1e3:.1f} bn | wholesale margin on food {m['hh46']/1e3:.1f} bn")
    print("by need:"); [print(f"   {n:<22} {a:8.1f} -> {b:8.1f}  (+{b-a:7.1f}, x{b/a:.2f})") for n, (a, b) in sorted(R["needs"].items(), key=lambda t: -t[1][1])]
    print("by line:")
    for r in sorted(R["lines"].values(), key=lambda r: -r["full_kWh"]): print(f"   {r['line']:<7}{r['name'][:40]:<40} {r['recipe_kWh']:8.1f} -> {r['full_kWh']:8.1f}  x{r['factor']:.2f}  [{r['rule']}]")
    with open(out + "/basket_full_chain_lines.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["line", "need", "name", "recipe_kWh", "full_chain_kWh", "added_kWh", "factor", "rule", "basis"])
        for r in sorted(R["lines"].values(), key=lambda r: -r["full_kWh"]): w.writerow([r["line"], r["need"], r["name"], f"{r['recipe_kWh']:.2f}", f"{r['full_kWh']:.2f}", f"{r['added_kWh']:.2f}", f"{r['factor']:.4f}", r["rule"], r["basis"]])
    json.dump(dict(total_recipe=R["total_recipe"], total_full=R["total_full"], needs=R["needs"], meta=m, lines=R["lines"]), open(out + "/basket_full_chain.json", "w"), indent=1)
