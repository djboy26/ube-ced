"""Stage 5, batch 1 of the source review (8 Dec 2026): replace assumed or recalled numbers with published ones.
Since v0.3.3 (22 Dec 2026) also the clothing and bedding values DJ adopted that day.

    python3 -B stage5_sources_1208.py <out dir>     (reads <out dir>/system_full.yaml, keeps the stage-4 copy as system_full_stage4.yaml,
                                                      writes the changed system_full.yaml and stage5_changes.csv)

Every change below names its source and the place in it. Nothing is fitted to a target. Running the script twice gives the same file:
it always starts again from the stage-4 copy.
"""
import csv, shutil, sys
from pathlib import Path
import yaml

HH = 2.13          # persons per household, Statistics Denmark FAM44N 2023 (locked decision)
MJ = 3.6           # MJ per kWh

MH2020 = dict(citation="Millward-Hopkins, Steinberger, Rao and Oswald (2020) Providing decent living with minimum energy: a global scenario, "
                       "Global Environmental Change 65, 102168 (https://doi.org/10.1016/j.gloenvcha.2020.102168)",
              year=2020, locator="Table 2", accessed="2026-12-08")
JRC_WASH = dict(citation="Boyano, Cordella, Espinosa, Villanueva and others (2017) Ecodesign and Energy Label for household washing machines and "
                         "washer-dryers, preparatory study, JRC109033; Task 5 draft of 27 Oct 2015 (https://susproc.jrc.ec.europa.eu/product-bureau/sites/"
                         "default/files/contentype/product_group_documents/1581684906/WASH_Prepstudy_T5-7_20151027.pdf)",
                year=2015, locator="Table 5.1, pp. 12-13: real-life base case 0.713 kWh a cycle, 0.210 kWh/kg, 220 cycles, 3.4 kg", accessed="2026-12-08")
EC_FRIDGE = dict(citation="European Commission, Energy Efficient Products: household refrigerating appliances, facts and figures "
                          "(https://energy-efficient-products.ec.europa.eu)", year=2020,
                 locator="average refrigerator-freezer sold in 2020: 181 kWh a year (1990: 477)", accessed="2026-12-07")
EA2018 = dict(citation="European Aluminium (2018) Environmental Profile Report: life-cycle inventory data for aluminium production and transformation "
                       "processes in Europe (https://european-aluminium.eu/wp-content/uploads/2023/01/European-Aluminium_Environmental-Profile-Report-2018_full-version.pdf)",
              year=2018, locator="Table 4-17 (primary consumed in Europe 1.6E+05 MJ/t), Table 8-3 (remelted 5.9E+03), Table 5-3 (sheet 9.0E+03), "
                                 "Table 7-3 (extrusion 1.6E+04); total primary energy, net calorific value", accessed="2026-12-08")
ACC_HDPE = dict(citation="Franklin Associates (ERG) for the American Chemistry Council (October 2020) Cradle-to-gate life cycle analysis of high-density polyethylene "
                         "(HDPE) resin (https://americanchemistry.com/content/download/8059/file/Cradle-to-Gate-Life-Cycle-Analysis-of-High-Density-Polyethylene-HDPE-Resin.pdf)",
                year=2020, locator="Table 2, p. 17: 73.8 GJ per 1,000 kg; p. 18: of which 49.5 GJ material feedstock energy. Heating values: the same preparer's 2011 "
                                   "nine-resins report (pp. 1-12, 1-13) quotes energy as HHV and gives LHV = 0.925 x HHV for plastics", accessed="2026-12-08")
HHV_TO_LHV = 0.925       # red team W3 (8 Dec 2026): North American HHV brought to the project's net basis; applied to the whole figure (ASSUMED for the process fuels)
TORRY = dict(citation="Waterman, J. J. (2001 ed.) Measures, stowage rates and yields of fishery products, Torry Advisory Note 17, FAO and SIFAR "
                      "(https://www.fao.org/4/x5898e/x5898e01.htm)", year=2001,
             locator="sec 7, edible portion of miscellaneous species, 'multiply landed weight by': shrimp, brown 0.30-0.40; prawn 0.4; mussel 0.08-0.20",
             accessed="2026-12-08")
