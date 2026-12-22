import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Uncertainty intervals for every whole-chain basket figure, by Monte Carlo.
# Recipe side: model v5's own convention. Each line has a band (low, central, high) in model v5's basket; the band is widened by the
#   line's source status and drawn as a modified PERT (Beta, lambda 4); the same relative band is laid on the matrix model's recipe.
#   Shared draws as in v5: one heating calibration factor (H_01, H_03), one food-loss regime.
# Chain side: every assumption of the whole-chain step that is a number gets a band of its own (table CHAIN below). These bands are judgement.
# Reported: 5th to 95th percentile, as in v5. Seed as in v5.
# Usage: python3 -I basket_intervals.py <out folder> [draws] [nocommon | choices_drawn | method=<half width>]
#   method=0 or method=0.5: the shared method draw gets that half width instead of 0.25; same random numbers, so runs differ by nothing else.
import csv, json, sys, time
import numpy as np
sys.path.insert(0, WORK + "/worldtable")
import dk_block as db, basket_full_chain as bf, comparator as cmp

V5 = REPO + "/model/wave4/ube_model_v5/"       # read only
out = sys.argv[1] if len(sys.argv) > 1 else WORK + "/worldtable/out_intervals"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
SEED = 20260907
rng = np.random.default_rng(SEED)

def pert(lo, mode, hi, size=None, lam=4.0):
    span = hi - lo
    if span <= 0: return np.full(size, float(mode)) if size else float(mode)
    return lo + rng.beta(1.0 + lam * (mode - lo) / span, 1.0 + lam * (hi - mode) / span, size) * span

# ---------------------------------------------------------------- chain-side bands: (low, central, high), what, basis
CHAIN = {
 "phi":          (0.667, 0.8165, 1.0,   "energy per unit of output abroad, 2023 against 2011", "IEA rates; from no gain to twice the gain"),
 "Dp_goods":     (1.10, 1.172, 1.30,    "price rise of goods imports 2011 to 2023", "Statistics Denmark total; spread for product mix"),
 "Dp_serv":      (1.25, 1.372, 1.50,    "price rise of service imports 2011 to 2023", "Statistics Denmark total; spread for product mix"),
 "cap_scale":    (0.75, 1.0, 1.25,      "Danish capital consumption and its product mix", "statistic for the total; mix assumed"),
 "world_cap":    (0.50, 1.0, 1.25,      "capital abroad (open 2011 matrix)", "for Denmark the matrix gives 666 bn against 489 measured"),
 "tail_fuel":    (0.0, 0.014, 0.028,    "services and capital of fuel supply, per kWh", "world table; from none to double"),
 "fE":           (1.5120 * 0.97, 1.5120, 1.5120 * 1.03, "electricity primary factor", "measured system; +/- 3 %"),
 "fH":           (1.2297 * 0.95, 1.2297, 1.2297 * 1.05, "district heat primary factor", "measured system; +/- 5 %"),
 "fF":           (1.05, 1.10, 1.20,     "fuel burned by industry, supply factor", "EN ISO 52000-1 default 1.1"),
 "tau_scale":    (0.70, 1.0, 1.30,      "energy supply's own chain per kWh sold", "block figure; allocation over carriers assumed"),
 "pharma_world_share": (0.0, 0.15, 0.45,  "imported medicines: place between Danish-made (0) and world chemicals (1)", "five readings, 0.115 to 0.436 (DJ ruling 22 Dec 2026)"),
 "pump_upstream": (1.10, 1.1252, 1.187, "diesel and petrol at the pump", "EU standard; world table gives 1.187"),
 "sea_share":    (0.0, 0.0, 0.30,       "share of land transport's sea-freight purchases that belongs to buses and trains", "central: none"),
 "site_energy_scale": (0.50, 1.0, 1.0,  "site energy of house building against the construction average", "average includes earthworks"),
 "constr":       (0.75, 1.0, 1.25,      "home: fit of the construction ratio (on the part above 1)", "one industry for houses, roads, repair"),
 "margin":       (0.60, 1.0, 1.40,      "trade margins on non-food goods", "spending-group averages"),
 "clothing_kg":  (9.0, 10.9, 13.2,      "clothing bought per person per year, kg", "Danish EPA: 10.9 kg clothing, 13.2 kg all textiles"),
 "water_sold":   (50.0, 54.97, 60.0,    "water sold per person, m3", "DANVA 59.43 m3 less 7.5 % loss"),
 "food_trade":   (0.70, 1.0, 1.10,      "food trade: basket's volume against Danish food purchases", "basket 656 kg; Danish purchases not weighed here"),
 "tail_49000":   (0.75, 1.0, 1.25,      "bus and rail: fit of land transport's average tail", "cost route gives 0.87"),
 "method_common": (0.75, 1.0, 1.25,     "one shared draw on every tail and ratio: error of the proportional-tail method itself", "errors of one method move together"),
 # freeze of 4 Dec 2026
 "freight_share": (0.04 / 1.04, 0.055 / 1.055, 0.08, "freight share of the value of imported goods", "OECD estimate for Denmark 5.5 %; 4 to 8 %"),
 "food_share_retail": ((3663.0) / 9787.0, (3663.0 + 0.5 * 1587.0) / 9787.0, (3663.0 + 1587.0) / 9787.0, "food shops' share of retail's energy", "Statistics Denmark 2004 survey; none, half or all of the hypermarkets"),
 "source_capital": (0.0, 1.0, 2.85,     "capital already inside life-cycle sources, against the amount read from them", "none inside, as read, or all capital inside (bound of 3 Dec)"),
 "appliance_share": (0.25, 0.5, 1.0,    "basket's share of Danish appliance purchases", "assumed half; a quarter to all"),
}
for c in ("36000", "37390", "61000", "47000", "46000", "86000"):
    CHAIN["tail_" + c] = (0.70, 1.0, 1.40, f"fit of industry {c}'s tail to the basket line", "one average product per industry")
