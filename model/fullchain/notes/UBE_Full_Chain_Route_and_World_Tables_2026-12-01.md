# UBE full supply-chain route and the world tables (1 Dec 2026)

Follows `claude/UBE_Matrix_Build_Complete_2026-11-29.md`. Nothing pushed, deployed or published. Model v5 untouched. The public calculator still shows v5.

## What was found on 1 Dec

- The matrix model's 7,817.7 kWh is NOT a complete CED. The solver is Leontief; the matrix is close to a tree.

| Measure | Value |
|---|---|
| Processes | 149 |
| Cells filled | 285 of 22,201 (1.3 %) |
| Basket lines with one input only | 37 of 59 |
| Loops | 2 (grid loss, district-heat pipe loss) |
| Materials with inputs of their own | 0 of 25 |

- The system file's own declaration still reads `capital_goods: excluded in stage 1 ... enters with stage 3`. Stage 3 built the home and the goods' recipes; networks, plants and vehicles were never added.
- Worked example, water (51 kWh): (18.3 m3 x 0.5 kWh/m3 + 18 m3 x 1.35 kWh/m3) x 1.512 = 50.6. Operating electricity only. No pipes, plants or chemicals. The 0.5 and 1.35 are DANVA 2023 figures that v5 marks "not verified by retrieval"; the first marks chart showed water as Danish statistic, which was too generous. 18.3 m3 is 50 litres a day, a floor choice.
- v5's own measure of the missing rounds, from the Danish input-output table (69 industries, 2023, construction C): 1.087 on the whole floor (`boundary_depth.factors_relative_to_B2.B3_measured`), 1.58 for water supply (industry 36000), 2.48 for sewerage and waste handling together (37390). Investment goods sit outside those ratios. v5 holds a literature bracket of 1.25 to 1.5 as ASSUMED.
- Claude's errors, stated to DJ: capital goods were planned for stage 3, were not built, and the build was called finished; the two marks charts measured how well sourced the counted part is and said nothing about the uncounted part.

## DJ's rulings of 1 Dec

| # | Ruling |
|---|---|
| 1 | For every basket item the energy of the entire supply chains, and their supply chains, is counted with Leontief's method. Partial figures such as operating-only water are not wanted |
| 2 | Go on the world-table route: a balanced world table as skeleton, our physical recipes set into it, overlaps removed |
| 3 | Open releases only, for now. "We need to mention that though": it must be stated in the published method |
| 4 | No ecoinvent for now: too expensive, and unusable for an open calculator |

DJ asked Claude to download the files; done the same day (below).

## The route

- UBE = e (I - A)^-1 f, with f the basket, A every process's inputs, e energy taken from nature.
- Complete means a balance holds at every product (made = used). A world table has it by construction; a tree of recipes cannot prove it.
- Closure test: all of Denmark's consumption must return Denmark's energy footprint; the world's must return world primary energy.

| # | Ingredient | State |
|---|---|---|
| 1 | World table with energy accounts | EXIOBASE 3, release 3.8.2 (open) |
| 2 | The same in physical units | EXIOBASE Hybrid v3.3.18, base year 2011 |
| 3 | 2023 refresh | nxsut 3.0: electricity mixes and trade, steel and hydrogen routes; the rest 2011 |
| 4 | Capital goods inside the table | Capital use matrices for 3.8.2 |
| 5 | Physical recipes where the table is too coarse | 19 built; they stay |
| 6 | Denmark's 2023 energy system | Built (stage 1) |
| 7 | Join without double counting | Method published (Agez et al. 2020; pyLCAIO); to be adapted to our recipes |
| 8 | Basket lines mapped to the table's products | To do, 59 lines |
| 9 | Solver and range for about 10,000 rows | Standard open tools (scipy; pymrio installable); the UBE core is for small systems |
| 10 | Outside checker who knows hybrid methods | Open |

First run planned: the whole basket through the physical world table, with and without capital; first complete figure and the gap per need against 7,818.

## Files downloaded on DJ's laptop (1 Dec 2026, about 16:50 local)

