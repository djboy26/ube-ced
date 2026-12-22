"""Second program for the firm-supply study (windless weeks), 22 December 2026.

    UBE_FIRM_DATA=/path/to/inputs python3 independent_check.py

Written by a separate AI session that checked the study, not by the one that made it. The hourly dispatch below was written
afresh; only the input arrays and the demand formula come from firmsupply.py (same folder). Inputs: see README.md. Two parts are skipped if their
files are missing: the second weather dataset (Zenodo 3253876 and 2613651, Danish column, the same three files as stress_test.py)
and the measured test (DATA/eds/measured.csv, capacity.csv, w2h.csv).
Prints, for each test, the hydrogen store and the battery-only size (kWh per person) that leave 0 unserved hours.
"""
import contextlib, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd, numba as nb
import firmsupply as F

POP, per, D = F.POP, 1e6 / F.POP, F.DATA
LEAN = [5.0, 2.0, 7.0, 5.0, 1500.0, 2.2, 1.5]      # land, sea, sun GW; battery, pit GWh; heat pump GW; electrolyser GW
FULL = [12.0, 4.8, 16.8, 5.0, 1500.0, 2.2, 0.8]


@nb.njit(cache=False)
def mine(gen, el, heat, cop, B, Bp, S, HP, EL, H2cap, b0, s0, h0, eb, loss, eel, et):
    b, s, h, uns = b0, s0, h0, 0.0
    for t in range(gen.size):
        s *= 1 - loss
        x = gen[t] - el[t]; c = cop[t]; hd = heat[t]; q = 0.0
        if x > 0: q = min(HP, x * c, hd + S - s)             # surplus power makes heat for now and for the pit
        x -= q / c
        if q >= hd: s += q - hd
        else:
            r = hd - q; u = min(s, r); s -= u; r -= u        # then the pit, then the heat pump, then resistance heat
            z = min(HP - q, r); x -= z / c; r -= z; x -= r
        if x >= 0:
            y = min(x, Bp, (B - b) / eb); b += y * eb; x -= y
            y = min(x, EL, (H2cap - h) / eel); h += y * eel
        else:
            y = min(-x, Bp, b * eb); b -= y / eb; x += y
            if x < 0:
                y = min(-x, h * et); h -= y / et; x += y
                if x < -1e-9: uns -= x
    return uns, b, s, h


def unserved(cap, el, heat, cop, gen, H2, eb=0.96, loss=7.8e-5, eel=0.6217, et=0.41):
    B, S, HP, EL = cap[3:]
    a = (B, B / 4, S, HP, EL, H2)
    r = mine(gen, el, heat, cop, *a, B, S, H2, eb, loss, eel, et)          # second pass starts from the first one's end state
    return mine(gen, el, heat, cop, *a, r[1], r[2], r[3], eb, loss, eel, et)[0]


def smallest(f, hi=60000.0, tol=0.05):
    lo = 0.0
    if f(hi) > 1e-6: return np.nan
    while hi - lo > tol:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if f(m) <= 1e-6 else (m, hi)
    return hi


def demand(ES=F.ES, HS=F.HS, el=1219.2, hp=97.4, heat=953.3, tr=1163.8 / 3, ind=654.9):
    return ((el - hp) * ES + hp * HS + (tr + ind) / 8760) / (1 - F.GRID_LOSS) * POP / 1e6, heat / (1 - F.PIPE_LOSS) * HS * POP / 1e6


def show(label, fleet=FULL, k=1.0, wind=(F.ON, F.OF, F.PV), cop=F.COP, d=None, scale=1.0, cut=1.0, **kw):
    e, q = d if d is not None else demand()
    n = len(wind[0]); e, q, cop = k * e[:n], k * q[:n], cop[:n]
    c = [scale * x for x in fleet[:3]] + fleet[3:]
    g = cut * (c[0] * wind[0] + c[1] * wind[1] + c[2] * wind[2])
    h = smallest(lambda H: unserved(c, e, q, cop, g, H, **kw))
    b = smallest(lambda B: unserved(c[:3] + [B] + c[4:6] + [0.0], e, q, cop, g, 0.0, **kw))
    print("%-58s hydrogen %6.1f   battery only %6.1f" % (label, h * per, b * per), flush=True)
    return h, b


