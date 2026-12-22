"""How much energy the UBE count uses inside Denmark, read from the whole-chain model in ../fullchain.

    python3 demand_inputs.py out.json

Raises one primary-energy factor of the Danish block a little (electricity fE, district heat fH, industry fuel fF) and reads how much
the count moves. The slope is the kWh of that carrier used in Denmark, per person a year. The diesel is the recipe line TR_01L
(1,309.51 kWh) divided by 1.1252 for making and delivering the fuel. No EXIOBASE download is needed: the model's stored Danish
tables (worldtable/dk_stored) are used when worldtable/dk has not been built.

demand_inputs_v0.3.3.json is this script's output for model v0.3.3. demand_inputs_v0.3.2.json is the same calculation on v0.3.2.
"""
import json, os, sys
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fullchain", "worldtable")
sys.path.insert(0, W)
import dk_block as db
import basket_full_chain as bf
if not os.path.exists(db.D + "dk_block.npz"):
    db.D = bf.D = os.path.join(W, "dk_stored") + os.sep

R0 = bf.run(); B = db.BASE; h = 1e-3
L, S = bf.read_basket()
out = {"total": R0["total_full"], "TR_01L": R0["lines"]["TR_01L"]["full_kWh"], "TR_01L_recipe": L["TR_01L"]["kWh"], "TR_01L_steps": S["TR_01L"]}
for k in ("fE", "fH", "fF"):
    a, b = bf.run({k: B[k] + h}), bf.run({k: B[k] - h})
    out[k] = (a["total_full"] - b["total_full"]) / (2 * h)
    out[k + "_need"] = {n: (a["needs"][n][1] - b["needs"][n][1]) / (2 * h) for n in a["needs"]}
d = db.load(); d2 = dict(d); d2["mimp"] = d["mimp"] * (1 + h)
out["imports_in_block"] = (bf.run(None, d2)["total_full"] - R0["total_full"]) / h
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("count %.1f; used in Denmark: electricity %.1f, district heat %.1f, industry fuel %.1f kWh a person a year" % (out["total"], out["fE"], out["fH"], out["fF"]))
