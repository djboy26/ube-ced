import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Closure test on the EXIOBASE 3.8.2 money table, 2011. Run with python3 -I.
import json, time, numpy as np, scipy.linalg as sla
O = WORK + "/worldtable/npy_m/"; t0 = time.time()
L = json.load(open(O + "labels.json")); labels = L["labels"]; ycols = L["ycols"]; stress = L["stress"]
x = np.load(O + "x.npy"); Y = np.load(O + "Y.npy"); F = np.load(O + "F.npy"); FY = np.load(O + "FY.npy"); Z = np.load(O + "Z.npy")
reg = np.array([l[0] for l in labels]); sec = np.array([l[1] for l in labels]); yreg = np.array([c[0] for c in ycols]); ycat = np.array([c[1] for c in ycols])
n = len(x); zrow = Z.sum(axis=1); y = Y.sum(axis=1); resid = x - zrow - y
print(f"regions {len(set(reg))} x products {n//len(set(reg))} | zero-output rows {int((x==0).sum())}")
print(f"A. row balance: sum|x - Z1 - Y1| / sum x = {100*np.abs(resid).sum()/x.sum():.6f} %")
xs = np.where(x != 0, x, 1.0); Z /= xs[None, :]; Z[:, x == 0] = 0.0; A = Z
v = np.ones(n) / np.sqrt(n)
for _ in range(300):
    w = A @ v; lam = float(np.linalg.norm(w)); v = w / lam
print(f"B. spectral radius of A about {lam:.4f} | largest column sum {A.sum(axis=0).max():.3f} | columns with sum above 1: {int((A.sum(axis=0) > 1).sum())}")
M = -A; M[np.diag_indices_from(M)] += 1.0; lu, piv = sla.lu_factor(M, overwrite_a=True, check_finite=False); np.save(O + "lu.npy", lu); np.save(O + "piv.npy", piv)
for name, f in (("recorded final demand", y), ("plus closing item", y + resid)):
    xh = sla.lu_solve((lu, piv), f, check_finite=False); print(f"   identity with {name}: production missed {100*np.abs(xh-x).sum()/x.sum():.3g} %")
print(f"   LU done {time.time()-t0:.0f}s")
S = F / xs[None, :] * (x != 0); Mlt = sla.lu_solve((lu, piv), S.T, trans=1, check_finite=False).T; np.save(O + "Mlt.npy", Mlt)
cats = ["Final consumption expenditure by households", "Final consumption expenditure by non-profit organisations serving households (NPISH)", "Final consumption expenditure by government",
        "Gross fixed capital formation", "Changes in inventories", "Changes in valuables", "Exports: Total (fob)"]
short = ["households", "non-profits", "government", "investment", "stock ch.", "valuables", "exports"]
print("\nC. world totals, EJ (industries + direct use by final users) and where they end up, %")
print(f"   {'':40s} {'industry':>9s} {'final us.':>9s} {'total':>9s} | " + " ".join(f"{s:>10s}" for s in short) + " | closing | check")
res = {}
for i, s in enumerate(stress):
    unit = 1e6 if not s.startswith("CO2") else 1e9   # TJ -> EJ ; kg -> Mt
    ind = F[i].sum() / unit; fin = FY[i].sum() / unit; tot = ind + fin
    parts = [(Mlt[i] @ Y[:, ycat == c].sum(axis=1) + FY[i][ycat == c].sum()) / unit for c in cats]; cl = (Mlt[i] @ resid) / unit
    res[s] = dict(industry=ind, final=fin, total=tot, parts=parts, closing=cl)
    print(f"   {s[:40]:40s} {ind:9.1f} {fin:9.1f} {tot:9.1f} | " + " ".join(f"{100*p/tot:10.2f}" for p in parts) + f" | {100*cl/tot:7.3f} | {100*(sum(parts)+cl)/tot:.4f}")
# Denmark
dk = reg == "DK"; ydk = yreg == "DK"; pop = 5.57e6
print("\nD. Denmark, PJ: territory-style account (Danish industries + Danish final users) and footprint of Danish final demand")
for i, s in enumerate(stress):
    if s.startswith("CO2"): u = 1e9; lab = "Mt"
    else: u = 1e3; lab = "PJ"
    terr = (F[i][dk].sum() + FY[i][ydk].sum()) / u
    foot = [(Mlt[i] @ Y[:, ydk & (ycat == c)].sum(axis=1) + FY[i][ydk & (ycat == c)].sum()) / u for c in cats]
    print(f"   {s[:40]:40s} territory {terr:8.1f} {lab} (industries {F[i][dk].sum()/u:8.1f}, final users {FY[i][ydk].sum()/u:7.1f}) | footprint {sum(foot):8.1f} = hh {foot[0]:7.1f} gov {foot[2]:6.1f} inv {foot[3]:6.1f} stock {foot[4]:6.1f}")
iN = stress.index("Energy Carrier Net Total")
top = np.argsort(-F[iN] * dk)[:8]
print("   Danish industries with the largest net energy use, PJ:", [(sec[k][:34], round(float(F[iN][k]) / 1e3, 1)) for k in top])
json.dump({k: v for k, v in res.items()}, open(O + "money_test.json", "w"))
print(f"total {time.time()-t0:.0f}s")
