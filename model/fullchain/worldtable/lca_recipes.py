"""Recipes for vehicle making (TR_02), the smartphone (CM_04), the laptop (CM_06), household appliances (C_04) and the bicycle (TR_04)
from published life-cycle studies.

DJ's request of 4 Dec 2026: replace the values model v5 carried "from memory" (TR_02) or in final energy (CM_04, CM_06) with
published life-cycle figures. Primary energy throughout (renewable plus non-renewable, net calorific value), MJ unless stated.
Each figure says where it comes from; ASSUMED marks a choice of this project, with its range.

The basket's travel (DLS split, model v5): 5,000 pkm a year, 80 % public, 15 % car, 5 % bicycle. Inside public transport the split
that reproduces v5's propulsion lines (TR_01L 1,163.8 and TR_01E 136.7 kWh) is 54 % bus, 46 % rail, the Danish 2023 split
(Statistics Denmark PKM1: bus 7,826, rail 6,657 million pkm). Making the bicycle is line TR_04 (batch 1 of 8 Dec 2026, below).
"""
import math

GJ = 1000.0          # MJ per GJ
KWH = 3.6            # MJ per kWh
PKM = dict(car=750.0, bus=4000.0 * 7826.0 / (7826.0 + 6657.0), rail=4000.0 * 6657.0 / (7826.0 + 6657.0))

# ---- car: Mercedes-Benz A 180 d (2018), 360-degree environmental check verified by TUV SUD: 403 GJ primary energy over 160,000 km, operation 70 %.
# Fuel production is taken as the project's pump factor (EU standard 1.1252) on operation; what remains is making the car (end of life is small).
# Check from the same document: lignite, natural gas, hard coal and uranium used for car production add to 79.4 GJ before oil and renewables.
CAR_TOTAL_GJ, CAR_OPERATION_SHARE, PUMP = 403.0, 0.70, 1.1252
car_GJ = CAR_TOTAL_GJ * (1.0 - CAR_OPERATION_SHARE) - (PUMP - 1.0) * CAR_TOTAL_GJ * CAR_OPERATION_SHARE
CAR = dict(GJ=car_GJ, GJ_lo=79.4, GJ_hi=car_GJ * 1500.0 / 1370.0,          # high: a 1,500 kg Danish average car against the 1,370 kg A 180 d (ASSUMED)
           life_km=254000.0, life_lo=200000.0, life_hi=300000.0,           # v5: Statistics Denmark 14,950 km a year over about 17 years
           occupancy=1.49)                                                 # Statistics Denmark PKM1 over VEJ23 (traces T-3)

# ---- bus: Volvo 7900 Electric EPD (S-P-11237, IVL, 2023): making the bus (upstream plus core) 8.20E-03 + 9.16E-04 renewable and
# 2.35E-02 + 1.23E-03 non-renewable MJ per pkm at 88 passengers and 800,000 km (70.4 million pkm).
# Diesel bus: Nordelof, Romare and Tivander 2019 give materials plus manufacturing of 6.8 g CO2e/pkm for the diesel bus against 8.3 for the
# electric bus on the same line, so the diesel bus is taken at 6.8/8.3 of the electric bus's energy.
volvo_MJ = (8.20e-3 + 9.16e-4 + 2.35e-2 + 1.23e-3) * 88.0 * 800000.0
DIESEL_OVER_ELECTRIC = (5.6 + 1.2) / (6.4 + 1.9)
ELECTRIC_SHARE = 0.062                                                     # Danish bus fleet 2023, Statistics Denmark BIL12 (traces 2.5)
bus_GJ = (ELECTRIC_SHARE * volvo_MJ + (1.0 - ELECTRIC_SHARE) * volvo_MJ * DIESEL_OVER_ELECTRIC) / GJ
BUS = dict(GJ=bus_GJ, GJ_lo=0.8 * bus_GJ, GJ_hi=volvo_MJ / GJ,              # low ASSUMED; high: every bus electric
           life_km=800000.0, life_lo=650000.0, life_hi=950000.0,           # EPD 10 years x 80,000 km; Nordelof 12 x 65,000
           occupancy=11.1)                                                 # Statistics Denmark PKM1 over VEJ23 (traces 2.5)

