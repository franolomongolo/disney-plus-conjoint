# Data visualization: chart specs

> **Status:** working list (6 Dec 2026). This is the **single place** for every chart we plan for the deck and the appendix; the notebooks link here instead of keeping their own lists.
> **Data:** every chart reads one sheet of `outputs/results.xlsx` (run `python scripts/run_all.py`), or one function in `src/conjoint/`. Built charts are saved to `docs/figures/` by `src/conjoint/charts.py`.
> Numbers are **preliminary** (19 respondents): charts rebuild from the code when new responses come in.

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
6. **Footnote on every chart:** "Preliminary, n = 19 · revenue per 100 respondents per year" (or whatever applies).
7. **Never show prices outside \$9.99-\$21.99**: we don't extrapolate.

## Priority

- **Deck**: the 6-8 charts that carry the story.
- **Appendix**: the backup.
- **Status**: ✅ built (final: in the notebook and in `docs/figures/`) · 🛠 in design (agreed idea, not built yet) · ⬜ to do · ✖ dropped.

---

## Data and quality (notebook 00)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **Q1** | Mostly students, and most don't have Disney+ today | Two small panels side by side | `respondents`: student, status, current_plan | Left: one stacked bar for students and one for non-students, split by Disney+ status (subscribe now / used to / never). Right: bars of the current plan people report | **Deck** (sample slide: working hypothesis of a price-sensitive sample) | ✅ `figures/sample-profile.png` |
| **Q2** | Who we drop | | | Explained in text (1 person, same rating on every card), no chart | | ✖ |
| **Q3** | Average rating of each card | | `card_means` | Table only in the notebook | | ✖ |

