import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Link the Danish 69-industry table to the world table: import intensities per Danish product class, capital coefficients per Danish industry.
# Run with python3 -I. Reads arrays prepared from EXIOBASE 3.8.2 (2011) and the capital use matrix.
import json, time, numpy as np, scipy.linalg as sla, scipy.io as sio
O = WORK + "/worldtable/npy_m/"; D = WORK + "/worldtable/dk/"; t0 = time.time()
KP = KBAR
L = json.load(open(O + "labels.json")); labels = L["labels"]; ycols = L["ycols"]; stress = L["stress"]
codes = json.load(open(D + "dk_meta.json"))["codes"]; ci = {c: k for k, c in enumerate(codes)}
x = np.load(O + "x.npy"); Y = np.load(O + "Y.npy"); F = np.load(O + "F.npy")
reg = np.array([l[0] for l in labels]); yreg = np.array([c[0] for c in ycols]); n = len(x); iN = stress.index("Energy Carrier Net Total")
M0 = np.load(O + "Mlt.npy")[iN]; MK = np.load(O + "MltK.npy")[iN]
# ---- concordance: EXIOBASE product index -> one Danish class (primary); Danish class -> EXIOBASE products that represent it
prim = {}
def put(idx, code):
    for i in idx: prim[i] = code
put(range(0, 17), "01000"); put([17], "02000"); put([18], "03000"); put(range(19, 42), "06090"); put(range(42, 54), "10120"); put([54, 55, 56], "13150")
put([57, 58], "16000"); put([59, 60, 61], "17000"); put([62], "18000"); put(list(range(63, 85)) + [91, 92, 93, 94], "19000"); put([85, 86, 87, 88, 89, 90], "20000")
put([95], "22000"); put(range(96, 103), "23000"); put(range(103, 116), "24000"); put([116], "25000"); put([117], "28000"); put([118, 120, 121], "26000"); put([119], "27000")
put([122], "29000"); put([123], "30000"); put([124], "31320"); put([125, 126] + list(range(175, 195)), "37390"); put(range(127, 148), "35000"); put([148], "36000"); put([149, 150], "41430")
put([151], "45000"); put([152, 154], "47000"); put([153], "46000"); put([155], "55560"); put([156, 157, 158], "49000"); put([159, 160], "50000"); put([161], "51000"); put([162], "52000")
put([163], "61000"); put([164], "64000"); put([165], "65000"); put([166], "66000"); put([167], "68203"); put([168], "77000"); put([169], "62630"); put([170], "72001"); put([171], "69700")
put([172], "84202"); put([173], "85202"); put([174], "86000"); put([195], "94000"); put([196], "90920"); put([197], "96000"); put([198], "97000"); put([199], "94000")
assert sorted(prim) == list(range(200))
rep = {c: [p for p in range(200) if prim[p] == c] for c in codes}; rep["31320"] = rep["31320"] + [121]
proxy = {"21000": "20000", "33000": "28000", "53000": "61000", "58000": "18000", "59600": "90920", "68100": "68203", "68300": "68203", "68204": "68203", "71000": "69700", "72002": "72001", "73000": "69700",
         "74750": "69700", "78000": "69700", "79000": "52000", "80820": "69700", "84101": "84202", "85101": "85202", "87880": "86000", "93000": "90920", "95000": "96000"}
for c, src in proxy.items():
    assert not rep[c], c; rep[c] = rep[src]
