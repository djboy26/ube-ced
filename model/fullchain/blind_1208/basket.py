import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Blind recalculation: primary energy (whole supply chain, LHV) of the UBE survival-floor basket, Denmark 2023.
# Every parameter: (central, low, high). Sources and ASSUMED flags are listed in report.md.
import json
PEF = json.load(open(WORK + '/blind_1208/pef.json'))
POP = 5.946e6          # DK population 2023 (approx. mid-year), Statistics Denmark FOLK1A
MJ = 1/3.6             # MJ -> kWh
HH = 2.13

def pef(scen, alloc):
    k = {'c': 'central', 'l': 'low', 'h': 'high'}[scen]
    return PEF[f'{k}|{alloc}']

def P(t, s):  # pick central/low/high from tuple
    return t[{'c': 0, 'l': 1, 'h': 2}[s]]

# ---------------- FOOD ----------------
# kWh NREU per kg at supermarket checkout (ifeu 2020 Table 7 unless ASSUMED/other source)
food = {  # line: (kg, (c,l,h) kWh/kg)
 'F_01 grains/bread': (90.0, (2.0, 1.5, 2.5)),
 'F_02 potatoes':     (34.9, (2.0, 1.0, 2.5)),
 'F_03 vegetables':   (96.8, (1.6, 1.0, 2.5)),
 'F_05 fruit/berries':(104.7,(1.2, 0.8, 2.0)),
 'F_06 legumes':      (14.0, (2.5, 1.5, 3.5)),
 'F_07 milk':         (75.0, (2.0, 1.5, 2.5)),
 'F_08 yoghurt':      (18.5, (2.5, 2.0, 3.5)),
 'F_09 cheese':       (6.8,  (8.0, 6.0, 10.0)),
 'F_10 butter/cream': (1.4,  (7.0, 4.0, 10.0)),
 'F_11 pork':         (4.7,  (21/3.6/0.72 + 0.8, 7.0, 11.0)),
 'F_12 beef':         (1.8,  (8.0, 6.0, 10.0)),
 'F_13 poultry':      (13.3, (10.0, 7.0, 12.0)),
 'F_14 other meat':   (0.16, (8.0, 6.0, 10.0)),
 'F_15 farmed fish':  (1.45, (15.0, 10.0, 20.0)),
 'F_16 demersal fish':(4.0,  (10.0, 6.0, 15.0)),
 'F_17 pelagic fish': (8.6,  (4.0, 2.0, 8.0)),
 'F_18 crustaceans':  (6.5,  (25.0, 10.0, 45.0)),
 'F_19 other fish':   (1.5,  (12.0, 8.0, 20.0)),
 'F_20 eggs':         (5.2,  (6.0, 4.5, 7.0)),
 'F_21 fats/oils':    (8.7,  (5.0, 4.0, 7.0)),
 'F_22 sugar':        (8.0,  (2.0, 1.5, 3.0)),
 'F_23 nuts/seeds':   (16.1, (4.0, 2.0, 7.0)),
 'F_24 salt/condim.': (2.5,  (3.0, 1.5, 5.0)),
}
RETAIL_STRIP = 0.95                   # remove store stage inside "checkout" boundary (ASSUMED)
REN_UP = (1.15, 1.05, 1.25)           # NREU -> total primary (ASSUMED)
TRUNC_FOOD = (1.25, 1.10, 1.50)       # process-LCA truncation (ASSUMED within Lenzen 2000 "order of 50%")
# tomato: total CED mix (Jensen et al. 2024; Carlsson-Kanyama 2003; Roos & Karlsson via Jensen) kWh/kg
TOMATO = (7.9, (7.2, 4.0, 13.0))

def food_lines(s):
    out = {}
    for k, (kg, t) in food.items():
        out[k] = kg * P(t, s) * RETAIL_STRIP * P(REN_UP, s) * P(TRUNC_FOOD, s)
    out['F_04 tomato'] = TOMATO[0] * P(TOMATO[1], s) * P(TRUNC_FOOD, s)
    return out