if len(sys.argv) > 3 and sys.argv[3] == "nocommon": CHAIN["method_common"] = (1.0, 1.0, 1.0) + CHAIN["method_common"][3:]      # variant: tails err independently
RATIO_KEYS = ["dk:01000", "dk:03000", "dk:10120", "w:01000", "w:03000", "w:10120", "w:13150", "w:17000", "w:20000", "w:26000", "w:27000", "w:29000", "w:30000", "w:31320"]   # w:27000 added 8 Dec 2026 (C_04)
RATIO_BAND = (0.60, 1.0, 1.50)          # on the part of each goods ratio above 1
CLASS_BAND = (0.70, 1.0, 1.40)          # level of the world-table figure of each product class, 69 independent draws

# ---------------------------------------------------------------- recipe-side bands from model v5's basket
P5 = json.load(open(V5 + "parameters_denmark_v5.json")); WID = P5["status_uncertainty_widening"]; REG = P5["food_loss_regimes"]; REG0 = P5["food_loss_default"]
CAL = P5["dwelling"]["calibration_R48"]; v5 = {r["line_id"]: r for r in csv.DictReader(open(V5 + "basket_denmark_v5.csv"))}
data = db.load(); C = bf.run(None, data); L = C["lines"]; ids = sorted(L); idx = {k: i for i, k in enumerate(ids)}; n = len(ids)
NEW = {"C_04"}                                     # not in model v5; since 8 Dec 2026 its band comes from lca_recipes.py (below)
assert all(k in v5 for k in ids if k not in NEW), [k for k in ids if k not in v5]
band = {k: [1.0, 1.0, "ASSUMED", "none"] for k in ids if k in NEW}
for k in ids:
    if k in NEW: continue
    r = v5[k]; i, lo, hi = float(r["intensity"]), float(r["intensity_low"]), float(r["intensity_high"]); f = WID.get(r["status"], 1.0)
    band[k] = [max(0.0, 1.0 - (1.0 - lo / i) * f), 1.0 + (hi / i - 1.0) * f, r["status"], r["loss_regime"]]
band["HC_02"] = [1.0, 1.0, "DERIVED", "none"]      # healthcare is computed by the block; its spread comes from the chain side
band.update(bf.lca.lines()[1])                     # 4 Dec 2026: vehicle making, phone and laptop re-sourced from life-cycle studies; their own ranges (lca_recipes.py)
# DJ ruling R2, 8 Dec 2026: appliance making by the recipe, the money route (half of Danish appliance purchases) as the band's low end
_money = bf.run(None, data, dict(appliances="share"))["lines"]["C_04"]["full_kWh"]; band["C_04"][0] = min(band["C_04"][0], _money / L["C_04"]["full_kWh"])
# 8 Dec 2026, batch 1: lines whose matrix value was re-sourced take their band from the new matrix record, not from model v5's basket
S5 = {r["record"]: r for r in csv.DictReader(open(WORK + "/matrix_dk/stage3/stage5_changes.csv"))}
for k in ("A_01", "A_02", "A_03", "A_04", "CM_02", "CM_05"):
    r = S5[f"Electricity -> L_{k}"]; v, lo, hi = float(r["new_value"]), float(r["new_low"]), float(r["new_high"])
    band[k] = [lo / v, hi / v, r["new_status"], band[k][3]]

