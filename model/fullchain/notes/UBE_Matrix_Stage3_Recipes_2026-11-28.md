# UBE matrix model, stage 3: recipes good by good (started 28 Nov 2026)

Read after `claude/UBE_Matrix_Stage2_and_Ruling_2026-11-28.md`. DJ said "go to stage 3", then "lets go to the next one", on 28 Nov. Status: **3 of 22 goods done (the home: C_01, C_03, C_02). Nothing pushed, deployed or published. Model v5 untouched.** DJ reads it in the Claude Doc "UBE tool review: the steps", tab "Stage 3" (tab id f0e2753c-42db, body node 5ac83686-3232).

## The 22 goods (model v5 values, kWh per person per year; total 2,638.1)

| Batch | Lines | kWh in v5 | Status |
|---|---|---|---|
| Home | C_01 structure 520.5; C_03 envelope extras 76.5; C_02 fittings and furnishings 70.0 | 667.0 | DONE: 568.9 (465.9 + 33.0 + 70.0 carried) |
| Food from plants | F_05 fruit 278.5; F_03 vegetables 189.7; F_01 grains 186.3; F_04 tomato 89.5; F_23 nuts 77.5; F_21 oils 62.7 | 884.2 | next |
| Food from animals | F_07 milk 136.5; F_13 poultry 111.4; F_09 cheese 85.9; F_11 pork 66.0; F_12 beef 54.0; F_08 yoghurt 51.8 | 505.6 | to do |
| Food from the sea | F_18 shellfish 108.6; F_16 white fish 78.4; F_17 oily fish 36.1 | 223.1 | to do |
| Goods and services | T_01 clothing 132.1; TR_02 vehicles 127.0; HY_07 waste service 50.0; HY_01 toilet paper 49.0 | 358.1 | to do |

In v5 every one of these is a quantity times one ESTIMATED or ASSUMED intensity with no recipe behind it. Whole matrix system after the home (stages 1, 2 and these three lines): 5,255.6 kWh. Core battery 13 of 13.

Pipeline: `build_stage1.py` -> `stage3_dwelling.py` (writes system_stage3a.yaml) -> `stage3_home_extras.py` (reads 3a, writes system_stage3b.yaml). Project copies: `claude/UBE_Matrix_Stage3_dwelling_recipe.py`, `claude/UBE_Matrix_Stage3_home_extras_recipe.py`.

## C_01, the home's structure: 465.9 kWh (v5 520.5; -10.5 %)

- Inventory (the Danish material inventory that data request DR-6 asked for): Birgisdottir & Madsen (2017), SBi 2017:08, Bilag 1, pp. 47-53, https://vbn.aau.dk/ws/portalfiles/portal/682589838/SBi_2017-08.pdf. Mass and service life of every material of three cases: "Parcel mur" (new one-storey brick detached house, 150 m2, 1,138 kg/m2), "Etage-tung" (heavy block, 1,400 m2, 1,052 kg/m2), "Etage-trae" (six timber terraces, 40 dwellings, 4,000 m2, 483 kg/m2). Mapped to DJ's reference mix R-49: detached 21 %, flats 55 %, terraced 24 %. LCAbyg service lives.
- Energy per kg: University of Bath Inventory of Carbon and Energy. From Hammond & Jones (2008), Proc. ICE Energy 161(2), Table 2 (https://core.ac.uk/download/161909861.pdf): concrete 0.95, steel general 24.4 (42.3 % recycled; secondary 9.5, primary 35.3), bricks 3, mortar 1.4, aerated blocks 3.5, glass 15, sawn softwood 7.4, plywood 15, MDF 11. From ICE summary rows seen in search results: mineral wool 16.6, expanded polystyrene 88.6 (46.2 feedstock), plasterboard 6.75. ASSUMED (ICE v2.0 values as Claude recalls them; the table could not be read back): aggregate 0.083, clay tile 6.5, ceramic tile 12, aluminium 155, paint 70, polyethylene 83.1, bitumen 51, rubber 91, cellulose 2.1; stand-ins: laminate floor = MDF, tile adhesive = mortar, equipment = steel, cement-bonded board 5.5.
- Method: kg per m2 and year = mass x ceil(50 / service life) / area / 50. Boundary: materials to gate or site, replacements included; not inside: transport to site, the building site, demolition and waste. The wood's own heat value is not counted; fossil feedstock in plastics is.

| Home type | kWh/m2/yr over 50 years | first build | share on assumed coefficients | largest items |
|---|---|---|---|---|
| Detached | 18.63 | 15.36 | 32.6 % | EPS 3.5, PE pipe 2.0, concrete 1.9, brick 1.7 |
| Flats | 23.75 | 21.15 | 10.3 % | steel 11.6, concrete 4.5, mineral wool 1.7 |
| Terraced (timber) | 13.82 | 11.46 | 27.6 % | timber 4.2, concrete 1.6, bitumen 1.6 |
| Reference mix | 20.29 | | | v5: 22.67 |

- 20.29 x 22.9595 m2 per person = 465.9 kWh, of which 404.2 first build and 61.7 replacements (building upkeep).
- Cross-check at 120 years against the report's own PEtot: flats 11.88 vs 13.9 (report adds end of life); timber terraces 7.89 vs 20.8, of which "nearly 60 %" renewable (read as the wood's own energy), leaving about 8.3.
- Sensitivities: reinforcing steel at 9.5 gives flats 16.7 and the mix about 16.3; a 120-year period roughly halves the yearly figure; counting wood's own energy raises timber homes steeply.

