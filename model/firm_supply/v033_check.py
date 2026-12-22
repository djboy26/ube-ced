"""Store sizes with the four demand inputs of UBE model v0.3.3 (22 Dec 2026), beside those of v0.3.2.
UBE_FIRM_DATA=<inputs, see README.md> python3 v033_check.py      about 50 seconds"""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import firmsupply as F
n = json.load(open(H + "/demand_inputs_v0.3.3.json")); per = 1e6 / F.POP

def inputs(el, heat, dies, ind, heat_el=97.4):
    e = ((el - heat_el) * F.ES + heat_el * F.HS + (dies * F.BUS + ind) / 8760) / (1 - F.GRID_LOSS)
    return e * F.POP / 1e6, heat / (1 - F.PIPE_LOSS) * F.HS * F.POP / 1e6

def battery(cap, e, q):
    lo, hi = 0.0, 20000.0
    while hi - lo > 0.1:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if F.run([*cap[:3], m, *cap[4:6], 0.0], e, q)["turb_e"] < 1e-6 else (m, hi)
    return hi * per

for tag, (e, q) in {"v0.3.2": F.case("B"), "v0.3.3": inputs(n["fE"], n["fH"], n["TR_01L_recipe"] / 1.1252, n["fF"])}.items():
    print(tag, "need %.1f kWh a person" % ((e + q / F.COP).sum() / F.N * per))
    for nm, c in (("lean", [5, 2, 7, 5, 1500, 2.2, 1.5]), ("larger", [12, 4.8, 16.8, 5, 1500, 2.2, 0.8])):
        r = F.run([float(x) for x in c], e, q, rec=True)
        print("  %s: hydrogen %.1f, battery if no hydrogen %.1f kWh a person" % (nm, r["H2"] * per, battery(c, e, q)))
