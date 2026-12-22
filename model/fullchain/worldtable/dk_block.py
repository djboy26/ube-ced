import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# The Danish block of the full-chain model.
#   69 Danish industries, 2023 (Statistics Denmark input-output table NAIO1F and energy accounts ENE2HA/ENE3H, as read by model v5's loader)
#   + capital consumed by each industry in 2023 (Statistics Denmark NABK69) spread over products by the 2023 investment mix
#   + imports carried at world-table intensities (EXIOBASE 3.8.2, 2011, with the capital-use matrix), by product class
# Importable: build(P) returns multipliers in GJ of primary energy per million DKK of output (2023 prices).
# Run with python3 -I for the printed checks.
import json
import numpy as np

D = WORK + "/worldtable/dk/"

BASE = dict(
    fE=1.5120,        # primary kWh per kWh of electricity at the socket, Denmark 2023 (matrix model, measured system)
    fH=1.2297,        # primary kWh per kWh of district heat at the radiator, Denmark 2023 (matrix model, measured system)
    fF=1.10,          # primary kWh per kWh of fuel burned by industry (1.0 + 0.1 supply; EN ISO 52000-1 default, as in the matrix model)
    tail_fuel=0.014,  # services and capital of fuel supply, per kWh of fuel (world table; mean of five fuels)
    EUR=7.45,         # DKK per EUR
    Dp_goods=1.172,   # price rise of Danish goods imports 2011 to 2023 (Statistics Denmark NAN1: 913.1/737.0 over 562.2/531.9)
    Dp_serv=1.372,    # price rise of Danish service imports 2011 to 2023 (NAN1: 768.5/624.3 over 323.8/360.8)
    phi=0.8165,       # energy per unit of output abroad, 2023 against 2011 (IEA yearly improvement rates, see the note)
    capital=True,     # count capital consumption inside the chain
    world_capital=True,   # imports carry the world table's capital too
    imports="world",  # "world" = world-table intensities; "danish" = imports made the Danish way (model v5's closure)
    cap_scale=1.0,    # multiplies Danish capital consumption (sensitivity)
    tau_scale=1.0,    # multiplies the energy-supply industry's own chain per kWh sold (uncertainty runs)
    # imported medicines: their place between the Danish pharmaceutical industry's figure (0) and the world chemicals figure (1); the world table has no such product.
    # v0.3.3, DJ's ruling of 22 Dec 2026: 0.15, from five readings of 0.115 to 0.436 (proposals/2026-12-22_healthcare_clothing/healthcare_evidence.py). Was 0, held as a convention.
    pharma_world_share=0.15,
    freight_share=0.055 / 1.055,   # freeze of 4 Dec 2026, change B: share of the value of imported goods that is freight and insurance to the border (OECD estimate for Denmark, 5.5 % on top of the value before freight, 2007 to 2011), carried at transport's intensity instead of the good's
    # clean-up sheet of 4 Dec 2026 (double-counting audit); each default keeps the frozen figure
    freight_goods_only=False,   # True: change B's freight is put on imported goods only, not on imported water, waste or construction services
    tau_drop_transport=(),      # transport classes bought by energy supply that are left out of its own chain: fuel delivery is already inside the EN 52000-1 supply mark-ups of the plant fuels
    # 22 Dec 2026, conventions the paper's appendix left out, so that their size can be shown; the defaults keep every figure
    freight_land=0.5,           # share of imported goods' freight that goes by land, the rest by sea (ASSUMED)
    mining_imports=False,       # True: industries other than energy supply and refining also carry the chain of the mining products (06090) they import
    tau_capital_out=0.0,        # energy supply's own output of capital goods (mDKK); it reaches users through their capital, so it is taken out of the output that carries the chain per kWh sold
)
ENERGY = ["19000", "35000"]
TRANSPORT = ["49000", "50000", "51000", "52000", "53000"]


def load():
    z = np.load(D + "dk_block.npz"); w = np.load(D + "world_link.npz"); k = np.load(D + "capital_dk.npz"); meta = json.load(open(D + "dk_meta.json"))
    return dict(x=z["x"], Zd=z["Zd"], Zi=z["Zi"], CF=z["CF"], CE=z["CE"], CH=z["CH"], mimp=w["mimp"], Kdd=k["Kdd"], Kmd=k["Kmd"], cfc=k["cfc"],
                codes=meta["codes"], pop=meta["pop"], allE=meta["allE"], hh_e=meta["hh_e"], exp_el=meta["export_EEL_GJ"])


def is_service(c):
    return (c >= "45000" and c not in TRANSPORT) or c == "33000"


