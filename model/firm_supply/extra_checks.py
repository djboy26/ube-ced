"""Numbers in NOTE.md that the other scripts do not cover, from the 37 modelled years.

    UBE_FIRM_DATA=/path/to/inputs python3 extra_checks.py            winters, single years, neighbours, perfect foresight
    UBE_FIRM_DATA=/path/to/inputs python3 extra_checks.py optimise   the optimiser's designs behind the grey line of Figure 1

The tables go to the folder you run it from. Needs scipy besides the packages of reproduce.py.
"""
import multiprocessing as mp, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import scipy.sparse as sp
from scipy.optimize import linprog
import firmsupply as F

LEAN = [5.0, 2.0, 7.0, 5.0, 1500.0, 2.2, 1.5]
FULL = [12.0, 4.8, 16.8, 5.0, 1500.0, 2.2, 0.8]
e, q = F.case("B")
T = pd.DatetimeIndex(F.DATE)
fleet = lambda c: c[0] * F.ON + c[1] * F.OF + c[2] * F.PV


def winters():
    """largest hydrogen draw in each winter, July to June, GWh"""
    W = pd.DataFrame({"winter": T.year - (T.month < 7), "reference": F.run(LEAN, e, q, rec=True)["out"][:, 0],
                      "ube_fleet": F.run(FULL, e, q, rec=True)["out"][:, 0]}).groupby("winter").max().loc[1982:2017]
    W.to_csv("results_winters_GWh.csv", float_format="%.4g")
    print("winters: lean fleet's largest draw %.0f GWh in %d, larger fleet's %.0f GWh in %d" % (W.reference.max(), W.reference.idxmax(), W.ube_fleet.max(), W.ube_fleet.idxmax()))


def single_years():
    """the lean fleet's store, sized on one weather year at a time"""
    whole = F.run(LEAN, e, q)["H2"]; g = fleet(LEAN); h = []
    for i in range(F.N):
        s = slice(i * 8760, (i + 1) * 8760)
        h.append(F.run(LEAN, e[s], q[s], gen=g[s], cop=F.COP[s])["H2"])
    print("single years: store below half of %.0f GWh in %d of %d years" % (whole, (np.array(h) < whole / 2).sum(), F.N))


def neighbours():
    """wind on land in the lean fleet's worst seven days, as a percentage of each country's own average"""
    c = ["DK", "DE", "NL", "UK", "NO", "SE", "PL", "FR"]
    w = pd.read_parquet(F.DATA + "PECD-2021.3-country-Onshore-2030.parquet", filters=[("country", "in", c)])
    w = w[w.year.isin(F.YEARS)].sort_values(["country", "year", "month", "day", "hour"])
    j = int(pd.Series(e + q / F.COP - fleet(LEAN)).clip(lower=0).rolling(168).sum().idxmax())
    r = {k: x.cf.values[j - 167:j + 1].mean() / x.cf.values.mean() for k, x in w.groupby("country")}
    print("worst seven days end %s; wind on land against own average: %s" % (T[j].date(), ", ".join("%s %.0f %%" % (k, 100 * r[k]) for k in c)))


def foresight(cap, a, z):
    """smallest hydrogen store with perfect foresight over one window (linear programme), beside the rule-based one; both start full"""
    s = slice(a, z); g, ee, qq, c = fleet(cap)[s], e[s], q[s], F.COP[s]
    B, S, Q, P = cap[3:]; n = len(g); k = 1 - F.PIT_LOSS
    I = sp.identity(n, format="csr"); Z = sp.csr_matrix((n, n)); z1 = sp.csr_matrix((n, 1)); lag = sp.diags([1.0], [-1], shape=(n, n), format="csr")
    # unknowns, n each: pump heat, boiler, pit level, battery charge, discharge, level, electrolyser, turbine, hydrogen missing; last: the store
    power = sp.hstack([sp.diags(1 / c), I, Z, I, -I, Z, I, -I, Z, z1])                       # use <= generation - demand
    heat = sp.hstack([-I, -I, I - k * lag, Z, Z, Z, Z, Z, Z, z1]); fh = -qq.copy(); fh[0] += k * S
    size = sp.hstack([Z] * 8 + [I, -np.ones((n, 1))])
    batt = sp.hstack([Z, Z, Z, -F.ETA_B * I, I / F.ETA_B, I - lag, Z, Z, Z, z1]); fb = np.zeros(n); fb[0] = B
    hyd = sp.hstack([Z, Z, Z, Z, Z, Z, F.ETA_EL * I, -I / 0.41, I - lag, z1])
    bounds = [(0, Q)] * n + [(0, None)] * n + [(0, S)] * n + [(0, B / 4)] * (2 * n) + [(0, B)] * n + [(0, P)] * n + [(0, None)] * (2 * n + 1)
    goal = np.zeros(9 * n + 1); goal[-1] = 1
    r = linprog(goal, A_ub=sp.vstack([power, heat, size]).tocsr(), b_ub=np.r_[g - ee, fh, np.zeros(n)], A_eq=sp.vstack([batt, hyd]).tocsr(),
                b_eq=np.r_[fb, np.zeros(n)], bounds=bounds, method="highs-ipm")
    rule = F.sim(g, ee, qq, c, B, S, Q, P, 0.41, 0.0, B, S, np.zeros((1, 8)), False)[0]
    assert r.status == 0, r.message
    return r.fun, rule


def job(x):
    nm, cap, y = x
    a = int(np.flatnonzero((T.year == y) & (T.month == 11))[0]); z = int(np.flatnonzero((T.year == y + 1) & (T.month == 4))[0])
    return (nm, y, *foresight(cap, a, z))


def optimise():
    lim = dict(all=(8, 4, 10), onpv=(10, 0, 12), ofpv=(0, 6, 12))
    jobs = [(f"{c}|{m}|{x}", F.case(c), lim[m], x, None) for c in "BAC" for m, x in (("all", .41), ("onpv", .41), ("ofpv", .41), ("all", .58))]
    jobs += [(f"B over {o}", F.case("B"), lim["all"], .41, o) for o in (4.173, 1.15, 1.3, 1.5, 1.75, 2.0, 2.5, 3.0)]
    jobs += [(f"C over {o}", F.case("C"), lim["all"], .41, o) for o in (1.3, 1.5, 2.0, 2.5, 3.0)]
    with mp.get_context("fork").Pool() as p:
        t = F.table(p.map(F.optimise, jobs, chunksize=1))
    t = t[["tag", "over", "H2_GWh", "turbine", "onshore", "offshore", "solar", "battery_GWh", "pit_GWh", "heatpump_GWth", "electrolyser"]]
    t.to_csv("results_optimised_designs.csv", index=False, float_format="%.4g"); print(t.round(3).to_string())


if __name__ == "__main__":
    F.run(LEAN, e, q)                                   # compile before the workers start
    t0 = time.time()
    if sys.argv[1:] == ["optimise"]:
        optimise()
    else:
        winters(); single_years(); neighbours()
        with mp.get_context("fork").Pool(min(6, os.cpu_count())) as p:
            for nm, y, best, rule in p.imap(job, [(nm, c, y) for nm, c in (("lean", LEAN), ("larger", FULL)) for y in (2008, 1996, 1995)]):
                print("perfect foresight, %s fleet, winter %d: %.0f GWh against %.0f, %.0f %% less" % (nm, y, best, rule, 100 * (1 - best / rule)), flush=True)
    print("%.0f seconds" % (time.time() - t0))