# v0.3.3 (DJ's ruling of 22 Dec 2026): clothing and bedding, 35 to 113.9 kWh per kg around 60, from their own matrix records
for k, rec in (("T_01", "P_Clothing"), ("T_02", "L_T_02")):
    r = S5[rec]; v = float(r["new_value"]); band[k] = [float(r["new_low"]) / v, float(r["new_high"]) / v, r["new_status"], band[k][3]]

# v0.3.2 (19 Dec 2026): telecom network, upper end of the recipe band. The central 30 kWh of operating electricity stays: it is the Danish national
# energy account (30.2) and a Swedish operator inventory (30.0), which agree to 1 %. The operators' own European figure is higher: Lunden, Malmodin,
# Bergmark and Lovehagen (2022), Sustainability 14(5):2637, ETNO members in Europe 2018, Table 8, overhead included, 28 kWh per mobile subscription
# and 65 per fixed line; with one fixed line shared by 2.13 persons (ASSUMED) that is 28 + 65 / 2.13 = 58.5 kWh a person, 1.95 times the recipe.
# The band's upper bound now reaches that figure (it was 1.38). Only the recipe part (45.4 of the line's 334 kWh) is scaled; the purchases-and-capital
# tail of the line is a count from household spending and is not touched.
band["CM_01"][1] = max(band["CM_01"][1], (28.0 + 65.0 / 2.13) / 30.0)

# DJ ruling 3, 10 Dec 2026: hot water's recipe band takes the pedigree scheme's default for an assumed quantity, x/÷ 1.27 at 5 and 95 %
# (was 0.94 to 1.18). PERT bounds solved so that the 5th and 95th percentiles of the draw are 1/1.27 and 1.27 (mode 1, lambda 4).
band["H_02"] = [0.67053771, 1.45192614, band["H_02"][2], band["H_02"][3]]
# DJ ruling 2, 10 Dec 2026: three choices of scope leave the band and become stated conventions, held at their central values;
# each is reported beside the result as a scenario (res["conventions"]). Their draws are still taken, so holding or drawing them leaves every other input's draws as they are.
# v0.3.3, DJ ruling 22 Dec 2026: imported medicines are no longer held; they are drawn like any other input. Their new band shifts the random
# numbers of the inputs drawn after them, so v0.3.2 and v0.3.3 do not share their draws.
CONVENTIONS = {"sea_share": 0.0}
FOOD_LOSS_HELD = len(sys.argv) <= 3 or sys.argv[3] != "choices_drawn"
if not FOOD_LOSS_HELD: CONVENTIONS = {}

PARTS = {}
def recipe_draws(correlated=False):
    R = np.ones((N, n))
    z = {s: pert(-1.0, 0.0, 1.0, N) for s in sorted({b[2] for b in band.values()})} if correlated else None
    for k in ids:
        lo, hi, st, _ = band[k]
        if hi - lo <= 0: continue
        R[:, idx[k]] = np.where(z[st] < 0, 1.0 + z[st] * (1.0 - lo), 1.0 + z[st] * (hi - 1.0)) if correlated else pert(lo, 1.0, hi, N)
    own = R.copy()
    cal = pert(CAL["low"], CAL["central"], CAL["high"], N) / CAL["central"]                     # one heating calibration factor per draw
    for k in ("H_01", "H_03"): R[:, idx[k]] *= cal
    names = list(REG); pick = rng.integers(0, len(names), N)                                     # one food-loss regime per draw
    if FOOD_LOSS_HELD: pick = np.full(N, names.index(REG0))                                       # ruling 2: the default regime, held
    for k in ids:
        reg = band[k][3]; fac = np.array([REG[nm][reg] / REG[REG0][reg] for nm in names])
        if np.ptp(fac) > 0: R[:, idx[k]] *= fac[pick]
    if not correlated: PARTS.update(own=own, cal=cal, pick=pick)
    return R

