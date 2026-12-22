"""Where the two travel lines come from: TR_01L (1,163.8 kWh of liquid fuel) and TR_01E (136.7 kWh of electricity) a person a year.

The project's working paper for them ("Supply Chain Traces", sections 2 and 4) is not in this repository, so the lines could be read but not traced
(reviewer point R5-Mo4, 22 Dec 2026). This file rebuilds them. It is a RECONSTRUCTION from the stored results, not the working paper itself:
the working paper left two traced baskets, the floor's split (80 % public transport, 15 % car, 5 % cycling) and the Danish split
(81 % car, 10 % bus, 9 % rail), each with a fuel and an electricity figure (parameters_denmark_v5.json, modal_split). With the traffic
figures below, these four numbers fix the four unknown intensities exactly; the results are then held against outside figures.

Delivered energy, kWh. Usage: python3 -I transport_trace.py
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); V5 = os.path.join(HERE, "..", "..", "wave4", "ube_model_v5", "parameters_denmark_v5.json")
BUS_MPKM, RAIL_MPKM = 7826.0, 6657.0        # Statistics Denmark PKM1, 2023, million passenger-km
BUS_OCC, CAR_OCC = 11.1, 1.49               # passengers per vehicle-km: PKM1 over VEJ23, 2023 (lca_recipes.py uses the same two)
EBUS = 0.062                                # electric share of the bus fleet, Statistics Denmark BIL12, 2023
RAIL_KWH, RAIL_EL = 0.15, 0.40              # kWh per passenger-km of rail and its electric share (note on line TR_01E, basket_denmark_v5.csv)
PUBLIC = BUS_MPKM / (BUS_MPKM + RAIL_MPKM)
FLOOR = dict(car=750.0, bus=4000.0 * PUBLIC, rail=4000.0 * (1.0 - PUBLIC))       # 250 km more by bicycle
DANES = dict(car=4050.0, bus=500.0, rail=450.0)


def traced():
    v = json.load(open(V5))["modal_split"]["variants"]
    g = lambda k: (v[k]["propulsion_liquid_kWh"], v[k]["propulsion_electric_kWh"])
    return dict(floor=g("dls_public_transport"), danes=g("danish_actual"))


def intensities():
    """Four equations, four unknowns: kWh of fuel per diesel-bus-km and per car-km, kWh of electricity per electric-bus-km and per car-km (fleet average)."""
    t = traced(); fuel, el, rf, re = [], [], [], []
    for pk, (L, E) in ((FLOOR, t["floor"]), (DANES, t["danes"])):
        bus_km, car_km = pk["bus"] / BUS_OCC, pk["car"] / CAR_OCC
        fuel.append([bus_km * (1.0 - EBUS), car_km]); rf.append(L - pk["rail"] * RAIL_KWH * (1.0 - RAIL_EL))
        el.append([bus_km * EBUS, car_km]); re.append(E - pk["rail"] * RAIL_KWH * RAIL_EL)
    bf, cf = np.linalg.solve(fuel, rf); be, ce = np.linalg.solve(el, re)
    return dict(bus_fuel=float(bf), car_fuel=float(cf), bus_electricity=float(be), car_electricity=float(ce))


def travel(pkm=None, bus_occ=BUS_OCC, rail_load=1.0, q=None):
    """Fuel and electricity for a travel pattern, by mode; rail_load scales passengers per train."""
    pkm = pkm or FLOOR; q = q or intensities(); b = pkm["bus"] / bus_occ; c = pkm["car"] / CAR_OCC; r = pkm["rail"] * RAIL_KWH / rail_load
    fuel = dict(bus=b * (1.0 - EBUS) * q["bus_fuel"], rail=r * (1.0 - RAIL_EL), car=c * q["car_fuel"])
    el = dict(bus=b * EBUS * q["bus_electricity"], rail=r * RAIL_EL, car=c * q["car_electricity"])
    return dict(fuel=fuel, electricity=el, TR_01L=sum(fuel.values()), TR_01E=sum(el.values()))


if __name__ == "__main__":
    q = intensities(); t = travel(q=q)
    print({k: round(v, 4) for k, v in q.items()})
    for k in ("fuel", "electricity"): print(k, {m: round(v, 1) for m, v in t[k].items()}, "sum", round(sum(t[k].values()), 1))
    L = 9.97      # kWh per litre of diesel, lower heating value
    print(f"diesel bus {q['bus_fuel'] / L * 100:.1f} litres per 100 km (blind check of 8 Dec 2026: 38, range 33 to 45)")
    print(f"car {q['car_fuel'] * 3.6:.2f} MJ of fuel per km (154 g CO2 per km, COWI for DSB 2023, at 73.7 g per MJ: {154 / 73.7:.2f} MJ of fossil fuel, biofuel blend on top)")
    kwh_el, l_diesel, pkm = 275952e3, 45544962.0, None
    print(f"rail: {100 * kwh_el / (kwh_el + l_diesel * L):.0f} % electric at DSB in 2023 (annual report, traction electricity and diesel); used here {100 * RAIL_EL:.0f} %")