METSA = dict(citation="Metsa Tissue, Metsa Tissue products for consumer markets (company article, no year) "
                      "(https://metsagroup.com/metsatissue/news-and-publications/cases-and-articles/metsa-tissue-products-for-consumer-markets)", year=2024,
             locator="Europeans consume around 14.3 kg of tissue paper per person a year; toilet paper nearly 10 kg, 68 %", accessed="2026-12-08")
CT2010 = dict(citation="Carbon Trust (2010) Industrial Energy Efficiency Accelerator, bakery sector, as tabulated in: Lopez-Aviles, Veldhuis, Leach and Yang (2019) "
                       "Sustainable energy opportunities in localised food production and transportation: a case study of bread in the UK, Sustainable Production and "
                       "Consumption 20, 98-116 (https://doi.org/10.1016/j.spc.2019.05.004; open copy ORA uuid 69beec5c-749a-4aa7-be1f-7ebb9050e3cd)",
              year=2010, locator="Table 1, p. 10: 89 large UK industrial bakery sites, final energy per kg of bread: electricity 0.224 kWh, natural gas 0.560, fuel oil "
                                 "and LPG 0.016, total 0.800 kWh (2.88 MJ)", accessed="2026-12-08")
UNIDO = dict(citation="Chukhno, V. (2012) Energy efficiency benchmarking in the bakery subsector of Ukraine's agro-industrial sector, UNIDO "
                      "(https://downloads.unido.org/ot/46/77/4677434/DRAECK_ENE_RRE_UKR_2015_103078_1.pdf)", year=2012,
             locator="Table 1 p. 20 and pp. 22-23: 14 bakeries, best 80.9 kg of conventional fuel (29.3 MJ/kg) and 46.8 kWh a tonne, average 115.0 kg and 89.3 kWh",
             accessed="2026-12-08")
IDF2022 = dict(citation="International Dairy Federation (2022) The IDF global Carbon Footprint standard for the dairy sector, Bulletin of the IDF 520/2022 "
                        "(https://doi.org/10.56169/FKRK7166)", year=2022,
               locator="sec 2.4.9, p. 14: for dairy co-products in the dairy site, allocation based on the mass of dry matter (DM) or milk solids (MS) is recommended",
               accessed="2026-12-08")
PRYSMIAN = dict(citation="Prysmian Group, Energy consumption of telecommunication access networks (white paper), sec. on customer premises equipment "
                         "(https://www.prysmian.com/staticres/energy-consumption-whitepaper/18/)", year=2020,
                locator="measured AVM Fritzbox 7490 9-11 W; average VDSL2-vectoring router set to 10 W, cable modem router 13 W", accessed="2026-12-08")
GARMENT = dict(citation="Five routes on one boundary (field or well to the garment factory's gate, primary energy, energy held in the fibre counted; no source states that it counts capital goods): "
                        "National Bureau of Statistics of China, Statistical Yearbook 2012, table 7-9 (year 2010); Allwood, Laursen, Malvido de Rodriguez and Bocken (2006) "
                        "Well dressed?, University of Cambridge, cotton T-shirt and viscose blouse; Apparel Impact Institute (2026) Taking Stock; Zamani, Svanstroem, Peters "
                        "and Rydberg (2014) J. Industrial Ecology, https://doi.org/10.1111/jiec.12208, Table 1",
               year=2026, locator="model/fullchain/proposals/2026-12-22_healthcare_clothing/clothing_evidence.py: 43.6, 44.4, 61.1, 67.8, 75.3 kWh/kg; mean 58.5, median 61.1",
               accessed="2026-12-22")
TRACES = dict(citation="UBE project, Supply Chain Traces sec 3.5 (laptop electricity, T2 divided by 2.13)", year=2026, locator="sec 3.5", accessed="2026-11-28")

