"""Hourly firm-supply model for Universal Basic Energy in Denmark.

Question: how much wind, sun and storage carries UBE's Danish energy need through every hour
of 37 weather years (1982-2018), with no unmet load?

Inputs (all CC BY 4.0, in DATA):
  PECD 2021.3 hourly capacity factors, Denmark      doi 10.5281/zenodo.7224854
  When2Heat-PECD heat demand and heat pump COP      doi 10.5281/zenodo.13962246
  PyPSA technology-data (Danish Energy Agency 2030)  used only to choose between designs
Units: GW and GWh nationally, per person where stated. Hydrogen is counted at its lower heating value.
"""
import os
import numpy as np, pandas as pd, numba as nb

DATA = os.environ.get("UBE_FIRM_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache")) + "/"
POP = 5_935_000
YEARS = list(range(1982, 2019))
N = len(YEARS)
H = N * 8760
GRID_LOSS, PIPE_LOSS = 0.0705, 0.20          # model v0.3.2 (Danish Energy Agency 2023 balances)
BUS = 1 / 3                                  # kWh electricity per kWh diesel replaced


def _pecd(name):
    d = pd.read_parquet(DATA + name, filters=[("country", "==", "DK")])
    d = d[d.year.isin(YEARS)].sort_values(["year", "month", "day", "hour"])
    assert len(d) == H
    return d


def _w2h(kind):
    out = []
    for y in YEARS:
        x = pd.read_csv(DATA + f"w2h/{kind}_hour_country_{y}.csv")
        x = x[x.country == "DK"].sort_values("hour")
        assert len(x) == 8760
        out.append(x.value.values)
    return np.array(out, float)


_on = _pecd("PECD-2021.3-country-Onshore-2030.parquet")
MONTH, HOUR = _on.month.values.astype(int), _on.hour.values.astype(int)
DATE = pd.to_datetime(_on[["year", "month", "day"]].astype(int)).values
ON = _on.cf.values.astype(float)
OF = _pecd("PECD-2021.3-country-Offshore-2030.parquet").cf.values.astype(float)
PV = _pecd("PECD-2021.3-country-LFSolarPV-2030.parquet").cf.values.astype(float)
_SH = _w2h("spaceHeat_2020")
COP = _w2h("airSourceRadiator_2030").reshape(-1)
HS = (_SH / _SH[-10:].mean()).reshape(-1) / 8760     # 1.0 a year = mean of 2009-2018, so older cold winters are above 1
_dem = pd.read_parquet(DATA + "PECD-country-demand_national_estimates-2025.parquet", filters=[("country", "==", "DK")])
_DM = _dem.groupby(["month", "hour"]).dem_MW.mean().unstack().values
ES = _DM[MONTH - 1, HOUR - 1]
ES = ES / ES.mean() / 8760                           # month-by-hour shape of Danish electricity use


def case(name, scale=1.0, total=11870.0, heat_el=97.4):
    """Hourly electricity excluding district heat pumps, and hourly heat at the plant (GWh per hour)."""
    if name == "A":                                  # home: heat, hot water, lights and appliances
        el, heat, flat = 420.0, 791.0, 0.0
    else:                                            # everything the basket uses inside Denmark, electrified
        el, heat, flat = 1219.2, 953.3, 1163.8 * BUS + 654.9
    e = (el - heat_el) * ES + heat_el * HS + flat / 8760
    e = e / (1 - GRID_LOSS)
    q = heat / (1 - PIPE_LOSS) * HS
    if name == "C":                                  # upper bound: the whole count, every kWh firm in Denmark
        e = e + (total - e.sum() / N - (q / COP).sum() / N) / 8760
    return e * scale * POP / 1e6, q * scale * POP / 1e6


ETA_B, PIT_LOSS, ETA_EL = 0.96, 0.000078, 0.6217     # one-way battery, pit loss per hour, electrolyser


@nb.njit(cache=True)
def sim(gen, e, q, cop, B, S, Qhp, Pel, etaT, D0, b0, s0, out, rec):
    """Greedy dispatch, no foresight. D = hydrogen missing from a full store. Every hour is served."""
    D, b, s = D0, b0, s0
    Dmax = tur = curt = tsum = elsum = boil = hps = bsum = 0.0
    Pb = B / 4
    for t in range(len(gen)):
        av = gen[t] - e[t]; c = cop[t]; s *= 1 - PIT_LOSS; qn = q[t]
        qh = min(Qhp, av * c, qn + S - s) if av > 0 else 0.0
        if qh < 0: qh = 0.0
        if qh >= qn:
            s += qh - qn
        else:
            need = qn - qh; f = min(s, need); s -= f; need -= f
            if need > 0:
                x = min(Qhp - qh, need); qh += x; need -= x
                if need > 0:
                    boil += need; av -= need         # electric boiler, 1:1
        av -= qh / c; hps += qh / c
        p = h = w = cb = 0.0
        if av >= 0:
            cb = min(av, Pb, (B - b) / ETA_B); b += cb * ETA_B; av -= cb
            h = min(av, Pel, D / ETA_EL); D -= h * ETA_EL; av -= h; elsum += h
            w = av; curt += w
        else:
            x = min(-av, Pb, b * ETA_B); b -= x / ETA_B; av += x; cb = -x; bsum += x
            if av < -1e-12:
                p = -av; tsum += p; D += p / etaT
                if p > tur: tur = p
        if D > Dmax: Dmax = D
        if rec:
            out[t, 0] = D; out[t, 1] = b; out[t, 2] = s; out[t, 3] = p; out[t, 4] = h; out[t, 5] = w; out[t, 6] = qh; out[t, 7] = cb
    return Dmax, tur, curt, tsum, elsum, boil, hps, D, b, s, bsum


