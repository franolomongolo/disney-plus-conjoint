# Data visualization: chart specs

> **Status:** working list (6 Dec 2026). This is the **single place** for every chart we plan for the deck and the appendix; the notebooks link here instead of keeping their own lists.
> **Data:** every chart reads one sheet of `outputs/results.xlsx` (run `python scripts/run_all.py`), or one function in `src/conjoint/`. Built charts are saved to `docs/figures/` by `src/conjoint/charts.py`.
> Data is **final** (26 responses, 25 used). Updated 8 Dec 2026: importance as the headline, case 1 as a flow (Sankey) and a split waterfall, Hulu on the whole menu, and the Q4 charts (zones, scorecard, who moves).

## Rules for every chart

1. **The title is the takeaway**, not the chart type: "A dollar matters more at low prices", not "Price curve".
2. **One y-axis per chart.** Two measures with different scales go in two small charts side by side.
3. **The same colour for the same plan in every chart:**
   - Ads monthly
   - Premium monthly
   - Premium annual
   - Bundle (no ads)
   - Bundle with ads
   - None (always grey)
   - Segments get their own fixed colours too.
4. **Thin marks, light grid, labels on the data.** Write the key number on the chart itself; never put a number on every point.
5. **Text stays in black or grey**, never in a series colour.
6. **Footnote on every chart:** "n = <usable responses> · revenue per 100 respondents per year" (the code fills in n from the data) (or whatever applies).
7. **Never show prices outside \$9.99-\$21.99**: we don't extrapolate.

## Priority

- **Deck**: the 6-8 charts that carry the story.
- **Appendix**: the backup.
- **Status**: ✅ built (final: in the notebook and in `docs/figures/`) · 🛠 in design (agreed idea, not built yet) · ⬜ to do · ✖ dropped.

---

## Data and quality (notebook 00)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **Q1** | Mostly students, and most don't have Disney+ today | Two count heatmaps side by side, one colour scale | `respondents`: student, status, current_plan | Rows = students / not students (n in the label). Left: columns = Disney+ status (subscribe now / used to / never). Right: columns = current plan people report. Count in each cell | **Deck** (sample slide: working hypothesis of a price-sensitive sample) | ✅ `figures/sample-profile.png` |
| **Q2** | Who we drop | | | Explained in text (1 person, same rating on every card), no chart | | ✖ |
| **Q3** | Average rating of each card | | `card_means` | Table only in the notebook | | ✖ |

## A. What customers value (notebook 01)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **A0** | Price moves ratings most; no ads and Hulu add 10-15 points; annual adds nothing | Vertical box plots, one per level, with every respondent as a dot | `respondents`: p9.99, p13.99, p17.99, noads, hulu, annual | Box = middle 50% (quartiles), line = median, whiskers, diamond = mean, dots = respondents; line at 0; base plan in the note | **Deck** | ✅ `figures/utilities.png` |
| **A1** | A dollar matters more at low prices | Line chart | `price_curve` + `respondents` (p9.99, p13.99, p17.99) | x = price (4 tested levels); y = rating points vs \$21.99. Grey line per respondent, blue average, dashed straight line for comparison. "Points per \$1" under each price step. Note explains the assumptions (straight lines between tested prices, no extrapolation, balanced design, equal weights) | **Deck** | ✅ `figures/price-curve.png` |
| **A2** | Price is the biggest part of the decision for 20 of 25 people, about half on average; a few care most about ads or Hulu | 100% stacked bar per respondent (headline) | `importance` + `respondents` | One bar per person split into price / ads / Hulu / commitment, grouped by the attribute that weighs most (price-first sorted by price weight), dashed line at 50%, averages in the legend; 95% intervals in `partworth_ci` | **Deck** (first conjoint slide) | ✅ `figures/importance.png` (box-plot version kept in notebook 01 as appendix) |
| **A3** | No ads is worth ~\$6 a month, Hulu ~\$3 | Dot + range per feature | `respondents`: wtp_noads, wtp_hulu, wtp_annual (+ *_beyond_range) | Dot = median; bar = middle 50% of people; \$0 line; note "x% value it beyond +\$8" | **Deck** | 🛠 pending: the team decides whether WTP goes in the deck |
| **A4** | Demand falls fast with price | All plans in one chart (step lines) | `demand_by_price` | x = monthly price; y = % who'd subscribe; one line per plan in plan colours, labelled at the end. Steps = each person drops out at one price. If it reads crowded: 4 small multiples | **Deck** | ✅ `figures/demand-curves.png` |
| **A5** | People differ a lot: why we model each person | Strip plot | `respondents`: wtp_noads | One dot per respondent; people at the +\$8 cap marked | Appendix | 🛠 goes with A3 |
| **A6** | Today's line-up: Disney+ & Hulu with ads takes the most, just \$0.50 above Basic | Donut (pie) | `status_quo` | One slice per plan in plan colours + "no subscription" in grey; % and price on each label; share who subscribe in the centre; plans with 0% in the note | **Deck** | ✅ `figures/market-share-today.png` |

