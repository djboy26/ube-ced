# Survival floor and decent living as sub-totals of the same 59 lines (DJ's ruling of 10 Dec 2026).
# Survival floor: food, water, heat and hot water, the home, home electricity (kitchen, light, laundry),
# clothing and bedding, hygiene and waste, healthcare. Decent living adds transport and communication.
# Usage: python3 -I survival_floor.py <basket_full_chain_lines.csv> [<draws .npz from keep_draws.py>]
import csv, sys
import numpy as np

ADDS = {"Transport", "Communication"}
rows = list(csv.DictReader(open(sys.argv[1])))
rows = [r for r in rows if r["line"] != "TOTAL"]
tot = sum(float(r["full_chain_kWh"]) for r in rows)
flo = sum(float(r["full_chain_kWh"]) for r in rows if r["need"] not in ADDS)
print(f"lines {len(rows)} | survival floor {sum(r['need'] not in ADDS for r in rows)} lines")
print(f"decent living   central {tot:,.1f} kWh/person/yr")
print(f"survival floor  central {flo:,.1f} kWh/person/yr")
print(f"decent adds     central {tot - flo:,.1f} kWh/person/yr")
if len(sys.argv) > 2:
    d = np.load(sys.argv[2])
    m = ~np.isin(d["need"], list(ADDS)); w = d["whole"]
    for name, s in (("decent living", w.sum(1)), ("survival floor", w[:, m].sum(1)), ("decent adds", w[:, ~m].sum(1))):
        p5, p50, p95 = np.percentile(s, [5, 50, 95])
        print(f"{name:15s} draws {len(s)}: 5 % {p5:,.1f} | median {p50:,.1f} | 95 % {p95:,.1f} | mean {s.mean():,.1f} | sd {s.std(ddof=1):,.1f}")