# ---- rail: Hitachi Rail HTR412 EPD (S-P-05471, 2022), the 4-car 'Blues' hybrid multiple unit (HMU) of 162,231 kg: making the train (upstream plus core) 9.3849E-04 + 3.7528E-03
# renewable and 7.6517E-03 + 7.6740E-03 non-renewable MJ per pkm at 498 passengers, load factor 94 %, 25 years x 130,000 km.
htr_MJ = (9.3849e-4 + 3.7528e-3 + 7.6517e-3 + 7.6740e-3) * 498.0 * 0.94 * 25.0 * 130000.0
HTR_KG = 162231.0
RAIL = dict(MJ_per_kg=htr_MJ / HTR_KG,
            train_kg=150000.0, kg_lo=110000.0, kg_hi=190000.0,             # Danish train mass per train-km, ASSUMED from the fleet mix
            life_km=4.0e6, life_lo=3.25e6, life_hi=6.0e6,                  # ASSUMED; EPD 3.25 million km, v5 6 million
            pass_per_train_km=6657.0 / 84.275)                             # Statistics Denmark 2023: PKM1 rail pkm over BANE31 train-km (traces 2.4)

def per_pkm():
    car = CAR["GJ"] * GJ / CAR["life_km"] / CAR["occupancy"]
    bus = BUS["GJ"] * GJ / BUS["life_km"] / BUS["occupancy"]
    rail = RAIL["MJ_per_kg"] * RAIL["train_kg"] / RAIL["life_km"] / RAIL["pass_per_train_km"]
    return dict(car=car, bus=bus, rail=rail)

def per_pkm_range():
    """Low and high per pkm for each mode: energy and lifetime moved together to their ends (one mode at a time)."""
    lo = dict(car=CAR["GJ_lo"] * GJ / CAR["life_hi"] / CAR["occupancy"], bus=BUS["GJ_lo"] * GJ / BUS["life_hi"] / BUS["occupancy"],
              rail=RAIL["MJ_per_kg"] * RAIL["kg_lo"] / RAIL["life_hi"] / RAIL["pass_per_train_km"])
    hi = dict(car=CAR["GJ_hi"] * GJ / CAR["life_lo"] / CAR["occupancy"], bus=BUS["GJ_hi"] * GJ / BUS["life_lo"] / BUS["occupancy"],
              rail=RAIL["MJ_per_kg"] * RAIL["kg_hi"] / RAIL["life_lo"] / RAIL["pass_per_train_km"])
    return lo, hi

# ---- smartphone: Fairphone 5 LCA (Sanchez, Baur and Eguren, Fraunhofer IZM 2024), 3-year baseline: abiotic depletion of fossil fuels
# 385 MJ for production and 40 MJ for transport. That indicator counts fossil fuels only; the non-fossil part of the primary energy of
# making electronics in East Asia is ASSUMED at 18 % (10 to 25 %). High end: a phone as heavy as Ercan and others' Sony Z5 (production
# 48 kg CO2e against the Fairphone 5's 32.7 kg).
PHONE_FOSSIL_MJ, FOSSIL_SHARE = 385.0 + 40.0, 0.82
PHONE = dict(MJ=PHONE_FOSSIL_MJ / FOSSIL_SHARE, MJ_lo=PHONE_FOSSIL_MJ / 0.90, MJ_hi=PHONE_FOSSIL_MJ / FOSSIL_SHARE * 48.0 / 32.7,
             life_yr=3.0, life_lo=2.0, life_hi=5.0, per_person=1.0)        # one phone per person (v5), kept 3 years (Fairphone 5 and Ercan baseline)

# ---- laptop: Deng, Babbitt and Williams 2011, J. Cleaner Production 19(11) 1198-1206, doi 10.1016/j.jclepro.2011.03.004, hybrid life-cycle
# assessment of a 2001 Dell Inspiron 2500 (3,779 g). Read in full on 8 Dec 2026 (DJ's copy). Table 4: making it takes 3,010 to 4,340 MJ of primary
# energy = process sum 1,315-2,645 (materials 280-665, semiconductors 247-405, circuit board 30-43, wafers 60, LCD 264-932, assembly 435-541)
# + input-output additions 1,693 (electronic chemicals 331, chip-making equipment 292, remaining value 1,070). Electricity counted at 2.76 MJ of
# fossil fuel per MJ (global average, sec 3.3); 3.44 if renewables are counted too (sensitivity, SI). The input-output part is the US EIOLCA
# model, which holds no capital, so the model adds only capital and trade. Cross-check: Millward-Hopkins 2020 Table 2, 3 GJ a laptop.
# The paper's lifespan is 2.9 years of first use; the model keeps 5 (3-7), whose low end covers it.
LAPTOP = dict(MJ=0.5 * (3010.0 + 4340.0), MJ_lo=3010.0, MJ_hi=4340.0,
              life_yr=5.0, life_lo=3.0, life_hi=7.0,                       # Oko-Institut 2012: 5 years base (2.9 in its sensitivity)
              per_person=1.0 / 2.13)                                       # one per household (v5, DLS), occupancy divisor 2.13