# ---- the changes: (kind, key, new fields, why)
# kind "coef": a coefficient found by (input, output); kind "ext": an external entry found by its process
A02 = 2500.0 * 6.0 * 365.0 / 1000.0                       # lm x h x days / 1000 = klm-h a household a year
CHANGES = [
    ("coef", ("Electricity", "L_A_02"),
     dict(value=A02 / 150.0 / HH, low=A02 / 200.0 / HH, high=A02 / 100.0 / HH, status="DERIVED", source=MH2020,
          note="lighting: 2,500 lm a household, 6 h a day, 150 lm/W (Millward-Hopkins Table 2), over 2.13 persons. Band: 200 to 100 lm/W (ASSUMED range of LED "
               "efficacy). DJ's ruling of 28 Nov 2026 (published value). Was 75 (project taxonomy, 4.4 times the reference)"),
     "DJ ruling 28 Nov: lighting to the published reference"),
    ("coef", ("Electricity", "L_A_04"),
     dict(value=80.0 * 2.4 / MJ, low=80.0 * 0.210, high=83.0, status="DERIVED", source=MH2020,
          note="laundry, washing and drying: 80 kg of washing a year at 2.4 MJ/kg (Millward-Hopkins Table 2). Low: the same 80 kg washed only, at the EU "
               "real-life 0.210 kWh/kg (JRC wash preparatory study, Table 5.1), dried on a line. High: model v5's 83 (project taxonomy). DJ's ruling of 28 Nov 2026"),
     "DJ ruling 28 Nov: laundry to the published reference"),
    ("coef", ("P_Clothing", "L_T_01"),
     dict(value=4.0, status="DERIVED", source=MH2020,
          note="4 kg of new clothing a year (Millward-Hopkins Table 2). The project's +0.75 kg Nordic premium had no source and is dropped (DJ's ruling of 28 Nov 2026). "
               "Danes buy 10.9 kg (Danish EPA 2018)"),
     "DJ ruling 28 Nov: clothing without the unsourced Nordic premium"),
    ("coef", ("Electricity", "L_A_01"),
     dict(value=85.0, low=75.0, high=2150.0 * 365.0 * 0.8 / 3600.0, status="DERIVED", source=MH2020,
          note="cooking: central 85 kWh, Millward-Hopkins 2020 supplementary data, 0.30-0.31 GJ a person a year (Sourcing Register D-48; unchanged). "
               "High: every one of 2,150 kcal a day cooked at the paper's 0.8 kJ/kcal (Table 2) = 174 kWh; was 350 (withdrawn project taxonomy). Low 75 kept"),
     "band top from the published intensity instead of the withdrawn 350 (needs DJ's yes)"),
    ("coef", ("Electricity", "L_A_03"),
     dict(value=440.0 / MJ / HH, low=440.0 / MJ / HH, high=181.0 / HH, status="DERIVED", source=MH2020,
          note="cold storage: one fridge-freezer a household at 0.44 GJ a year (Millward-Hopkins Table 2), over 2.13 persons. High: the average refrigerator-freezer "
               "sold in the EU in 2020, 181 kWh a year (European Commission). Was 98 (project taxonomy 75-120)"),
     "published reference replaces the taxonomy value (needs DJ's yes)"),
    ("coef", ("Electricity", "L_CM_05"),
     dict(value=220.0 / MJ / HH, low=0.7 * 220.0 / MJ / HH, high=1.3 * 220.0 / MJ / HH, status="DERIVED", source=MH2020,
          note="laptop in use: 220 MJ a laptop a year, one a household (Millward-Hopkins Table 2), over 2.13 persons. Band +/-30 % ASSUMED; the project's own "
               "trace gave 21 kWh (Supply Chain Traces sec 3.5), inside the band"),
     "published reference replaces the assumed value (needs DJ's yes)"),
    ("ext", "M_alu",
     dict(value=((1 - 0.33) * 160.0 + 0.33 * 7.2 + 12.5) / MJ, low=(0.5 * 160.0 + 0.5 * 5.9 + 9.0) / MJ, high=(0.8 * 160.0 + 0.2 * 8.5 + 16.0) / MJ,
          status="DATABASE", source=EA2018,
          note="aluminium as a formed part: primary aluminium consumed in Europe 160 MJ/kg and recycled metal 7.2 MJ/kg, the mean of remelted new scrap 5.9 (Table 8-3) and "
               "refined old scrap 8.5 (Table 8-6) (European Aluminium 2018), recycled share 33 % "
               "(ASSUMED, ICE's share; band 20-50 %), plus forming, the mean of sheet 9.0 and extrusion 16.0 MJ/kg. Low: half recycled, sheet. High: a fifth recycled, "
               "extrusion. Was 155 MJ/kg (ICE as recalled, not read back)"),
     "recalled ICE value replaced by the European Aluminium figures (needs DJ's yes)"),
    ("ext", "M_pe",
     dict(value=73.8 * HHV_TO_LHV / MJ, low=0.9 * 73.8 * HHV_TO_LHV / MJ, high=1.1 * 73.8 * HHV_TO_LHV / MJ, status="DATABASE", source=ACC_HDPE,
          note="polyethylene (HDPE resin), cradle to gate, 73.8 MJ/kg gross of which 49.5 feedstock (Franklin Associates for the ACC, October 2020), times 0.925 to net "
               "heating value = 68.3 MJ/kg, feedstock 45.8 (the preparer's own HHV-to-LHV factor for plastics). Band +/-10 % ASSUMED. Was 83.1 MJ/kg (ICE as recalled, "
               "not read back). Ruling B: packaging film burned within the year carries no feedstock, so 45.8 MJ/kg is taken off in the whole-chain script"),
     "recalled ICE value replaced by a published resin inventory (needs DJ's yes)"),
    # ---- batch 2 (8 Dec 2026)
    ("coef", ("LandedCrustacean", "P_Shellfish"),
     dict(value=0.8 / 0.35, low=0.5 / 0.40, high=1.0 / 0.30, status="ASSUMED", source=TORRY,
          note="kg landed per kg eaten: 80 % shrimp and prawn by eaten weight (50 to 100 %, ASSUMED), peeled yield 0.35 (0.30 to 0.40), Torry Advisory Note 17: "
               "brown shrimp 0.30-0.40, prawn 0.4 of landed weight. Was 0.33 (0.25 to 0.40), assumed. The species mix is still the weakest input of the fish lines"),
     "yield from the Torry/FAO table; species mix still assumed"),
    ("coef", ("LandedMussel", "P_Shellfish"),
     dict(value=0.2 / 0.14, low=0.0, high=0.5 / 0.08, status="ASSUMED", source=TORRY,
          note="kg landed per kg eaten: 20 % mussels by eaten weight (0 to 50 %, ASSUMED), meat yield 0.14 (0.08 to 0.20), Torry Advisory Note 17. Was 0.25, assumed"),
     "yield from the Torry/FAO table; species mix still assumed"),
    ("coef", ("P_Tissue", "L_HY_01"),
     dict(value=14.3 * 0.68, low=5.0, high=12.0, status="DERIVED", source=METSA,
          note="toilet paper 9.7 kg per person per year: Europeans' 14.3 kg of tissue, 68 % of it toilet paper (Metsa Tissue, a producer's article, no year; "
               "no Danish statistic found open). Band 5 to 12 kept (12: Germany). Was 8, assumed"),
     "producer's published European average replaces an assumed 8 kg (weak source; needs DJ's yes)"),
    # ---- batch 3 (8 Dec 2026)
    ("coef", ("Electricity", "L_CM_02"),
     dict(value=29.0, low=29.0, high=111.0 / HH, status="ASSUMED", source=PRYSMIAN,
          note="home broadband router: 29 kWh a person (one box a household at about 7 W, always on; Supply Chain Traces sec 3.4), kept by DJ's ruling of 8 Dec 2026. "
               "Upper part of the band from published figures: a typical VDSL2 router at 10 W = 41.1 (Prysmian white paper; Fritzbox measured 9-11 W) and 111 kWh a "
               "year measured for a fibre modem plus Wi-Fi router in a Swedish home = 52.1 (Malmodin, Ericsson 2023, 'Just measure it')"),
     "DJ ruling 8 Dec: router kept at 29; published 10 W and 111 kWh set the top of the band"),
]
# bakery (DJ: estimate it): the Carbon Trust's measured average of 89 large UK bakeries, 0.800 kWh of final energy a kg of bread, 28 % electricity.
# Band: the best and the average of 14 Ukrainian bakeries (UNIDO 2012): 0.706 and 1.025 kWh a kg (conventional fuel at 29.3 MJ/kg).
# 1.19539 kg of bread a kg of the grain mix and milling 0.07 kWh a kg (0.05 to 0.10) as before.
GAS_NCV_GCV = 0.185 / 0.205   # red team W5: the Carbon Trust table's gas is on gross calorific value (DEFRA 2012 factors 0.185 gross, 0.205 net kg CO2/kWh)
KB = 0.573785 / (0.6 * 0.8); LO, HI = (80.933 * 29.3 / 3600 + 0.046774) / 0.800, (114.985 * 29.3 / 3600 + 0.089269) / 0.800
CHANGES += [
    ("coef", ("Electricity", "P_Grains"),
     dict(value=0.07 + 0.224 * KB, low=0.05 + 0.224 * LO * KB, high=0.10 + 0.224 * HI * KB, status="DERIVED", source=CT2010,
          note=f"milling 0.07 kWh a kg of grain (0.05 to 0.10, ASSUMED) plus the bakery's electricity, 0.224 kWh a kg of bread (Carbon Trust 2010, 89 large UK "
               f"bakeries), times {KB:.3f} kg of bread a kg of the grain mix. Band: bakery energy from the best ({LO * 0.8:.3f}) to the average ({HI * 0.8:.3f} kWh a kg) of "
               f"14 Ukrainian bakeries (UNIDO 2012). Was 40 % of an assumed 0.8 kWh a kg"),
     "bakery electricity from measured plants (DJ: estimate it)"),
    ("coef", ("ChainFuels", "P_Grains"),
     dict(value=(0.560 * GAS_NCV_GCV + 0.016) * KB, low=(0.560 * GAS_NCV_GCV + 0.016) * LO * KB, high=(0.560 * GAS_NCV_GCV + 0.016) * HI * KB, status="DERIVED", source=CT2010,
          note=f"the bakery's oven and boiler fuel, {0.560 * GAS_NCV_GCV + 0.016:.3f} kWh a kg of bread: gas 0.560 on gross calorific value brought to net (x{GAS_NCV_GCV:.3f}) "
               f"+ oil and LPG 0.016 (Carbon Trust 2010), times {KB:.3f}. Band as for electricity (UNIDO 2012, net basis). Was 60 % of an assumed 0.8 kWh a kg"),
     "bakery fuel from measured plants (DJ: estimate it)"),
]
for prod in ("P_Milk", "P_Yoghurt", "P_Cheese", "P_Butter"):
    CHANGES.append(("coef", ("MilkAtDairy", prod), dict(status="DERIVED", source=IDF2022),
                    "dairy allocation by dry matter is the IDF 2022 standard's recommendation; value unchanged"))
