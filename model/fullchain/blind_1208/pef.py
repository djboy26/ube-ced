import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Danish 2023 primary energy factors (PEF) for delivered electricity and district heat.
# Source: Danish Energy Agency, Energy Statistics 2023 (publ. Dec 2024), https://ens.dk/media/6308/download
#   p.13 "Fuel consumption for electricity production" (TJ), p.17 "Fuel consumption for district heating production" (TJ),
#   p.11 electricity production / net imports / losses, p.16 district heating production / losses, p.39: 200% method for CHP split.
# Upstream (fuel supply chain + plant/turbine capital) factors are ASSUMED (see report).
import json, sys

E = dict(  # electricity production fuels, TJ (DEA p.13)
    coal=20196, gas=4415, oil=2515, waste=8516, biomass=57288, biogas=6199, wind=69815, solar=12108, hydro=71)
E_gross = 121439; E_imp = 11280; E_loss = 6944
H_tot = 84069   # DH fuels total, TJ (DEA p.17)
H = dict(coal=4159, gas=5684, oil=1106, elec=1607, waste=7466)
H_ren_total = 64048; H_solar = 2621; H_ambient = 2231; H_geo = 70
H_bio_biogas = H_ren_total - H_solar - H_ambient - H_geo   # biomass+biogas, 59,126 TJ
H_gross = 134571; H_loss = 26801

def pefs(up, pef_imp, alloc):
    """up: upstream multipliers; pef_imp: PEF of imported electricity; alloc: '200' (DEA) or 'energy'."""
    E_del = E_gross + E_imp - E_loss
    H_del = H_gross - H_loss
    th_E = {k: E[k] for k in ['coal','gas','oil','waste','biomass','biogas']}
    th_H = dict(coal=H['coal'], gas=H['gas'], oil=H['oil'], waste=H['waste'], bio=H_bio_biogas)
    def prim(d):  # primary incl. upstream
        s = 0
        for k, v in d.items():
            key = 'biomass' if k in ('biomass','biogas','bio') else k
            s += v * up[key]
        return s
    ren_E = E['wind']*up['wind'] + E['solar']*up['solar'] + E['hydro']
    thE_out = E_gross - E['wind'] - E['solar'] - E['hydro']
    hp_heat = H['elec'] + H_ambient
    thH_out = H_gross - hp_heat - H_solar - H_geo
    thermal_primary = prim(th_E) + prim(th_H)
    thermal_fuel = sum(th_E.values()) + sum(th_H.values())
    if alloc == '200':
        pE_th = prim(th_E); pH_th = prim(th_H)
    else:
        share_E = thE_out / (thE_out + thH_out)
        pE_th = thermal_primary * share_E; pH_th = thermal_primary * (1 - share_E)
    # electricity: solve imports at given PEF
    pef_el = (pE_th + ren_E + E_imp * pef_imp) / E_del
    # district heat: electricity input at pef_el, ambient heat counted 1:1, solar heat w/ capital
    pef_dh = (pH_th + H['elec']*pef_el + H_ambient + H_solar*up['solar_heat'] + H_geo) / H_del
    return dict(pef_el=pef_el, pef_dh=pef_dh, E_del=E_del, H_del=H_del,
                thermal_fuel=thermal_fuel, thermal_out=thE_out+thH_out, eff=(thE_out+thH_out)/thermal_fuel)

UP0 = dict(coal=1.0, gas=1.0, oil=1.0, waste=1.0, biomass=1.0, wind=1.0, solar=1.0, solar_heat=1.0)
UPc = dict(coal=1.10, gas=1.10, oil=1.15, waste=1.00, biomass=1.10, wind=1.03, solar=1.10, solar_heat=1.05)
UPl = dict(coal=1.06, gas=1.06, oil=1.10, waste=1.00, biomass=1.05, wind=1.02, solar=1.06, solar_heat=1.03)
UPh = dict(coal=1.15, gas=1.18, oil=1.20, waste=1.02, biomass=1.18, wind=1.06, solar=1.15, solar_heat=1.08)
NET = 1.02  # grid/plant/network capital allowance, ASSUMED

out = {}
for name, up, imp in [('no_upstream', UP0, 1.8), ('central', UPc, 1.8), ('low', UPl, 1.3), ('high', UPh, 2.3)]:
    for alloc in ['200', 'energy']:
        r = pefs(up, imp, alloc)
        f = 1.0 if name == 'no_upstream' else NET
        out[f'{name}|{alloc}'] = dict(pef_el=round(r['pef_el']*f, 3), pef_dh=round(r['pef_dh']*f, 3))
        if name == 'central' and alloc == '200':
            print('delivered elec TJ', r['E_del'], 'delivered DH TJ', r['H_del'], 'thermal eff', round(r['eff'],3))
for k, v in out.items():
    print(k, v)
json.dump(out, open(WORK + '/blind_1208/pef.json', 'w'), indent=1)
