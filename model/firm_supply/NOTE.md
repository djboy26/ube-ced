# Firm supply: carrying UBE through Denmark's windless weeks

About a quarter of the count, 2,844 of 11,870 kWh per person a year, is used inside Denmark and has to be met hour by hour. In a model of 37 weather years (1982 to 2018), wind, sun and storage serve that part in every hour. The larger fleet below also holds on Danish output measured from January 2016 to December 2026, the still November of 2024 included. It needs large pit heat stores, plus either a battery of about 30 to 45 kWh per person or a hydrogen store of about 90 to 120 kWh per person. The model has no breakdowns, and Denmark has neither store at that scale today.

22 December 2026. The code, the results and the steps to rerun them are in [README.md](README.md). A separate AI session checked the study the same day with a dispatch program of its own (`independent_check.py`). It got the same design sizes, and its harder tests widened the ranges given here. No outside expert has reviewed the study yet.

## Which part is Danish electricity demand

The central count is 11,870 kWh per person a year (range 11,196 to 13,356), and most of it is used in factories, farms and ships abroad. A Danish wind lull does not touch those directly, so UBE matches them over the year by credit.

| Part of the count | How it is treated | kWh per person a year |
| --- | --- | --- |
| Electricity at home, in shops and services | Used in Denmark, as counted | 1,314 |
| District heat | Made by heat pumps, with pit heat stores | 408 |
| Bus, rail and car fuel | Electrified, one third of the diesel energy | 417 |
| Fuel in Danish industry and shops | Electrified one for one, the cautious choice | 705 |
| **Must be met hour by hour** | **Electricity at the plant, grid losses included** | **2,844** |
| Supply chains abroad | Matched over the year by credit | about 6,800 |

The two parts do not add up to 11,870, because the count is in primary energy. What Denmark uses today counts as about 5,050 kWh there. Run on electricity, the same services take 2,844, and about 2,200 kWh of fuel and conversion losses disappear.

Three inputs come from the UBE model v0.3.2, by raising one energy factor slightly and reading how much the count moves (`demand_inputs.py`). The diesel is the model's recipe line for transport fuel, 1,309.5 kWh, divided by 1.1252 for making and delivering the fuel. The industry fuel covers all Danish industries, transport firms included, and does not overlap with the diesel.

| Input to the hourly model | kWh per person a year | Largest needs behind it |
| --- | --- | --- |
| Electricity used in Denmark | 1,219.2 | Home electricity 263, food 243, healthcare 181, transport 167 |
| District heat used in Denmark | 953.3 | Home heat 792, healthcare 144 |
| Diesel for bus, rail and car | 1,163.8 | Transport only |
| Fuel burned in Danish industry and shops | 654.9 | Healthcare 220, food 191, transport 81, home 66, communication 60 |

For 5,935,000 people the hourly part is 16.9 TWh a year. It is the UBE basket only, not all Danish demand. If the whole count had to be firm in Denmark, storage would be about 6.3 to 8.6 TWh, four to five times the lean fleet's.

The numbers in this note were run on model v0.3.2. Version 0.3.3, released on 22 December 2026, puts the count at 11,888 kWh (range 11,255 to 13,426) and the hourly part at 2,823, 0.8 % lower. With its inputs the larger fleet needs a hydrogen store of 87 kWh per person or a battery of 29, and the lean fleet 275 of hydrogen. The energy used abroad rises from about 6,800 to 6,900. The sizes and the ranges below stand.

## What it takes

| | Lean fleet | Larger fleet, built to generate the full energy share |
| --- | --- | --- |
| Yearly generation against the hourly need | 1.7 times | 4.2 times |
| Wind on land, wind at sea, sun (GW) | 5, 2, 7 | 12, 4.8, 16.8 |
| Pit heat stores (kWh of heat per person) | 253 | 253 |
| Batteries (kWh per person) | 0.8 | 0.8 |
| Hydrogen store (TWh) | 1.7 | 0.5 |
| Hydrogen store (kWh per person) | 284 | 88 |
| Need met from hydrogen | 6.5 % | 1.7 % |
| Battery size if there is no hydrogen (kWh per person) | 66 | 29 |
| Hours unserved in 37 years | 0 | 0 |