CHANGES += [
    # ---- DJ's rulings of 8 Dec 2026
    ("coef", ("L_A_05", "PersonYear"),
     dict(value=0.0, status="DERIVED", source=MH2020,
          note="other household electronics: OUT of the floor by DJ's ruling of 8 Dec 2026, because Millward-Hopkins Table 2 has no such row (cooker, "
               "fridge-freezer, washing, light, phone and laptop only) and the 40 kWh had no published source. The line stays in the model with its 40 kWh "
               "at the socket as an add-on the visitor can tick or type on the page"),
     "DJ ruling 8 Dec: out of the floor, an add-on on the page"),
]
# ---- v0.3.3: DJ's ruling of 22 Dec 2026 (decision card, "Adopt all three"); the medicines part of it is in worldtable/dk_block.py and basket_intervals.py
GARMENT_KG = (35.0, 60.0, 6000.0 * 0.691 / 10.1152 / MJ)      # kWh of primary energy per kg of garment; the top is the value used until v0.3.2 (Sandin and others 2019)
BEDDING_KG = 1.5                                              # kg of bedding a person a year, model v5's quantity, kept (ASSUMED, no source)
CHANGES += [
    ("ext", "P_Clothing",
     dict(value=GARMENT_KG[1], low=GARMENT_KG[0], high=GARMENT_KG[2], status="DERIVED", source=GARMENT,
          note="making 1 kg of clothing, fibre to finished garment: 60 kWh of primary energy, between the mean (58.5) and the median (61.1) of five routes put on one "
               "boundary. Low 35: just under the lowest end of any route (37, China 2010). High 113.9: Sandin and others 2019, the value used until v0.3.2, about 1.5 times "
               "the step build from the same group; the process behind that gap is unresolved"),
     "DJ ruling 22 Dec: clothing from five sources on one boundary instead of one report"),
    ("coef", ("Electricity", "L_T_02"),
     dict(value=0.0, low=0.0, high=0.0, status="DERIVED", source=GARMENT,
          note="bedding: its energy is one figure made abroad since v0.3.3 (record L_T_02), so no Danish grid electricity"),
     "DJ ruling 22 Dec: bedding on clothing's energy per kg"),
    ("ext", "L_T_02",
     dict(value=BEDDING_KG * GARMENT_KG[1], low=BEDDING_KG * GARMENT_KG[0], high=BEDDING_KG * GARMENT_KG[2], status="ASSUMED", source=GARMENT,
          tags=dict(source_class="mixed", carrier="bedding_production_abroad"),
          note="bedding: 1.5 kg a year (model v5's quantity, no source) at clothing's energy per kg, ASSUMED to hold for bed textiles. Was 19.5 kWh/kg, "
               "which model v5 marks as having no source"),
     "DJ ruling 22 Dec: bedding on clothing's energy per kg"),
    ("coef", ("L_T_02", "PersonYear"),
     dict(note="bedding: once per person-year", source=GARMENT),
     "label only: the line has a recipe since v0.3.3; value unchanged"),
]