# F_25 retail + wholesale (Statistics Denmark ENE2HA 2023, GJ)
RET = dict(tot=10033399, el=4468250, dh=3221099, diesel=1164430)
WHS = dict(tot=13693887, el=3628852, dh=3546857, diesel=4809315)
RET_SHARE = (0.33, 0.22, 0.45)   # food-basket share of retail energy (ASSUMED)
WHS_SHARE = (0.15, 0.08, 0.25)   # food-basket share of wholesale energy excl. truck diesel (ASSUMED)
TRADE_SC = (1.6, 1.3, 2.0)       # supply-chain multiplier on direct energy (ASSUMED)
def direct_primary(d, pe, include_diesel=True, other_f=1.12, wtt=1.18):
    other = d['tot'] - d['el'] - d['dh'] - d['diesel']
    gj = d['el']*pe['pef_el'] + d['dh']*pe['pef_dh'] + other*other_f
    if include_diesel: gj += d['diesel']*wtt
    return gj
def retail(s, alloc):
    pe = pef(s, alloc)
    r = direct_primary(RET, pe) * P(RET_SHARE, s)
    w = direct_primary(WHS, pe, include_diesel=False) * P(WHS_SHARE, s)
    return (r + w) * 1e9 / POP / 3.6e6 * P(TRADE_SC, s)

# ---------------- HOME ----------------
AREA = 22.96
A1A5 = (1100, 950, 1300)        # kWh/m2 Atemp, CED, production stage (SBUF 12912 / IVL Blå Jungfrun, p.4)
ATEMP2GROSS = 0.95              # ASSUMED
TYPE_MIX = 1.03                 # detached/terraced vs flats (SBi 2020:04 GWP 7.4/7.1/7.0) ASSUMED scaling
EOL = 1.03                      # end-of-life C1-C4 ASSUMED +3%
TRUNC_BLD = (1.4, 1.15, 2.0)    # hybrid/process (Lenzen 2000 ~50%; Bontinck 2017 x2.59 upper) ASSUMED central
LIFE = 50
def building(s):
    return P(A1A5, s) * ATEMP2GROSS * TYPE_MIX * EOL * P(TRUNC_BLD, s) / LIFE * AREA
B4_SHARE = (0.25, 0.15, 0.35)   # replacements over 50 y as share of initial (ASSUMED, Danish LCA practice)
FURN_KG = (12, 8, 18); FURN_MJ = (35, 25, 50)          # EEB 2017: EU28 furniture 10.5 Mt/y (~20.5 kg/cap), 60% households ASSUMED
HTEX_KG = (1.5, 1.0, 2.5); HTEX_MJ = (300, 250, 400)   # household textiles excl. bedding (ASSUMED; Sandin 2019 ~426 MJ/kg garments)
KIT_KG = (3, 2, 5); KIT_MJ = (60, 40, 80)              # kitchenware, tools, lamps (ASSUMED)
TRUNC_GOODS = (1.3, 1.1, 1.6)
def upkeep(s):
    b4 = P(A1A5, s) * ATEMP2GROSS * TYPE_MIX * P(B4_SHARE, s) * P(TRUNC_BLD, s) / LIFE * AREA
    goods = (P(FURN_KG, s)*P(FURN_MJ, s) + P(HTEX_KG, s)*P(HTEX_MJ, s) + P(KIT_KG, s)*P(KIT_MJ, s)) * MJ * P(TRUNC_GOODS, s)
    return b4, goods
# appliances (MJ per unit: production + distribution + EoL), lifetime (JRC Consumer BoP appliances Table 3)
WM = ((4246+650+87), (4246+650+87), (4246+650+543)), 12.5   # MEErP WASH prep study Table 5-14
FR = ((5500+650+90), (4500+650+90), (6600+650+90)), 15      # scaled from WM by BoM (JRC BoP Table 133) ASSUMED
CK = ((2200+650+50), (1700+650+50), (2800+650+50)), 19      # scaled from oven BoM (JRC BoP Table 138) ASSUMED
def appliances(s):
    mj = sum(P(t, s)/life for t, life in (WM, FR, CK)) / HH
    return mj * MJ * P(TRUNC_GOODS, s)

