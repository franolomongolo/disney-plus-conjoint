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
| **B1** | Most of the market is price-first | Scatter | `seg_members`: imp_Price, imp_Ads (+ segment) | One dot per respondent; x = price importance, y = ads importance; colour = segment | **Deck** | ⬜ |
| **B2** | Who each segment is and what it would pay for | Segment cards (one tile per segment) | `seg_profile` + `seg_partworths` | Size, profile (months, hours, student, kids), top attribute, WTP no ads / Hulu | Appendix | ⬜ |

## C. Business cases (notebooks 03-06)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **C1a** | The ad tier pays off at \$11.49 + \$16.49 | Heatmap | `case1_ads_grid`: p_ads, p_premium, revenue_both | x = ad price, y = premium price, colour = revenue (one-hue scale); best cell outlined | Appendix | ⬜ |
| **C1b** | New subscribers far outweigh downgraders | Waterfall | `case1_ads_grid`, best row | Premium only (same price) → + won (acquisition) → − price lost → + ads recovered → ads + premium | **Deck** | ⬜ |
| **C2a** | *Takeaway once run:* how the best annual discount moves with the premium price | Two small charts side by side (no double axis) | `case2_annual_by_price` (sheet to build with the scripts) | x = premium price. Left: best discount. Right: revenue gain per 100 at that discount. Line at the recommended premium price | **Deck** (one slide: supporting case) | ⬜ |
| **C2c** | At one price, new subscribers drive the annual gain | Stacked bars per discount + net line | `case2_annual_grid` (at \$17.99) | x = discount; bars = new subscribers, switchers gaining (up), switchers losing (down); net line | Appendix | ⬜ |
| **C2b** | People who'd pay a few months still take the annual plan (survey bias) | Dot plot | `case2_people` | x = months a year; colour = choice at the best discount; break-even line at 12 × (1 − discount) | Appendix | ⬜ |
| **C3a** | *Takeaway once run:* how the Hulu upcharge people accept moves with the Disney+ price | Two small charts side by side (no double axis) | `case3_hulu_by_price` (sheet to build with the scripts) | x = Disney+ price. Left: best upcharge, with the room left under \$21.99 drawn as a dashed cap. Right: % willing at that upcharge | **Deck** (one slide: supporting case) | ⬜ |
| **C3c** | At one price: a few would pay a lot, most only a little | Two small charts side by side (no double axis) | `case3_hulu_revenue` (at \$13.99) | Left: % willing vs upcharge. Right: revenue vs upcharge | Appendix | ⬜ |
| **C3b** | A third of people value Hulu beyond what we tested | Strip plot | `respondents`: wtp_hulu, wtp_hulu_beyond_range | One dot per respondent; chosen upcharge marked; cap at +\$8 shown | Appendix | ⬜ |
| **C4a** | The recommended line-up | Price card (table-like graphic) | `joint_top`, first row | 5 plans: price, share of respondents; plan colours | **Deck** | ⬜ |
| **C4e** | Offer Hulu on both tiers: +6% vs premium only | Two bars + plan-share strip under each | `hulu_placement` | Bar = revenue per 100 for each version, labelled; under it, the plan shares as one stacked strip | **Deck** | ⬜ |
| **C4b** | Pricing the plans together adds 24% | Two bars | `joint_vs_one_by_one` | One-by-one vs joint revenue per 100, labelled | **Deck** | ⬜ |
| **C4c** | Each segment picks its own plan | Heatmap | `seg_x_plan` | Rows = segment, columns = plan, cell = share; labels in cells | Appendix | ⬜ |
| **C4d** | The ad price only matters if ads are worth almost double | Small table | `revenue_stress_test` | Ad revenue per hour (\$0 / 0.12 / 0.24 / 0.45) × recommended prices and revenue | Appendix | ⬜ |

## D. Can we trust it? (notebook 07)

| ID | Takeaway (title) | Chart | Data | Encoding | Use | Status |
|---|---|---|---|---|---|---|
| **D-a** | The model predicts a hidden card within ~15 points | Scatter | `block_d(...)["d3_predictions"]` (not in the Excel yet) | x = actual rating, y = predicted; 45° line; lines at 50 | Appendix | ⬜ |
| **D-b** | With a stricter bar, prices fall: read ours as the top of the range | Dumbbell chart | `check_d5_threshold70` | One row per price; dot at bar 50 and at bar 70, joined | Appendix | ⬜ |
| **D-c** | Five checks, one verdict each | Trust table | `check_d1` … `check_d5` sheets | Check · result · ✅ / ⚠ | **Deck** (closing) | ⬜ |
