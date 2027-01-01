# ube-ced

**Energy accounting for survival goods and services, at a fully specified reference condition.**
The core tool of the Universal Basic Energy (UBE) project. UBE 101.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23651855.svg)](https://doi.org/10.5281/zenodo.23651855)
[![tests](https://github.com/djboy26/ube-ced/actions/workflows/tests.yml/badge.svg)](https://github.com/djboy26/ube-ced/actions)
Code MIT · data and documents CC-BY-4.0 · results derived from EXIOBASE CC-BY-SA-4.0

The public site, [universalbasicenergy.org](https://universalbasicenergy.org/) (the old address ube-calculator.vercel.app redirects there), is built from the branch
[`calculator-site`](https://github.com/djboy26/ube-ced/tree/calculator-site) (see its README); since 10 Dec 2026 it leads with the
v0.3.1 range, rounded (about 11,400 to 13,700 kWh a year), with 12,151 shown as the middle estimate, and since 12 Dec it cites the v0.3.1 archive, serves the 12 Dec white paper, links the Substack, and has a definition page (/what-is-universal-basic-energy/) and an About page; since 13 Dec the phone menu keeps its top padding when open, and the home page and the calculator's Done screen carry a Substack subscribe box, the white paper PDF on /paper/ is the 38-page editorial build, and since 14 Dec the tomato section ends on the kilo's own 3.4 kWh with a line bridging to the yearly range, and the home page keeps caveats and explanations as small print under each section, and since 14 Dec each home page section shows only its headline, key number and one short line, with the rest behind a Details tap (the calculator panel too), and the home page title carries the question "If AI and robots do all the work, and they run on energy not dollars, then who owns the energy?" under it, while the calculator's question headers use a sturdier serif and its third question reads "Who is this for?", and since 14 Dec afternoon that home page line is set smaller and thinner, and since 14 Dec the white paper page, the UBE vs UBI page and the definition page say "energy share" wherever they mean the unit (statistical shares, Middelgrunden wind shares and shares in Danish law keep the plain word). On 15 Dec the home page's UBI vs UBE block graded its marks (strong, partial, weak) and gained a sourced warning line. On 15 Dec 2026 the home page headings, quotes, number blocks, opening story lines and supply-chain tree labels were made easier on the eyes: sturdier type, more room, softer glow, and shared labels in the tree. Also on 15 Dec 2026 the home page number blocks were fitted to their card at every width and zoom level, and the UBI vs UBE headline was updated. Also on 15 Dec 2026 the top-bar site name was made larger (desktop 17 px and up, phone 14 to 18 px, weight 600). Also on 15 Dec 2026 the UBE vs UBI comparison page was rebuilt around one large graded table with figures and numbered sources. Also on 15 Dec 2026 the UBE vs UBI page was made compact, with UBI and UBE as two labelled columns and the full evidence folded under each row. Also on 15 Dec 2026 the UBE vs UBI page lost the heading, legend and sub-line above its table, keeping only the Open all evidence button, and the key to the marks moved to the foot. Also on 15 Dec 2026 the white paper page and PDF were replaced by the final text without version labels, and the UBE vs UBI page dropped the text that repeated its table. The UBE vs UBI page then got more room between its rows, columns and lines of text. Later on 15 Dec 2026 the white paper (page and PDF) was corrected to match the journal manuscript: the grid cases are labelled as switching only Danish electricity and district heat, the energy share is sized on the 11,449 to 13,688 kWh range, the red team's ten fixed errors are stated, and clothing joins the open items. On 29 Dec 2026 a page on how much energy one person needs in a year was added in English and Danish (/how-much-energy/), with six figures and seven countries side by side, and the page titles for search were reworded.

![core block diagram](docs/core_block_diagram.svg)

## The one equation

```
ε = e · (I − A)⁻¹        kWh of external energy per unit of each process
CED(f) = ε · f           kWh of external energy per functional unit (a good, a service, a basket)
```

`A` holds the recipes (units of input *i* per unit of output *j*), `e` the energy that enters the chain
from outside at each process, `f` what is demanded. The inverse resolves the infinite upstream regress
(flour needs electricity needs steel needs electricity …) in one operation.

## What the core is, and is not

| The core holds | The core does not hold |
|---|---|
| The accounting formalism at **one place, one instant, one fully specified chain** | Any country, year, grid, fuel mix, PEF, averaging rule, renewable convention, boundary preference |
| Records with provenance: every number carries unit, status (MEASURED / DATABASE / DERIVED / ASSUMED), source, low/high | Bare floats |
| Two implementations of the solve that must agree to 1e-9 | A second solver anywhere else |
| Uncertainty in as three numbers, out as percentiles (≥ 10,000 draws) | Point values reported alone |
| Exact decomposition by tier, by sector, and by **any tag** on the external energy | An opinion on what the tags should be |
| A fixed nine-part report, generated, with the two mandatory depictions | Prose results |
| A corruption battery and a conformance check for specific models | Heuristics |

Everything in the right-hand column is declared by a **specific model** and printed verbatim in section 8
of its report. The specification is `docs/SPEC_v2_core.md`; the one-page version is `docs/CORE.md`.

## Try it in two minutes

```bash
pip install -e ".[test]"
cd examples/reference_condition
ube-ced run system.yaml --out out
open out/report.html          # or xdg-open / start
```

The example is a **fictional** town on one winter noon: bread, water, heat, electricity, transport and a
clinic visit for one person-day, with the loops (steel ↔ electricity ↔ diesel) that make the inverse
necessary. Every number in it is ASSUMED and says so. It exists to show the mechanism, not to claim anything.

What the report shows for it: 35 – 49 kWh external energy per person-day (central 41), of which 9.7 kWh
tagged `stock` and 31.4 kWh tagged `flow`; plain addition would miss 3.3 kWh (8 %); the largest assumption
swing is the heating line (79 %). Change a number, re-run, the report regenerates.

```bash
ube-ced run system.yaml --basket basket_vulnerable_day.yaml --out out_v    # your own basket
ube-ced battery system.yaml                                               # 13 mutations, all must be caught
ube-ced conform .                                                         # reproduces its pinned results
```

## Writing your own system

One YAML file. Three required blocks plus the declaration. See `examples/reference_condition/system.yaml`
for every field with comments. The loader refuses with **all** violations listed at once; fix them together.

- `processes`: name and unit.
- `coefficients`: one record per input→output, `value`/`low`/`high`, `unit` as `input_unit/output_unit`, `status`, `source` unless ASSUMED, optional `tags`.
- `external`: kWh entering the chain per unit of a process's output, with the same fields; `tags` here drive the tag decomposition.
- `declaration`: functional unit, place, instant, boundary notes, and a list of named conventions with reasons.

A basket is a second small YAML of lines (process, quantity, low, high, unit, status). Or make the basket a
process of its own, as the example does with `PersonDay`, and the tree opens from it.

## Specific models

`model/wave4/ube_model_v5/` is the project's Danish survival-floor model, frozen as published in Sept 2026
(63 lines, Statistics Denmark IO tables, dwelling heat balance). It is the first conformance target: the core
is complete when `conform()` reproduces its 189 result cells with no edit to v5. That adapter is the next
stage. Its figures (6,761 kWh/person/yr on the DK-2023 grid) are specific-model outputs, not core outputs,
and are **superseded** by the whole-chain model below.

`model/fullchain/` is the **whole-chain model, Denmark 2023** (state of 8 Dec 2026, released in v0.3.0; uncertainty rulings of 10 Dec in v0.3.1; the home over 80 years and the telecom band of 19 Dec in v0.3.2; clothing, bedding and imported medicines of 22 Dec in v0.3.3): the
59-line basket solved with this core, then carried through every supply chain behind it with a Danish 2023
input-output block linked to EXIOBASE 3.8.2 and its capital-use matrix. It is the source of the project's
figures:

| kWh primary energy per person per year | 5–95 % range (20,000 draws) | Central point |
|---|---|---:|
| Decent living | **11,255 to 13,426** | 11,888 |
| Survival floor (8 of the 10 needs) | **8,141 to 9,900** | 8,635 |

The range is the headline (DJ's ruling of 10 Dec 2026). The central point is every input at its most likely value; it is kept
because reproducing the run needs a single number to check against. Until 19 Dec 2026 (v0.3.1) the figures were 11,449 to 13,688 (12,151)
and 8,343 to 10,171 (8,902); v0.3.2 spreads the home's materials over 80 years instead of 50
and gave 11,196 to 13,356 (11,870) and 8,094 to 9,822 (8,621). v0.3.3 changes clothing, bedding and imported medicines, which nearly cancel in the total
(`model/fullchain/notes/UBE_v0.3.3_Changes_2026-12-22.md`).

Healthcare (2,027 kWh) is provisional. `bash model/fullchain/run.sh` rebuilds every figure from the raw
inputs and checks it against the stored outputs; see `model/fullchain/README.md`.
See `docs/CANONICAL_FIGURES.md` for the project's figures and withdrawals.

## Repository map

| Path | What |
|---|---|
| `ube_ced/` | the core: `records`, `system`, `solve`, `stress`, `propagate`, `scenario`, `report`, `diagrams`, `battery`, `conform`, `cli` |
| `examples/reference_condition/` | the fictional worked example and its own conformance file |
| `examples/legacy_v01/` | the v0.1 six-sector toy, kept for `docs/ERRATA.md` |
| `model/fullchain/` | the whole-chain model of 8 Dec 2026 (current figures), its stored outputs, reviews and notes |
| `model/firm_supply/` | the windless weeks study: hourly wind, sun and storage for the Danish part of the count, with code and results |
| `model/wave4/` | the Danish v5 model and the reference files its regression battery reads |
| `docs/` | `CORE.md`, `SPEC_v2_core.md`, `CANONICAL_FIGURES.md`, `ERRATA.md`, `OPEN_QUESTIONS.md`, `METHOD.md` |
| `tests/` | core tests; v5 regression wrapper |

## Cite

`CITATION.cff`. Concept DOI https://doi.org/10.5281/zenodo.23651855 resolves to the latest release.

Sourabh Jogalekar, Universal Basic Energy project. sourabhrj26@gmail.com
- 15 Dec 2026: white paper clothing row corrected (site-paper4).
- 17 Dec 2026: grid cases on the paper page and calculator now say Danish electricity only; rounding fixes (site 36bdd55).
- 17 Dec 2026: white paper PDF rebuilt from the corrected source and swapped on /paper/ (site 0016390).
- 17 Dec 2026: new /questions/ page (ten objections answered, each with white paper page numbers) and a "Questions" link in the footer (site 9bd9282).
- 17 Dec 2026: Vercel Web Analytics script added to the eight live pages (site 4ed1ccf); cookieless, first-party, no change to content.
- 19 Dec 2026: white paper revised for UBE beside UBI (summary, sections 1, 4, 12, 15, 18, A7) and swapped on /paper/, both PDF addresses; /questions/ page numbers moved to the 37-page PDF (site bf1c012).
- 19 Dec 2026: /ube-vs-ubi/ reworked as "UBI and UBE" (how the two fit together, each warning paired with what an energy share changes), the home UBI and UBE block and the top-bar label to match (site f740bf1).
- 19 Dec 2026: one address per page: internal links drop "index.html" (site f09f657), and vercel.json sends /x/index.html and /x to /x/ with a permanent redirect.
- 19 Dec 2026: new pages /alternatives-to-ubi/ and /basic-income-and-energy-prices/ (Gemini briefs 002 and 016, checked), linked from home (site 0b86740).
- 19 Dec 2026: last UBE-beside-UBI lines on the what-is and Questions pages; district heating counts in the white paper and on what-is updated from Dansk Fjernvarme (site 3e929db).
- 19 Dec 2026: six Questions answers corrected after an outside check (upkeep provisions, method error, electrification, dilution, energy price spikes, land rent and housing); one wording for the definition (site 1e199af).
- 19 Dec 2026: shorter answers on the Questions page, about 900 words in place of 1,540; the upkeep answer now uses Middelgrunden's 2025 annual report (site c327a74).
- 20 Dec 2026: the site and white paper carry model v0.3.2 (about 11,200 to 13,400 kWh a year, DOI 10.5281/zenodo.25420002), the share image shows the new range, and the cash-trial evidence cites the published QJE article (Vivalt et al. 2026) (site 643ac28).
- 21 Dec 2026: "energy share" wording on the /paper/ table and body lines and on the Middelgrunden line of /what-is-universal-basic-energy/ (site 3a70351).
- 22 Dec 2026: the site and white paper carry model v0.3.3 (about 11,300 to 13,400 kWh a year, DOI 10.5281/zenodo.25518884). What Danes consume today is corrected from 41,444 to 40,534 kWh, because household energy had been counted twice (site 434ad99).
- 22 Dec 2026: calculator fixes. On phones each question now opens below the bar, "see why" keeps the basket open, and the basket opens at its top; the item list is now called "Choose your basket". Totals unchanged (site 884e743).
- 22 Dec 2026: the white paper (page and PDF) counts Denmark's district heating companies from Fjernvarmens Hus, June 2026: 286 of 354 are cooperatives owned by their users (site adac005).
- 22 Dec 2026: windless weeks. The white paper (page and PDF) and question 1 on /questions/ now give the storage result: about a quarter of the count must be met hour by hour, with 30 to 45 kWh of battery per person beside large heat stores (site 913265d).
- 22 Dec 2026: lighter home page, same look. A phone that opens it and does not scroll loads about 7 MB in the first 10 seconds, down from about 15.5 MB: the sun video streams as it plays, and the Earth and wind pictures load on scroll (site 50df356).
- 22 Dec 2026: two limits back on /questions/. Question 3 says imports stay as exposed to a supply shock as they are today; question 7 says what plant that people own adds, resistance to energy price spikes and budget cuts (site deb0109).
- 22 Dec 2026: "Rambøll" spelled correctly on the about page (site 515c24a).
- 22 Dec 2026: energy receipt on the calculator. "Get your receipt" turns the answers into a picture to save or share: the ten needs as middle estimates, the 5 to 95 % range for decent living as the total (site 5fe2ffd).
- 22 Dec 2026: two home page lines corrected against the printed sources. Popper's question about bad rulers now has the wording of the first edition, and the Tesla sentence says that the energy is sent out and received in small amounts (site 1cc4ae2).
- 22 Dec 2026: new page /energy-resilience/ with its own menu tab: a 3D map of Denmark, its 98 municipalities and five regions, and what is known today at five levels of energy resilience. Local figures at level 1 only, the rest are for the whole country (site f36679b).
- 22 Dec 2026: home page in the Sunrise look: centred text on the films, new lettering, ember colours, same words (site 998df3f).
- 22 Dec 2026: white paper wording corrected in five places. The 87 % emissions figure is gone, and the text says what each emission total covers; UBE's effect on emissions is limited to the energy used inside Denmark; two small open choices in the count are named (site 6bf5416).
- 23 Dec 2026: the energy resilience page is redrawn. It opens on a flat world map of the countries Denmark's energy came from in 2025, then zooms in to Europe, Denmark, its regions and municipalities, and to what happens when the power fails. Shorter text. Fifteen local figures corrected by one point each, and the sentence on the 2003 blackout corrected (site 58ae0d8).
- 23 Dec 2026: the energy resilience page has a new look and about half the visible text: maroon page like the home page, a flat map in a frame drawn from Natural Earth and ESA WorldCover coastlines, five short rows under the map, and one drop-down for method, tables and sources. No figure changed. One wrong sentence corrected: surveys have asked people if they are ready for three days, not only about single needs (site a9f22c8).
- 23 Dec 2026: the calculator is rebuilt as one day in ten Danish paintings, from a walk on the beach to a summer evening by the sea. You guess first, then see the kWh behind each hour, all 59 items, and a receipt. The model and its figures are unchanged (site 2b12cca).
- 23 Dec 2026: the calculator now shows photographs instead of paintings: ten pictures of people at the work behind each hour, from Pexels, printed in the colour of the page. The receipt has a matching picture. The model and its figures are unchanged (site 9c6f451).
- 24 Dec 2026: the energy resilience page is corrected. About 57 % of the energy Denmark used in 2025 came from other countries; the page said about 53 %. The old count put all oil in one mix, so part of the Danish crude sold abroad was still counted as used in Denmark. The country table, the map labels and the method follow the new count, and a Correction item on the page says so (site 1678f67).
- 24 Dec 2026: the energy resilience page now gives backup power as a share of residents: about 3 %, some 160,000 people, probably 100,000 to 240,000 (YouGov for Bolius, July 2025). It said near 0 % before, because that survey had been missed; a second Correction item on the page says so. A drop-down leads to seven new pages under /decent-living/ (Denmark, Sweden, Norway, Germany, Austria, Switzerland, Spain): a first version of the energy a decent life takes in each country, not checked outside the project (site b8c03f5).
- 24 Dec 2026: the whole website is now also in Danish, under /da/, with a language switch on every page that opens the same page in the other language. The site opens in English. The calculator gives the same numbers in both. No Danish reader outside the project has checked the wording yet; the English version applies in case of doubt, and the PDFs are in English only (site 8411200).
- 28 Dec 2026: the front page has a new section with a pyramid of needs, after A. H. Maslow (1943), in English and Danish. Gold marks the ten needs an energy share is sized to; the physiological base is all gold. The rest is left to money, or to neither money nor energy. A paragraph on it stands under Sources and credits. No figures change (site c4d1f18).
- 29 Dec 2026: the white paper (English, Danish and PDF), Appendix A2, now says "No expropriation by the settlement or its members" where it said "No expropriation", to agree with section 4, which says a hostile government could still tax or expropriate an energy share. No figures change (site 44d27d1).
- 29 Dec 2026: the white paper (English, Danish and PDF) has a new paragraph in section 4 on a government that raises a payment before an election, with two studies (Manacorda, Miguel and Vigorito 2011; Imai, King and Velasco Rivera 2020). Two sentences are corrected: Alaska's dividend in Appendix A2, and laundry in section 9, which is per person in the source too. No figures change (site 4df6847).
- 30 Dec 2026: on the UBE vs UBI page and the front page (English and Danish), UBE's mark for "Value retained under inflation" goes from partial to a new mark, mostly strong (three quarters); UBI's stays partial. The row now says that a kWh gives the same heat and light at any price, while wages, repairs and materials are still paid in money, and that a shortage of flour or labour costs the same extra under both. No figures change (site 1b14b67).
- 30 Dec 2026: the front page (English and Danish) has two new lines: "Our mission is to democratize energy." under "The sun belongs to everyone who lives under it", and "In the language of the field, this is decentralized ownership of distributed energy resources." under "Universal Basic Energy makes every person an owner". No figures change (site 51bfeac).
- 30 Dec 2026: on the front page (English and Danish), the line "In the language of the field, this is decentralized ownership of distributed energy resources." moves up to stand under "Our mission is to democratize energy." No figures change (site a7f8c02).
- 1 Jan 2027: the white paper (English, Danish and PDF) no longer says that surplus energy comes mostly in summer. Rule P7 and the table in Appendix A6 now say that it comes in any season, which ten years of measured Danish wind and sun (2016 to 2025) show. No figures change (site db7b21f).
- 1 Jan 2027: a new page, in English and Danish, on what the 98 Danish municipalities could keep running from their own wind, sun and stored energy if the main grid failed (/when-the-grid-fails/ and /da/when-the-grid-fails/). It answers the opinion piece that the president and the provost of the Technical University of Denmark (DTU) published in Information on 18 December 2026. The counts assume that wind and sun keep running. The table and the code can be downloaded from the page. No earlier figure changes (site 0cf2d8f).