print("kWh a person; 0 unserved hours in every row")
h, _ = show("lean fleet, base", LEAN); print("   = %.1f GWh hydrogen (author 1683.399)" % h)
h, _ = show("FULL FLEET, base"); print("   = %.1f GWh hydrogen (author 523.523)" % h)
for k in (0.9, 1.1, 1.2): show("need x%.1f" % k, k=k)
for t in (11196, 13356):
    show("count %d, fleet scaled, need kept (author's way)" % t, scale=t / 11870)
    show("count %d, fleet and need scaled" % t, scale=t / 11870, k=t / 11870)
y24 = (F.ON * .251 / F.ON.mean(), F.OF * .419 / F.OF.mean(), F.PV * .113 / F.PV.mean())
for k in (1.0, 1.1, 1.2): show("2024 yields, need x%.1f" % k, wind=y24, k=k)
show("10 % of the fleet always out", cut=0.9)
show("no pit heat stores", FULL[:4] + [0.0] + FULL[5:])
show("heat pump efficiency x0.8", cop=F.COP * .8)
show("battery 0.92 each way", eb=.92)
show("pit loses heat four times as fast", loss=4 * 7.8e-5)
show("vehicles need 45 % of the diesel energy, not 33 %", d=demand(tr=1163.8 * .45))
show("Danish industry and shop fuel x1.5", d=demand(ind=654.9 * 1.5))
if os.path.exists(D + "pv_optimal.csv"):
    V = []
    for k in ("onshore_wind_1979-2017", "offshore_wind_1979-2017", "pv_optimal"):
        x = pd.read_csv(D + k + ".csv", sep=";", usecols=["utc_time", "DNK"]); t = pd.to_datetime(x.utc_time).dt.tz_localize(None)
        V.append(x.DNK.values[((t.dt.year >= 1982) & ~((t.dt.month == 2) & (t.dt.day == 29))).values].astype(float))
    for k in (1.0, 1.1): show("second weather dataset, own yields, need x%.1f" % k, wind=V, k=k)

g = FULL[0] * F.ON + FULL[1] * F.OF + FULL[2] * F.PV; e, q = demand(); need = e + q / F.COP
w = pd.Series(need - g).rolling(168).sum().max() * per
print("\nworst 7 days, full fleet: net shortfall %.1f kWh a person (the note's 43 leaves out the hours with surplus)" % w)
prim = 1219.2 * 1.512 + 953.3 * 1.2297 + (1163.8 + 654.9) * 1.1252
print("primary energy used inside Denmark %.0f, so abroad %.0f kWh a person = %.1f TWh" % (prim, 11870 - prim, (11870 - prim) * POP / 1e9))
g24 = FULL[0] * .251 + FULL[1] * .419 + FULL[2] * .113
print("full fleet makes %.0f kWh a person at the model's 2030 yields, %.0f at 2024 yields" % (g.sum() / F.N * per, g24 * 8760 * per))

if os.path.exists(D + "eds/measured.csv"):
    ns = {"__file__": os.path.join(HERE, "measured_test.py"), "__name__": "measured"}
    with contextlib.redirect_stdout(io.StringIO()):                      # the author's loader only: yields and heat()
        exec(open(ns["__file__"]).read().split("\nmo, hr = ")[0], ns)
    m = ns["m"]; s = F._DM[m.index.month - 1, m.index.hour]; s = s / s.mean() / 8760
    Y = (ns["ON"], ns["OF"], ns["PV"])
    print("\nmeasured output, 2016 to 11 December 2026; %.0f %% of the hours have borrowed heat" % (100 * (m.index.year >= 2023).mean()))
    R = []
    for year in F.YEARS:
        hs, cop = ns["heat"](year)
        with contextlib.redirect_stdout(io.StringIO()): R.append(show("", wind=Y, cop=cop, d=demand(s, hs)))
    R = np.array(R) * per
    print("each of the 37 heat years in turn for 2023 to 2026: hydrogen %.1f to %.1f, battery only %.1f to %.1f" % (*R[:, 0][[R[:, 0].argmin(), R[:, 0].argmax()]], R[:, 1].min(), R[:, 1].max()))
    hs, cop = ns["heat"](2010)
    for k in (1.1, 1.2, 1.3): show("measured, cold heat year 2010, need x%.1f" % k, wind=Y, cop=cop, d=demand(s, hs), k=k)
    a = pd.Series(FULL[0] * Y[0] + FULL[1] * Y[1] + FULL[2] * Y[2], index=m.index).loc[:"2025"].groupby(lambda t: t.year).sum() * per
    print("full fleet's yearly output at measured yields, kWh a person: " + ", ".join("%d %.0f" % i for i in a.items()) + "; mean %.0f" % a.mean())