## B. Segments (notebook 02)

On standby until the final sample (segments = k-means on importances, 3 groups; see the discovery doc §5).

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **B1** | Three groups: value seekers, pure price, ad-averse | Bubble chart in a 2×2 | `seg_members` (importances + group) | Bubbles at each group's average; bubble size = group size; colour = group. Proposed axes: x = Hulu importance, y = ads importance (bottom-left = "only price matters"); faint dots = each respondent; price importance written on each bubble | **Deck** | 🛠 in design |
| **B2** | Who each segment is and what it would pay for | Segment cards (one tile per segment) | `seg_profile` + `seg_partworths` | Size, profile (months, hours, student, kids), top attribute, WTP no ads / Hulu | Appendix | 🛠 after B1 |

## C. Business cases (notebooks 03-06)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **C1a** | The ad plans bring in 6 new subscribers and pull only 5 down | Flow chart (Sankey) | `case1_people` + `case1_today_gain` | Left = plan without the ad plans, right = plan in today's line-up; band width = people; colour = acquired / cannibalised / stays; legend with people and \$ per 100 | **Deck** (Q1) | ✅ `figures/ad-tier-flow.png` (count matrix kept as appendix: `figures/ad-tier-switch.png`) |
| **C1b** | The ad plans add +\$2,909 per 100 a year: the 6 new subscribers bring far more than the 5 who move down cost | Waterfall, split by money type | `case1_today_gain` | Without → acquired: subscription, ads → cannibalised: subscription lost, ads gained → today; blue = subscription money, amber = ad money; brackets with each group's net | **Deck** (Q1) | ✅ `figures/ad-tier-waterfall.png` |
| **C1c** | The ad price only matters if ads are worth almost double | Small table | `revenue_stress_test` | Ad revenue per hour (\$0 / 0.12 / 0.24 / 0.45) × case 1 gain, recommended prices and revenue | Appendix | 🛠 may be dropped for simplicity |
| **C2a** | In today's line-up the annual discount barely moves revenue: \$9,923-\$10,871 at any discount from 0% to 40% | Bars, one per discount | `case2_annual_grid`: discount, revenue_per_100, n_annual, no_annual_revenue_per_100 | x = discount (today's 16.6% included); bar = revenue per 100 / year of today's line-up; number above each bar = people on the annual plan; today and best tested in dark aqua with labels; dashed line = no annual plan | **Deck** (supporting case) | ✅ `figures/annual-revenue-by-discount.png` |
| **C2b** | People who'd pay a few months still take the annual plan (survey bias) | Dot plot | `case2_people` | x = months a year; colour = choice at today's discount; break-even line at 10 months | Appendix | ⬜ |
| **C3a** | Counting the add-on alone, Hulu would peak at +\$7, paid by only 5 people | Two small charts side by side (no double axis) | `case3_hulu_cascade` | Left: aggregate demand (people still willing at each upcharge). Right: Hulu add-on revenue per 100 / month. Today's +\$0.50 and the maximum marked on both | Appendix (reservation prices) | ✅ `figures/hulu-demand-revenue.png` |
| **C3c** | On the whole menu, Hulu on the ad plan pays most at +\$1.50; above +\$2 people leave | Two small charts side by side | `case3_hulu_cascade` + `case3_full_menu` | Left: add-on money only (grey). Right: yearly revenue of the whole menu (blue) per upcharge; today dashed; best labelled | **Deck** (Q3) | ✅ `figures/hulu-full-menu.png` |
| **C3b** | Each person's reservation price for Hulu: a few would pay a lot | Strip plot | `case3_reservation_prices` | One dot per respondent at their reservation price; today's +\$0.50 marked; the +\$9.50 ceiling shown | Appendix | ⬜ |
| **C-seg** | Which segment drives each case | Small bars per case | `seg_x_case` | One panel per case; bars = people per segment (acquired / takes the annual / pays the Hulu upcharge) | Appendix | 🛠 waits for the segments |
| **C4a** | The recommended line-up | Price card (table-like graphic) | `joint_top`, first row | 5 plans: price, share of respondents; plan colours | **Deck** | ⬜ |
| **C4e** | Offer Hulu on both tiers: +6% vs premium only | Two bars + plan-share strip under each | `hulu_placement` | Bar = revenue per 100 for each version, labelled; under it, the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4b** | Re-pricing the line-up adds 25% over today | Two bars + plan-share strip under each | `joint_vs_today` | Today's vs recommended revenue per 100, labelled; under each bar the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4f** | Revenue peaks on a ridge: ads at \$11.99 and Hulu +\$2 matter most; premium and the annual discount can move with little loss | Two heatmaps side by side, one colour scale | `joint` grid + `joint_near_optimal` | (a) ads price × premium price, (b) annual discount × Hulu upcharge, the other two levers at the optimum; revenue in \$k in each cell; star = best; outlined = within 5% of the best; finer-grid (\$0.25, 2.5%) ranges in the note | **Deck** / Appendix | ✅ `figures/revenue-heatmaps.png` |
| **C4g** | Revenue peaks at ads ≈ \$12 and falls fast as the ad price rises; premium moves it less | 3D surface | `joint` grid | Same slice as C4f (a); surface joining the \$1 grid points (triangles), star = best; note says real revenue moves in steps and the axis starts above 0 | Appendix | ✅ `figures/revenue-surface-3d.png` |
| **C4c** | Each segment picks its own plan | Heatmap | `seg_x_plan` | Rows = segment, columns = plan, cell = share; labels in cells | Appendix | 🛠 waits for the segments |

