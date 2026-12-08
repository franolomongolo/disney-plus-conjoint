# Improvements backlog (specs)

A living list of what to change before the final report. Each item says what to build, from which data, and when it is done. Items move from "Open" to "Agreed" once the team decides.

Started 2026-12-08. Data: 26 responses, 25 usable (final export).

## Status

| # | Item | Status |
|---|---|---|
| S1 | Conjoint core exhibits, starting with importance | Agreed, to build |
| S2 | Case 1: flow (Sankey) chart of who moves | Agreed, to build |
| S3 | Case 1: waterfall split into subscription and ads | Agreed, to build |
| S4 | Fix stale text in notebooks and summary | Agreed, to build |
| S5 | Case 5 (new annual plans) into the repo | Proposed |
| S6 | Case 4: "who moves" decomposition | Proposed |
| D1 | Hulu: raise the upcharge | Decided |
| O1 | Case 2 (annual): how to present it | Open |
| O2 | Case 4: storyline | Open |

---

## S1. Conjoint core exhibits (the "armour")

Every strong past report on Canvas shows these, and the syllabus requires part of them (attributes and levels, base case, sample size and who, no overfitting). Build them as report-ready exhibits, in this order.

| # | Exhibit | What it shows | Today in the repo | To do |
|---|---|---|---|---|
| S1.1 | **Importance (first and headline)** | Share of each person's decision driven by price, ads, Hulu, commitment | Notebook 01 §2 (box plot + table) | Headline exhibit: ordered horizontal bars of the mean, each person as a dot, median marked. Add a column "number of people for whom it is the top attribute" (price 20, ads 3, commitment 1, Hulu 1). Title states the conclusion: "Price drives half of every decision". |
| S1.2 | Design | Attributes and levels: Hulu yes/no, ads yes/no, monthly/annual, price $9.99 / $13.99 / $17.99 / $21.99; 16 of 32 cards (orthogonal); base case = Disney+ only, with ads, monthly, $21.99 | Discovery doc only | One table exhibit. Uses the words "base case". |
| S1.3 | Sample | n = 26 answers, 25 used (R17 excluded: same rating on all cards); students, current / past / never subscribers, age | Notebook 00 | One table exhibit plus one sentence for the report. |
| S1.4 | Part-worths with uncertainty | Mean and median points per feature, share positive, **95% interval** | Notebook 01 §1 (no intervals) | Add a bootstrap interval over respondents for mean part-worths and median WTP, so no claim rests on a noisy coefficient. |
| S1.5 | No overfitting | 7 parameters per person from 16 cards (9 degrees of freedom left); median R² 0.85 | Notebook 00 §3 | One line in the method paragraph, numbers from the repo. |
| S1.6 | WTP in dollars vs today's price | Median WTP vs what Disney charges: no ads $5.14 vs $9.00 step; Hulu $2.58 vs +$0.50; annual −$0.34 vs 16.6% off | Notebook 01 §3 (WTP only) | Table with a "Disney charges today" column and the gap. |
| S1.7 | Validation | Holdout: error 14.5 pts vs 22.1 naive, 81% on the right side of 50 | Notebook 07 | Small table for the trust section. |
| S1.8 | Market at today's prices | Simulated share and revenue of today's line-up | Notebook 01 §5 | Keep. It is the base case for every business case. |
| S1.9 | Sensitivity | Threshold 70; ad revenue $0 / $0.12 / $0.24 / $0.45 per viewing hour | Notebooks 03 §3, 06 §6 | One combined table: what changes in the recommendation under each check. |
| S1.10 | Questionnaire | The 16 cards and the profile questions | Not in repo | Exhibit in the appendix. |

**Done when:** each exhibit has its own function in `charts.py` or `report.py`, a sheet in `outputs/results.xlsx`, and a figure in `docs/figures/` where it is a chart; tests pass.

## S2. Case 1: flow chart of who moves (Sankey)

Replaces the switch matrix in notebook 03 §1 (`ad-tier-switch.png`).

- **Left (state 1):** today's line-up without the ad plans: Premium monthly, Premium annual, Disney+ & Hulu (no ads), no subscription.
- **Right (state 2):** today's line-up: the same plans plus Ads monthly and Disney+ & Hulu with ads.
- **Flows:** width = number of people. Color by group: acquired (none → ad plan), cannibalised (ad-free plan → ad plan), stay.
- **Labels:** each group with its people and its revenue per 100, so the chart answers both "does it cannibalise?" and "how much money does it bring?".
- **Counts to reproduce** (notebook 03, person-by-person table):