# ---------------------------------------------------------------- chain draws: one model run per draw
t0 = time.time(); draws = {k: pert(v[0], v[1], v[2], N) for k, v in CHAIN.items()}
for k, v in CONVENTIONS.items(): draws[k] = np.full(N, v)
METHOD = float(sys.argv[3].split("=")[1]) if len(sys.argv) > 3 and sys.argv[3].startswith("method=") else None      # 22 Dec 2026, reviewer point R3-M1
if METHOD is not None:      # a PERT around 1 with the same shape: widening it is the same as stretching the draws
    draws["method_common"] = 1.0 + (draws["method_common"] - 1.0) * METHOD / 0.25; CHAIN["method_common"] = (1.0 - METHOD, 1.0, 1.0 + METHOD) + CHAIN["method_common"][3:]
ratio = {k: pert(*RATIO_BAND, N) for k in RATIO_KEYS}; cls = pert(*CLASS_BAND, (N, len(data["codes"])))
LIN = np.zeros((N, n)); CON = np.zeros((N, n)); base = data["mimp"]
# 22 Dec 2026, reviewer points R1-M1 and R3-M5: what Danes use today is counted with the same multipliers, so it is recomputed in every draw
FD, META = cmp.load(db.D); DANES = np.zeros(N); danes0 = cmp.danish_actual(C["B"], FD, META)["all_consumption"]
for j in range(N):
    m = base.copy(); m[:, 2] = m[:, 1] + draws["world_cap"][j] * (m[:, 2] - m[:, 1]); m[:, :3] *= cls[j][:, None]
    d = dict(data); d["mimp"] = m
    P = {k: float(draws[k][j]) for k in ("phi", "Dp_goods", "Dp_serv", "cap_scale", "tail_fuel", "fE", "fH", "fF", "tau_scale", "pharma_world_share", "freight_share")}
    mc = float(draws["method_common"][j])
    u = dict(tail={c: mc * float(draws["tail_" + c][j]) for c in ("49000", "36000", "37390", "61000", "47000", "46000", "86000")}, ratio={k: mc * float(ratio[k][j]) for k in RATIO_KEYS},
             constr=mc * float(draws["constr"][j]), margin=mc * float(draws["margin"][j]), clothing_kg=float(draws["clothing_kg"][j]), water_sold=float(draws["water_sold"][j]),
             food_trade=float(draws["food_trade"][j]), sea_share=float(draws["sea_share"][j]), appliance_share=float(draws["appliance_share"][j]))
    Rj = bf.run(P, d, dict(u=u, pump_upstream=float(draws["pump_upstream"][j]), site_energy_scale=float(draws["site_energy_scale"][j]),
                           f25_direct_scale=float(draws["food_share_retail"][j]), source_capital=float(draws["source_capital"][j])))
    DANES[j] = cmp.danish_actual(Rj["B"], FD, META)["all_consumption"]; Rj = Rj["lines"]
    for k in ids: LIN[j, idx[k]] = Rj[k]["lin_kWh"]; CON[j, idx[k]] = Rj[k]["const_kWh"]
print(f"{N} model runs in {time.time()-t0:.0f} s")
lin0 = np.array([L[k]["lin_kWh"] for k in ids]); con0 = np.array([L[k]["const_kWh"] for k in ids]); cen = lin0 + con0; rec0 = np.array([L[k]["recipe_kWh"] for k in ids])
RI = recipe_draws(False); RC = recipe_draws(True)
# every recipe error moving together (one draw for all lines): the far end of dependence, a bound and not an estimate
_z = pert(-1.0, 0.0, 1.0, N)[:, None]; _b = np.array([band[k][:2] for k in ids]); RA = np.where(_z < 0, 1.0 + _z * (1.0 - _b[:, 0]), 1.0 + _z * (_b[:, 1] - 1.0))
CASES = {"recipes_and_chain": LIN * RI + CON, "recipes_only": lin0 * RI + con0, "chain_only": LIN + CON, "recipes_and_chain_status_correlated": LIN * RC + CON, "recipes_and_chain_all_recipes_correlated": LIN * RA + CON, "recipe_energy_itself": rec0 * RI}
q = lambda a: [float(v) for v in np.percentile(a, [5, 50, 95])] + [float(np.mean(a))]
needs = sorted({L[k]["need"] for k in ids}); nmask = {nd: np.array([L[k]["need"] == nd for k in ids]) for nd in needs}
res = dict(draws=N, seed=SEED, central_total=float(cen.sum()), recipe_total=float(rec0.sum()), lines={}, needs={}, totals={})
F = CASES["recipes_and_chain"]
for k in ids:
    i = idx[k]; res["lines"][k] = dict(need=L[k]["need"], name=L[k]["name"], rule=L[k]["rule"], recipe=float(rec0[i]), central=float(cen[i]), band=band[k][:3],
                                        whole=q(F[:, i]), recipes_only=q(CASES["recipes_only"][:, i]), chain_only=q(CASES["chain_only"][:, i]), recipe_energy=q(CASES["recipe_energy_itself"][:, i]))