- The lean fleet has 7 GW of wind. Denmark had 8.4 GW of wind and 5.4 GW of sun registered in November 2026.
- UBE already asks for the larger fleet, because it also has to credit the energy used abroad. That size cuts the store to a third.
- The larger fleet is twice today's wind capacity, and 2.4 times today's wind and sun together. The storage gets easier because the build gets bigger.
- **The larger fleet generates the full energy share only at 2030 yields.** It makes 11,840 kWh per person a year in the model. At the yields measured from 2016 to 2025 it would have made 9,384 to 10,727, on average 10,176.
- That average still covers the hourly need, storage losses and the energy used abroad, about 9,860 kWh together. Two of the ten years, 2021 and 2025, fall short. To generate 11,870 at measured yields, the fleet would have to be about 17 % larger.
- Each store is sized to the largest draw in the record, so zero unserved hours is how the sizes are defined. It carries no safety margin.

![Figure 1. Hydrogen store needed against fleet size. The two marked fleets are the ones in the table. The grey line is the cheapest design at each size, so a hand-picked fleet can need less storage than the line](figures/figure1_fleet_vs_store.png)

## The hardest weeks

- **The worst seven days end on 19 December 2007.** The lean fleet falls 55 kWh per person short of a 65 kWh need, before storage.
- **For the lean fleet the hard case is a weak winter.** Its store drains for 105 days, from 1 December 2008 to 16 March 2009.
- **For the larger fleet the hard case is the windless spell.** Its store drains for twelve days, from 10 to 22 December 2007.
- **The worst measured week is 5 to 12 November 2024.** It leaves the larger fleet 28 to 31 kWh per person short before storage. In the modelled years the worst is 41.
- **One year of data is not enough.** Sized on a single year, the lean fleet's store would come out at less than half the size needed in 27 of the 37 years.

![Figure 2. December 2007 with the larger fleet, day by day](figures/figure2_december_2007.png)

![Figure 3. Largest draw on the hydrogen store in each winter](figures/figure3_winters.png)

## Does the store exist?

- **Pit heat stores.** The design uses 1,500 GWh of heat, about 26 million m³ of water. That is some 129 stores of 200,000 m³.
- **Batteries.** Without hydrogen, the larger fleet's base case takes 175 GWh of batteries for the whole country.
- **Gas today.** Denmark's two gas stores held about 10 TWh of methane in 2024. Hydrogen holds roughly a third of that energy in the same space, and storing hydrogen in an aquifer is not proven at scale.
- **Hydrogen planned.** Green Hydrogen Hub is planned at 200 to 240 GWh. The larger fleet needs two to three of them, the lean fleet seven to eight. A February 2026 report still had it before the investment decision.
- **Biogas is the nearer route.** Burned in turbines in place of hydrogen, it would take 0.7 TWh a year for the larger fleet and 1.2 TWh in the worst year. Denmark made 8 to 9 TWh in 2024, depending on the source, and that gas already has other users.

## The plant for 10,000 people

The white paper's engineering sketch holds on the present count, for home heat and power only. It has three 4 MW turbines, a 14,200 m³ pit store, a 5 MW heat pump and a 216 MWh battery (22 kWh per person).

| Battery | Wind series | Import in the worst week (kWh per person) | Years with any import |
| --- | --- | --- | --- |
| 216 MWh | Country average | 0 | 0 of 37 |
| 216 MWh | Rough single site | 2 to 9 | 1 to 3 of 37 |
| 2 MWh | Country average | 7 to 8 | 37 of 37 |
| 2 MWh | Rough single site | 12 to 25 | 37 of 37 |

So the right to import, principle P6 of the UBE white paper, is needed even with the big battery. The single-site series is a rough approximation, and a real site needs its own wind record.

## What could break it

| Test | Lean fleet, hydrogen (TWh) | Larger fleet, hydrogen (kWh per person) | Larger fleet, battery if no hydrogen (kWh per person) |
| --- | --- | --- | --- |
| Base | 1.7 | 88 | 29 |
| Measured output, 2016 to 2026 | store does not refill | 64 to 70 | 27 to 30 |
| Need 10 % lower | 1.2 | 72 | 25 |
| Need 10 % higher | 3.6 | 105 | 36 |
| Need 20 % higher | store does not refill | 122 | 43 |
| Count 11,196 to 13,356, fleet and need both scaled | 1.6 to 2.2 | 83 to 100 | 28 to 33 |
| Yields measured in 2024 | 3.7 | 99 | 35 |
| 2024 yields and need 10 % higher | store does not refill | 117 | 44 |
| Second weather dataset, its own yields | store does not refill | 96 | 38 |
| Second dataset and need 10 % higher | store does not refill | 113 | 47 |
| 10 % of the fleet always out | 2.6 | 95 | 33 |
| Danish industry fuel 50 % higher | store does not refill | 110 | 38 |
| No pit heat stores | 7.2 | 167 | 43 |

