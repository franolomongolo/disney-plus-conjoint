# Improvements backlog (specs)

A living list of what to change before the final report. Each item says what to build, from which data, and when it is done. Items move from "Open" to "Agreed" once the team decides.

Started 2026-12-08. Data: 26 responses, 25 usable (final export).

## Analysis structure (agreed 2026-12-08)

1. **Q1-Q3 diagnose**, one lever at a time at today's prices: ad plans (03), annual discount (04), Hulu (05, on the whole menu).
2. **Q4 compares three scenarios** with today's line-up on one scorecard (notebook 08):
   - A. Fine-tune: today's structure with the best single moves of cases 2 and 3.
   - B. Annual lock-in: the most robust line-up of stable zone Z1.
   - C. Cheap ads: the most robust line-up of stable zone Z2.
3. **Each scenario gets the same read:** data (revenue, plan shares, who moves), robustness (bootstrap, bar 70, ad revenue $0.12 / $0.45, worst neighbour, edge of tested prices), a qualitative read and risks.
4. **Final recommendation** from that comparison (draft in notebook 08 §6: zone Z1, phased; C as the alternative, A as the floor).

Data visualization follows that thinking: importance as the headline, flows (who moves) for case 1 and for each scenario, the waterfall split by money type, Hulu on the whole menu, the zone map and the scenario scorecard.

## Status

| # | Item | Status |
|---|---|---|
| S1 | Conjoint core exhibits, starting with importance | Built 2026-12-08 (S1.1-S1.9; S1.10 questionnaire still to add, no file in the repo) |
| S2 | Case 1: flow (Sankey) chart of who moves | Built: `figures/ad-tier-flow.png` (count matrix kept as appendix) |
| S3 | Case 1: waterfall split into subscription and ads | Built: `figures/ad-tier-waterfall.png` |
| S4 | Fix stale text in notebooks and summary | Done (banners, D4 count, summary title, chart footnotes) |
| S5 | Case 5 (new annual plans) into the repo | Proposed, not built (numbers in the narrated Word doc, appendix) |
| S6 | Case 4: "who moves" decomposition | Built for every scenario: `q4_moves` sheet, `figures/scenario-flow-b.png`, `-c.png` |
| S7 | Case 3: add full-menu revenue next to add-on revenue | Built: `case3_full_menu` sheet, `figures/hulu-full-menu.png` |
| S8 | Bootstrap zone search, three scenarios, scorecard | Built: `src/conjoint/scenarios.py`, notebook 08, `q4_*` sheets, tests |
| D1 | Hulu: raise the ad-tier upcharge to about +$2 (not +$7) | Decided |
| O1 | Case 2 (annual): how to present it | Resolved: case 2 is a diagnostic (the discount alone barely moves revenue); the annual discount only pays together with a cheaper premium (scenario B) |
| O2 | Case 4: recommend a stable zone instead of the single top | Resolved: zones + three scenarios (notebook 08); final pick open for team feedback |

---|---|---|
| S1 | Conjoint core exhibits, starting with importance | Agreed, to build |
| S2 | Case 1: flow (Sankey) chart of who moves | Agreed, to build |
| S3 | Case 1: waterfall split into subscription and ads | Agreed, to build |
| S4 | Fix stale text in notebooks and summary | Agreed, to build |
| S5 | Case 5 (new annual plans) into the repo | Proposed |
| S6 | Case 4: "who moves" decomposition | Proposed |
| S7 | Case 3: add full-menu revenue next to add-on revenue | Agreed, to build |
| D1 | Hulu: raise the ad-tier upcharge to about +$2 (not +$7) | Decided |
| O1 | Case 2 (annual): how to present it | Open |
| O2 | Case 4: recommend a stable zone (bootstrap) instead of the single top | Open, leaning Z1 |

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

- **Hulu:** raise the upcharge from +$0.50 to about +$2 on the ad tier.

Why +$2 and not the +$7 of case 3 (checked 2026-12-08):

- Case 3's +$7 maximises **only the add-on money** (upcharge × people still willing: 5 × $7). It ignores what the other 11 do when they drop Hulu: some stay on ads only, some leave Disney+.
- On the **full menu at today's other prices**, the ad-tier upcharge peaks at +$1.50 ($9,555 per 100, +$231 vs today). At +$2.50 revenue falls to $8,430 because people leave. Case 4 also lands on +$2.
- The premium tier cannot go up: premium is $21.49 and $21.99 is the top price we tested, so +$0.50 is all that fits.
- **To build (S7):** case 3 also reports full-menu revenue next to the add-on revenue. The cascade stays as the reservation-price exhibit; the recommendation comes from full-menu revenue.

## Open for discussion

- **O1. Case 2 (annual):** confirmed it runs at today's prices: only the annual discount moves, everything else stays as today. Still open: how to present it, given that the discount alone barely moves revenue (best 0% off, +$1,032 vs no annual plan) and the 30% only appears once premium drops in case 4.
- **O2. Case 4: recommend a stable zone, not a single peak.** Today case 4 searches 5,464 line-ups and reports the top one. With 25 respondents, one person is worth about $400-600 per 100, so a single top line-up can be 2-4 people crossing a line. Proposed approach, first run 2026-12-08 (scratch, not in the repo):
  - **Grid:** every line-up at $0.50 price steps, 5-point annual-discount steps, Hulu on both tiers (19,374 line-ups).
  - **Bootstrap:** 1,000 resamples of the 25 people. In each resample, flag the line-ups within 5% of that resample's best.
  - **Stable zone:** line-ups flagged in at least 25% of resamples. Then check the zone at threshold 70 and with ad revenue of $0.12 and $0.45 per hour.
  - **Result:** 16 line-ups pass, in two zones.

| | Z1 "annual lock-in" (proposed recommendation) | Z2 "cheap ads, little discount" |
|---|---|---|
| Line-ups in the zone | 10 | 6 |
| Ads | $11.49-12.99 | $9.99 (lowest price tested) |
| Premium | $16.49-19.49 | $14.49-21.99 |
| Annual discount | 25-35% | 0-35% |
| Hulu upcharge | +$1.50-3.00 | +$0-4.50 |
| Revenue per 100 (today $9,324) | $11,285-11,668 (mean $11,494) | $11,166-11,556 (mean $11,352) |
| Beats today in the bootstrap | 97% | 95% |
| Gain vs today at threshold 70 (mean / worst) | +$2,355 / +$1,382 | +$2,317 / +$1,788 |
| Gain vs today, ads at $0.12/h | +$2,291 | +$1,817 |
| Gain vs today, ads at $0.45/h | +$1,960 | +$2,400 |

  Readings:
  - No single line-up wins often: the most frequent bootstrap winner wins only 12% of resamples. So we recommend a **zone with ranges**, not exact prices.
  - Z1 is the case 4 line-up ($11.99 / $17.99 / 30% / +$2) seen as the centre of a stable zone rather than a lucky peak. It is inside the tested range and holds when ad revenue is low.
  - Z2 sits at the edge of the tested prices (ads at $9.99, the lowest we tested) and depends more on ad revenue. Present it as the alternative and risk discussion, with the near-tie line-up.
  - Note: the bootstrap mean of a line-up equals its plain revenue, so the bootstrap adds the spread and the "how often near the best", not a different average.

  To build (S8, once agreed):
  - Bootstrap zone search in `cases.py`, with tests.
  - Zone table and a chart: revenue vs bootstrap frequency, coloured by zone.
  - Case 4 text rewritten as "recommended zone + centre line-up + risks".
