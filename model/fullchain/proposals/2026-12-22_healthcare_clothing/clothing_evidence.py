"""Clothing: primary energy to make one kilogram of finished garment, every source put on one boundary (22 Dec 2026).
Boundary: field or well to garment-factory gate, primary energy, energy held in the fibre counted; no shops, no use. No source states that it counts capital; 4 rests on databases that may include some.
Prints the table in PROPOSAL.md. ASSUMED marks a choice made here."""
KWH = 3.6
def show(name, lo, c, hi): print(f"{name:66s} {c:5.0f} MJ/kg = {c/KWH:5.1f} kWh/kg   ({lo/KWH:.0f} to {hi/KWH:.0f})")

# 1-2 Allwood et al. 2006, Well dressed?, pp. 26-29: material + production, MJ per garment over its mass
show("Allwood 2006, cotton T-shirt, 250 g", *[(16 + 24) / 0.25] * 3)
show("Allwood 2006, viscose blouse, 200 g", *[(33 + 11) / 0.20] * 3)

# 3 step build from Zamani et al. 2014, Table 1 (MJ electricity, MJ fuel or heat per kg; process losses)
def steps(fibre, fe, fh=1.1 / 0.85, ff=1.1):              # ASSUMED: electricity 2.9 (2.5-3.3), steam 1.1 over an 85 % boiler, fuel supply 1.1
    el, fu, loss, sel, sh = dict(cotton=(12.1, 47.7, .20, 12.24, 1.18), polyester=(15.2, 82.2, .02, 13.75, 1.38))[fibre]
    fabric = 1 / (1 - .15); yarn = fabric / (1 - .05); raw = yarn / (1 - loss)
    return raw * (el * fe + fu * ff) + yarn * (sel * fe + sh * fh) + fabric * (7.6 * fe + 1.92 * fe + 26.78 * fh) + .47 * fe
mix = lambda fe: (49 * steps("cotton", fe) + 30 * steps("polyester", fe)) / 79      # Sandin's mix, 49 % cotton and 30 % polyester, scaled to 100
show("Step build, Zamani 2014 inventory, cotton and polyester", mix(2.5), mix(2.9), mix(3.3))

# 4 Apparel Impact Institute 2026: 1,003.75 Mt CO2e from 72.178 Mt of fibre, 20 % lost in cutting
co2e = 1003.75 / (72.178 * .8); per = 15.7                  # MJ per kg CO2: world textiles, clothing and leather, FIGARO 2023 (this project's calculation)
fs = lambda s, e: 1.25 * s * e                              # energy held in the polymer, not burned: synthetic part s, e MJ/kg (ASSUMED .6, 22)
# CO2e over CO2 = 1.20 (1.10 to 1.30): ASSUMED
show(f"World apparel, {co2e:.1f} kg CO2e/kg", co2e / 1.30 * per, co2e / 1.20 * per + fs(.6, 22), co2e / 1.10 * per + fs(.7, 40))

# 5 China 2010: Statistical Yearbook 2012 table 7-9 (textile, wearing apparel, chemical fibre; 10,000 tce) over fibre processed
pj = (6204.53 + 748.42 + 1440.91) * 1e4 * 29.3076 / 1e6; fibre = 29.87 / .70        # chemical fibre processed 29.87 Mt = 70.0 % of all (chemical fibre plan)
mill = pj / fibre; ch = lambda raw, y: (mill + raw) * y     # raw cotton or polymer before the fibre plant 65 MJ/kg (50-85), kg fibre per kg garment 1.28 (1.25-1.5): ASSUMED
print(f"   China 2010: {pj:,.0f} PJ over {fibre:.1f} Mt = {mill:.1f} MJ per kg of fibre processed")
show("China 2010, national energy statistics", ch(50, 1.25), ch(65, 1.28), ch(85, 1.5))

print("Money routes (shown beside, prices blur the kilograms)")
print(f"   model's own block, Danish purchases: 649.5 kWh over 10.9 kg = {649.5/10.9:.1f} kWh/kg with capital and services; on the recipe's basis {649.5/10.9*455.42/525.54:.1f}")
print(f"   FIGARO 2023, Danish purchases, no capital, no energy held in polymers: 377 kWh over 13.2 to 10.9 kg = {377/13.2:.1f} to {377/10.9:.1f} kWh/kg")
print(f"In use: Sandin et al. 2019: {6000*.691/10.1152:.0f} MJ/kg = {6000*.691/10.1152/KWH:.1f} kWh/kg")
print("Not comparable: fibre at the fibre plant's gate 77 to 125 MJ/kg (21 to 35 kWh/kg); model v5's 100 MJ/kg (27.8) is final energy")
import statistics as st
c = [160/KWH, 220/KWH, mix(2.9)/KWH, (co2e/1.20*per + fs(.6, 22))/KWH, ch(65, 1.28)/KWH]
print("five physical routes: mean %.1f, median %.1f, geometric mean %.1f, spread %.0f to %.0f kWh/kg" % (st.mean(c), st.median(c), st.geometric_mean(c), min(c), max(c)))