Folder: `C:\Users\soura\projects\UBE research\CALCULATIONS\world_tables\`. 24 files, 1.77 GB. Every file's MD5 matches the value on its Zenodo record (checked with certutil on the laptop; nine files also checked after staging into the workspace).

| Subfolder | File(s) | Size | Zenodo record | Licence |
|---|---|---|---|---|
| `nxsut_3.0` | `nxsut_v3.0_2023.zip` (md5 ee2fed9c81945b2ef3ef30f3099956cc), `readme.txt` | 170.5 MB | 21638002 | CC BY-SA 4.0 |
| `exiobase_hybrid_v3_2011` | 16 files incl. `MR_HIOT_2011_v3_3_18_by_product_technology.csv` (256.3 MB, md5 b6048840cebdc18b9ba0ca3fdadabcb2), `MR_HSUP` (152.3 MB), `MR_HUSE` (293.7 MB), extensions, final demand, classifications, guide | 803.5 MB | 7244919 | CC BY 4.0 |
| `exiobase_hybrid_v3_2011\revised_files_record_10148587` | `EXIOBASE_hybrid_version_guide_v2.pdf`, revised `MR_HIOT_2011_v3.3.18_waste_coeff.xlsx`, `MR_HSUTs_2011_v3_3_18_waste_fractions.xlsx` | 40.1 MB | 10148587 (latest; the big tables there are byte-identical to 7244919) | CC BY 4.0 |
| `exiobase_3.8.2` | `IOT_2011_pxp.zip` (md5 da353441b542bec95f6c29ecabae79e7), `readme.txt` | 735.8 MB | 5589597 | CC BY-SA 4.0 |
| `capital_use_exiobase_3.8.2` | `Kbar_exio_v3_8_2_2011_cfc_pxp.mat` (md5 0fdfe2f4c28a0effbf6d143f94ca79a6) | 19.7 MB | 7073276 | CC BY 4.0 |

- Year 2011 chosen for the monetary table and the capital matrix: it is the last year built on real supply-use tables in 3.8.2 and it matches the physical table. Capital matrices exist for 1995 to 2020 (52 files, 1.1 GB); only 2011 pxp was taken.
- Not downloaded: nxsut 2024 and 2025; other EXIOBASE years; the ixi tables.
- Downloaded with curl through Desktop Commander at DJ's request. Laptop C: had 23.2 GB free before.

## First look inside (workspace copies, read only)

- Physical table (HIOT): 7,872 x 7,872 = 48 regions x 164 products. Units per region: 80 products in tonnes, 33 in "tonnes (service)", 14 in TJ, 37 in Meuro.
- Vegetables, fruit and nuts are ONE product (tonnes). Wearing apparel is in tonnes. Water supply ("Collected and purified water, distribution services of water") and health are in Meuro. Steam and hot water, and electricity by source (wind and others), are in TJ.
- Resources extension: 39 resources in tonnes, among them crude oil, natural gas, natural gas liquids, peat, four coals, uranium and thorium ores. Wind, sun and hydro appear as electricity products in TJ. Primary energy can therefore be built: fuels by heating value, renewables from the electricity rows.
- nxsut 3.0: 48 regions, 186 activities, 197 commodities, GHG accounts ONLY, electricity folded into one grid commodity with 2023 mixes (EMBER) and ENTSO-E trade. It has no energy account, so it serves as the 2023 electricity refresh and the energy account comes from EXIOBASE Hybrid.
- Capital matrix: `Kbar`, 9,800 x 9,800 sparse (200 products x 49 regions), sum 8.90 million MEUR.
- EXIOBASE 3.8.2 readme: economic structure real to 2011, energy to 2015, later years now-casts; it carries a net energy account by type.

## To be stated in the published method (ruling 3)

- The calculation uses open releases only: EXIOBASE 3.8.2, EXIOBASE Hybrid v3.3.18, the capital use matrices for 3.8.2, nxsut 3.0, each with version, DOI and licence.
- Why: the newest EXIOBASE (3.10.1, data to 2022) is licensed to universities, non-profit institutes, NGOs and agencies and bars publishing its coefficients.
- Consequence: world structure of 2011, electricity of 2023, Denmark's own energy system of 2023.
- Attribution is owed to each source; the two CC BY-SA sources carry share-alike on adapted material.

## Open

- Licence check: is the UBE repo's data licence compatible with CC BY-SA 4.0 for published tables derived from EXIOBASE 3.8.2 and nxsut? Not settled; Claude is not a lawyer.
- Water and health are in euros in the physical table: price enters for those unless a physical recipe replaces them.
- The 736 MB zip is above the folder link's default 400 MB per file for staging; to be split or processed on the laptop.
- Step 8 (headline and range), clothing at 541, vehicles and waste service, outside checker, read-backs: unchanged from 29 Nov. The 7,818 and its range will move once the full chains are in.