## Q4. Scenarios and recommendation (notebook 08)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **Q4a** | No single line-up wins often, but two zones stay near the best across resamples | Scatter | `q4_zone_grid` + `q4_scorecard` | x = revenue per 100, y = % of bootstrap resamples within 5% of the best; grey = every line-up, blue = Z1, orange = Z2; dashed line at 25%; today and A as vertical lines, B and C labelled | **Deck** (method slide) | ✅ `figures/zone-map.png` |
| **Q4b** | B adds the most and keeps it under every stress; A is the safe floor; C leans on ad revenue | Bars + markers, one row per scenario | `q4_scorecard` | Bar = gain vs today; black line = bootstrap 10th-90th percentile; markers = gain with bar 70, ads \$0.12 and \$0.45 an hour, worst one-step neighbour | **Deck** (decision slide) | ✅ `figures/scenario-scorecard.png` |
| **Q4c** | Where each scenario's money comes from | Flow chart (Sankey), today → scenario | `q4_moves` | Band width = people; colour = new subscriber / switches / stays / leaves; legend with \$ per 100 | **Deck** (B) / Appendix (C) | ✅ `figures/scenario-flow-b.png`, `figures/scenario-flow-c.png` |

## D. Can we trust it? (notebook 07)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **D-a** | The model predicts a hidden card within ~15 points | Scatter | `block_d(...)["d3_predictions"]` (not in the Excel yet) | x = actual rating, y = predicted; 45° line; lines at 50 | Appendix | ⬜ |
| **D-b** | With a stricter bar, prices fall: read ours as the top of the range | Dumbbell chart | `check_d5_threshold70` | One row per price; dot at bar 50 and at bar 70, joined | Appendix | ⬜ |
| **D-c** | Five checks, one verdict each | Trust table | `check_d1` … `check_d5` sheets | Check · result · ✅ / ⚠ | **Deck** (closing) | ⬜ |
