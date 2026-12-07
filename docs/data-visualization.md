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
- **Status**: ✅ built · ⬜ to do.

---

## Data and quality (notebook 00)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **Q1** | Who answered: mostly students, few current subscribers | Small horizontal bars in one strip (4 panels) | `respondents`: age, status, student, kids | One panel per question; bar = share of respondents | Appendix | ⬜ |
| **Q2** | The model fits most people well | Dot plot, one dot per respondent | `respondents`: r2, flag | x = $R^2$; the excluded and D1-flagged respondents marked | Appendix | ⬜ |
| **Q3** | Cheap bundles without ads win; dear ad plans lose | 16 horizontal bars, ranked | `card_means` | Bar = mean rating; label = plan + price; line at 50 | Appendix | ⬜ |

## A. What customers value (notebook 01)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **A1** | A dollar matters more at low prices | Line chart | `price_curve` + `respondents` (p9.99, p13.99, p17.99) | x = price (4 tested levels); y = rating points vs \$21.99. Grey line per respondent, blue average, dashed straight line for comparison. "Points per \$1" written under each price step | **Deck** | ✅ `figures/price-curve.png` |
| **A2** | Price drives half of every decision | 4 horizontal bars | `basic_partworths`: imp_Price, imp_Ads, imp_Hulu, imp_Commitment (mean) | Bar = average importance, labelled in % | **Deck** | ⬜ |
| **A3** | No ads is worth ~\$6 a month, Hulu ~\$3 | Dot + range per feature | `respondents`: wtp_noads, wtp_hulu, wtp_annual (+ *_beyond_range) | Dot = median; bar = middle 50% of people; \$0 line; note "x% value it beyond +\$8" | **Deck** | ⬜ |
| **A4** | Demand falls fast above \$12 | One line per plan | `demand_by_price` | x = monthly price; y = % who'd subscribe; reference line at 50%; plan colours | **Deck** | ⬜ |
| **A5** | People differ a lot: why we model each person | Strip plot | `respondents`: wtp_noads | One dot per respondent; people at the +\$8 cap marked | Appendix | ⬜ |

## B. Segments (notebook 02)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **B1** | Three groups: value seekers, pure price, ad-averse (to confirm with the final sample) | Scatter | `seg_members`: imp_Price, imp_Ads, imp_Hulu (+ segment) | One dot per respondent; x = price importance, y = ads importance, dot size = Hulu importance; colour = k-means group | **Deck** | ⬜ |
| **B2** | Who each segment is and what it would pay for | Segment cards (one tile per segment) | `seg_profile` + `seg_partworths` | Size, profile (months, hours, student, kids), top attribute, WTP no ads / Hulu | Appendix | ⬜ |

## C. Business cases (notebooks 03-06)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **C1a** | At today's prices, the ad tier lifts subscribers from 32% to 47% | Two stacked bars (menu A, menu B) | `case1_today_menus` | One bar per menu; segments = share on ads / premium monthly / premium annual / none (plan colours, none in grey); revenue per 100 written above each bar | **Deck** (supporting case) | ⬜ |
| **C1b** | The ad tier wins 3 new subscribers for every 1 it pulls down | Waterfall | `case1_today_gain` | Menu A revenue → + acquired → − price lost (cannibalised) → + ads recovered → menu B revenue; head-counts in the labels | **Deck** (supporting case) | ⬜ |
| **C2a** | Today's annual discount pays; a deeper one could pay more | Stacked bars per discount + net line | `case2_annual_grid` | x = discount; bars = new subscribers (up), loyal payers' discount (down); net line; today's 16.6% bar highlighted | **Deck** (supporting case) | ⬜ |
| **C2b** | People who'd pay a few months still take the annual plan (survey bias) | Dot plot | `case2_people` | x = months a year; colour = choice at today's discount; break-even line at 12 × (1 − 16.6%) = 10 months | Appendix | ⬜ |
| **C3a** | Today's +\$0.50 for Hulu is far below what people would pay | Two small charts side by side (no double axis) | `case3_hulu_cascade` | x = Hulu upcharge. Left: people still willing (the cascade, a step line). Right: Hulu revenue per 100. Today's +\$0.50 and the best +\$7 marked on both | **Deck** (supporting case) | ⬜ |
| **C3b** | Each person's reservation price for Hulu: a few would pay a lot | Strip plot | `case3_reservation_prices` | One dot per respondent at their reservation price; today's +\$0.50 marked; the +\$9.50 ceiling shown | Appendix | ⬜ |
| **C4a** | The recommended line-up | Price card (table-like graphic) | `joint_top`, first row | 5 plans: price, share of respondents; plan colours | **Deck** | ⬜ |
| **C4e** | Offer Hulu on both tiers: +6% vs premium only | Two bars + plan-share strip under each | `hulu_placement` | Bar = revenue per 100 for each version, labelled; under it, the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4b** | Re-pricing the line-up adds 25% over today | Two bars + plan-share strip under each | `joint_vs_today` | Today's vs recommended revenue per 100, labelled; under each bar the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4c** | Each segment picks its own plan | Heatmap | `seg_x_plan` | Rows = segment, columns = plan, cell = share; labels in cells | Appendix | ⬜ |
| **C4d** | The ad price only matters if ads are worth almost double | Small table | `revenue_stress_test` | Ad revenue per hour (\$0 / 0.12 / 0.24 / 0.45) × case 1 gain at today's prices, recommended prices and revenue | Appendix | ⬜ |

## D. Can we trust it? (notebook 07)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **D-a** | The model predicts a hidden card within ~15 points | Scatter | `block_d(...)["d3_predictions"]` (not in the Excel yet) | x = actual rating, y = predicted; 45° line; lines at 50 | Appendix | ⬜ |
| **D-b** | With a stricter bar, prices fall: read ours as the top of the range | Dumbbell chart | `check_d5_threshold70` | One row per price; dot at bar 50 and at bar 70, joined | Appendix | ⬜ |
| **D-c** | Five checks, one verdict each | Trust table | `check_d1` … `check_d5` sheets | Check · result · ✅ / ⚠ | **Deck** (closing) | ⬜ |