def build(P=None, data=None):
    P = {**BASE, **(P or {})}; d = data or load(); codes = d["codes"]; ci = {c: k for k, c in enumerate(codes)}; n = len(codes)
    x = d["x"]; xs = np.where(x > 0, x, 1.0); svc = np.array([is_service(c) for c in codes]); en = np.array([c in ENERGY for c in codes])
    Ad = d["Zd"] / xs[None, :]; Am = d["Zi"] / xs[None, :]
    # energy carriers are counted physically (delivered energy times a primary factor), never through money purchases
    Ad[en, :] = 0.0; Am[en, :] = 0.0
    if P["mining_imports"]: Am[ci["06090"], [ci[c] for c in ENERGY]] = 0.0
    else: Am[ci["06090"], :] = 0.0
    Ad[ci["06090"], [ci[c] for c in ENERGY]] = 0.0
    # wood chips, pellets and straw bought by energy supply are fuels: already inside the measured primary factors
    for c in ("01000", "02000", "16000"): Ad[ci[c], ci["35000"]] = 0.0; Am[ci[c], ci["35000"]] = 0.0
    for c in P["tau_drop_transport"]: Ad[ci[c], ci["35000"]] = 0.0; Am[ci[c], ci["35000"]] = 0.0
    Kdd = d["Kdd"] * P["cap_scale"]; Kmd = d["Kmd"] * P["cap_scale"]
    ws = P["pharma_world_share"]
    if ws < 1.0:                                 # imported pharmaceuticals: the share 1 - ws is treated as made by the Danish pharmaceutical industry
        k = ci["21000"]; Ad = Ad.copy(); Ad[k, :] += (1.0 - ws) * Am[k, :]; Am[k, :] = ws * Am[k, :]
        Kdd = Kdd.copy(); Kmd = Kmd.copy(); Kdd[k, :] += (1.0 - ws) * Kmd[k, :]; Kmd[k, :] = ws * Kmd[k, :]
    # GJ per million DKK (2023) for each TJ per million EUR (2011)
    g = np.array([1000.0 / P["EUR"] / (P["Dp_serv"] if is_service(c) else P["Dp_goods"]) * P["phi"] for c in codes])
    sold = d["allE"]["EEL"] + d["hh_e"]["EEL"] + d["exp_el"] + d["allE"]["EFJV"] + d["hh_e"]["EFJV"] + d["allE"]["ENGF"] + d["hh_e"]["ENGF"]   # GJ sold by energy supply, 2023
    I = np.eye(n); out = dict(P=P, codes=codes, ci=ci, x=x, svc=svc, g=g, sold=sold, pop=d["pop"], Ad=Ad, Am=Am, Kdd=Kdd, Kmd=Kmd)
    var = {}
    for name, rows_off, cap, col in (("P", svc, False, 0), ("F", None, False, 1), ("K", None, P["capital"], 2 if P["world_capital"] else 1)):
        A1 = Ad.copy(); A2 = Am.copy()
        if rows_off is not None: A1[rows_off, :] = 0.0; A2[rows_off, :] = 0.0
        if cap: A1 = A1 + Kdd; A2 = A2 + Kmd
        tau = 0.0; tf = 0.0 if name == "P" else P["tail_fuel"]
        for _ in range(4 if name != "P" else 1):   # the energy carriers' own tail feeds back into every industry's direct energy
            dd = (d["CF"] * (P["fF"] + tf) + d["CE"] * (P["fE"] + tau) + d["CH"] * (P["fH"] + tau)) / xs
            if P["imports"] == "world":
                mi = d["mimp"][:, col] * g
                if P["freight_share"]:           # imported goods are valued with their freight to the border; that part is transport, half by land and half by sea (assumed)
                    gd_ = np.array([not is_service(c) and c not in TRANSPORT and c not in ENERGY and not (P["freight_goods_only"] and c in ("36000", "37390", "41430")) for c in codes]); fr = P["freight_land"] * mi[ci["49000"]] + (1.0 - P["freight_land"]) * mi[ci["50000"]]
                    mi = np.where(gd_, (1.0 - P["freight_share"]) * mi + P["freight_share"] * fr, mi)
                m = np.linalg.solve((I - A1).T, dd + mi @ A2)
            else:
                m = np.linalg.solve((I - A1 - A2).T, dd); mi = m
            if name == "P": break
            k = ci["35000"]; tau_new = m[k] * (x[k] - P["tau_capital_out"]) / sold * P["tau_scale"]
            if abs(tau_new - tau) < 1e-7: break
            tau = tau_new
        var[name] = dict(m=m, mi=mi, A1=A1, A2=A2, dd=dd, tau=tau, tail_fuel=tf)
    out["var"] = var
    return out


def first_tier(B, v, c):
    """What the whole-chain figure of industry c is made of, one step back: list of (label, kind, class, GJ per mDKK)."""
    V = B["var"][v]; j = B["ci"][c]; codes = B["codes"]; n = len(codes); m, mi = V["m"], V["mi"]; cap = v == "K" and B["P"]["capital"]
    rows = [("direct energy", "direct", c, float(V["dd"][j]))]
    Ai = V["A1"] - (B["Kdd"] if cap else 0.0); Aim = V["A2"] - (B["Kmd"] if cap else 0.0)
    for i in range(n):
        if Ai[i, j]: rows.append((f"buys from Danish {codes[i]}", "dom", codes[i], float(m[i] * Ai[i, j])))
        if Aim[i, j]: rows.append((f"imports of class {codes[i]}", "imp", codes[i], float(mi[i] * Aim[i, j])))
        if cap and B["Kdd"][i, j]: rows.append((f"capital made in Denmark by {codes[i]}", "capdom", codes[i], float(m[i] * B["Kdd"][i, j])))
        if cap and B["Kmd"][i, j]: rows.append((f"capital imported, class {codes[i]}", "capimp", codes[i], float(mi[i] * B["Kmd"][i, j])))
    tot = sum(r[3] for r in rows); assert abs(tot - m[j]) < 1e-6 * max(m[j], 1.0), (c, tot, m[j])
    return rows


