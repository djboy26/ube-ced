"""Draw the three figures of NOTE.md.

    UBE_FIRM_DATA=/path/to/inputs python3 draw_figures.py [folder with the results_*.csv tables]

Reads results_optimised_designs.csv and results_winters_GWh.csv (default: results/ beside this file) and runs both fleets for the rest.
The figures go to the folder you run it from. Needs matplotlib.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import firmsupply as F

TAB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results")
LEAN = [5.0, 2.0, 7.0, 5.0, 1500.0, 2.2, 1.5]
FULL = [12.0, 4.8, 16.8, 5.0, 1500.0, 2.2, 0.8]
BL, OR, GR = "#1F5FA8", "#D9860A", "#8A8A8A"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
e, q = F.case("B")
R, U = F.run(LEAN, e, q), F.run(FULL, e, q, rec=True)
letter = lambda ax, s: ax.text(-0.07, 1.02, s, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="right", va="bottom")

# 1. fleet size against hydrogen store
b = pd.read_csv(os.path.join(TAB, "results_optimised_designs.csv"))
b = b[b.tag.str.startswith("B over")].sort_values("over")
fig, ax = plt.subplots(figsize=(7.2, 3.5))
ax.plot(b.over, b.H2_GWh / 1e3, "-o", color=GR, ms=5, label="Cheapest design at each fleet size")
for r, m, c, n, t in ((R, "D", BL, "Lean fleet", BL), (U, "s", OR, "Larger fleet", "#9A5C00")):
    x, y = r["gen"] / r["load"], r["H2"] / 1e3
    ax.plot([x], [y], m, color=c, ms=8, label=n)
    ax.annotate("%.2g TWh" % y, (x, y), xytext=(-9, -13), textcoords="offset points", ha="right", fontsize=8, color=t)
ax.set(xlabel="Yearly wind and sun generation ÷ yearly Danish need", ylabel="Hydrogen store needed (TWh)", xlim=(1, 4.35), ylim=(0, 6.6),
       title="A larger wind and sun fleet shrinks the store")
ax.legend(loc="upper right")
fig.savefig("figure1_fleet_vs_store.png"); plt.close(fig)

# 2. December 2007 with the larger fleet, day by day
o = U["out"]; per = 1e6 / F.POP
d = pd.DataFrame({"wind": FULL[0] * F.ON + FULL[1] * F.OF, "sun": FULL[2] * F.PV, "need": e + q / F.COP, "pump": o[:, 6] / F.COP, "el": e,
                  "hydrogen": o[:, 3], "battery": -o[:, 7]}, index=pd.DatetimeIndex(F.DATE))
d = d.loc["2007-12-07":"2007-12-29"].groupby(level=0).sum() * per
d["pit"] = (d.need - d.el - d.pump).clip(lower=0)            # heat taken from the pit, as the heat pump electricity it saves that day
d["battery"] = d.battery.clip(lower=0)
d["direct"] = d.need - d.pit - d.battery - d.hydrogen
t = np.arange(len(d))
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.9), sharex=True)
ax = axs[0]
ax.bar(t, d.wind, color=BL, width=.8, label="Wind")
ax.bar(t, d.sun, bottom=d.wind, color="#F2C14E", edgecolor="#7A5A00", lw=.5, width=.8, label="Sun")
ax.plot(t, d.need, "k-", lw=1.5, label="Danish need")
ax.set(ylim=(0, 62), ylabel="kWh per person a day", title="Generation falls below the need for most of 10 to 22 December 2007")
ax.legend(loc="upper center", ncol=3)
ax = axs[1]; base = np.zeros(len(t))
for c, col, l, h, ed in (("direct", BL, "Wind and sun, same day", None, BL), ("pit", "#C65D3B", "Stored heat", "///", "white"),
                         ("battery", "#777777", "Battery", None, "#777777"), ("hydrogen", "#B9A3D6", "Hydrogen", "...", "#4B2E83")):
    ax.bar(t, d[c], bottom=base, color=col, width=.8, label=l, hatch=h, edgecolor=ed, lw=.3); base = base + d[c].values
ax.set(ylim=(0, 13.5), ylabel="kWh per person a day", title="Every day is served, hydrogen carrying the still days", xlabel="Day of December 2007", xlim=(-.7, len(t) - .3))
ax.set_xticks(t); ax.set_xticklabels([x.day for x in d.index]); ax.legend(loc="upper center", ncol=4)
letter(axs[0], "a"); letter(axs[1], "b"); fig.tight_layout()
fig.savefig("figure2_december_2007.png"); plt.close(fig)

# 3. largest draw on the hydrogen store in each winter
W = pd.read_csv(os.path.join(TAB, "results_winters_GWh.csv")).set_index("winter") / 1e3
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.4), sharex=True)
for ax, c, col, n, top, r in ((axs[0], "reference", BL, "Lean fleet: yearly generation %.1f times the Danish need", 1.9, R), (axs[1], "ube_fleet", OR, "Larger fleet: %.1f times the Danish need", .62, U)):
    ax.vlines(W.index, 0, W[c], color="#BBBBBB", lw=1); ax.plot(W.index, W[c], "o", color=col, ms=4.5)
    ax.set(title=n % (r["gen"] / r["load"]), ylim=(0, top), xlim=(1981, 2018))
    y = W[c].idxmax(); ax.annotate("%d/%02d" % (y, (y + 1) % 100), (y, W[c].max()), xytext=(7, -2), textcoords="offset points", fontsize=8)
axs[1].set_xlabel("Winter starting in"); fig.supylabel("Largest hydrogen draw in the winter (TWh)", fontsize=9)
letter(axs[0], "a"); letter(axs[1], "b"); fig.tight_layout()
fig.savefig("figure3_winters.png"); plt.close(fig)
