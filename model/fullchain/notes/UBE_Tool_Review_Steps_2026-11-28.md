# UBE tool review: steps, rulings and log (28 Nov 2026, updated same day after DJ's rulings)

Working doc for DJ (Claude Doc, two tabs: "The plan" and "Sitting 1"): "UBE tool review: the steps", https://claude.ai/artifact/2LdgRieHBJkNduXdXJMxso. This file keeps what later sessions need. Read it before any tool-review session. The plan was lost once (the 23 Nov session could not find it); this is the written copy.

## Scope (DJ)

- "Tool review" = a method review of the calculation: how the number is made, where the data comes from, how it is computed. Not a review of the page's look (23 Nov).
- Goal (28 Nov): tool checked, reviewed and ready, so the methodology can be published and the tool launched, at least for Denmark.
- Each step passes the hands approved on 29 Oct: modeler, validator, code checks, red team, DJ gate. No new roles.
- Nothing is pushed, sent or published without DJ's word in chat. Model v5 stays frozen; changes land in one re-run after the walk.

## DJ's rulings of 28 Nov

| Call | Ruling | What Claude does with it |
|---|---|---|
| Route | Launch on the reviewed v5, rebuild on the matrix method after | Under way |
| Depth of the source trace | 81% is not good enough; wants it reasonably good, a balance between 20 lines and all 58 | Claude's cut: the 38 largest lines = 95.4% of the headline. The other 21 carry 4.6%, none above 0.5%; even if every one were double the headline moves under 5% |
| Pace | Five paired sittings (1+2, 3, 4+5, 6 to 8, 9+10) | Sitting 1 prepared 28 Nov |
| Ready bar | Go ahead with the seven tests | An eighth added from the next row |
| User input | The tool must be "user input ready": add or change basket items and numbers in all categories, with a few worked-out scenarios shown | Step 2 gives every line a unit; step 3 supplies kWh per unit; page work before launch |
| Tomato | Local and imported both, as an either/or | Step 3 audits one figure per origin; imported may need two (Spain unheated, Netherlands heated) |
| Conventions | "Switch" | Claude reads it as moving to the alternatives, and disagrees on two of four (see below). Both sets are computed at step 4 before anything changes. If DJ meant a switch on the page, the same two computations feed it |
| Healthcare | Keep provisional | Today's Danish service stays the standard |
| Roads and rail | Claude's pick | Out of the start figure, tick kept on the page, reason stated; schools the same |
| Headline | Claude decides | Follows DJ's own rulings R-8 and R-85: the floor is published as a range; a basket's own figure sits inside it. Final at step 8 |
| Red-team threshold | +/- 10% for now | About 750 kWh on 7,543 |
| Step 11 | Asked what is needed from him | One yes on a one-page sheet: each change, the number before, the number after |
| Steps 13, 14 | Show the work before | Method statement, every repo change and a private page preview shown before any push or deploy |

Claude's disagreement on "switch" (stated to DJ): counting sun and wind at about 2.5 (substitution method) makes an owned turbine's kWh weigh the same as a fossil plant's and would overturn R-17 (a kWh generated discharges a kWh) and R-99 (owned generation sized to the floor on renewable terms, about 5,900 to 8,600 kWh). Counting the energy stored in food counts sunlight on the field, which the Solar Commons principle leaves out. The other two conventions (losses, capital goods) raise no such conflict.

## The rulings register (found 28 Nov in the connected folder)

Location on DJ's laptop: `C:\Users\soura\projects\UBE research\decisions.json` (last updated 31 Oct, cites R-1 to R-101) and `REPORTS\research\outputs\wave2\WAVE2_RULINGS.md` (R-1 to R-12), `wave3\WAVE3_RULINGS.md` (R-13 to R-21), `wave4\WAVE4_RULINGS.md` (R-22 to R-101). Same tree: `wave2\Sourcing_Register.md`, `wave2\Supply_Chain_Traces.md`, `wave2\CED_Framework_Spec_v3.md`, `wave4\Floor_Resize.md`, `wave4\Resize_Verification.md`, `wave4\Rerun_Verification.md`, `wave4\IO_Double_Count_Check.md`, `wave4\Outside_Desk_Check.md`, `research\LOCKED_FACTS.md`, `CALCULATIONS\Complete Taxonomy of Survival Goods.md`. These are the internal documents the public basket file cites.

Rulings that bear on the method:

- R-5 tomato about 11 kWh/kg delivered (annual; about 12 winter); 18 kept only as domestic lit winter glasshouse heat.
- R-6 and R-74 mobility: a bus and rail pass, 5,000 passenger-km; the literature's 8,540 km shown as a sensitivity.
- R-8 and R-85: the floor is published as a range, not a point. R-85 (19 Sep) set the range at 6,841 to 9,890 (DK-2023, with healthcare), central 6,761 "not published as a point", depth factors 0.852 (narrow) and 1.069 (whole chain) with the six service-provider lines counted as fully captured. It also recorded as owed: apply that weighting in `ube_model_v5` so it reproduces the interval.
- R-17: crediting is literal; the 1.6 and 2.5 crediting conventions are rejected.
- R-23, R-89: the guarantee is a predefined basket, never a number of kWh; a national basket standard that co-ops may add to but not subtract from.
- R-25: children count in full.
- R-32 area 20 m² plus 10 m² per person, net, costed gross. R-33 warmth 20/18 °C, +2 °C for vulnerable groups (R-50). R-34, R-48 (x1.5 calibration, range 1.0 to 2.5), R-49 new-build mix. R-51 hot water 20 L. R-64 food from the official dietary guidelines by age band. R-42 phone lines.
- R-38, R-39 healthcare construction; R-9 disclosures (production-based; pharmacy drugs missing; single-region).
- R-72, R-73, R-86: desk check against published outside data; the floor's label ("Internally reproduced; not independently replicated...").
- R-92: three open tools published as each passes its checks: the costing method, the basket standard, a co-op template.
- R-93, R-99: each person owns generation sized to their floor on renewable terms.

## Ready means (eight tests)

1. One basis for the headline, stated on the page. Today: no.
2. Each of the 38 largest lines (95.4%) points to a published source, or is labelled assumed with its swing. Today: no.
3. Every ruling made is in the model the page reads. Today: no (diesel pump mix of 26 Oct; R-85 depth weighting).
4. Each convention declared beside the number its alternative gives. Today: no.
5. Reproducible from the public repo. Today: yes (28 Nov: pytest 16 passed; regression battery; 189 cells reconcile; self-test; `--check` byte for byte, sha256 1028978d5e34...93c9, about 5 minutes).
6. A blind recomputation of the largest lines lands inside the range, or the method explains the gap. Today: not run.
7. Page, repo documents and method statement agree; no withdrawn figure. Today: no.
8. Open to the visitor's own basket: items and numbers in every category, page still equals the model. Today: no (13 of 59 lines are single sums, 1,170 kWh).

## The steps

| # | Step | Done when | Status |
|---|---|---|---|
| 0 | Freeze and log | Pins and log written | Done 28 Nov (main 8ccad95; calculator-site 5197cea; this file) |
| 1 | The question | Written down, findings logged | Done; calls ruled 28 Nov |
| 2 | The basket: 58 quantities in 10 needs | Each quantity has a published source or a named ruling | Prepared 28 Nov (Sitting 1 tab); three calls wait |
| 3 | Energy per unit | 38 largest lines traced to a published source and recomputed blind; other 21 lighter check plus swing | |
| 4 | Conversion to primary energy | Each factor sourced with its alternative number; diesel ruling applied | |
| 5 | Losses | Loss chain sourced; nothing counted twice | |
| 6 | Chain depth (Leontief) | The model reproduces the ruled 1.069 and its range | |
| 7 | Healthcare (Leontief) | Clear what 782 stands for; what lifts the provisional mark | |
| 8 | Total and range | One headline, one basis, one range | |
| 9 | The calculator | Page equals model; sentences match the method; a visitor can change or add any line | |
| 10 | The checks | Each gap has a new test or a stated limit | |
| 11 | Rule and re-run | One sheet, DJ's yes, one re-run, page check re-run | |
| 12 | Outside eyes | Blind agent pass, red team, outside person later; no open objection above 10% | |
| 13 | Publish the method | Statement, repo documents, release with DOI; DJ sees it all first | |
| 14 | Launch for Denmark | Private preview shown; DJ says go; deploy through DJ's Chrome | |

## Sitting 1 (steps 1 and 2), prepared 28 Nov

Quantity origins, 59 headline lines: DJ ruling on a published standard 33 lines / 4,887 kWh / 64.8%; published standard without a ruling 5 / 372 / 4.9%; internal document only 11 / 961 / 12.7%; no origin stated 8 / 185 / 2.5%; computed in the model (shop energy, healthcare) 2 / 1,139 / 15.1%.

