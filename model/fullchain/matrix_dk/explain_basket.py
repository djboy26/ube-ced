"""Break every basket line of the solved matrix into its supply-chain steps and say how solid each step is.

    python3 explain_basket.py <out dir>        (reads <out dir>/system_full.yaml; writes basket_breakdown_lines.csv and basket_breakdown_steps.csv)

A line's kWh is followed down its chain until it reaches either an energy carrier of the shared system
(electricity, district heat, fuel at the pump, factory fuel, a material) or a number that enters from outside
(a farm value, a published product value, a sum carried from model v5). Every such end is one step.
Each step gets one of five marks, read off the status labels already in the matrix:
  statistic   every record on the way is a Danish statistic, a standard default or derived from them
  published   the energy value is a published figure from another place or year
  assumed qty an assumed quantity, share, yield, mix or distance sits on the way
  assumed kWh the energy value itself is assumed
  carried     the sum is carried from model v5 (its own status is kept)
"""
import csv, sys, collections
from pathlib import Path
import yaml
from ube_ced.system import load_system
from ube_ced.solve import solve

TERMINAL = {"Electricity", "DistrictHeat", "PumpFuel", "ChainFuels", "ShopHeat"}
CAR = {"Electricity": "electricity, Danish grid", "DistrictHeat": "district heat", "PumpFuel": "diesel or petrol", "ChainFuels": "factory fuel", "ShopHeat": "shop heating fuel"}
PUBLISHED = {"farm_gate_primary_energy", "food_delivered_to_scandinavia", "heated_greenhouse", "unheated_greenhouse", "clothing_production_abroad", "mill_fuel_incl_wood_liquor",
             "electricity_abroad", "food_farm_gate_plus_freight"}
NEED = {"H": "Heat", "A": "Home electricity", "V": "Home electricity", "CM": "Communication", "W": "Water", "TR": "Transport", "F": "Food", "C": "Home",
        "T": "Clothing and bedding", "HY": "Hygiene and waste", "HC": "Healthcare"}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    d = yaml.safe_load(open(out / "system_full.yaml", encoding="utf-8"))
    s = load_system(out / "system_full.yaml"); f = s.unit_demand("PersonYear", 1.0); sol = solve(s, f)
    eps = {p: float(e) for p, e in zip(s.processes, sol.epsilon)}
    cin = collections.defaultdict(list); ext = collections.defaultdict(list)
    for c in d["coefficients"]:
        if c["input"] != c["output"]: cin[c["output"]].append(c)
    for x in d["external"]: ext[x["process"]].append(x)
    mat_status = {p: ("ASSUMED" if any(x["status"] == "ASSUMED" for x in ext[p]) else "DATABASE") for p in eps if p.startswith("M_")}

    def leaves(p, qty, sts, notes, parent):
        if p in TERMINAL or p.startswith("M_"):
            st = sts + ([mat_status[p]] if p.startswith("M_") else ["ASSUMED"] if p == "ShopHeat" else [])
            yield (parent, p, qty * eps[p], sts, st[-1] if st else "DERIVED", "terminal", notes, qty)
            return
        for x in ext[p]:
            yield (p, x["tags"].get("carrier", "?"), qty * x["value"], sts, x["status"], "external", notes + ([x.get("note", "")] if x["status"] == "ASSUMED" else []), qty)
        for c in cin[p]:
            yield from leaves(c["input"], qty * c["value"], sts + [c["status"] + ("*P" if pub(c) else "")], notes + ([c.get("note", "")] if c["status"] == "ASSUMED" else []), p)

    def pub(c):
        """8 Dec 2026 (red team W1): a non-assumed record whose source is a publication other than a Danish statistic is 'published', not 'statistic'."""
        src = c.get("source"); cit = src.get("citation", "") if isinstance(src, dict) else ""
        return c["status"] != "ASSUMED" and bool(cit) and not any(k in cit for k in ("Statistics Denmark", "Danmarks Statistik", "Energistyrelsen", "Danish Energy Agency", "statistikbanken", "DTU Foedevareinstituttet", "UBE model v5", "UBE project"))

    def mark(leaf):
        parent, name, kwh, sts, last, kind, notes, qty = leaf
        if name == "carried_from_v5" or any("CARRIED" in n for n in notes) or (kind == "terminal" and any("CARRIED" in c.get("note", "") for c in cin[parent] if c["input"] == name)): return "carried"
        if last == "ASSUMED" and (kind == "external" or name.startswith("M_") or name == "ShopHeat"): return "assumed kWh"
        if "ASSUMED" in sts: return "assumed qty"
        if (kind == "external" and name in PUBLISHED) or name.startswith("M_") or any(s.endswith("*P") for s in sts): return "published"      # a material's energy per kg is a published value, not a Danish statistic
        return "statistic"

    lines = sorted((p for p in eps if p.startswith("L_")), key=lambda p: -eps[p])
    L, S = [], []
    tot = collections.Counter()
    for lp in lines:
        lid = lp[2:]; agg = collections.OrderedDict(); note_of = {}
        for lf in leaves(lp, 1.0, [], [], lp):
            m = mark(lf); key = (lf[0], lf[1], m)
            agg[key] = agg.get(key, 0.0) + lf[2]
            if lf[6] and key not in note_of: note_of[key] = lf[6][0]
        assert abs(sum(agg.values()) - eps[lp]) < 1e-6 * max(1, eps[lp]), (lid, sum(agg.values()), eps[lp])
        by = collections.Counter()
        for (par, nm, m), v in agg.items(): by[m] += v; tot[m] += v
        name = next((c.get("note", "") for c in cin["PersonYear"] if c["input"] == lp), "").split(":")[0]
        L.append(dict(line=lid, need=NEED[lid.split("_")[0]], name=name, kWh=round(eps[lp], 2), **{k: round(by[k], 2) for k in ("statistic", "published", "assumed qty", "assumed kWh", "carried")}))
        for (par, nm, m), v in sorted(agg.items(), key=lambda t: -t[1]):
            S.append(dict(line=lid, parent=par, step=CAR.get(nm, nm), kWh=round(v, 3), mark=m, assumed_note=" ".join(note_of.get((par, nm, m), "").split())[:150]))
    for fn, rows in (("basket_breakdown_lines.csv", L), ("basket_breakdown_steps.csv", S)):
        with open(out / fn, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    T = sum(tot.values())
    print(f"basket {T:.1f} | " + " | ".join(f"{k} {v:.0f} ({100 * v / T:.0f}%)" for k, v in tot.most_common()))
    nd = collections.defaultdict(collections.Counter)
    for r in L:
        for k in ("statistic", "published", "assumed qty", "assumed kWh", "carried"): nd[r["need"]][k] += r[k]
    for n, c in sorted(nd.items(), key=lambda t: -sum(t[1].values())):
        print(f"  {n}: {sum(c.values()):.0f} | " + " ".join(f"{k} {c[k]:.0f}" for k in ("statistic", "published", "assumed qty", "assumed kWh", "carried")))
    if len(sys.argv) > 2:
        for r in L:
            st = [x for x in S if x["line"] == r["line"]][:int(sys.argv[2])]
            print(f"{r['line']} {r['name'][:26]} {r['kWh']:.0f} [st {r['statistic']:.0f} pub {r['published']:.0f} aq {r['assumed qty']:.0f} ak {r['assumed kWh']:.0f} car {r['carried']:.0f}] " +
                  "; ".join(f"{x['parent'].replace('L_' + r['line'], '.')}>{x['step']} {x['kWh']:.0f} {x['mark'][:9]}" for x in st))