for nd in needs:
    mk = nmask[nd]; res["needs"][nd] = dict(recipe=float(rec0[mk].sum()), central=float(cen[mk].sum()), **{c: q(A[:, mk].sum(axis=1)) for c, A in CASES.items()})
for c, A in CASES.items(): res["totals"][c] = q(A.sum(axis=1))
# the basket as a share of what Danes use today, both sides from the same draw. The comparator moves with the chain-side inputs the two have in common (prices and
# efficiency abroad, capital, primary factors, medicines, the 69 class levels); fits of a tail or ratio to one basket line, and recipe errors, belong to the basket only.
FLOOR = np.array([L[k]["need"] not in ("Transport", "Communication") for k in ids])
pct = lambda a: q(100.0 * a)
res["danish_consumption"] = dict(central=danes0, draws=q(DANES), sd=float(DANES.std()), correlation_with_basket=float(np.corrcoef(DANES, F.sum(axis=1))[0, 1]))
res["share_of_danish_consumption_pct"] = dict(
    decent_living=dict(central=100.0 * float(cen.sum()) / danes0, both_drawn=pct(F.sum(axis=1) / DANES), consumption_held=pct(F.sum(axis=1) / danes0),
                       both_drawn_status_correlated=pct(CASES["recipes_and_chain_status_correlated"].sum(axis=1) / DANES)),
    survival_floor=dict(central=100.0 * float(cen[FLOOR].sum()) / danes0, both_drawn=pct(F[:, FLOOR].sum(axis=1) / DANES), consumption_held=pct(F[:, FLOOR].sum(axis=1) / danes0)))
res["survival_floor"] = {c: q(A[:, FLOOR].sum(axis=1)) for c, A in CASES.items()}
# what moves the total: squared correlation of each input with the total (first-order share of the variance)
T = F.sum(axis=1); drv = {}
for k, v in draws.items():
    if np.ptp(v) > 0: drv["chain: " + CHAIN[k][3]] = float(np.corrcoef(v, T)[0, 1] ** 2)      # held conventions have no spread
for k in RATIO_KEYS: drv["chain: goods ratio " + k] = float(np.corrcoef(ratio[k], T)[0, 1] ** 2)
cc = np.array([np.corrcoef(cls[:, c], T)[0, 1] ** 2 for c in range(cls.shape[1])]); drv["chain: level of the world figures, all 69 classes together"] = float(cc.sum())
for k in ids:
    if np.ptp(PARTS["own"][:, idx[k]]) > 0: drv[f"recipe: {k} {L[k]['name']}"] = float(np.corrcoef(PARTS["own"][:, idx[k]], T)[0, 1] ** 2)
drv["recipe: heating calibration factor (H_01, H_03 together)"] = float(np.corrcoef(PARTS["cal"], T)[0, 1] ** 2)
if not FOOD_LOSS_HELD:
    gm = np.array([T[PARTS["pick"] == g].mean() for g in range(len(REG))]); gw = np.array([(PARTS["pick"] == g).mean() for g in range(len(REG))])
    drv["recipe: food-loss regime (all food lines together)"] = float((gw * (gm - T.mean()) ** 2).sum() / T.var())