def apply(d):
    log = []
    for kind, key, new, why in CHANGES:
        if kind == "coef":
            hits = [c for c in d["coefficients"] if (c["input"], c["output"]) == key]
        else:
            hits = [x for x in d["external"] if x["process"] == key]
        assert len(hits) == 1, (key, len(hits))
        h = hits[0]; old = (h.get("value"), h.get("low"), h.get("high"), h.get("status"))
        for k, v in new.items():
            h[k] = round(v, 6) if isinstance(v, float) else v
        if "low" not in new and "low" in h and h.get("distribution") != "fixed":
            pass
        log.append(dict(record=f"{key[0]} -> {key[1]}" if kind == "coef" else key, old_value=old[0], old_low=old[1], old_high=old[2], old_status=old[3],
                        new_value=h.get("value"), new_low=h.get("low"), new_high=h.get("high"), new_status=h.get("status"), why=why))
    return log


if __name__ == "__main__":
    out = Path(sys.argv[1])
    full, keep = out / "system_full.yaml", out / "system_full_stage4.yaml"
    if not keep.exists():
        shutil.copyfile(full, keep)
    d = yaml.safe_load(open(keep, encoding="utf-8"))
    log = apply(d)
    full.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=220), encoding="utf-8")
    with open(out / "stage5_changes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0])); w.writeheader(); w.writerows(log)
    for r in log:
        print(f"{str(r['record']):<28} {r['old_value']!s:>10} -> {r['new_value']!s:<10} [{r['new_low']}, {r['new_high']}] {r['new_status']}")
