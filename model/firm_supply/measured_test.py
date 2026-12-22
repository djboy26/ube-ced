"""Test the two firm-supply fleets on measured Danish wind and sun, January 2016 to 11 December 2026.

    UBE_FIRM_DATA=/path/to/inputs python3 measured_test.py

Inputs in DATA/eds/: measured.csv and capacity.csv (Energinet, Energi Data Service: ProductionConsumptionSettlement and
CapacityPerMunicipality, summed over Denmark by fetch_measured.py), w2h.csv (Open Power System Data, When2Heat 2023-07-27).
Hourly yield = measured output / capacity registered that month. Heat demand after 2022 is not published there, so
those years repeat 2010 (the coldest, 18 % above normal) or 2012 (4 % above normal).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import firmsupply as F

D = F.DATA + "eds/"
m = pd.read_csv(D + "measured.csv", index_col=0, parse_dates=True).loc["2016":]
c = pd.read_csv(D + "capacity.csv", index_col=0, parse_dates=True)
c = c.reindex(m.index, method="ffill")
ON, OF, PV = (m.on / c.OnshoreWindCapacity).values, (m.of / c.OffshoreWindCapacity).values, (m.pv / c.SolarPowerCapacity).values
y = m.index.year
print("measured yield by year\n", pd.DataFrame(dict(on=ON, of=OF, pv=PV), index=m.index).groupby(y).mean().round(3).T.to_string())

cols = dict(DK_COP_ASHP_radiator="cop", DK_heat_profile_space_SFH="sfh", DK_heat_profile_space_MFH="mfh", DK_heat_profile_space_COM="com")
h = pd.read_csv(D + "w2h.csv", sep=";", decimal=",", usecols=["utc_timestamp", *cols], low_memory=False).rename(columns=cols)
h.index = pd.to_datetime(h.utc_timestamp).dt.tz_localize(None)
h = h.drop(columns="utc_timestamp").apply(pd.to_numeric, errors="coerce").loc["2016":"2022"]
h = h[~h.index.duplicated()]
full = pd.date_range("2016-01-01", "2022-12-31 23:00", freq="h")
print("hours filled by interpolation in the heat file:", len(full.difference(h.index)) + int(h.sfh.isna().sum()))
h = h.reindex(full).interpolate().bfill()
# profiles are given per TWh of a normal year; mix of house types as in When2Heat's Danish total is not in the file after 2015, so single-family homes are used
p = h.sfh / h.sfh.groupby(h.index.year).transform("sum")                    # each year sums to 1, so the model's own yearly heat is kept
pecd = pd.DataFrame(dict(hs=F.HS, cop=F.COP), index=pd.to_datetime(F.DATE) + pd.to_timedelta(F.HOUR - 1, unit="h"))
a, b = pecd.loc["2016":"2018"], h.loc["2016":"2018"]
j = a.index.intersection(b.index)
kcop = (a.cop[j].mean() / b.cop[j].mean())
print("heat profile, 2016-2018, the two sources: daily correlation %.3f; COP scaled by %.3f" % (a.hs[j].resample("D").sum().corr(p[j].resample("D").sum()), kcop))


def heat(cold):
    """2016-2018 as in the main run, 2019-2022 Open Power System Data, later years a repeat of the year named"""
    hs, cop = [], []
    for t in m.index:
        if t.month == 2 and t.day == 29:
            t = t.replace(day=28)
        if t.year <= 2018:
            hs.append(pecd.hs[t]); cop.append(pecd.cop[t])
        elif t.year <= 2022:
            hs.append(p[t]); cop.append(h.cop[t] * kcop)
        else:
            t = t.replace(year=cold)
            hs.append(pecd.hs[t]); cop.append(pecd.cop[t])
    hs, cop = np.array(hs), np.array(cop)
    assert np.isfinite(hs).all() and np.isfinite(cop).all()
    return hs, cop


mo, hr = m.index.month.values, m.index.hour.values
ES = F._DM[mo - 1, hr]
ES = ES / ES.mean() / 8760
per = 1e6 / F.POP
REFERENCE = [5.0, 2.0, 7.0, 5.0, 1500.0, 2.2, 1.5]
FULL = [12.0, 4.8, 16.8, 5.0, 1500.0, 2.2, 0.8]
nyears = len(m) / 8760


def events(D_, k=4):
    """largest drawdowns, one per winter (July to June)"""
    w = np.where(mo < 7, y - 1, y)
    s = pd.DataFrame(dict(w=w, D=D_, t=m.index))
    i = s.groupby("w").D.idxmax()
    e = s.loc[i].sort_values("D", ascending=False).head(k)
    return "; ".join("%d/%02d %.0f GWh on %s" % (a, (a + 1) % 100, d, t.date()) for a, d, t in zip(e.w, e.D, e.t))


for cold in (2010, 2012):
    HS, COP = heat(cold)
    e = ((1219.2 - 97.4) * ES + 97.4 * HS + (1163.8 / 3 + 654.9) / 8760) / (1 - F.GRID_LOSS) * F.POP / 1e6
    q = 953.3 / (1 - F.PIPE_LOSS) * HS * F.POP / 1e6
    need = e + q / COP
    print("\n=== heat after 2022 taken from", cold, "; need TWh a year %.2f" % (need.sum() / nyears / 1e3))
    for nm, cap in (("lean", REFERENCE), ("full energy share", FULL)):
        g = cap[0] * ON + cap[1] * OF + cap[2] * PV
        r = F.run(cap, e, q, rec=True, gen=g, cop=COP)
        def ok(b):
            return F.run([0, 0, 0, b, 1500, 2.2, 0], e, q, gen=g, cop=COP)["turb_e"] < 1e-6
        lo, hi = 0.0, 20000.0
        while hi - lo > 0.1:
            x = (lo + hi) / 2
            lo, hi = (lo, x) if ok(x) else (x, hi)
        short = pd.Series(need - g, index=m.index).rolling(168).sum()
        print("%s: generation/need %.2f, hydrogen store %.0f GWh (%.0f kWh a person), refills %s, need met from hydrogen %.1f %%, turbine %.2f GW" % (
            nm, r["gen"] / r["load"], r["H2"], r["H2"] * per, r["D_end"] <= r["D_start"] + 1e-6, 100 * r["turb_e"] / r["load"], r["turbine"]))
        print("   battery alone %.0f kWh a person; worst 7 days short %.1f kWh a person, week to %s" % (hi * per, short.max() * per, short.idxmax().date()))
        print("   ", events(r["out"][:, 0], 5))

# how the model's weather series compares with what was measured, 2016 to 2018
k = slice(F.YEARS.index(2016) * 8760, F.H)
md = pd.DataFrame(dict(on=ON, of=OF, pv=PV), index=m.index).loc["2016":"2018"]
md = md[~((md.index.month == 2) & (md.index.day == 29))]
for nm, a in (("onshore", F.ON), ("offshore", F.OF), ("solar", F.PV)):
    b = md[{"onshore": "on", "offshore": "of", "solar": "pv"}[nm]].values
    a = a[k]
    print("%s 2016-2018: model yield %.3f, measured %.3f, daily correlation %.3f" % (nm, a.mean(), b.mean(), np.corrcoef(a.reshape(-1, 24).mean(1), b.reshape(-1, 24).mean(1))[0, 1]))
