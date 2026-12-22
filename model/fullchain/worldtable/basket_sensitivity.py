import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Sensitivity of the whole-chain basket to each assumption, and a top-down comparison with what Danes actually consume.
# Usage: python3 -I basket_sensitivity.py <out folder>
import json, sys
import numpy as np
sys.path.insert(0, WORK + "/worldtable")
import dk_block as db, basket_full_chain as bf, comparator as cmp
D = WORK + "/worldtable/dk/"; out = sys.argv[1] if len(sys.argv) > 1 else WORK + "/worldtable/out_basket"
data = db.load(); C = bf.run(None, data); c0 = C["total_full"]
CASES = [
 ("central", {}, {}),
 ("capital left out everywhere", dict(capital=False), {}),
 ("capital counted in Denmark only, not abroad", dict(world_capital=False), {}),
 ("Danish capital consumption x0.75", dict(cap_scale=0.75), {}),
 ("Danish capital consumption x1.25", dict(cap_scale=1.25), {}),
 ("no efficiency gain abroad since 2011", dict(phi=1.0), {}),
 ("efficiency gain abroad twice as large", dict(phi=0.8165 ** 2), {}),
 ("imports made the Danish way (model v5's rule)", dict(imports="danish"), {}),
 ("imported medicines at the world chemicals figure", dict(pharma_world_share=1.0), {}),
 ("imported medicines made the Danish way (held so until v0.3.2)", dict(pharma_world_share=0.0), {}),
 ("import prices: one deflator 1.246 for goods and services", dict(Dp_goods=1.246, Dp_serv=1.246), {}),
 ("import prices: goods deflator 1.10", dict(Dp_goods=1.10), {}),
 ("import prices: goods deflator 1.30", dict(Dp_goods=1.30), {}),
 ("fuel supply tail left out", dict(tail_fuel=0.0), {}),
 ("fuel supply tail doubled", dict(tail_fuel=0.028), {}),
 ("services by the ratio rule only", {}, dict(service_method="ratio")),
 ("trade margins on non-food goods left out", {}, dict(margins=False)),
 ("clothing: 5.2 % of capital taken off its recipe, as until v0.3.2 (ruled out 22 Dec 2026)", {}, dict(clothing_source_capital=True)),
 ("clothing trade by embodied energy, not by kilograms", {}, dict(clothing_margin="energy")),
 ("bus and rail keep the industry's sea-freight purchases", {}, dict(transport_drop_sea=False)),
 ("pump fuel upstream at the world table's 1.187", {}, dict(pump_upstream=1.187)),
 ("healthcare with residential care added", {}, dict(health_with_care=True)),
 ("bus and rail tail by cost of the pass, 2.5 DKK per passenger-km (assumed)", {}, dict(transport_method="spend", cost_per_pkm=2.5)),
 ("home: site energy of house building at half the construction average", {}, dict(site_energy_scale=0.5)),
 # freeze of 4 Dec 2026: the four changes, each switched back or pushed to its other end
 ("A off: capital inside the sources not taken off", {}, dict(source_capital=0.0)),
 ("A at its bound: no capital at all on life-cycle sourced steps", {}, dict(source_capital=0.0, capital_inside_steps=("clothing_production_abroad", "farm_gate_primary_energy", "heated_greenhouse", "unheated_greenhouse", "food_farm_gate_plus_freight"))),
 ("B off: freight to the border left out", dict(freight_share=0.0), {}),
 ("B high: freight 8 % of the value of imported goods", dict(freight_share=0.08), {}),
 ("C off: v5's assumed 60 % food share of retail's energy kept (as on 3 Dec)", {}, dict(f25_direct_scale=bf.TRACE_FOOD_SHARE)),
 ("C low: none of the hypermarkets' energy is food", {}, dict(f25_direct_scale=3663.0 / 9787.0)),
 ("C high: all of the hypermarkets' energy is food", {}, dict(f25_direct_scale=(3663.0 + 1587.0) / 9787.0)),
 ("C_04 off: making of household appliances left out", {}, dict(appliances=False)),
 ("C_04 by the money route of 4 Dec: half of what Danes buy in appliances (ASSUMED share)", {}, dict(appliances="share")),
 ("C_04 money route, the full Danish purchase", {}, dict(appliances="share", u=dict(appliance_share=1.0))),
 # 8 Dec 2026: re-sourcing batches and DJ's rulings, each undone
 ("other household electronics back inside the floor (ruled out 8 Dec)", {}, dict(addons_in_floor=True)),
 ("healthcare: services only, medical goods bought outside the health industry left out (before ruling R3)", {}, dict(health_goods=False)),
 ("grid case: every kWh from fossil plants at 40 %", dict(fE=bf.GRID_CASES["fossil"][1], fH=bf.GRID_CASES["fossil"][2]), {}),
 ("grid case: every kWh from wind and sun", dict(fE=bf.GRID_CASES["wind_sun"][1], fH=bf.GRID_CASES["wind_sun"][2]), {}),
 # clean-up sheet of 4 Dec 2026 (approved) and DJ's ruling B, each undone; ruling A for comparison
 ("clean-up undone: the six double counts of the audit kept", {}, dict(f25_trace_share=None, nonfood_retail=False, hospital_food=True, tau_fuel_delivery=True, tau_capital_output=True, freight_goods_only=False)),
 ("ruling B undone: packaging polyethylene with its feedstock", {}, dict(pe_feedstock=True)),
 ("re-sourcing undone: vehicles, phone, laptop and bicycle at model v5's figures, appliance making left out", {}, dict(lca_devices=False)),
 ("ruling A instead of B: waste-fired heat and power carry no waste fuel, plastics keep feedstock", dict(fE=db.BASE["fE"] - 0.067344 * db.BASE["fE"] / 1.40540536,
   fH=(0.89576093 - 0.10147 + 0.058192 * (db.BASE["fE"] - 0.067344 * db.BASE["fE"] / 1.40540536)) / 0.8), dict(pe_feedstock=True)),
 # 22 Dec 2026: conventions of the code that the paper's appendix did not state, each set the other way
 ("freight on imported goods all by land (assumed half)", dict(freight_land=1.0), {}),
 ("freight on imported goods all by sea (assumed half)", dict(freight_land=0.0), {}),
 ("freight also on imported water, waste and construction services", {}, dict(freight_goods_only=False)),
 ("imports of mining products kept in the purchases of industries (energy industries excepted)", dict(mining_imports=True), {}),
 ("energy supply: transport of fuel to the plants kept in tau", {}, dict(tau_fuel_delivery=True)),
 ("energy supply: its own output of capital goods kept in tau", {}, dict(tau_capital_output=True)),
 ("shops that sell no food at the retail trade's average energy", {}, dict(nonfood_retail=False)),
 ("bus and rail fuel not put on the industries' fuel factor before the tail is added", {}, dict(same_basis_pass_tail=False)),
]
rows = []; FD, META = cmp.load(D)
for name, P, o in CASES:
    R = bf.run(P, data, o); rows.append(dict(case=name, total=R["total_full"], delta=R["total_full"] - c0, needs={k: v[1] for k, v in R["needs"].items()}, tau=R["meta"]["tau"], danish_consumption=cmp.danish_actual(R["B"], FD, META)["all_consumption"]))
    print(f"{name:<58} {R['total_full']:9.1f}  {R['total_full']-c0:+8.1f}  ({100*(R['total_full']/c0-1):+5.1f} %)   health {R['needs']['Healthcare'][1]:7.1f}  food {R['needs']['Food'][1]:7.1f}  transport {R['needs']['Transport'][1]:7.1f}  home {R['needs']['Home'][1]:7.1f}")
