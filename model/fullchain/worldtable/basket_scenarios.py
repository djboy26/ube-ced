import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
# What the basket would cost if its CONTENTS were chosen differently, and one technology case: travel with electric vehicles.
# Reviewer points R2-M2, R5-M2, R5-Mo3 and R5-Mo4 (22 Dec 2026). These are choices, so they stand beside the range and not inside it; the headline does not use them.
# Every case is the central model with the stated lines changed. Share = total over what Danes use today (comparator.py), which stays at its central value.
# Usage: python3 -I basket_scenarios.py <out folder>
import csv, json, sys
import numpy as np
sys.path.insert(0, WORK + "/worldtable")
import dk_block as db, basket_full_chain as bf, comparator as cmp, transport_trace as tt, lca_recipes as lca
out = sys.argv[1] if len(sys.argv) > 1 else WORK + "/worldtable/out_basket"
data = db.load(); FD, META = cmp.load(db.D); C = bf.run(None, data); L0 = {k: r["full_kWh"] for k, r in C["lines"].items()}; B = C["B"]; P = B["P"]; ci = B["ci"]
ADDS = ("Transport", "Communication"); FLOOR = {k for k, r in C["lines"].items() if r["need"] not in ADDS}; danes = cmp.danish_actual(B, FD, META)["all_consumption"]
E1 = P["fE"] + B["var"]["K"]["tau"]; H1 = P["fH"] + B["var"]["K"]["tau"]; F1 = P["fF"] + P["tail_fuel"]      # primary kWh, whole chain, per kWh delivered to a home
total = lambda **o: bf.run(None, data, o)["lines"]
rows = []
def add(group, name, lines, note, extra=0.0, extra_in_floor=True, danes=danes):
    """lines: every line's kWh in this case; extra: kWh for something that is no line of the basket."""
    t = sum(lines.values()) + extra; f = sum(v for k, v in lines.items() if k in FLOOR) + (extra if extra_in_floor else 0.0)
    rows.append(dict(group=group, case=name, decent_living=t, change=t - C["total_full"], change_pct=100 * (t / C["total_full"] - 1), survival_floor=f, share_of_danish_consumption_pct=100 * t / danes, note=note))
full = lambda R: {k: r["full_kWh"] for k, r in R.items()}
add("as published", "central basket", L0, "")

# ---- 1. contents
k = 8540.0 / 5000.0
add("contents", "travel of 8,540 km a person instead of 5,000", full(total(line_scale=dict(TR_01L=k, TR_01E=k, TR_02=k))), "same split between bus, rail, car and bicycle; one bicycle a person as before; 8,540 km is the high-income figure of Kikstra and others 2021")
tr = tt.traced(); per = lca.per_pkm(); veh = lambda pk: sum(per[m] * pk[m] for m in per) / 3.6
sc = dict(TR_01L=tr["danes"][0] / tr["floor"][0], TR_01E=tr["danes"][1] / tr["floor"][1], TR_02=veh(tt.DANES) / veh(tt.FLOOR))
R = full(total(line_scale=sc)); hold = dict(R)
for ln in ("TR_01L", "TR_01E"):      # the land-transport industry's purchases (depots, staff transport, upkeep) follow public transport, not private cars
    r = C["lines"][ln]; pub = tt.travel()["fuel" if ln == "TR_01L" else "electricity"]; now = tt.travel(tt.DANES)["fuel" if ln == "TR_01L" else "electricity"]
    s = lambda d: (d["bus"] + d["rail"]) / sum(d.values()); hold[ln] = r["full_kWh"] * sc[ln] - r["parts"]["service_tail"] * (sc[ln] - s(now) * sc[ln] / s(pub))
add("contents", "5,000 km the way Danes travel (81 % car), cars' upkeep not counted", hold, "land transport's purchases follow bus and rail only; the upkeep of private cars has no line in the model, so this is the low reading")
add("contents", "5,000 km the way Danes travel (81 % car), upkeep as for buses", R, "land transport's purchases per kWh of fuel applied to private cars too: the high reading")
m = B["var"]["K"]["m"]; educ = sum(float(FD[g + "__dom"][ci[c]]) * m[ci[c]] for g in ("ACO", "ACPT", "ANPISH") for c in ("85101", "85202")) / B["pop"] / cmp.GJ
add("contents", "education added, all that Denmark provides", L0, "schools, universities and courses, public and paid by households, whole chain; not in the basket", extra=educ, extra_in_floor=False)
add("contents", "residential care added to healthcare", full(total(health_with_care=True)), "nursing homes, home care and social care")
half = dict(L0); half["HC_02"] *= 0.5; add("contents", "healthcare at half of what Denmark provides", half, "a plain halving, to show the weight of the choice")

# Danish homes as they are: Eurostat nrg_d_hhq, Denmark 2023, TJ (data of 9 June 2026), final energy of households by purpose. Heat pumps' ambient heat is left out, as in the comparator.
HHQ = json.load(open(WORK + "/worldtable/data/eurostat_nrg_d_hhq_DK_2023.json"))["TJ"]
def home(use):
    v = HHQ[use]; fuel = v.get("G3000", 0) + v.get("O4000", 0) + v.get("RA000", 0) - v.get("RA600", 0)
    return (v.get("E7000", 0) * E1 + v.get("H8000", 0) * H1 + fuel * F1) * 1e3 / B["pop"] / cmp.GJ