res["drivers"] = dict(sorted(drv.items(), key=lambda t: -t[1])[:25]); res["drivers_sum_all"] = float(sum(drv.values()))
# stability of the percentiles: the two halves of the run against each other
h = N // 2; res["halves_total"] = [q(T[:h]), q(T[h:])]
# ruling 2: the conventions (and, since v0.3.3, the two ends for medicines) as scenarios, each one at a time from the central model
_sc = {}
_sc["imported medicines at the world chemicals figure (pharma_world_share 1)"] = sum(r["full_kWh"] for r in bf.run(dict(pharma_world_share=1.0), data)["lines"].values())
_sc["imported medicines made the Danish way (pharma_world_share 0, held so until v0.3.2)"] = sum(r["full_kWh"] for r in bf.run(dict(pharma_world_share=0.0), data)["lines"].values())
_sc["buses and trains keep 30 % of land transport's sea-freight purchases (sea_share 0.3)"] = sum(r["full_kWh"] for r in bf.run(None, data, dict(u=dict(sea_share=0.3)))["lines"].values())
_sc["buses and trains keep all of land transport's sea-freight purchases"] = sum(r["full_kWh"] for r in bf.run(None, data, dict(transport_drop_sea=False))["lines"].values())
for nm in REG:
    fac = np.array([REG[nm][band[k][3]] / REG[REG0][band[k][3]] for k in ids]); _sc[f"food-loss regime {nm}" + (" (held)" if nm == REG0 else "")] = float((lin0 * fac + con0).sum())
res["conventions"] = dict(held=dict(sea_share=0.0, food_loss_regime=REG0) if FOOD_LOSS_HELD else {}, scenarios_central_kWh=_sc)
res["central_rank_pct"] = float(100 * (T < cen.sum()).mean())
res["chain_bands"] = {k: dict(low=v[0], central=v[1], high=v[2], what=v[3], basis=v[4]) for k, v in CHAIN.items()}
res["chain_bands"]["goods_ratio (14 independent)"] = dict(low=RATIO_BAND[0], central=1.0, high=RATIO_BAND[2], what="fit of each goods ratio, on the part above 1", basis="one average product per class")
res["chain_bands"]["class_level (69 independent)"] = dict(low=CLASS_BAND[0], central=1.0, high=CLASS_BAND[2], what="level of the world-table figure of each product class", basis="aggregation and data error of the world table")
import os; os.makedirs(out, exist_ok=True); json.dump(res, open(out + "/basket_intervals.json", "w"), indent=1)
with open(out + "/basket_intervals_lines.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["line", "need", "name", "recipe_kWh", "whole_chain_central_kWh", "p05", "median", "p95", "mean", "recipe_band_low", "recipe_band_high", "v5_status"])
    for k in sorted(ids, key=lambda k: -res["lines"][k]["central"]):
        r = res["lines"][k]; w.writerow([k, r["need"], r["name"], f"{r['recipe']:.1f}", f"{r['central']:.1f}"] + [f"{v:.1f}" for v in r["whole"]] + [f"{r['band'][0]:.3f}", f"{r['band'][1]:.3f}", r["band"][2]])
print(f"central {cen.sum():.1f} | recipes {rec0.sum():.1f}")
for c, v in res["totals"].items(): print(f"   {c:<38} p05 {v[0]:8.0f}  median {v[1]:8.0f}  p95 {v[2]:8.0f}  mean {v[3]:8.0f}")
print("Danes' consumption:", round(danes0), [round(v) for v in res["danish_consumption"]["draws"]], "| basket's share, %:", {k: {c: ([round(x, 2) for x in v] if isinstance(v, list) else round(v, 2)) for c, v in r.items()} for k, r in res["share_of_danish_consumption_pct"].items()})
print("halves:", [[round(x) for x in hh] for hh in res["halves_total"]])
print("by need (central | p05, median, p95):")
for nd, r in sorted(res["needs"].items(), key=lambda t: -t[1]["central"]): print(f"   {nd:<22} {r['central']:7.0f} | {r['recipes_and_chain'][0]:7.0f} {r['recipes_and_chain'][1]:7.0f} {r['recipes_and_chain'][2]:7.0f} | recipes only {r['recipes_only'][0]:6.0f}-{r['recipes_only'][2]:6.0f} | chain only {r['chain_only'][0]:6.0f}-{r['chain_only'][2]:6.0f}")
print("drivers (share of the total's variance, first order):"); [print(f"   {v:5.3f}  {k}") for k, v in list(res["drivers"].items())[:16]]; print("   sum over all inputs", round(res["drivers_sum_all"], 3))