Blind check against Millward-Hopkins et al. 2020 (table 2, opened) and the Danish official dietary guidelines (opened): floor area formula fits (10 m² a person plus 20 m² shared); water 50 L/day fits (file cites DANVA for it); hot water 20 L fits the table (the paper's text says 15); clothing 4 kg fits (basket 4.75 = 4 plus an assumed Nordic premium); mobility range in the paper is 5,000 to 15,000 km (basket at the bottom); phone and laptop counts fit; fruit and vegetables 574 g/day against the guideline's 600; fish 422 g/week and meat 382 g/week fit the guideline's 350 on a raw-weight reading. Not opened: the paper's supplement (cooking 85 kWh) and the DTU 2020 report behind the food model.

Step 2 findings: S1 grains (90 kg, 186 kWh) kept the old taxonomy quantity; the model's guideline table (`food_findings_v5.json`, `model2_g_per_10MJ`) has no cereal group (new). S2 8 lines with no origin and 11 on internal documents only = 1,146 kWh, 15%. S3 lighting 75 kWh is about three times the paper's level (Claude's estimate: 2,500 lm x 6 h at 100 lm/W over 2.13 people = 26 kWh). S4 water cites the wrong source for a right number. S5 clothing premium and bedding unsourced. S6 hot-water inconsistency inside the source. S7 food amounts fit; checked in part.

Objections ranked (effect on 7,543): mobility at 8,540 km +1,217 (+16%); Danish car split +922 (+12%); hot water 41 L +431; cooking 350 +424; Rao and Min area -270; customary food -252; lighting at the paper's level about -80; laundry at the paper's level about -50; clothing without the premium about -20. The first two pass the 10% threshold; both are DJ rulings (R-74, R-6) and choices on the page, treated as declared choices.

User-input readiness: 46 lines carry a unit; 13 are single sums (HY_01 to HY_07, C_02, TR_02, TR_04, CM_04, CM_06, HC_02). Worked baskets proposed: the floor (average resident, children in full); an adult living alone (adult food, 30 m²); a family of four per person (15 m² each); Danish habits (car, 41 L, 8,540 km).

Calls waiting from sitting 1: (1) worked baskets [A the four]; (2) lighting, laundry, clothing to their published references, about 150 kWh less [A]; (3) the 13 single sums get units, healthcare and upkeep kept as sums behind a tick [A].

## Findings log

Verdicts kept apart: new, already known, stale, wrong.

| # | Date | Step | Finding | Verdict |
|---|---|---|---|---|
| 1a | 23 Nov | 1 | Headline adds a whole-chain healthcare line to a floor counted as traced | Real problem; settled by the headline decision at step 8 |
| 1b | 23 Nov | 1 | Roads and rail (278 kWh) left out | Ruled 28 Nov: out, tick kept |
| 1c | 23 Nov | 1 | "One person" is the average resident incl. children; page says "you" | Follows R-25; page wording plus worked baskets |
| 1d | 23 Nov | 1 | Grid 1.6 is a 2025 value, building rules use 1.9; renewable 1.0 is a convention | Already known; step 4 |
| 1e | 23 Nov | 1 | Central 7,543 against median 8,074 | Already known; step 8 |
| F1 | 28 Nov | 3 | 25 of 59 lines (3,666 kWh, 48.6%) name only internal documents as source; 21 (2,751) internal plus published; 12 (1,051) published only. Keyword scan. The documents exist in the research folder | New; blocks publication until citations are carried through |
| F2 | 28 Nov | 4 | Diesel pump-mix ruling (26 Oct) not in v5; TR_01L (1,373 kWh) on assumed 1.18 | New; waits for the re-run |
| F3 | 28 Nov | 13 | No public document describes the Denmark method end to end | New; the walk writes it |
| F4 | 28 Nov | 8 | One model and one ruling give: 6,761; 7,543; ruled range 6,841 to 9,890; page range 6,670 to 9,940 (median 8,074); 7,676 (6,735 to 8,668) with depth limited to the measured range; whole chain 8,010 at 1.069 or 8,132 at 1.087 (Claude's arithmetic) | Known facts set side by side |
| F5 | 28 Nov | 8 | Top of the page's range rests on the assumed +50% bracket the Danish measurement contradicts | Already flagged in the model |
| F6 | 28 Nov | 13 | Denmark model has its own matrix code, does not run through the core | Already known |
| F7 | 28 Nov | 3 | 1 of 58 lines VERIFIED (6 kWh); 45 lines low confidence (51.3%); status split of 6,761: DERIVED 6 / 2,972; ESTIMATED 24 / 2,208; ASSUMED 18 / 1,134; PROVISIONAL 4 / 235; ILLUSTRATIVE 2 / 105; ACCEPTABLE 3 / 102; VERIFIED 1 / 6 | Already known |
| F8 | 28 Nov | 13 | Repo documents disagree (6,500 to 9,400; 6,761; 10,672 to 11,953; diesel "undecided"; healthcare 640/1,000/2,200; dead paths `tests/test_core.py`, `model/denmark_v5/`, `examples/01_tomato.py`; CITATION 0.1.0 vs code 0.2.0) | Stale; step 13 |
| F9 | 28 Nov | 10 | All tests pass; full run reproduces byte for byte | Checked; nothing wrong |
| F10 | 28 Nov | 6, 8 | R-85 set depth factors 0.852 / 1.069 and the range 6,841 to 9,890. The published model carries 0.803 / 1.087 and the page shows 6,670 to 9,940. The model's own `sensitivity_v5.csv` gives a third variant (0.862 / 1.065: 6,878 to 9,873). The code change R-85 recorded as owed was never made | New; the page's range is wrong against the ruling until the re-run |
| F11 | 28 Nov | 8 | R-8 and R-85 say range only; the page leads with a point, 7,543 | New to this review; Claude decides at step 8 (DJ's word) |
| F12 | 28 Nov | 9 | R-17 and R-99 size a share: literal kWh, on renewable terms. Start basket on renewable terms = 6,584 kWh = 8 shares of 900. The page shows 9 (DJ's 11 Nov ruling) because it divides the Danish-grid figure | Two rulings pull apart; bring to DJ at step 9 |
| F13 | 28 Nov | 13 | R-92: tools are published as each passes its checks; the costing method is the first | Already ruled; fits this review |
| F14 | 28 Nov | 11 | The register stops at R-101 (31 Oct); the public repo (26 Oct), the public calculator (18 Nov) and the 28 Nov rulings are not in it | New; enter at step 11 |
| F15 | 28 Nov | 0 | The folder's `CLAUDE.md` is an old "run phase 1" orchestrator file that names the withdrawn 18 kWh tomato and the 62 kWh phone as non-negotiable | Already known (open Asana task); do not follow it |

Also still true: project memory (overview) carries the withdrawn 10,672 to 11,953 floor; it changes only through DJ's pick on R11 of the 21 Nov review.

## Weak spots

- F1 is a keyword scan; the internal documents are located but read only in part.
- The 38-line cut is Claude's.
- 8,010 and 8,132 are Claude's arithmetic on model rows.
- The lighting estimate assumes 100 lm/W.
- Time estimates are untested; step 3 can stretch.
- No second agent has read the plan or sitting 1 (no agents were spawned).
- No browser check of the live page on 28 Nov.

## Tool knowledge

- DJ connected `C:\Users\soura\projects\UBE research` on 28 Nov. `device_list_dir` and `device_stage_files` work on it; staged copies land under `/mnt/user-data/uploads/UBE research/...` in the cloud workspace. Staged on 28 Nov: decisions.json, the three WAVE*_RULINGS.md, Sourcing_Register.md, Supply_Chain_Traces.md, CED_Framework_Spec_v3.md, Floor_Resize.md, LOCKED_FACTS.md, the taxonomy. An earlier request for folder access from the cloud session was refused by the session's permission classifier; DJ adding the folder himself is the route.
- Public repo: `git clone https://github.com/djboy26/ube-ced.git`, then `git fetch origin calculator-site:calculator-site`. Model files need `encoding='utf-8-sig'`. Results file: `row_type` LINE / SCENARIO / INTERVAL / FLOOR_TOTAL; headline column `CED_DK_2023_1.6_kWh_cap_yr`; floor lines have `in_floor_total == 1`.
- Labels: model v5 uses B1/B2/B3 for chain depth (narrow / as traced / whole chain); the 29 Oct method graph uses B1 to B5 for other things. Use words with DJ.
- Claude Doc: container 0ad6dfff-c0a5-42d4-97d3-16ad4303642e; main tab 190ea242-b789 (body 13a15586-0fde); Sitting 1 tab d0b8947b-b873 (body 650602f5-c89c); route drawing widget 049d0e76-b314; Status enum 6ed26223-61af (Done, Next, Waiting on a call, Not started); Your pick enum c6ea23a3-4907 (A, B, C, D, Hold). Comment threads left by Claude: route 654085fa-071c, depth of trace 66c119c0-e685 (answered and resolved by DJ), pace 6d582953-dbc6.
- Asana project "Universal Basic Energy" (gid 1220002640912599): 22 tasks, none completed as of 28 Nov; not updated by this session.
