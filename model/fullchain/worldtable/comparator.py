# What Danes actually use, counted the same way as the basket: the comparator of the energy share's size (kWh of primary energy per person, 2023).
# Importable: danish_actual(B, fd, meta) for one built Danish block B (dk_block.build), so it can be computed inside every draw.
#
# Rule (22 Dec 2026, reviewer point on eq. A.5). Energy carriers are counted once, physically: the energy households receive, times a primary factor
# that already holds the carrier's supply (fF, fE, fH), plus the carrier's own services and capital (tail_fuel, tau). What households PAY for those same
# carriers (products 19000 and 35000, wherever they are bought: heating, power, petrol) must then stay out of the money sum, as dk_block does for
# industries. The same holds for firewood and pellets (02000, 16000, 01000) bought as home energy, ACP0450: their heat is in the household fuel account.
# The same holds for what the waste industry (37390) sells under ACP0450. That group is "electricity, gas and other fuels"; refuse collection is ACP0440, where the
# same industry sells 15,210 mDKK. The 2,051 mDKK here are therefore read as heat and power from waste plants (INFERRED from the classification, no source
# states it; found by the independent check of 22 Dec 2026), and household heat is in the energy accounts already.
# Until v0.3.3's first draft these purchases were left in, so the supply chain of household energy was counted twice (1,197 kWh of 41,731, 2.9 %).
# The margins of shops, wholesalers and hauliers on those purchases are not in any primary factor and are kept.
import numpy as np

MONEY = ("ACPT", "ANPISH", "ACOI", "ACOKOL")             # households, non-profits, government individual, government collective
NAMES = dict(ACPT="household_purchases", ANPISH="non_profits", ACOI="government_individual", ACOKOL="government_collective")
CARRIERS = ("19000", "35000")                            # refined fuels; electricity, gas and district heat (dk_block.ENERGY)
HOME_ENERGY = "ACP0450"                                  # spending group: electricity, gas and other fuels
SOLID_FUELS = ("01000", "02000", "16000")                # straw, firewood, pellets: fuels when bought under ACP0450
WASTE_HEAT = ("37390",)                                  # waste industry: heat and power when sold under ACP0450 (inferred, see above)
GJ = 3.6e-3


def multipliers(B):
    """Danish and import multipliers with capital; imported medicines follow the block's own rule."""
    V = B["var"]["K"]; m = V["m"]; mi = V["mi"].copy(); ws = B["P"]["pharma_world_share"]; k = B["ci"]["21000"]
    mi[k] = ws * mi[k] + (1.0 - ws) * m[k]
    return m, mi


def purchases(B, fd, group, rows=None, mult=None):
    """Whole chain of a spending group's purchases, kWh per person; rows limits it to some product classes."""
    m, mi = mult or multipliers(B); k = slice(None) if rows is None else [B["ci"][c] for c in rows]
    return float((fd[group + "__dom"][k] * m[k]).sum() + (fd[group + "__imp"][k] * mi[k]).sum()) / B["pop"] / GJ


def household_energy(B, meta, chain=True):
    """Energy households receive, times the primary factors. chain=False leaves out what the money route would hold: tau, tail_fuel and the supply part of fF."""
    hd = meta["hh_direct"]; P = B["P"]; tau = B["var"]["K"]["tau"] if chain else 0.0; fF = P["fF"] + P["tail_fuel"] if chain else 1.0
    return (hd["fuel_excl_ambient_plus_gasworks"] * fF + hd["delivered_electricity_EEL"] * (P["fE"] + tau) + hd["delivered_district_heat_EFJV"] * (P["fH"] + tau)) / B["pop"] / GJ


def counted_twice(B, fd, mult=None):
    """The household purchases left out, because the physical count of household energy already holds them."""
    mult = mult or multipliers(B)
    return dict(energy_carriers=purchases(B, fd, "ACPT", CARRIERS, mult), firewood_pellets_straw=purchases(B, fd, HOME_ENERGY, SOLID_FUELS, mult),
                heat_from_waste_plants=purchases(B, fd, HOME_ENERGY, WASTE_HEAT, mult))


def danish_actual(B, fd, meta):
    """Dict of kWh per person by part, with all_consumption = their sum."""
    mult = multipliers(B); act = dict(household_direct_energy=household_energy(B, meta))
    for g in MONEY: act[NAMES[g]] = purchases(B, fd, g, mult=mult)
    act["household_purchases"] -= sum(counted_twice(B, fd, mult).values())
    act["all_consumption"] = sum(act.values())
    return act


def money_route(B, fd, meta):
    """The same total with the supply of household energy taken from the money paid for it and none of it from the factors. It tests that part only
    (compare supply_by_factors with the purchases left out); everything else is common to both routes."""
    mult = multipliers(B)
    return household_energy(B, meta, chain=False) + sum(purchases(B, fd, g, mult=mult) for g in MONEY)


def supply_by_factors(B, meta):
    """What the primary factors and the carriers' own chain add to household energy that the money route gets from purchases."""
    return household_energy(B, meta) - household_energy(B, meta, chain=False)


def load(folder):
    import json
    with np.load(folder + "fd.npz") as z: fd = {k: z[k] for k in z.files}
    return fd, json.load(open(folder + "dk_meta.json"))
