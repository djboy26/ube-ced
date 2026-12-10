import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Capital goods inside the chain: EXIOBASE 3.8.2 money table 2011 + capital use matrix (Sodersten et al.). Run with python3 -I.
import json, time, numpy as np, scipy.linalg as sla, scipy.io as sio
O = WORK + "/worldtable/npy_m/"; t0 = time.time()
KP = KBAR
L = json.load(open(O + "labels.json")); labels = L["labels"]; ycols = L["ycols"]; stress = L["stress"]
x = np.load(O + "x.npy"); Y = np.load(O + "Y.npy"); F = np.load(O + "F.npy"); FY = np.load(O + "FY.npy")
reg = np.array([l[0] for l in labels]); sec = np.array([l[1] for l in labels]); yreg = np.array([c[0] for c in ycols]); ycat = np.array([c[1] for c in ycols])
n = len(x); xs = np.where(x != 0, x, 1.0); secs = list(sec[:200])
K = sio.loadmat(KP)["Kbar"]; K = np.asarray(K.todense()) if hasattr(K, "todense") else np.asarray(K)
print("K", K.shape, "| sum", round(K.sum()), "MEUR | negatives", int((K < 0).sum()), "| nonzero", int((K != 0).sum()))
gfcf = Y[:, ycat == "Gross fixed capital formation"].sum(axis=1)
print(f"world: capital used up {K.sum()/1e6:.2f} trillion EUR | gross investment {gfcf.sum()/1e6:.2f} | total output {x.sum()/1e6:.1f} | household consumption {Y[:, ycat == 'Final consumption expenditure by households'].sum()/1e6:.1f}")
dom = sum(K[np.ix_(reg == r, reg == r)].sum() for r in sorted(set(reg))) / K.sum(); print(f"share of capital goods bought inside the using region: {100*dom:.1f} %  (a scrambled ordering would give about 2 %)")
rows = K.sum(axis=1).reshape(49, 200).sum(0); cols = K.sum(axis=0).reshape(49, 200).sum(0); xw = x.reshape(49, 200).sum(0)
print("capital goods supplied, top products:", [(secs[k][:32], f"{100*rows[k]/K.sum():.1f}%") for k in np.argsort(-rows)[:7]])
print("capital used per euro of output, top products with output over 100 bn:", [(secs[k][:30], round(float(cols[k]/xw[k]), 3)) for k in np.argsort(-(cols / np.maximum(xw, 1)) * (xw > 1e5))[:7]])
kx = K.sum(axis=0) / xs * (x != 0); print(f"capital use per euro of output: world mean {K.sum()/x.sum():.3f} | columns above 1: {int((kx > 1).sum())} | above 0.5: {int((kx > 0.5).sum())}")
Z = np.load(O + "Z.npy"); Z /= xs[None, :]; Z[:, x == 0] = 0.0; K /= xs[None, :]; K[:, x == 0] = 0.0; Z += K; AK = Z; del K
v = np.ones(n) / np.sqrt(n)
for _ in range(300):
    w = AK @ v; lam = float(np.linalg.norm(w)); v = w / lam
