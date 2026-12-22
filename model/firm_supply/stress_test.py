"""Stress tests behind the ranges in the firm-supply note (NOTE.md): both fleets, hydrogen store and battery-only size side by side.

    UBE_FIRM_DATA=/path/to/inputs python3 stress_test.py

Besides the inputs of reproduce.py it needs the second weather dataset (Victoria and Andresen, Zenodo 3253876 and 2613651):
onshore_wind_1979-2017.csv, offshore_wind_1979-2017.csv, pv_optimal.csv, and demand_inputs_v0.3.2.json (made by demand_inputs.py, kept in this folder).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import firmsupply as F

LEAN = [5.0, 2.0, 7.0, 5.0, 1500.0, 2.2, 1.5]
FULL = [12.0, 4.8, 16.8, 5.0, 1500.0, 2.2, 0.8]
per = 1e6 / F.POP
e, q = F.case("B")
W30 = (F.ON, F.OF, F.PV)


def size(cap, wind=W30, k=1.0, scale=1.0, cut=1.0, e=e, q=q):
    """hydrogen store and battery-only size, kWh a person, with no unserved hour; None if the store never refills"""
    n = len(wind[0]); ee, qq, cop = k * e[:n], k * q[:n], F.COP[:n]
    g = cut * scale * sum(c * w for c, w in zip(cap[:3], wind))
    r = F.run(cap, ee, qq, gen=g, cop=cop)
    ok = lambda b: F.run([0, 0, 0, b, *cap[4:6], 0], ee, qq, gen=g, cop=cop)["turb_e"] < 1e-6
    lo, hi = 0.0, 60000.0
    if not ok(hi): hi = np.nan
    else:
        while hi - lo > 0.1:
            m = (lo + hi) / 2
            lo, hi = (lo, m) if ok(m) else (m, hi)
    return r["H2"] * per if r["D_end"] <= r["D_start"] + 1e-6 else np.nan, hi * per


Y24 = tuple(w * y / w.mean() for w, y in zip(W30, (.251, .419, .113)))
V = []
for f in ("onshore_wind_1979-2017.csv", "offshore_wind_1979-2017.csv", "pv_optimal.csv"):
    s = pd.read_csv(F.DATA + f, sep=";", usecols=["utc_time", "DNK"], parse_dates=["utc_time"]).set_index("utc_time").DNK
    V.append(s[(s.index.year >= 1982) & ~((s.index.month == 2) & (s.index.day == 29))].values.astype(float))
fuel = 0.5 * 654.9 / (1 - F.GRID_LOSS) * F.POP / 1e6 / 8760
nopit = lambda c: [*c[:4], 0.0, *c[5:]]
tests = [("Base", {}), ("Need 10 % lower", dict(k=.9)), ("Need 10 % higher", dict(k=1.1)), ("Need 20 % higher", dict(k=1.2)),
         ("Count 11,196, fleet and need scaled", dict(k=11196 / 11870, scale=11196 / 11870)), ("Count 13,356, fleet and need scaled", dict(k=13356 / 11870, scale=13356 / 11870)),
         ("No pit heat stores", "nopit"), ("Yields measured in 2024", dict(wind=Y24)), ("2024 yields, need 10 % higher", dict(wind=Y24, k=1.1)),
         ("Second weather dataset, its own yields", dict(wind=V)), ("Second dataset, need 10 % higher", dict(wind=V, k=1.1)),
         ("10 % of the fleet always out", dict(cut=.9)), ("Danish industry fuel 50 % higher", dict(e=e + fuel))]
rows = []
for nm, kw in tests:
    row = dict(test=nm)
    for tag, cap in (("lean", LEAN), ("full", FULL)):
        h, b = size(nopit(cap)) if kw == "nopit" else size(cap, **kw)
        row.update({tag + "_hydrogen_kWh": h, tag + "_hydrogen_TWh": h / per / 1e3, tag + "_battery_kWh": b})
    rows.append(row)
T = pd.DataFrame(rows); T.to_csv("results_stress.csv", index=False, float_format="%.4g"); print(T.round(2).to_string())

need = e + q / F.COP; g = sum(c * w for c, w in zip(FULL[:3], W30))
x = pd.Series(need - g)
print("larger fleet, worst 7 modelled days: net of surplus hours %.1f, shortfall hours only %.1f kWh a person" % (x.rolling(168).sum().max() * per, x.clip(lower=0).rolling(168).sum().max() * per))

# energy used inside Denmark today, in the count's own terms (primary), and what is left abroad
d = json.load(open(os.path.join(HERE, "demand_inputs_v0.3.2.json")))
parts = dict(electricity=d["fE"] * 1.5120, district_heat=d["fH"] * 1.2297, vehicle_fuel=1309.5, industry_fuel=d["fF"] * 1.10)
ins = sum(parts.values()); ab = d["total"] - ins
r = F.run(FULL, e, q, rec=True)
loss = (r["gen"] - r["load"] - r["spill"]) * per
hourly = r["load"] * per
print("inside Denmark, primary:", {k: round(v, 1) for k, v in parts.items()}, "sum %.0f; abroad %.0f kWh a person = %.1f TWh" % (ins, ab, ab * F.POP / 1e9))
print("hourly need %.0f + storage losses %.0f + abroad %.0f = %.0f; fleet makes %.0f at 2030 yields" % (hourly, loss, ab, hourly + loss + ab, r["gen"] * per))
m = pd.read_csv(F.DATA + "eds/measured.csv", index_col=0, parse_dates=True).loc["2016":"2025"]
c = pd.read_csv(F.DATA + "eds/capacity.csv", index_col=0, parse_dates=True); last = c.iloc[-1] / 1e3; when = c.index[-1].date(); c = c.reindex(m.index, method="ffill")
a = (FULL[0] * m.on / c.OnshoreWindCapacity + FULL[1] * m.of / c.OffshoreWindCapacity + FULL[2] * m.pv / c.SolarPowerCapacity).groupby(m.index.year).sum() * per
print("fleet output at measured yields:", a.round(0).astype(int).to_dict(), "mean %.0f; enlargement for 11,870: x%.3f" % (a.mean(), 11870 / a.mean()))
on, of, pv = last.OnshoreWindCapacity, last.OffshoreWindCapacity, last.SolarPowerCapacity
print("registered %s: wind %.2f GW, sun %.2f GW; larger fleet is %.2f x wind, %.2f x wind and sun" % (when, on + of, pv, 16.8 / (on + of), 33.6 / (on + of + pv)))

# where the surplus can go: rest of Denmark (38.1 TWh in 2024 less UBE's own direct electricity), then 9.232 GW of cables
w = r["out"][:, 5]; rest = (38.1e3 - 1219.2 * F.POP / 1e6) * F.ES; CAB = 1.632 + .715 + 2.5 + .7 + 1.4 + 1.7 + .585
def unsold(old):
    home = np.maximum(rest - old, 0); oldx = np.minimum(np.maximum(old - rest, 0), CAB)      # today's fleet is served first
    left = np.maximum(w - home, 0); return np.maximum(left - (CAB - oldx), 0).sum() / F.N / 1e3
print("surplus %.1f TWh a year; unsold with no other fleet %.1f, with today's registered fleet running %.1f at its 2024 yields, %.1f at 2030 yields"
      % (w.sum() / F.N / 1e3, unsold(0 * w), unsold(on * Y24[0] + of * Y24[1] + pv * Y24[2]), unsold(on * F.ON + of * F.OF + pv * F.PV)))
print("pit stores: %.0f GWh = %.1f million m3 = %.0f of 200,000 m3" % (FULL[4], FULL[4] / 58.1 * 1.0, FULL[4] * 1e6 / 58.1 / 2e5))