def checks(data=None):
    d = data or load(); codes = d["codes"]; ci = {c: k for k, c in enumerate(codes)}; x = d["x"]; fd = np.load(D + "fd.npz")
    res = {}
    # 1. the Danish table adds up: output = sales to Danish industries + final demand, product by product
    y = fd["AIAE__dom"]; gap = np.abs(d["Zd"].sum(axis=1) + y - x); res["row_balance_max_gap_pct"] = float(100 * (gap / np.where(x > 0, x, 1)).max()); res["row_balance_total_gap_mDKK"] = float(gap.sum())
    # 2. the block reproduces frozen model v5's healthcare multiplier when given v5's own conventions
    B = build(dict(fE=1.6, fH=1.08, fF=1.0, tail_fuel=0.0, capital=False, imports="danish", pharma_world_share=1.0), d)
    # v5 keeps energy purchases inside the money matrix; this block removes them. So the comparison is made on a matrix with the rows put back.
    xs = np.where(x > 0, x, 1.0); A = (d["Zd"] + d["Zi"]) / xs[None, :]; dd = (d["CF"] * 1.0 + d["CE"] * 1.6 + d["CH"] * 1.08) / xs
    m = np.linalg.solve((np.eye(len(codes)) - A).T, dd); k = ci["86000"]
    res["v5_health_multiplier_GJ_per_mDKK"] = float(m[k]); res["v5_health_kWh_per_person"] = float(m[k] * x[k] / d["pop"] / 3.6e-3)
    res["block_health_same_conventions_energy_rows_removed"] = float(B["var"]["F"]["m"][k])
    return res


if __name__ == "__main__":
    data = load(); R = checks(data)
    print(f"Danish table: largest row gap {R['row_balance_max_gap_pct']:.4f} % of output, all gaps together {R['row_balance_total_gap_mDKK']:.1f} mDKK")
    print(f"model v5's healthcare multiplier rebuilt from these arrays: {R['v5_health_multiplier_GJ_per_mDKK']:.2f} GJ/mDKK = {R['v5_health_kWh_per_person']:.1f} kWh per person (v5 itself: 94.2 and 782.2)")
    print(f"   same conventions with energy purchases taken out of the money matrix: {R['block_health_same_conventions_energy_rows_removed']:.2f} GJ/mDKK")
    B = build(None, data); ci = B["ci"]; x = B["x"]; V = B["var"]
    print(f"energy sold by the energy-supply industry: {B['sold']/1e6:.1f} PJ | its non-energy chain per kWh sold: without capital {V['F']['tau']:.4f}, with capital {V['K']['tau']:.4f}")
    print(f"electricity {B['P']['fE']:.4f} -> {B['P']['fE']+V['K']['tau']:.4f} | district heat {B['P']['fH']:.4f} -> {B['P']['fH']+V['K']['tau']:.4f} | GJ/mDKK per TJ/MEUR: goods {B['g'][ci['10120']]:.1f}, services {B['g'][ci['86000']]:.1f}")
    print("industry: direct (recipe convention) | physical chain | all inputs | with capital, GJ primary per mDKK | with capital over physical | over direct | output bn DKK")
    for c in ["01000", "03000", "10120", "13150", "17000", "20000", "21000", "22000", "23000", "24000", "31320", "35000", "36000", "37390", "41430", "46000", "47000", "49000", "50000", "52000", "61000", "68203", "86000", "87880"]:
        k = ci[c]; dP = V["P"]["dd"][k]
        print(f"   {c}: {dP:7.1f} | {V['P']['m'][k]:7.1f} | {V['F']['m'][k]:7.1f} | {V['K']['m'][k]:7.1f} | {V['K']['m'][k]/V['P']['m'][k]:5.2f} | {V['K']['m'][k]/dP if dP else 0:6.2f} | {x[k]/1e3:6.1f}")
    for c in ["86000", "36000", "37390", "61000", "47000", "49000", "35000", "01000", "10120", "41430"]:
        rows = first_tier(B, "K", c); tot = sum(r[3] for r in rows); g = {}
        for r in rows: g[r[1]] = g.get(r[1], 0.0) + r[3]
        print(f"{c}: {tot:.0f} = direct {g.get('direct',0):.0f} + Danish inputs {g.get('dom',0):.0f} + imported inputs {g.get('imp',0):.0f} + capital Danish {g.get('capdom',0):.0f} + capital imported {g.get('capimp',0):.0f}")
        print("      " + "; ".join(f"{r[0]} {r[3]:.0f}" for r in sorted(rows, key=lambda r: -r[3])[:7]))