def run(cap, e, q, etaT=0.41, rec=False, gen=None, cop=None):
    a, o, v, B, S, Q, P = [float(x) for x in cap]
    gen = a * ON + o * OF + v * PV if gen is None else gen
    cop = COP if cop is None else cop
    dum = np.zeros((1, 8))
    r = sim(gen, e, q, cop, B, S, Q, P, etaT, 0.0, B, S, dum, False)          # pass 1 from full stores
    out = np.zeros((len(gen), 8)) if rec else dum
    r2 = sim(gen, e, q, cop, B, S, Q, P, etaT, r[7], r[8], r[9], out, rec)    # pass 2 starts where pass 1 ended
    n = len(gen) / 8760
    R = dict(H2=r2[0], turbine=r2[1], spill=r2[2] / n, turb_e=r2[3] / n, elz_e=r2[4] / n, boiler=r2[5] / n, hp_e=r2[6] / n,
             bat_e=r2[10] / n, D_start=r[7], D_end=r2[7], gen=gen.sum() / n, load=(e.sum() + (q / cop).sum()) / n)
    if rec: R["out"] = out
    return R


crf = lambda L, r=0.04: r / (1 - (1 + r) ** -L)
K = dict(on=1383.3 * (crf(30) + .012167), of=(2115 + 850 + 30 * 4.51) * (crf(30) + .023185), pv=482.5 * (crf(40) + .024757),
         bE=189.9 * crf(25) + 213.9 / 4 * (crf(10) + .003375), S=1.3356 * (crf(30) + .002354), Q=1143.8 * (crf(25) + .002336),
         P=1886 * (crf(25) + .04), H=2.6741 * crf(100), T41=581.4 * (crf(25) + .0178), T58=1108.7 * (crf(25) + .0335))


def cost(cap, e, q, etaT=0.41, gen=None, cop=None):
    """Million EUR a year (GW x EUR/kW). Only used to choose between designs; it is not an estimate of what UBE costs."""
    r = run(cap, e, q, etaT, gen=gen, cop=cop)
    a, o, v, B, S, Q, P = cap
    c = (a * K["on"] + o * K["of"] + v * K["pv"] + B * K["bE"] + S * K["S"] + Q * K["Q"] + P * K["P"]
         + r["H2"] * K["H"] + r["turbine"] * (K["T41"] if etaT < .5 else K["T58"]))
    return c + 1e3 * max(0.0, r["D_end"] - r["D_start"] - 1e-6)     # hydrogen must refill over the record


def optimise(args):
    """args: tag, (e,q), (max onshore, offshore, solar as multiples of mean load), etaT, over (fixed generation/load or None)"""
    from scipy.optimize import differential_evolution, minimize
    tag, (e, q), ub, eta, over = args
    n = len(e); L = (e.sum() + (q / COP).sum()) / n; qm = q.mean()
    bnd = [(0, max(x, 1e-6) * L) for x in ub] + [(0, 24 * L), (0, 4800 * qm), (0.5 * qm, 5 * qm), (0.05 * L, 5 * L)]
    m = np.array([ON.mean(), OF.mean(), PV.mean()])

    def fix(x):
        x = np.clip(np.array(x, float), 0, None)
        if over is not None:
            x[:3] *= over * L / max((x[:3] * m).sum(), 1e-9)
        return x
    f = lambda x: cost(fix(x), e, q, eta)
    r = differential_evolution(f, bnd, popsize=9, maxiter=90, tol=1e-5, seed=1, polish=False, init="sobol")
    r = minimize(f, r.x, method="Nelder-Mead", options=dict(maxfev=900, xatol=1e-3, fatol=1e-2, adaptive=True))
    x = fix(r.x)
    return tag, x, float(r.fun), run(x, e, q, eta)


def table(res):
    rows = []
    for tag, x, f, R in res:
        rows.append(dict(tag=tag, onshore=x[0], offshore=x[1], solar=x[2], battery_GWh=x[3], pit_GWh=x[4], heatpump_GWth=x[5], electrolyser=x[6],
                         H2_GWh=R["H2"], turbine=R["turbine"], load_TWh=R["load"] / 1e3, gen_TWh=R["gen"] / 1e3, over=R["gen"] / R["load"],
                         spill_TWh=R["spill"] / 1e3, turbine_TWh=R["turb_e"] / 1e3, cost_MEUR=f, EUR_per_kWh=f / R["load"]))
    return pd.DataFrame(rows)