# ---------------- HEAT ----------------
HEAT = 585 + 460 + 84.5
DH_SH = 0.7; COP = 3.5
HP_MJ = (9000, 6000, 13000); HP_LIFE = (18, 20, 15)    # ASSUMED
def heat(s, alloc):
    pe = pef(s, alloc)
    dh = HEAT*DH_SH*pe['pef_dh']
    hp = HEAT*(1-DH_SH)/COP*pe['pef_el']
    hpcap = P(HP_MJ, s)/P(HP_LIFE, s)/HH*(1-DH_SH)*MJ*P(TRUNC_GOODS, s)
    return dh, hp, hpcap

# ---------------- ELECTRICITY ----------------
EL_HOME = 85 + 17.1 + 57.4 + 53.3 + 48.3
def home_el(s, alloc): return EL_HOME * pef(s, alloc)['pef_el']

# ---------------- WATER & WASTE ----------------
DW_KWH = 0.44              # DANVA Vand i tal 2024 p.25 (2023 data), gross energy per m3 sold
WW_EL = 1.40; WW_HEAT = 0.04   # DANVA p.46-47: purchased electricity per m3 sold; purchased heat 10,231 MWh vs 256,990 MWh el
DKK_MJ_SERV = 0.375; DKK_MJ_CAP = 0.5   # MJ per DKK, ASSUMED (1.5x and 2x DK average 0.25 MJ/DKK = 695 PJ / DKK 2,781 bn)
DW_CAPEX = (6.0, 3.0, 10.0); DW_OPP = (1.7, 1.0, 2.5)     # DKK/m3, ASSUMED
WW_CAPEX = (14.4, 8.0, 24.0)   # 60% of 23.94 DKK/m3 investments as replacement (DANVA p.36), ASSUMED share
WW_OPP = (2.8, 1.5, 4.0)       # non-energy purchases DKK/m3 (of 13.68 op cost, DANVA p.37), ASSUMED
INT_S = (1.0, 0.6, 1.6)        # scaling on the per-DKK intensities, ASSUMED
def water(s, alloc):
    pe = pef(s, alloc)
    dw = 18.3*(DW_KWH*pe['pef_el'] + (P(DW_CAPEX, s)*DKK_MJ_CAP + P(DW_OPP, s)*DKK_MJ_SERV)*P(INT_S, s)*MJ)
    ww = 18.0*(WW_EL*pe['pef_el'] + WW_HEAT*pe['pef_dh'] + (P(WW_CAPEX, s)*DKK_MJ_CAP + P(WW_OPP, s)*DKK_MJ_SERV)*P(INT_S, s)*MJ)
    return dw, ww
WASTE_T = 3139e3/5.90e6        # t/person (MST Affaldsstatistik 2022, Table 3.4) -> 0.532 t
WASTE_MJ_T = (350, 200, 700)   # collection + treatment + plant capital, MJ/t ASSUMED
def waste(s): return WASTE_T * P(WASTE_MJ_T, s) * MJ

# ---------------- HYGIENE ----------------
TP_KG = 9.7; TP_MJ = (40, 25, 60)          # ASSUMED
DET_KG = 2.5 + 1.0 + 0.4 + 4.5 + 2.0       # 10.4 kg
DET_MJ = (35, 20, 55)                      # ASSUMED
TRUNC_H = (1.2, 1.05, 1.5)
def hygiene(s): return (TP_KG*P(TP_MJ, s) + DET_KG*P(DET_MJ, s)) * MJ * P(TRUNC_H, s)

# ---------------- CLOTHING ----------------
# Sandin et al. 2019 (Mistra Future Fashion 2019:05) Table 4.1: 6,000 MJ/cap/y, production ~71%; volume 101,152 t/y (Table 2.2), Sweden ~10.1 M
CLO_MJKG = (6000*0.71/(101152e3/10.1e6), 300, 500)
BED_MJKG = (300, 200, 426)
TRUNC_T = (1.2, 1.05, 1.4)
def clothing(s): return (4.0*P(CLO_MJKG, s) + 1.5*P(BED_MJKG, s)) * MJ * P(TRUNC_T, s)