## C_03, envelope extras: 33.0 kWh (v5 76.5)

v5's C_03 is an assumed 0.6 GJ/m2 over 50 years for "insulation, triple glazing, the heat-recovery unit and ducts, solar shading" (Decent Dwelling Standard sec 5.2; no external source). The three homes are low-energy class 2015 buildings, so their insulation is already inside C_01; adding v5's lump would count it twice. The recipe counts only what the homes lack:

| Item | kWh/person/yr | Basis |
|---|---|---|
| Third pane of glass | 12.4 | 0.2166 m2 window per m2 floor (inventory), 10 kg per pane per m2 (inventory), 20-year life, glass 15 MJ/kg. Sourced |
| Solar shading | 12.8 | 1.5 kg aluminium per m2 window, 25-year life. ASSUMED |
| Ventilation ducts | 4.7 | 1.5 kg galvanised steel per m2 floor (0.8 to 3), 50-year life (BUILD 2021:32 service life). Mass ASSUMED |
| Heat-recovery units, flats only | 3.0 | 43 kg per unit as in the other two homes, one per dwelling of 2.13 people, 25-year life. ASSUMED |

The Danish default-values document for installations (Social- og Boligstyrelsen) gives only CO2 per m2 and service lives, no masses.

## C_02, fittings and furnishings: 70.0 kWh carried, DJ's call open

- v5's 70 is one sum for "maintenance, fittings and furnishings" with no list. Maintenance is now counted in C_01 (61.7 kWh of replacements), so 70 can cover maintenance or furnishings, not both.
- Call put to DJ in the Stage 3 tab: A (Claude's pick, carried in the matrix) = fittings and furnishings only, kept at 70 as an assumed sum behind the tick until a list is set; Claude's rough all-assumed list (kitchen units, doors, sanitary ware, beds, storage, table and chairs, sofa; about 380 kg per person, 20-year life, 12 MJ/kg) lands near 63. B = 8 (70 minus the maintenance now in the structure). C = DJ names the list and Claude builds its recipe.
- DJ's ruling 4 of 28 Nov already says upkeep stays a sum behind a tick.

## Open items

- DJ's call on C_02 (above).
- Verify the ASSUMED ICE values from the original table; source duct and shading masses.
- Whether the reference period (50 years) and wood's stored energy become page switch settings.

## Method notes for the remaining goods

- Rule: each good's number must come out of its recipe (physical quantities x sourced energy per unit); a database value may stand at the edge and must be declared.
- Web reading limits met on 28 Nov: the automated reader scrambles ICE v2.0's table columns and returned feedstock values as totals (EPS 46.2, bitumen 42, PE 54.4); it refuses verbatim table dumps; two other ICE copies failed to load. Ask for tables as "one row per line".
- Danish sources already located for food: DST ENE2HA (dairies 1.212 MJ per kg raw milk; slaughterhouses 0.652 kWh per kg carcass; retail 1.4 MJ per kg sold), JRC 2015 food-sector stage shares, the project's tomato tree and route docs.