# ---- household appliances (line C_04, batch 1 of 8 Dec 2026): the basket's set is the Millward-Hopkins 2020 set, one cooker, one fridge-freezer and one
# washing machine a household (Table 2), over 2.13 persons. Making each one: the EU ecodesign studies' EcoReport results, primary energy (GER) of
# production (materials plus manufacturing) and distribution, per unit over its life. End of life is left out (net +87 MJ for the washer, -1.3 GJ for the
# fridge-freezer, a recycling credit the basket does not take). Cross-check: Millward-Hopkins Table 2 gives 4, 2 and 1 GJ (indirect, final energy) for the three.
APPLIANCES = dict(
    # VHK and ARMINES (2016) household refrigeration review, final report: base case COLD7 (fridge-freezer, 70 kg), Table 38 p. 134: production 7.1 GJ,
    # distribution 1.6 GJ; life: "12-13 years in the kitchen followed by a 3-4 year (re)use" (sec 10, p. 130), 16 years in the LCC (Table 40)
    fridge_freezer=dict(MJ=7100.0 + 1600.0, life_yr=16.0, life_lo=12.5, life_hi=17.0),
    # JRC wash preparatory study, Task 5 draft of 27 Oct 2015: real-life base case (69.6 kg), Table 5.14 p. 37: materials 3,312 + manufacturing 934 MJ,
    # distribution 650 MJ; life 12.5 years (sec 5.1.1.3, p. 16). Life band 10-15 ASSUMED
    washing_machine=dict(MJ=3312.0 + 934.0 + 650.0, life_yr=12.5, life_lo=10.0, life_hi=15.0),
    # JRC cooking appliances review study, second draft (2021): base case 1, radiant electric hob (8.3 kg), Table 80 p. 314: materials 810 + manufacturing
    # 54 MJ, distribution 184 MJ; life 15 years (p. 289). High end: base case 2, the induction hob (11.2 kg), Table 82 p. 318: production 5,218 MJ,
    # distribution 184 MJ, its power electronics holding most of it. Life band 12-19 ASSUMED (19 is the study's life for gas hobs)
    hob=dict(MJ=810.0 + 54.0 + 184.0, MJ_hi=5218.0 + 184.0, life_yr=15.0, life_lo=12.0, life_hi=19.0),
    per_person=1.0 / 2.13)

# ---- bicycle (line TR_04, batch 1): bill of materials of the ecoinvent dataset "bicycle production, RER" (17 kg, aluminium frame) as printed in
# openLCA's bike-sharing case study (GreenDelta 2025, Table 1, pp. 3-4) times published material energies. The factory's own energy is not in the
# bill of materials: ASSUMED 10 % of the materials (5-25 %). Life: ASSUMED 15 years (10-20); the dataset's 15,000 km would take 60 years at the
# basket's 250 km a year (5 % of 5,000 pkm), so calendar age, theft and wear, not distance, ends a Danish bicycle.
MAT_MJ_KG = dict(alu=((1 - 0.33) * 160.0 + 0.33 * 7.2 + 12.5),   # European Aluminium 2018 (same figure as the matrix model's M_alu)
                 steel=24.4,                                       # Hammond and Jones 2008, Table 2: steel general (42.3 % recycled)
                 stainless=56.7,                                   # Hammond and Jones 2008, Table 2: stainless
                 pe=73.8 * 0.925,                                  # Franklin Associates for the ACC, Oct 2020: HDPE resin, gross to net (same as M_pe)
                 rubber=91.0)                                      # ICE rubber, as recalled, not read back: ASSUMED
BIKE_BOM_KG = [("alu", 7.5, "aluminium, wrought alloy"), ("steel", 4.9, "steel, low-alloyed, hot rolled"), ("stainless", 1.6, "steel, chromium steel 18/8"),
               ("pe", 2.0, "polyethylene, HDPE"), ("pe", 0.3, "polyurethane foam (polyethylene's value as a stand-in, ASSUMED)"),
               ("rubber", 0.6, "synthetic rubber"), ("pe", 0.1, "coating powder (polyethylene's value as a stand-in, ASSUMED)")]
BIKE = dict(factory=0.10, factory_lo=0.05, factory_hi=0.25, life_yr=15.0, life_lo=10.0, life_hi=20.0, per_person=1.0)

HYBRID = {"CM_06"}         # lines whose source is a hybrid figure: no goods ratio, only the capital part of the world figure and the trade margin