HEAT, WATER, POWER, PHONES = ("H_01", "H_03"), ("H_02",), ("A_01", "A_02", "A_03", "A_04", "V_01"), ("CM_02", "CM_03", "CM_05")
def swap(drop, kwh): return {k: v for k, v in L0.items() if k not in drop}, kwh
# lighting and appliances in the statistic include routers, phones and laptops: their use leaves the communication lines and enters here, inside the floor
l, e = swap(POWER + PHONES, home("CK") + home("LE")); add("homes as they are", "home electricity and cooking as Danes use them now", l, "all appliances in Danish homes, routers and laptops included; an upper bound for a need", extra=e)
l, e = swap(WATER, home("WH")); add("homes as they are", "hot water as Danes use it now", l, "today's fuels and heat sources", extra=e)
l, e = swap(HEAT, home("SH")); add("homes as they are", "space heating as Danes use it now", l, "the whole stock, old homes, today's floor space, today's fuels", extra=e)
l, e = swap(HEAT + WATER + POWER + PHONES, sum(home(u) for u in ("SH", "WH", "CK", "LE"))); add("homes as they are", "all home energy as Danes use it now", l, "the three above together; the home itself unchanged", extra=e)
meter = lambda lines, x: 100 * (sum(v for k, v in lines.items() if k in HEAT + WATER + POWER) + x) / (sum(lines.values()) + x)
meters = dict(central_basket_pct=meter(L0, 0.0), danish_homes_now_pct=meter(l, e))
k = 15.39 / 19.54; AREA = ("C_01", "C_03", "V_01", "H_01", "H_03"); add("contents", "home of 15.39 m2 a person instead of 19.54", full(total(line_scale={a: k for a in AREA})), "Rao and Min's area; structure, ventilation and heating in proportion to area")

# ---- 2. technology: electric buses, trains and cars for the same travel (working paper's figure, 541 kWh of electricity and no fuel)
EL = json.load(open(tt.V5))["fleet_electrification"]["fully_electrified_propulsion_electric_kWh"]
def electric(P1):
    R = bf.run(P1, data); r = R["lines"]; t = R["B"]["var"]["K"]["tau"]; pp = R["B"]["P"]; q = full(r)
    q["TR_01E"] = EL * (pp["fE"] + t) + r["TR_01E"]["parts"]["service_tail"] + r["TR_01L"]["parts"]["service_tail"]; q["TR_01L"] = 0.0; return q
ws = dict(fE=bf.GRID_CASES["wind_sun"][1], fH=bf.GRID_CASES["wind_sun"][2])
danes_ws = cmp.danish_actual(bf.run(ws, data)["B"], FD, META)["all_consumption"]
note = "companies' purchases and capital per person kept as they are; the extra energy of making batteries is not counted; Danes' own vehicles are not switched in the share"
add("electric travel", "electric buses, trains and cars, Danish electricity of 2023", electric(None), note)
add("electric travel", "Danish electricity from wind and sun, vehicles as now", full(bf.run(ws, data)["lines"]), "the published grid case; what Danes use now is put on the same electricity and heat", danes=danes_ws)
add("electric travel", "electric vehicles and electricity from wind and sun", electric(ws), note + "; electricity and heat are", danes=danes_ws)

# ---- 3. how full buses and trains run
def load(bus_occ, rail_load):
    t = tt.travel(bus_occ=bus_occ, rail_load=rail_load); mk = per["car"] * tt.FLOOR["car"] + per["bus"] * tt.FLOOR["bus"] * tt.BUS_OCC / bus_occ + per["rail"] * tt.FLOOR["rail"] / rail_load
    return full(total(line_scale=dict(TR_01L=t["TR_01L"] / tr["floor"][0], TR_01E=t["TR_01E"] / tr["floor"][1], TR_02=mk / 3.6 / veh(tt.FLOOR))))
x = 4000.0 * B["pop"] / 1e6 / (tt.BUS_MPKM + tt.RAIL_MPKM)
add("occupancy", "buses at 7.5 passengers instead of 11.1", load(1795.1 / 239.9446, 1.0), "scheduled buses only, Trafikstyrelsen 2023; the 11.1 includes coaches")
add("occupancy", f"buses and trains {x:.2f} times as full", load(tt.BUS_OCC * x, x), "the basket's 4,000 km for everyone is that much more than Danish buses and trains carried in 2023; here today's services carry it all")

for r in rows: print(f"{r['group']:<18} {r['case']:<72} {r['decent_living']:8.0f} {r['change']:+7.0f} ({r['change_pct']:+5.1f} %)  floor {r['survival_floor']:6.0f}  share {r['share_of_danish_consumption_pct']:5.1f} %")
print("through the home's own meters:", {k: round(v, 1) for k, v in meters.items()}, "%")
json.dump(dict(cases=rows, danish_consumption=danes, danish_consumption_wind_sun=danes_ws, own_meters=meters, travel=dict(intensities=tt.intensities(), floor=tt.travel(), extra_public_transport=x)), open(out + "/basket_scenarios.json", "w"), indent=1)
with open(out + "/basket_scenarios.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["group", "case", "decent_living_kWh", "change_kWh", "change_pct", "survival_floor_kWh", "share_of_danish_consumption_pct", "note"])
    for r in rows: w.writerow([r["group"], r["case"]] + [f"{r[c]:.1f}" for c in ("decent_living", "change", "change_pct", "survival_floor", "share_of_danish_consumption_pct")] + [r["note"]])