The lean fleet is fragile. With its store sized to suit, the larger one held in every test here, and that is the design to defend. The public range, about 30 to 45 for a battery and 90 to 120 for hydrogen, runs from the base case to the harder tests with pit heat stores. One test goes past it, at 47, and a few milder ones fall below it.

- **Neighbours help, but are not counted on.** In the worst week wind on land ran at 8 % of its own average in Denmark, 58 % in Germany, 104 % in Britain and 107 % in Sweden. No import is used in any design above.
- **Credit abroad is a yearly promise.** The larger fleet has 52.2 TWh of surplus at 2030 yields, against about 40 TWh used abroad. Storage and conversion cost about 190 kWh per person a year, 1.6 % of the count, which the count does not yet include.
- **Cables cannot carry it all at once.** The surplus peaks at 25.5 GW and export cables take 9.2 GW. With today's registered wind and sun also running, about 13 TWh of the 52 would find neither a Danish customer nor a cable. With no other fleet in Denmark it would be 1.8 TWh.

## Limits of the method

- Denmark is one point, with no internal grid limits and no breakdowns. A real system needs spare capacity on top.
- Heat pumps, buses and industry are assumed electric. They mostly are not today.
- The 37 modelled years use the yields of a 2030 fleet: 31 % on land and 50 % at sea, against 25 % and 42 to 43 % measured in 2024.
- The measured test uses grid output over registered capacity. Heat demand after 2022 was not available, so 36 % of the hours in that test, the worst week included, borrow another year's heat. The independent check tried all 37 heat years in that place. The larger fleet's battery stayed between 27 and 30 kWh per person, and its store always refilled.
- The dispatch uses no forecast. A perfect-foresight check needed 13 to 25 % less storage in the years tested, so the sizes are sufficient and not the smallest possible.
- No costs are given here. Published 2030 costs only steered the choice of designs.

## Sources

- Demand: UBE model v0.3.2, DOI 10.5281/zenodo.25420002. Compared with v0.3.3, DOI 10.5281/zenodo.25518884
- Wind and sun by the hour: [PECD 2021.3](https://doi.org/10.5281/zenodo.7224854). Heat demand and heat pump efficiency: [When2Heat on PECD](https://doi.org/10.5281/zenodo.13962246)
- Second weather dataset: Victoria and Andresen, [wind](https://doi.org/10.5281/zenodo.3253876) and [sun](https://doi.org/10.5281/zenodo.2613651)
- Measured wind and sun output and capacity: [Energinet, Energi Data Service](https://api.energidataservice.dk/dataset/ProductionConsumptionSettlement?limit=5). Heat demand 2019 to 2022: [Open Power System Data](https://data.open-power-system-data.org/when2heat/2023-07-27/)
- Gas stores: [Danish Utility Regulator, national report 2025](https://forsyningstilsynet.dk/Media/638924853153921019/2025%20National%20Report%20.pdf). Biogas: [Danish Energy Agency, preliminary statistics 2024](https://ens.dk/sites/default/files/media/documents/2025-03/Forel%C3%B8big%20enenergistatistik%202024.pdf) (8.9 TWh), [Energinet](https://www.energinet.dk/media/r2rfwdto/redegorelse-for-gasforsyningssikkerhed-2024.pdf) (just under 8.1 TWh in gas year 2023/24)
- Hydrogen store plans: [Energinet](https://energinet.dk/media/ahwlgqf0/green-hydrogen-hub-press-release_english.pdf), [Interreg North Sea report, February 2026](https://www.interregnorthsea.eu/sites/default/files/2026-02/Pilot%20Report%201%20Hydrogen%20Ecosystem%20and%20Green%20Public%20Procurement.pdf)
- Cables: [Danish Energy Agency, AF25 interconnector note](https://ens.dk/media/7605/download)
- Other studies agree that many weather years are needed: [Ruhnau and Qvist 2022](https://doi.org/10.1088/1748-9326/ac4dc8) for Germany, [Kittel and others 2026](https://doi.org/10.1038/s41467-026-72681-5) for Europe. The second has an [author correction](https://doi.org/10.1038/s41467-026-75342-9) that could not be opened for this note. Heat stores on district heating networks cut the need for long storage, by 36 % on average in [Schmidt, Roth and Schill 2025](https://doi.org/10.48550/arXiv.2505.21516)