assert all(rep[c] for c in codes), [c for c in codes if not rep[c]]
pidx = np.tile(np.arange(200), 49); dk = reg == "DK"; ydk = yreg == "DK"
# ---- physical-only chain in the world table: no purchases of services
SVC = [151, 152, 153, 154, 155] + list(range(163, 175)) + [195, 196, 197, 198, 199]
xs = np.where(x != 0, x, 1.0); Z = np.load(O + "Z.npy"); imp_w = Z[:, dk].sum(axis=1) + Y[:, ydk].sum(axis=1); imp_all = imp_w.copy(); imp_w[dk] = 0.0       # what Denmark buys from abroad, MEUR 2011
Z /= xs[None, :]; Z[:, x == 0] = 0.0; Z[np.isin(pidx, SVC), :] = 0.0
Mm = -Z; Mm[np.diag_indices_from(Mm)] += 1.0; lu, piv = sla.lu_factor(Mm, overwrite_a=True, check_finite=False)
s = F[iN] / xs * (x != 0); MP = sla.lu_solve((lu, piv), s, trans=1, check_finite=False); del lu, Z, Mm
print(f"physical-only multipliers done {time.time()-t0:.0f}s | world mean ratio full/physical (output-weighted): {float((M0*x).sum()/(MP*x).sum()):.3f} | with capital: {float((MK*x).sum()/(MP*x).sum()):.3f}")
# ---- import intensities per Danish class (TJ per MEUR 2011), weighted by what Denmark imported in 2011
mimp = {}
for c in codes:
    m = np.isin(pidx, rep[c]) & ~dk; w = imp_w * m
    if w.sum() <= 0: w = x * m
    mimp[c] = [float((v * w).sum() / w.sum()) for v in (MP, M0, MK)] + [float(w.sum())]
# ---- capital coefficients for Danish industries from the capital use matrix (EUR of capital good per EUR of output, 2011)
K = sio.loadmat(KP, spmatrix=True)["Kbar"].tocsc()[:, np.where(dk)[0]]; K = np.asarray(K.todense())          # 9800 x 200, Danish columns
xdk = x[dk]; nC = len(codes); Kdd = np.zeros((nC, nC)); Kmd = np.zeros((nC, nC)); rowclass = np.array([ci[prim[p]] for p in pidx])
for c in codes:
    q = rep[c]; out = xdk[q].sum()
    if out <= 0: continue
    col = K[:, q].sum(axis=1) / out
    Kdd[:, ci[c]] = np.bincount(rowclass[dk], weights=col[dk], minlength=nC); Kmd[:, ci[c]] = np.bincount(rowclass[~dk], weights=col[~dk], minlength=nC)
print(f"Danish capital use 2011: {K.sum():.0f} MEUR on output {xdk.sum():.0f} MEUR = {K.sum()/xdk.sum():.3f} per EUR | made in Denmark {100*K[dk].sum()/K.sum():.0f} %")
show = ["01000", "10120", "35000", "36000", "37390", "41430", "47000", "49000", "61000", "68203", "86000"]
print("capital per EUR of output (Danish-made + imported):", {c: f"{Kdd[:, ci[c]].sum():.3f}+{Kmd[:, ci[c]].sum():.3f}" for c in show})
print("import intensity TJ/MEUR 2011 (physical-only | full | with capital), imports MEUR:")
for c in ["01000", "10120", "13150", "17000", "20000", "22000", "23000", "24000", "26000", "28000", "29000", "41430", "49000", "50000", "61000", "69700", "86000"]:
    print(f"   {c}: {mimp[c][0]:7.2f} | {mimp[c][1]:7.2f} | {mimp[c][2]:7.2f} | {mimp[c][3]:8.0f}")
np.save(O + "MltP.npy", MP)
iS = stress.index("Energy Carrier Supply: Total"); fuel = {}
for name, plist in (("motor gasoline", [66]), ("gas/diesel oil", [71]), ("heavy fuel oil", [72]), ("natural gas", [28]), ("coal", [19, 20, 21, 22])):
    m = np.isin(pidx, plist); w = imp_all * m; cont = F[iS][m].sum() / x[m].sum()
    v = [float((u * w).sum() / w.sum()) / cont for u in (MP, M0, MK)]; fuel[name] = dict(TJ_per_MEUR=float(cont), upstream_physical=v[0], upstream_full=v[1], upstream_with_capital=v[2], tail=v[2] - v[0])
    print(f"   fuel {name:<15}: {cont:6.1f} TJ per MEUR | upstream per unit of fuel: physical {v[0]:.3f}, with services {v[1]:.3f}, with capital {v[2]:.3f} | tail {v[2]-v[0]:.4f}")
json.dump(fuel, open(D + "fuel_tails.json", "w"))
np.savez(D + "world_link.npz", mimp=np.array([mimp[c] for c in codes]), Kdd=Kdd, Kmd=Kmd)
json.dump(dict(prim={str(k): v for k, v in prim.items()}, proxy=proxy, services=SVC), open(D + "concordance.json", "w")); print(f"done {time.time()-t0:.0f}s")