| From (no ad plans) | To (today) | People | Group |
|---|---|---|---|
| none | Disney+ & Hulu with ads | 4 | acquired |
| none | Ads monthly | 2 | acquired |
| Disney+ & Hulu (no ads) | Disney+ & Hulu with ads | 4 | cannibalised |
| Premium monthly | Ads monthly | 1 | cannibalised |
| Premium annual | Premium annual | 3 | stay |
| Disney+ & Hulu (no ads) | Disney+ & Hulu (no ads) | 1 | stay |
| Premium monthly | Premium monthly | 1 | stay |
| none | none | 9 | — |

- **Title:** states the conclusion, e.g. "The ad plans bring in 6 new subscribers and pull only 5 down".
- **Tech:** the repo charts are matplotlib; draw the Sankey there (bands between stacked bars) to avoid a new dependency.

**Done when:** the chart replaces `ad-tier-switch.png` in notebook 03 and `docs/figures/`, built from the case 1 output (no hard-coded counts), with a test that flow totals match acquired / cannibalised / stay.

## S3. Case 1: waterfall split into subscription and ads

Today the waterfall has one "new subscribers" bar (subscription and ads together) and shows ads only for the people who move down. Split both groups:

| Bar | Per 100 respondents |
|---|---|
| Without the ad plans | $6,415 |
| Acquired: subscription | +$2,810 |
| Acquired: ads | +$752 |
| Cannibalised: subscription lost | −$936 |
| Cannibalised: ads gained | +$283 |
| Today's line-up | $9,324 |

Check: 6,415 + 2,810 + 752 − 936 + 283 = 9,324.

- Two colors: subscription vs ads. Group labels above the bars: "6 acquired" / "5 cannibalised".
- Add the four components to the case 1 output table (today it has `acquisition`, `price_lost`, `ads_recovered`), keeping `delta`.

**Done when:** `ad-tier-waterfall.png` shows the 6 bars, the numbers come from the case 1 output, and a test checks the bars add up to the today's line-up revenue.

## S4. Fix stale text

- Notebook 06 §5 says "the same 19 people": n is 25. Read n from the data.
- Notebook 03 says "only 2 respondents are current subscribers with a plan the conjoint covers"; check D4 lists 3.
- Remove the "Preliminary data: the survey is still collecting responses" banners and "(preliminary)" in `outputs/summary.md`: the data is final.

**Done when:** no hard-coded sample sizes remain in notebook text.

## S5. Case 5: plans Disney does not sell today (proposed)

Built and checked by hand outside the repo on 2026-12-08: each menu re-optimised on the case 4 grid.

| Menu | Revenue per 100 | vs 5 plans |
|---|---|---|
| 5 plans (case 4) | $11,319 | — |
| + annual with ads | $11,369 | +0.4% |
| + annual Disney+ & Hulu | $13,269 | +17% |
| + annual Disney+ & Hulu with ads | $13,076 | +16% |
| All 8 combinations | $14,147 | +25% |

To do: function in `cases.py`, a notebook section, a chart, and a regression test with these numbers.

## S6. Case 4: "who moves" decomposition (proposed)

A table or chart of today's line-up → recommended line-up, by move, so the +$1,995 is explained (computed 2026-12-08, per 100):

| Move | People | Revenue change |
|---|---|---|
| Disney+ & Hulu with ads → Premium annual | 3 | +$1,020 |
| none → Ads monthly | 1 | +$724 |
| none → Premium annual | 1 | +$604 |
| Disney+ & Hulu with ads → Disney+ & Hulu (no ads) | 2 | +$360 |
| Ads monthly → Premium annual | 2 | +$184 |
| Disney+ & Hulu with ads, stays | 3 | +$108 |
| Premium annual, stays (pays less) | 3 | −$768 |
| Premium monthly, stays (pays less) | 1 | −$168 |
| Others staying | 2 | −$72 |
| none, stays | 7 | $0 |

## D1. Decided

- **Hulu:** raise the upcharge from +$0.50 to about +$2 on both tiers (range $1.25-$4.00).

## Open for discussion

- **O1. Case 2 (annual):** how to present it, given that at today's other prices the discount barely moves revenue and the 30% only appears in the full line-up.
- **O2. Case 4 storyline:** how to tell "cases 1-3 one lever at a time → case 4 all levers together → case 5 new plan", and how to present the near-tied alternative (ads $9.99, premium $21.99, no annual discount, Hulu +$0: $11,271).