## A. What customers value (notebook 01)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **A0** | Price moves ratings most; no ads and Hulu add 10-15 points; annual adds nothing | Vertical box plots, one per level, with every respondent as a dot | `respondents`: p9.99, p13.99, p17.99, noads, hulu, annual | Box = middle 50% (quartiles), line = median, whiskers, diamond = mean, dots = respondents; line at 0; base plan in the note | **Deck** | ✅ `figures/utilities.png` |
| **A1** | A dollar matters more at low prices | Line chart | `price_curve` + `respondents` (p9.99, p13.99, p17.99) | x = price (4 tested levels); y = rating points vs \$21.99. Grey line per respondent, blue average, dashed straight line for comparison. "Points per \$1" under each price step. Note explains the assumptions (straight lines between tested prices, no extrapolation, balanced design, equal weights) | **Deck** | ✅ `figures/price-curve.png` |
| **A2** | Price drives half of every decision; ads and Hulu about a fifth each | Vertical box plots, one per attribute, with every respondent as a dot | `respondents`: imp_Price, imp_Ads, imp_Hulu, imp_Commitment | Same encoding as A0; y = importance in % | **Deck** | ✅ `figures/importance.png` |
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
| **C1a** | Adding the ad plan wins 3 people who wouldn't pay for premium and pulls down only 1 | Unit chart: one square per respondent, two rows | `case1_people` + `case1_today_menus` | Top row = choice without the ad plan, bottom row = with it; same person in the same column; grouped (stay on premium / leave premium for ads / new subscribers / don't subscribe); arrows on the people who move; % subscribing and revenue per 100 at the right of each row; plan colours | **Deck** (supporting case) | ✅ `figures/ad-tier-people.png` (replaces the stacked bars) |
| **C1b** | The ad tier wins 3 new subscribers for every 1 it pulls down | Waterfall | `case1_today_gain` | Without the ad plan → + new subscribers → − the one who leaves premium pays less → + ads shown to that person → with the ad plan; plain-word labels; gains green, losses red, totals in the plan blue | **Deck** (supporting case) | ✅ `figures/ad-tier-waterfall.png` |
| **C1c** | The ad price only matters if ads are worth almost double | Small table | `revenue_stress_test` | Ad revenue per hour (\$0 / 0.12 / 0.24 / 0.45) × case 1 gain, recommended prices and revenue | Appendix | 🛠 may be dropped for simplicity |
| **C2a** | Every discount step that wins someone new pays: today's 16.6% earns \$6,791, 40% would earn \$8,955 | Bars, one per discount | `case2_annual_grid`: discount, revenue_per_100, n_annual, monthly_only_revenue_per_100 | x = discount (today's 16.6% included); bar = revenue per 100 / year; number above each bar = people on the annual plan; today and best tested in dark aqua with labels; dashed line = premium monthly only | **Deck** (supporting case) | ✅ `figures/annual-revenue-by-discount.png` |
| **C2b** | People who'd pay a few months still take the annual plan (survey bias) | Dot plot | `case2_people` | x = months a year; colour = choice at today's discount; break-even line at 10 months | Appendix | ⬜ |
| **C3a** | Today's +\$0.50 for Hulu earns little: +\$7 would bring 5× more | Two small charts side by side (no double axis) | `case3_hulu_cascade` | Left: aggregate demand (people still willing at each upcharge, step line = reservation prices sorted). Right: Hulu revenue per 100 / month. Today's +\$0.50 and the maximum marked on both | **Deck** (supporting case) | ✅ `figures/hulu-demand-revenue.png` |
| **C3b** | Each person's reservation price for Hulu: a few would pay a lot | Strip plot | `case3_reservation_prices` | One dot per respondent at their reservation price; today's +\$0.50 marked; the +\$9.50 ceiling shown | Appendix | ⬜ |
| **C-seg** | Which segment drives each case | Small bars per case | `seg_x_case` | One panel per case; bars = people per segment (acquired / takes the annual / pays the Hulu upcharge) | Appendix | 🛠 waits for the segments |
| **C4a** | The recommended line-up | Price card (table-like graphic) | `joint_top`, first row | 5 plans: price, share of respondents; plan colours | **Deck** | ⬜ |
| **C4e** | Offer Hulu on both tiers: +6% vs premium only | Two bars + plan-share strip under each | `hulu_placement` | Bar = revenue per 100 for each version, labelled; under it, the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4b** | Re-pricing the line-up adds 25% over today | Two bars + plan-share strip under each | `joint_vs_today` | Today's vs recommended revenue per 100, labelled; under each bar the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4f** | Revenue peaks on a ridge: ads at \$11.99 and Hulu +\$2 matter most; premium and the annual discount can move with little loss | Two heatmaps side by side, one colour scale | `joint` grid + `joint_near_optimal` | (a) ads price × premium price, (b) annual discount × Hulu upcharge, the other two levers at the optimum; revenue in \$k in each cell; star = best; outlined = within 5% of the best; finer-grid (\$0.25, 2.5%) ranges in the note | **Deck** / Appendix | ✅ `figures/revenue-heatmaps.png` |
| **C4g** | The revenue landscape is a bumpy plateau, not a smooth hill | 3D bars | `joint` grid | Same slice as C4f (a); one bar per line-up, height = revenue (axis from a floor, said in the note); best in yellow | Appendix | ✅ `figures/revenue-bars-3d.png` |
| **C4c** | Each segment picks its own plan | Heatmap | `seg_x_plan` | Rows = segment, columns = plan, cell = share; labels in cells | Appendix | 🛠 waits for the segments |

## D. Can we trust it? (notebook 07)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **D-a** | The model predicts a hidden card within ~15 points | Scatter | `block_d(...)["d3_predictions"]` (not in the Excel yet) | x = actual rating, y = predicted; 45° line; lines at 50 | Appendix | ⬜ |
| **D-b** | With a stricter bar, prices fall: read ours as the top of the range | Dumbbell chart | `check_d5_threshold70` | One row per price; dot at bar 50 and at bar 70, joined | Appendix | ⬜ |
| **D-c** | Five checks, one verdict each | Trust table | `check_d1` … `check_d5` sheets | Check · result · ✅ / ⚠ | **Deck** (closing) | ⬜ |
