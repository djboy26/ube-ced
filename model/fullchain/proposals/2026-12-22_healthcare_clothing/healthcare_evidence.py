"""Healthcare (HC_02): scope, energy of the services, and where imported medicines sit between Danish-made and world chemicals (22 Dec 2026).
The Eurostat figures are printed by eurostat_check/ (FIGARO 2023 with the energy accounts, no capital goods). ASSUMED marks a choice made here."""
DK, CHEM = 243.9, 2146.4                        # model v0.3.2, GJ of primary energy per million DKK: Danish medicines, world chemicals
ws = lambda x, lo, hi: (x - lo) / (hi - lo)     # 0 = imported medicines take as much energy as Danish ones, 1 = as much as world chemicals

print("Scope, million DKK, Denmark 2023")
print(f"   model, final demand for hospitals, doctors and clinics    163,115\n   Eurostat health accounts, curative and rehabilitative care 161,601   ({100*(163115/161601-1):+.1f} %)")
print("Services, kWh per person, no capital goods")
for tag, v in (("central", 1117.5), ("lower power losses outside Europe", 1102.3), ("30 % less energy per CO2 outside Europe", 1032.7)): print(f"   FIGARO 2023, {tag:42s} {v:7.1f}   model 1,110.2 ({100*(1110.2/v-1):+.1f} %)")
print("Imported medicines, position between Danish-made (0) and world chemicals (1)")
for tag, v in (("FIGARO and energy accounts, central (3.34, 1.45, 17.34 MJ per EUR)", ws(3.34, 1.45, 17.34)),
               ("same, 30 % less energy per CO2 outside Europe (2.87, 1.28, 15.13)", ws(2.87, 1.28, 15.13)),
               ("imported over Danish, 2.30, applied to the model's Danish figure", ws(2.30 * DK, DK, CHEM)),
               ("CO2 instead of energy (0.160, 0.070, 0.586 kg per EUR)", ws(.160, .070, .586)),
               ("half of world chemicals (Eriksen et al. 2026; for energy ASSUMED equal)", ws(CHEM / 2, DK, CHEM))): print(f"   {tag:72s} {v:.3f}")
print("Proposed: 0.15, drawn over 0 to 0.45")