def lines():
    """Recipe steps (step label, kWh, note) and band [low, high] as factors on the central, per line."""
    p = per_pkm(); lo, hi = per_pkm_range()
    st = {}
    st["TR_02"] = [(f"{m}_production_lca", PKM[m] * p[m] / KWH, f"{PKM[m]:.0f} pkm x {p[m]:.4f} MJ/pkm") for m in ("car", "bus", "rail")]
    c = sum(k for _, k, _ in st["TR_02"])
    dl = math.sqrt(sum((PKM[m] * (p[m] - lo[m]) / KWH) ** 2 for m in p)); dh = math.sqrt(sum((PKM[m] * (hi[m] - p[m]) / KWH) ** 2 for m in p))
    band = {"TR_02": [1.0 - dl / c, 1.0 + dh / c, "DERIVED", "none"]}
    ph = PHONE["MJ"] / PHONE["life_yr"] * PHONE["per_person"] / KWH
    st["CM_04"] = [("phone_production_lca", ph, f"{PHONE['MJ']:.0f} MJ a phone over {PHONE['life_yr']:.0f} years")]
    e_lo, e_hi = PHONE["MJ_lo"] / PHONE["MJ"], PHONE["MJ_hi"] / PHONE["MJ"]; l_lo, l_hi = PHONE["life_yr"] / PHONE["life_hi"], PHONE["life_yr"] / PHONE["life_lo"]
    band["CM_04"] = [1.0 - math.hypot(1 - e_lo, 1 - l_lo), 1.0 + math.hypot(e_hi - 1, l_hi - 1), "DERIVED", "none"]
    lp = LAPTOP["MJ"] / LAPTOP["life_yr"] * LAPTOP["per_person"] / KWH
    st["CM_06"] = [("laptop_hybrid_lca", lp, f"{LAPTOP['MJ']:.0f} MJ a laptop over {LAPTOP['life_yr']:.0f} years, one per household of 2.13")]
    e_lo, e_hi = LAPTOP["MJ_lo"] / LAPTOP["MJ"], LAPTOP["MJ_hi"] / LAPTOP["MJ"]; l_lo, l_hi = LAPTOP["life_yr"] / LAPTOP["life_hi"], LAPTOP["life_yr"] / LAPTOP["life_lo"]
    band["CM_06"] = [1.0 - math.hypot(1 - e_lo, 1 - l_lo), 1.0 + math.hypot(e_hi - 1, l_hi - 1), "ESTIMATED", "none"]
    # household appliances: one step per appliance
    A = APPLIANCES; pp = A["per_person"]
    st["C_04"] = [(f"{n}_production_lca", a["MJ"] / a["life_yr"] * pp / KWH, f"{a['MJ']:.0f} MJ over {a['life_yr']:g} years, one a household of 2.13")
                  for n, a in A.items() if n != "per_person"]
    c = sum(k for _, k, _ in st["C_04"])
    dl = math.sqrt(sum((a["MJ"] / a["life_yr"] - a["MJ"] / a["life_hi"]) ** 2 for n, a in A.items() if n != "per_person")) * pp / KWH
    dh = math.sqrt(sum((a.get("MJ_hi", a["MJ"]) / a["life_lo"] - a["MJ"] / a["life_yr"]) ** 2 for n, a in A.items() if n != "per_person")) * pp / KWH
    band["C_04"] = [1.0 - dl / c, 1.0 + dh / c, "DERIVED", "none"]
    # bicycle: materials plus the factory's share, over the bicycle's life
    mat = sum(kg * MAT_MJ_KG[m] for m, kg, _ in BIKE_BOM_KG); B = BIKE
    st["TR_04"] = [("bicycle_materials_lca", mat / B["life_yr"] * B["per_person"] / KWH, f"{sum(kg for _, kg, _ in BIKE_BOM_KG):.1f} kg, {mat:.0f} MJ of materials over {B['life_yr']:g} years"),
                   ("bicycle_factory_assumed", mat * B["factory"] / B["life_yr"] * B["per_person"] / KWH, f"{100 * B['factory']:.0f} % of the materials (ASSUMED)")]
    c = sum(k for _, k, _ in st["TR_04"])
    lo = mat * (1 + B["factory_lo"]) / B["life_hi"] * B["per_person"] / KWH; hi = mat * (1 + B["factory_hi"]) / B["life_lo"] * B["per_person"] / KWH
    band["TR_04"] = [lo / c, hi / c, "ESTIMATED", "none"]
    return st, band

# capital already inside the sources (change A's rule): GaBi-based car and bus figures carry none; the ecoinvent-based train and phone
# figures carry their suppliers' plant (the factory's own machines are outside an EPD).
SOURCE_CAPITAL = [("rail_production_lca", None, "upstream_abroad", "29000"), ("phone_production_lca", None, "upstream_abroad", "26000")]