print(f"spectral radius with capital inside about {lam:.4f}")
bx = AK @ x                                   # intermediate plus capital use, by product
M = -AK; M[np.diag_indices_from(M)] += 1.0; lu, piv = sla.lu_factor(M, overwrite_a=True, check_finite=False); np.save(O + "luK.npy", lu); np.save(O + "pivK.npy", piv)
yK = x - bx                                   # what is left for final use once capital is inside = consumption + net investment + stock changes
xh = sla.lu_solve((lu, piv), yK, check_finite=False); print(f"identity with capital inside: production missed {100*np.abs(xh-x).sum()/x.sum():.3g} % | LU {time.time()-t0:.0f}s")
S = F / xs[None, :] * (x != 0); MK = sla.lu_solve((lu, piv), S.T, trans=1, check_finite=False).T; np.save(O + "MltK.npy", MK); M0 = np.load(O + "Mlt.npy")
iN = stress.index("Energy Carrier Net Total")
cons = ["Final consumption expenditure by households", "Final consumption expenditure by non-profit organisations serving households (NPISH)", "Final consumption expenditure by government"]
ycons = Y[:, np.isin(ycat, cons)].sum(axis=1); yst = Y[:, np.isin(ycat, ["Changes in inventories", "Changes in valuables"])].sum(axis=1); ynet = yK - ycons - yst
tot = F[iN].sum() + FY[iN].sum(); dirc = FY[iN].sum()
print(f"\nWORLD net energy {tot/1e6:.1f} EJ | capital outside: consumption {100*(M0[iN]@ycons + dirc)/tot:.1f} %, gross investment {100*(M0[iN]@gfcf)/tot:.1f} %, stock changes {100*(M0[iN]@yst)/tot:.1f} %")
print(f"                          | capital inside : consumption {100*(MK[iN]@ycons + dirc)/tot:.1f} %, net investment {100*(MK[iN]@ynet)/tot:.1f} %, stock changes {100*(MK[iN]@yst)/tot:.1f} % | check {100*(MK[iN]@yK + dirc)/tot:.4f}")
# Denmark
ydk = yreg == "DK"; pop = 5.57e6; kwh = lambda tj: tj * 1e9 / 3.6e6 / pop    # TJ -> kWh per person
print("\nDENMARK direct net energy of final users, PJ, by column:", {c[:28]: round(float(FY[iN][ydk & (ycat == c)].sum()) / 1e3, 1) for c in sorted(set(ycat))})
print("DENMARK industries net energy PJ:", round(float(F[iN][reg == 'DK'].sum()) / 1e3, 1), "| of which marine", round(float(F[stress.index('Energy Carrier Net TMAR')][reg == 'DK'].sum()) / 1e3, 1))
for lab, c in (("households", cons[0]), ("non-profits", cons[1]), ("government", cons[2])):
    yv = Y[:, ydk & (ycat == c)].sum(axis=1); d = FY[iN][ydk & (ycat == c)].sum()
    print(f"   {lab:12s} spending {yv.sum()/pop*1e6:8.0f} EUR/person | footprint kWh/person: direct {kwh(d):7.0f} + chain {kwh(M0[iN]@yv):7.0f} = {kwh(M0[iN]@yv + d):7.0f} | with capital inside chain {kwh(MK[iN]@yv):7.0f} = {kwh(MK[iN]@yv + d):7.0f} | capital adds {100*(MK[iN]@yv - M0[iN]@yv)/(M0[iN]@yv + d):5.1f} %")
yhh = Y[:, ydk & (ycat == cons[0])].sum(axis=1)
print("\nDanish products: net energy per million EUR, TJ (chain without capital | with capital | ratio) and what Danish households spend, EUR/person")
want = ["Electricity by coal", "Electricity by gas", "Electricity by wind", "Electricity by biomass and waste", "Transmission services of electricity", "Distribution and trade services of electricity", "Steam and hot water supply services",
        "Collected and purified water, distribution services of water", "Health and social work services (85)", "Construction work (45)", "Real estate services (70)", "Food products nec", "Dairy products", "Vegetables, fruit, nuts",
        "Wearing apparel; furs (18)", "Railway transportation services", "Other land transportation services", "Sea and coastal water transportation services", "Post and telecommunication services (64)",
        "Retail  trade services, except of motor vehicles and motorcycles; repair services of personal and household goods (52)", "Motor Gasoline", "Gas/Diesel Oil", "Other waste for treatment: waste water treatment", "Food waste for treatment: waste water treatment"]
out = {}
for wn in want:
    k = np.where((reg == "DK") & (sec == wn))[0]
    if len(k) == 0: print("   not found:", wn); continue
    k = int(k[0]); spend = sum(yhh[(sec == wn)]) / pop * 1e6
    out[wn] = dict(m=float(M0[iN][k]), mK=float(MK[iN][k]), x=float(x[k]), hh_eur=float(spend))
    print(f"   {wn[:52]:52s} {M0[iN][k]:8.2f} | {MK[iN][k]:8.2f} | x{MK[iN][k]/M0[iN][k] if M0[iN][k] else 0:5.2f} | output {x[k]:8.0f} MEUR | households {spend:7.1f}")
json.dump(out, open(O + "capital_products_dk.json", "w")); print(f"total {time.time()-t0:.0f}s")