lo = bf.run(dict(capital=True, cap_scale=0.75, phi=0.8165 ** 2, tail_fuel=0.0, Dp_goods=1.30, pharma_world_share=0.0), data, dict(margins=False, transport_method="spend", site_energy_scale=0.5))
hi = bf.run(dict(cap_scale=1.25, phi=1.0, pharma_world_share=1.0, tail_fuel=0.028, Dp_goods=1.10), data, dict(clothing_margin="energy", service_method="ratio", pump_upstream=1.187))
print(f"all low choices together {lo['total_full']:.1f} | all high choices together {hi['total_full']:.1f} | central {c0:.1f} | recipes {C['total_recipe']:.1f}")
# ---- what the block says Danes actually use, whole chain, per person (2023); energy carriers counted once (comparator.py)
B = C["B"]; ci = B["ci"]; m = B["var"]["K"]["m"]; pop = B["pop"]; fd, meta = cmp.load(D); mult = cmp.multipliers(B)
act = cmp.danish_actual(B, fd, meta); twice = cmp.counted_twice(B, fd, mult); other = cmp.money_route(B, fd, meta)
print("Danes' actual consumption 2023, whole chain with capital, kWh per person:", {k: round(v) for k, v in act.items()})
print("   energy bought, left out because the energy itself is counted:", {k: round(v) for k, v in twice.items()}, "| same total by the money route:", round(other))
print(f"   the basket is {100 * c0 / act['all_consumption']:.2f} % of it")
# by group: what is bought, less the energy carriers and home fuels
kwh = lambda u: cmp.purchases(B, fd, u, mult=mult) - cmp.purchases(B, fd, u, cmp.CARRIERS + (cmp.SOLID_FUELS + cmp.WASTE_HEAT if u == cmp.HOME_ENERGY else ()), mult)
grp = {"food and drink": ["ACP0113", "ACP0120", "ACP0212", "ACP0290"], "clothing and footwear": ["ACP0310", "ACP0320"], "housing, water, upkeep": ["ACP0410", "ACP0420", "ACP0430", "ACP0440"],
       "furnishings and household goods": ["ACP0510", "ACP0520", "ACP0530", "ACP0540", "ACP0550", "ACP0560"], "health": ["ACP0610", "ACP0620", "ACP0634"], "vehicles and transport": ["ACP0710", "ACP0720", "ACP0730", "ACP0740"],
       "communication": ["ACP0810", "ACP0820", "ACP0830"], "recreation and culture": ["ACP0910", "ACP0920", "ACP0930", "ACP0940", "ACP0950", "ACP0960", "ACP0970", "ACP0980"], "education": ["ACP1000"],
       "restaurants and hotels": ["ACP1110", "ACP1120"], "insurance, finance, other": ["ACP1210", "ACP1220", "ACP1310", "ACP1320", "ACP1330", "ACP1390"], "energy bought: margins of shops and hauliers only (ACP0450)": ["ACP0450"]}
byg = {g: sum(kwh(u) for u in us) for g, us in grp.items()}; print("household purchases by spending group:", {k: round(v) for k, v in byg.items()})
gov = {c: float(fd["ACO__dom"][ci[c]] * m[ci[c]]) / pop / 3.6e-3 for c in ("86000", "87880", "85202", "84202")}; print("government consumption by industry:", {k: round(v) for k, v in gov.items()})
json.dump(dict(cases=rows, low=lo["total_full"], high=hi["total_full"], central=c0, recipes=C["total_recipe"], danish_actual=act, energy_purchases_left_out=twice, household_energy_supply_by_factors=cmp.supply_by_factors(B, meta), danish_actual_money_route=other, danish_actual_by_group=byg, government_by_industry=gov), open(out + "/basket_sensitivity.json", "w"), indent=1)