# ---------------- TRANSPORT ----------------
BUS_PKM = 4000*0.54; RAIL_PKM = 4000*0.46; CAR_PKM = 750
BUS_OCC = 1795.1/239.9446     # pkm per bus-km (Trafikstyrelsen Nøgletal 2023, Tabel 12-13)
EBUS = 832.8/3179.5           # electric share of fleet (Tabel 15)
BUS_L = (0.38, 0.33, 0.45)    # L diesel-eq per km, ASSUMED (consistent with ~3.5x Movia e-bus 1.1 kWh/km)
EBUS_KWH = (1.2, 1.0, 1.5)    # Movia, Trafikdage 2023 p.8: 0.99-1.12 kWh/km metered + 0.04-0.16 kWh/km HVO heater
WTT = (1.18, 1.12, 1.25)      # fossil fuel well-to-tank, ASSUMED
DEAD = (1.10, 1.05, 1.15)     # dead/positioning mileage on top of timetable km, ASSUMED
BUS_OPP = (0.2, 0.1, 0.35)    # MJ/pkm operator purchases (ASSUMED from 4.47 DKK/pkm cost, Tabel 1/13)
RAIL_MJ = 0.49; RAIL_EL_SH = 275952*3.6/(275952*3.6 + 45544962*35.9e-3*1000/1000)  # DSB AR2023 Table 1-2
RAIL_NONTR = 2910/(275952*3.6/1000 + 45544962*35.9/1e6)   # total energy 2.91 PJ vs traction
RAIL_OPP = (0.15, 0.08, 0.30)  # MJ/pkm ASSUMED
CAR_G = 154; CAR_OCC = 1.3     # COWI 2023 for DSB: fleet avg g CO2/vkm, occupancy (TU 2021)
CAR_MJ = CAR_G/73.7            # fossil MJ/vkm (73.7 g CO2/MJ petrol/diesel blend, ASSUMED)
CAR_EL = 0.042                 # MJ elec/vkm (7% BEV x 0.6 MJ/km) ASSUMED
CAR_MAINT = 6650/240000        # kWh/vkm Green NCAP Table 8-9 (my calc)
def transport(s, alloc):
    pe = pef(s, alloc)
    bus_bkm_mj = (1-EBUS)*P(BUS_L, s)*35.9*P(WTT, s) + EBUS*P(EBUS_KWH, s)*3.6*pe['pef_el']
    bus = BUS_PKM*(bus_bkm_mj*P(DEAD, s)/BUS_OCC + P(BUS_OPP, s))*MJ
    rail_prop = RAIL_MJ*(RAIL_EL_SH*pe['pef_el'] + (1-RAIL_EL_SH)*P(WTT, s))*RAIL_NONTR
    rail = RAIL_PKM*(rail_prop + P(RAIL_OPP, s))*MJ
    car = CAR_PKM/CAR_OCC*((CAR_MJ*P(WTT, s) + CAR_EL*pe['pef_el'])*MJ + CAR_MAINT)
    return bus, rail, car
CAR_KWH = (34700, 28000, 42000); CAR_KM = (240000, 280000, 200000)  # Green NCAP Tables 4,6,7 (my calc)
BUS_KWH = (240000 + EBUS*350*372, 180000 + EBUS*300*351, 300000 + EBUS*400*403)  # ASSUMED 12 t x 20 kWh/kg + battery (Green NCAP Table 7)
BUS_KM = (906000, 1100000, 700000)   # 75,500 km/y (Tabel 12) x 12 y ASSUMED
RAIL_VEH = (30, 15, 60)              # kWh ASSUMED
TRUNC_V = (1.2, 1.05, 1.5)
def vehicles(s):
    car = CAR_PKM/CAR_OCC*P(CAR_KWH, s)/P(CAR_KM, s)*P(TRUNC_V, s)
    bus = BUS_PKM/BUS_OCC*P(BUS_KWH, s)/P(BUS_KM, s)*P(TRUNC_V, s)
    return car, bus, P(RAIL_VEH, s)
BIKE_MJ = (1200, 800, 2000); BIKE_LIFE = (12, 15, 8)   # ASSUMED
def bike(s): return P(BIKE_MJ, s)/P(BIKE_LIFE, s)*MJ

