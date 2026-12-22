"""Rerun the headline numbers of the firm-supply note (NOTE.md) from the public input files.

    UBE_FIRM_DATA=/path/to/inputs python3 reproduce.py

Needs numpy, pandas, pyarrow, numba. Input files are listed in README.md. Takes about 15 seconds.
The tables go to the folder you run it from. "Reference" is the note's lean fleet, "full fleet" its larger fleet.
Every design is a fixed list of sizes, so nothing here depends on an optimiser.
Sizes: onshore GW, offshore GW, solar GW, battery GWh, pit heat store GWh, heat pumps GW of heat, electrolysers GW.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import firmsupply as F

REFERENCE = [5.0, 2.0, 7.0, 5.0, 1500.0, 2.2, 1.5]
FULL = [12.0, 4.8, 16.8, 5.0, 1500.0, 2.2, 0.8]
per = 1e6 / F.POP
e, q = F.case("B")
need = e + q / F.COP
rows = []


def add(name, cap, e=e, q=q, eta=0.41):
    r = F.run(cap, e, q, eta, rec=True)
    o = r["out"]
    a, of, v = cap[:3]
    gen = a * F.ON + of * F.OF + v * F.PV
    # the books must balance in every hour: generation + hydrogen turbine + battery = demand + heat pumps + electrolyser + surplus
    bal = gen + o[:, 3] - o[:, 7] - (e + o[:, 6] / F.COP + o[:, 4] + o[:, 5])
    if r["boiler"] < 1e-9:
        assert abs(bal).max() < 1e-9, name
    refills = r["D_end"] <= r["D_start"] + 1e-6
    rows.append(dict(design=name, need_TWh=r["load"] / 1e3, generation_TWh=r["gen"] / 1e3, ratio=r["gen"] / r["load"],
                     hydrogen_store_GWh=r["H2"], store_kWh_per_person=r["H2"] * per, turbine_GW=r["turbine"],
                     hydrogen_power_TWh=r["turb_e"] / 1e3, share_of_need_pct=100 * r["turb_e"] / r["load"],
                     surplus_TWh=r["spill"] / 1e3, store_refills=refills))
    return r


R = add("reference", REFERENCE)
U = add("full energy share fleet", FULL)
half = lambda c: [*c[:4], 0.0, *c[5:]]
add("reference, no pit heat store", half(REFERENCE))
add("full fleet, no pit heat store", half(FULL))
add("reference, combined cycle turbine 58 %", REFERENCE, eta=0.58)
for k in (0.9, 1.1, 1.2):
    add(f"reference, need x{k}", REFERENCE, e * k, q * k)
    add(f"full fleet, need x{k}", FULL, e * k, q * k)
for tot, tag in ((11196, "low"), (13356, "high")):
    s = tot / 11870
    add(f"full fleet, {tag} end of the count ({tot} kWh)", [x * s for x in FULL[:3]] + FULL[3:])

T = pd.DataFrame(rows)
T.to_csv("results_designs.csv", index=False, float_format="%.4g")
print(T.round(3).to_string())

# windless spells, against the reference fleet, with no storage at all
g = REFERENCE[0] * F.ON + REFERENCE[1] * F.OF + REFERENCE[2] * F.PV
sp = []
for days in (3, 7, 14, 28):
    short = pd.Series(need - g).rolling(24 * days).sum()
    i = int(short.idxmax())
    sp.append(dict(days=days, shortfall_kWh_per_person=short.max() * per, need_kWh_per_person=need[i - 24 * days + 1:i + 1].sum() * per, ends=str(F.DATE[i])[:10]))
S = pd.DataFrame(sp)
S.to_csv("results_spells.csv", index=False, float_format="%.4g")
print(S.round(1).to_string())

# gas turbine in place of hydrogen: fuel per year at 41 %
for nm, r in (("reference", R), ("full fleet", U)):
    y = r["out"][:, 3].reshape(F.N, 8760).sum(1) / 0.41 / 1e3
    print(nm, "gas fuel TWh a year: mean %.2f, highest %.2f in %d" % (y.mean(), y.max(), F.YEARS[int(y.argmax())]))

# plant for 10,000 people: home heat and power only, no hydrogen, shortfall imported
eA, qA = [x * 1e4 / F.POP * 1e3 for x in F.case("A")]
rows = []
for nT in (2, 3):
    for scale, tag in ((1.0, "2030 fleet yield"), (0.251 / F.ON.mean(), "yield measured in 2024")):
        for m3 in (14200, 28400):
            for bat in (2.0, 216.0):
                r = F.run([0, 0, 0, bat, m3 * 0.0581, 5.0, 0.0], eA, qA, gen=nT * 4 * F.ON * scale, rec=True)
                p = r["out"][:, 3]
                w = pd.Series(p).rolling(168).sum()
                y = p.reshape(F.N, 8760).sum(1)
                rows.append(dict(turbines_4MW=nT, yield_=tag, pit_m3=m3, battery_MWh=bat, import_kWh_per_person_year=y.mean() / 10, import_worst_year=y.max() / 10,
                                 import_worst_week_kWh_per_person=w.max() / 10, week_ends=str(F.DATE[int(w.idxmax())])[:10], imported_pct=100 * y.mean() / r["load"]))
P = pd.DataFrame(rows)
P.to_csv("results_settlement.csv", index=False, float_format="%.4g")
print(P.round(1).to_string())

# The country-wide wind series is smoother than one site. Rough single-site version: keep the order of the hours,
# but give them the spread of one turbine (Weibull k = 2 wind, cubic power curve from 3 to 12 m/s, cut-out 25 m/s).
def single_site(mean_cf):
    u = (F.ON.argsort().argsort() + 0.5) / len(F.ON)
    def cf(A):
        v = A * np.sqrt(-np.log(1 - u))
        return np.where(v > 25, 1.0, np.clip((v**3 - 27) / (1728 - 27), 0, 1))     # the few hours above cut-out kept at full power: they are the windiest, never the short ones
    lo, hi = 4.0, 20.0
    for _ in range(60):
        A = (lo + hi) / 2
        lo, hi = (A, hi) if cf(A).mean() < mean_cf else (lo, A)
    return cf(A)

rows = []
for mean in (F.ON.mean(), 0.251):
    c = single_site(mean)
    for nT in (2, 3):
        for m3 in (14200, 28400):
            for bat in (2.0, 216.0):
                r = F.run([0, 0, 0, bat, m3 * 0.0581, 5.0, 0.0], eA, qA, gen=nT * 4 * c, rec=True)
                p = r["out"][:, 3]
                w = pd.Series(p).rolling(168).sum()
                y = p.reshape(F.N, 8760).sum(1)
                rows.append(dict(mean_yield=mean, turbines_4MW=nT, pit_m3=m3, battery_MWh=bat, import_kWh_per_person_year=y.mean() / 10, import_worst_year=y.max() / 10,
                                 import_worst_week_kWh_per_person=w.max() / 10, week_ends=str(F.DATE[int(w.idxmax())])[:10], years_with_import=int((y > 1).sum()),
                                 hours_at_zero_pct=100 * (c <= 0).mean()))
Q = pd.DataFrame(rows)
Q.to_csv("results_settlement_single_site.csv", index=False, float_format="%.4g")
print(Q.round(2).to_string())

# How large a battery removes the hydrogen store altogether?
def battery_only(cap, e, q):
    lo, hi = 0.0, 20000.0
    f = lambda b: F.run([*cap[:3], b, *cap[4:6], 0.0], e, q)["turb_e"] < 1e-6
    if not f(hi):
        return np.nan
    while hi - lo > 0.1:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if f(m) else (m, hi)
    return hi
for nm, cap in (("reference", REFERENCE), ("full fleet", FULL)):
    b = battery_only(cap, e, q)
    print(nm, "battery alone, no hydrogen: %.0f GWh = %.0f kWh per person" % (b, b * per))
for nm, cap in (("reference", REFERENCE), ("full fleet", FULL)):
    b = 21.6 / per
    r = F.run([*cap[:3], b, *cap[4:]], e, q)
    print(nm, "with 21.6 kWh of battery per person (%.0f GWh): hydrogen store %.0f GWh, hydrogen power %.3f TWh a year" % (b, r["H2"], r["turb_e"] / 1e3))
for tot in (11196, 13356):
    b = battery_only([x * tot / 11870 for x in FULL[:3]] + FULL[3:], e, q)
    print("full fleet at %d kWh a person: battery alone %.0f GWh = %.1f kWh per person" % (tot, b, b * per))
for k in (0.251 / F.ON.mean(),):
    b_ = FULL[0] * F.ON * k + FULL[1] * F.OF * 0.419 / F.OF.mean() + FULL[2] * F.PV * 0.113 / F.PV.mean()
    for nm, need_k in (("yields of 2024", 1.0),):
        lo, hi = 0.0, 5000.0
        while hi - lo > 0.1:
            m = (lo + hi) / 2
            ok = F.run([0, 0, 0, m, 1500, 2.2, 0], e, q, gen=b_)["turb_e"] < 1e-6
            lo, hi = (lo, m) if ok else (m, hi)
        print("full fleet, %s: battery alone %.1f kWh per person" % (nm, hi * per))
