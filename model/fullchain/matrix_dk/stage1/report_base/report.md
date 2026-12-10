# Denmark 2023 matrix model, stage 1 :: base

**4,678 – 5,763 kWh external energy per functional unit** (median 5,170; central 4,687)

- by tag `carrier`: coal 256, gas 99.5, oil 1,126, waste 205, biomass 1,173, biogas 135, wind 688, sun 153, hydro 0.699, imported_electricity 111, geothermal 0.616, biofuel 73.3, oil_upstream 209, gas_and_heat 112, chain_fuels 312, chain_fuel_supply 31.2
- by tag `source_class`: stock 2,352, flow 2,224, import 111
- ρ(A) 0.2000; 99 % by tier 5; reconciliation gap 5.5e-11; draws 100000, rejected 0
- largest assumption swing: EXTERNAL -> PumpFuel {'source_class': 'stock', 'carrier': 'oil'} (23.3 %)
- could not obtain: Traced supply chains of plant fuels (standard mark-ups stand in); capital goods; a measured biofuel share at the pump; a sourced well-to-tank value; the fuel mix inside healthcare's chain; the agency's own splitting rule.