# ---------------- COMMUNICATION ----------------
NET_KWH = (100, 70, 120)       # Traficom (FI 2021): 650 GWh / 5.54 M = 117 kWh/cap; DK scaled ASSUMED
NET_CAP = (0.4, 0.2, 0.7)      # embodied network equipment + operator purchases, ASSUMED
CM_EL = 29 + 3.9 + 28.7
MJ_PER_KGCO2 = (321/35.2*1.15, 8.0*1.05, 10.0*1.25)   # Fairphone 4 LCA Table 11 ADPf/GWP, +non-fossil share ASSUMED
PHONE_KG = (48+5.6, 40, 70)    # Ercan et al. (Ericsson/Sony) Z5 production + transport
LAPTOP_KG = (214, 150, 280)    # Prakash et al. 2012 (UBA Texte 45/2012) Table 23
TRUNC_E = (1.2, 1.05, 1.4)
def comm(s, alloc):
    pe = pef(s, alloc)
    net = P(NET_KWH, s)*pe['pef_el']*(1+P(NET_CAP, s))
    el = CM_EL*pe['pef_el']
    phone = P(PHONE_KG, s)*P(MJ_PER_KGCO2, s)*MJ*P(TRUNC_E, s)/3
    laptop = P(LAPTOP_KG, s)*P(MJ_PER_KGCO2, s)*MJ*P(TRUNC_E, s)/5/HH
    return net, el, phone, laptop

# ---------------- HEALTHCARE ----------------
H86 = dict(tot=6584191, el=2666180, dh=2442817, diesel=358219)  # DST ENE2HA 2023, GJ, NACE 86
DIRECT_SH = (0.15, 0.22, 0.11)     # direct energy share of health energy footprint; derived from Region H 2022 carbon split (energy 3.7%, purchases ~95%) with ASSUMED carbon->energy conversion
PICHLER_T = 0.71; LTC = 0.22; CO2_KWH = (0.24, 0.28, 0.20)  # Pichler 2019 Table 1 (2014, incl. LTC); LTC share & CO2/kWh ASSUMED
def health(s, alloc):
    pe = pef(s, alloc)
    r1 = direct_primary(H86, pe)*1e9/POP/3.6e6/P(DIRECT_SH, s)
    r2 = PICHLER_T*1000*(1-LTC)/P(CO2_KWH, s)
    if s == 'c': return (r1 + r2)/2, r1, r2
    if s == 'l': return min(r1, r2), r1, r2
    return max(r1, r2), r1, r2

# ---------------- RUN ----------------
def run(s, alloc):
    g = {}
    fl = food_lines(s)
    g['Food'] = sum(fl.values()) + retail(s, alloc)
    b4, goods = upkeep(s)
    g['Home'] = building(s) + b4 + goods + appliances(s)
    g['Heat'] = sum(heat(s, alloc))
    g['Home electricity'] = home_el(s, alloc)
    g['Water and waste'] = sum(water(s, alloc)) + waste(s)
    g['Hygiene'] = hygiene(s)
    g['Clothing'] = clothing(s)
    g['Transport'] = sum(transport(s, alloc)) + sum(vehicles(s)) + bike(s)
    g['Communication'] = sum(comm(s, alloc))
    g['Healthcare'] = health(s, alloc)[0]
    return g, fl

res = {}
for alloc in ['200', 'energy']:
    for s in 'clh':
        res[(alloc, s)] = run(s, alloc)[0]
groups = list(res[('200','c')].keys())
table = {}
for gname in groups:
    c = (res[('200','c')][gname] + res[('energy','c')][gname])/2
    lo = min(res[('200','l')][gname], res[('energy','l')][gname])
    hi = max(res[('200','h')][gname], res[('energy','h')][gname])
    table[gname] = (c, lo, hi)
tot_c = sum(v[0] for v in table.values())
tot_l = min(sum(res[(a,'l')].values()) for a in ['200','energy'])
tot_h = max(sum(res[(a,'h')].values()) for a in ['200','energy'])
# combined range by root-sum-square of group deviations (independent groups)
import math
rss_l = tot_c - math.sqrt(sum((v[0]-v[1])**2 for v in table.values()))
rss_h = tot_c + math.sqrt(sum((v[2]-v[0])**2 for v in table.values()))
print(f"{'group':20s} {'central':>8s} {'low':>8s} {'high':>8s}")
for k, (c, l, h) in table.items():
    print(f"{k:20s} {c:8.0f} {l:8.0f} {h:8.0f}")
print(f"{'TOTAL':20s} {tot_c:8.0f} {tot_l:8.0f} {tot_h:8.0f}   RSS range {rss_l:.0f}-{rss_h:.0f}")
print('total by allocation, central: 200%', round(sum(res[('200','c')].values())), ' energy', round(sum(res[('energy','c')].values())))

# detail lines (central, mean of the two allocations)
def mean2(f):
    a = f('200'); b = f('energy')
    if isinstance(a, tuple): return tuple((x+y)/2 for x, y in zip(a, b))
    return (a+b)/2
print('\n--- detail (central) ---')
fl = food_lines('c')
for k, v in fl.items(): print(f'  {k:22s} {v:7.1f}')
print('  F_25 retail+wholesale', round(mean2(lambda a: retail('c', a)), 1))
print('  C_01+C_03 building', round(building('c'), 1), ' C_02 B4', round(upkeep('c')[0], 1), ' C_02 goods', round(upkeep('c')[1], 1), ' C_04', round(appliances('c'), 1))
print('  heat DH/HP-el/HP-cap', [round(x, 1) for x in mean2(lambda a: heat('c', a))])
print('  home el', round(mean2(lambda a: home_el('c', a)), 1))
print('  water DW/WW', [round(x, 1) for x in mean2(lambda a: water('c', a))], ' waste', round(waste('c'), 1))
print('  hygiene', round(hygiene('c'), 1), ' clothing', round(clothing('c'), 1), ' clothing MJ/kg', round(CLO_MJKG[0], 1))
print('  TR_01 bus/rail/car', [round(x, 1) for x in mean2(lambda a: transport('c', a))])
print('  TR_02 car/bus/rail veh', [round(x, 1) for x in vehicles('c')], ' TR_04 bike', round(bike('c'), 1))
print('  CM net/el/phone/laptop', [round(x, 1) for x in mean2(lambda a: comm('c', a))])
print('  HC route1/route2', [round(x, 1) for x in mean2(lambda a: health('c', a))[1:]])
print('  bus occ', round(BUS_OCC, 2), ' ebus', round(EBUS, 3), ' rail el share', round(RAIL_EL_SH, 3), ' rail nontraction', round(RAIL_NONTR, 3), ' car fossil MJ/vkm', round(CAR_MJ, 3))
print('  PEF mid el', round((PEF['central|200']['pef_el']+PEF['central|energy']['pef_el'])/2, 3), ' DH', round((PEF['central|200']['pef_dh']+PEF['central|energy']['pef_dh'])/2, 3))
json.dump({k: [round(x) for x in v] for k, v in table.items()} | {'TOTAL': [round(tot_c), round(tot_l), round(tot_h)], 'RSS': [round(rss_l), round(rss_h)]},
          open(WORK + '/blind_1208/results.json', 'w'), indent=1)

# cross-check route 3: Region Hovedstaden 2022 health-care footprint composition (Groen omstilling i Region H 2022, p.4,7,10)
RH_T = 1.3e6; RH_ENERGY_T = 47300; RH_PURCH = 0.95; RH_CONSTR = 0.124 + 0.077; RH_POP = 1.89e6   # pop ASSUMED
for ci_dir, ci_pur in [(0.08, 0.27), (0.06, 0.32), (0.10, 0.22)]:
    direct = RH_ENERGY_T*1000/ci_dir
    purch = RH_T*(RH_PURCH - RH_CONSTR/2)*1000/ci_pur
    print('Region H cross-check: direct share %.2f, kWh/cap %.0f (ci_dir %.2f, ci_purch %.2f)' % (direct/(direct+purch), (direct+purch)/RH_POP, ci_dir, ci_pur))
