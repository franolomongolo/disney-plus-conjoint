# Discovery doc: Disney+ conjoint analysis

> **Status:** working draft (last updated 7 Dec 2026). The method is simplified and frozen. Numbers in this doc are the **n = 19 snapshot**; the final data (26 responses, 25 used) and the Q4 scenarios are in `outputs/summary.md` and notebooks 00-08.
> **Which numbers are current:** the latest run (7 Dec, **26 responses, 25 usable**) is in `outputs/summary.md` and `outputs/results.xlsx`, and the charts in `docs/figures/` are drawn from it. The result tables in §4-§7 below are still from the 6 Dec run (19 usable) and are refreshed with the final sample. **The recommended line-up did not change** between the two runs (ads \$11.99 · premium \$17.99 · annual −30% · Hulu +\$2 on both tiers); revenue per 100 is \$11,319 vs \$9,324 for today's line-up (+21%).
> **Code:** `src/conjoint/` (one module per step), one notebook per block in `notebooks/`, every assumed number in `config.toml`. `python scripts/run_all.py` writes all tables to `outputs/results.xlsx`.
> Plain-language version: [executive summary](executive-summary.md). Chart specs: [data visualization](data-visualization.md). Repo guide: [README](../README.md).

---

## 0. Decision log

| Date | Decision | Why |
|---|---|---|
| 6 Dec | Order of the story: **A** basic read → **B** segments → **C** business cases → **D** checks | First what customers value and who they are, then the pricing decisions built on both |
| 6 Dec | **Segments by top attribute** instead of k-means | With ~20 answers k-means only isolated 3 outliers. "You're in the price group because price drives most of your choice" is easier to explain and gives the same insight |
| 6 Dec | **Segments: planned move to k-means on importances, 3 groups** (value seekers, pure price, ad-averse); **open until the final sample** | The top-attribute rule puts 15 of 19 in one group. k-means with 3 groups on each person's four importances splits that group into two that make business sense (price + Hulu vs price only). Not built in the code yet: we confirm it when all responses are in |
| 6 Dec | **Each person's own price curve everywhere**, never one "points per dollar" for the whole range | A dollar costs 5 points between \$9.99 and \$13.99 but only 2 between \$17.99 and \$21.99. One slope gets every step wrong. The simulator already followed the curve; now WTP and the Hulu case do too. Bonus: no respondent is left out of WTP any more |
| 6 Dec | **Revenue formula built on the survey data and stress-tested** | Viewing hours and months come straight from the survey (no assumed 50% Disney+ share); the ad price per hour was corrected (4 ad minutes = 8 ads → \$0.24/hour); every variable is named in plain English. Rebuilt by hand: matches to the cent |
| 6 Dec | **Revenue only, in every case** (subscriptions + ads) | We have no cost data: not the cost per subscriber, not Hulu's content cost, not cannibalised Hulu subscribers. The \$2/month cost we had was our own guess |
| 6 Dec | **Hulu case = revenue from reservation prices** | Same reason: no Hulu cost or cannibalisation data |
| 6 Dec | **Only the full line-up (case 4) sets final prices; cases 1-3 are supporting cases** | One recommendation, from the one simulation where every plan competes. Cases 1-3 each look at one decision at today's prices: the ad tier (acquired vs cannibalised), the annual discount, the Hulu upcharge |
| 6 Dec | **Full line-up also tests where Hulu goes:** only with premium (4 plans) or with premium and with ads (5 plans, same upcharge) | The model can already score Hulu with ads (orthogonal design: every combination is predictable). What changes is the menu Disney sells, so we compare both menus. Tests the idea that Hulu-only-with-premium upsells people from the ad plan |
| 6 Dec | **Cases 1-3 run at today's Disney+ prices**; the sweeps by price level are dropped | Simpler and closer to the business question: is today's set-up right, one decision at a time? (ad tier at \$12.49 / \$21.49; today's 16.6% annual discount; today's +\$0.50 Hulu upcharge). All the price search happens once, in case 4 |
| 6 Dec | **Cases 1 and 2 run on today's full line-up** (5 plans at today's prices), not on cut-down menus | The cut-down menus (premium only; monthly vs annual with no ad plan) don't exist in the market and inflated the effects: with no cheap plan on the menu, the annual plan was the only way to pay less, so any discount looked strong. On today's line-up the ad plans and the discount compete with the plans Disney already sells |
| 6 Dec | **Today's prices from the team's EVC doc**, checked against press coverage of the Sept 2026 increase | Basic with ads \$12.49 · Premium \$21.49 · annual \$214.99/yr · Disney+ & Hulu \$12.99 / \$21.99. All inside the tested \$9.99-\$21.99 |
| 6 Dec | **Cases use the plan each person picks in the simulation, not the plan they have today** | Only 2 respondents are current subscribers with a plan the conjoint covers; D4 compares the two for them. The plan sets how they pay: annual = 12 months; monthly = the months they'd watch (survey). Cases 1 and 2 use today's full line-up for that reason |
| 6 Dec | **Simulated market share is the demand proxy** in every optimisation | The choice rule says who picks each plan; that share, through the revenue formula, gives revenue. Standard conjoint market simulation (Krishna, S5) |
| 6 Dec | **Executive summary = objectives, survey, model, analyses, next steps; no results** | The exec says what we do and why; results and calculation detail live here, charts in [data visualization](data-visualization.md) |
| 6 Dec | **Checks cut from 10 to 5** (dropped: good-price range, bootstrap, Hulu cost grid, tornado) | Keep only what the team can explain to the professor in one sentence each |
| 6 Dec | **Survey weaknesses explained in Block D, with a proposal for a stronger survey** | Most odd results (annual, stated intent) trace back to a low-stakes class survey |
| 6 Dec | Respondents whose rating barely moves with price (R04, R19) **count as valid** | They may simply not care about price. With the curve method their WTP is just "beyond what we tested" |
| 6 Dec | Fixed check D4: a subscriber on the bundle **with ads** can now "move to a cheaper plan" (Disney+ only with ads) | Before, that answer could never match |
| 7 Dec | **Data updated: 26 responses, 25 usable** | New export from the form. The 20 earlier answers are identical in it. The recommended line-up is unchanged (ads \$11.99 · premium \$17.99 · annual −30% · Hulu +\$2); the global fine-grid check still matches the local search (ads \$12.24 · premium \$17.99 · −27.5% · Hulu +\$2.25, \$11,848) |
| 7 Dec | **One team member's answer (R26) is kept** | It is a valid response and passes every quality rule. Sensitivity check: without it the recommended line-up is the same |
| 7 Dec | **Missing months or viewing hours → sample median** | One new respondent left the months question blank. The engine already fills a blank with the median of the usable sample, so the person still counts in the market share; now written down here |
| 7 Dec | **Hardening: frozen test data, invariant tests, no hand-typed numbers in charts** | The regression test runs on a frozen copy of the data (`tests/fixtures/`), so new responses never break it and a failure means the code changed the results. `tests/test_invariants.py` checks what must hold for any data (no timestamps or e-mails, 16 balanced cards, choice rule, revenue rebuilt by hand, case 1 decomposition, shares add to 1, search finds the max, constraints). Chart footnotes read the sample size from the data. `scripts/anonymize_export.py` turns a raw export into the analysis file |

---

## 1. Objectives

| # | Question | Hypothesis | Output |
|---|---|---|---|
| **A** | What do customers value? | Price matters most; ads and Hulu are worth a few dollars a month | Utilities, price curve, importance, WTP, demand curves, share with today's line-up |
| **B** | Who are our customers? | A price-driven majority plus smaller groups who pay to avoid ads or to get Hulu | Segment sizes, profiles and WTP |
| **C1** | In today's line-up, do the ad plans pay off? (supporting) | The ad plans **acquire** more than they **cannibalise** | Market share and revenue, today's line-up with vs without its ad plans; acquired vs cannibalised |
| **C2** | Is today's annual discount well set? (supporting) | An annual plan locks in on-and-off subscribers without giving too much away to loyal ones | Revenue of today's line-up at today's 16.6% vs every other discount; where the change comes from |
| **C3** | Is today's +\$0.50 Hulu upcharge right? (supporting) | Hulu is worth more than \$0.50 to many people | Reservation-price cascade: who pays each upcharge, and the revenue |
| **C4** | What is the best full line-up? (**the recommendation**) | Plans steal from each other, so prices must be set **together**; Hulu-only-with-premium upsells from the ad plan | Final line-up and prices vs today's; where Hulu goes; which segment picks which plan |
| **D** | Can we trust it? | | 5 checks covering the data, the model and the results, plus how to run a stronger survey |

---

## 2. Data

- **16 cards** rated **1-100**; **50 = would subscribe**. 26 responses on 7 Dec, 25 usable (R17 gave every card the same rating). The tables below are from the 6 Dec run (20 responses, 19 usable).
- **Attributes:**
  - Content: D+ only / D+ & Hulu
  - Ads: with / without
  - Commitment: monthly / 12-month
  - Price: \$9.99 / \$13.99 / \$17.99 / \$21.99
- **Base plan:** D+ only, with ads, monthly, \$21.99.
- **Orthogonal design.** The four attributes give 2 × 2 × 2 × 4 = 32 possible plans; each respondent rated 16 of them. The attributes vary independently of each other, so the regression separates the effect of each one, and the model can score **all 32 combinations** (and any price in between), including the ones nobody saw on a card. Hulu with ads, for example, was on 4 cards (one per price); the model scores it at every price, monthly or annual.
- **Balanced design.** Each price appears on 4 cards, always with the same mix of the other attributes (2 with Hulu, 2 without; 2 with ads, 2 without; 2 annual, 2 monthly). This is what lets us read the price effect like for like (§3).
- **Profile questions used:**
  - **months a year** they'd keep paying for a Disney+-like service, month to month ("months watching")
  - **weekly viewing hours** on the streaming service they watch the most (asked to everyone, including people without Disney+)
  - reaction to **+\$2**
  - student · kids under 13 · Disney+ status and current plan
- **Questions in the form with no answers in the export** (checked 6 Dec): months actually subscribed last year, weekly hours on Disney+/Hulu, other streaming services paid. The code falls back to the stated months and the most-watched-service hours. Worth checking that the form is saving them. **7 Dec:** the new export no longer has these columns (removed from the form), so the fallback is now permanent.
- **Who is dropped:** only respondents who rated fewer than 12 cards or gave every card the same rating.
- **Privacy:** the anonymised file (no timestamps) is in `data/`; the raw export stays out of git.

---

## 3. Method (one engine for everything)

### The model at a glance (slide candidate)

Same text as the [executive summary](executive-summary.md), §3. One engine answers every question. It has two outputs: **utility** (what each person would choose) and **revenue** (what Disney makes from those choices).

**Utility: what each person would choose.** One regression per person turns their 16 ratings into points for each feature and each price. Prices are read off each person's own price curve, because a dollar weighs more at low prices than at high ones.

$$
\text{Utility of a plan} = \text{baseline} + \text{Hulu points} \cdot \mathbb{1}[\text{Hulu}] + \text{no-ads points} \cdot \mathbb{1}[\text{no ads}] + \text{annual points} \cdot \mathbb{1}[\text{annual}] + \text{price points}(\text{plan price})
$$

$$
\text{Choice} =
\begin{cases}
\text{the plan with the highest utility} & \text{if that utility} \ge 50 \\
\text{no subscription} & \text{otherwise}
\end{cases}
$$

**Revenue: what Disney makes**

$$
\text{Yearly revenue from a person} =
\begin{cases}
\text{ad plan price} \times \text{months watching} \;+\; \text{ad revenue per month} \times \text{months watching} & \text{Ads monthly} \\[4pt]
\text{premium price} \times \text{months watching} & \text{Premium monthly} \\[4pt]
\text{premium price} \times (1 - \text{annual discount}) \times 12 & \text{Premium annual} \\[4pt]
(\text{premium price} + \text{Hulu upcharge}) \times \text{months watching} & \text{Disney+ \& Hulu} \\[4pt]
(\text{ad plan price} + \text{Hulu upcharge}) \times \text{months watching} \;+\; \text{ad revenue per month} \times \text{months watching} & \text{Disney+ \& Hulu with ads} \\[4pt]
0 & \text{no subscription}
\end{cases}
$$

$$
\text{Ad revenue per month} = \text{weekly viewing hours} \times 4.33 \;\text{weeks} \times \$0.24 \text{ per viewing hour}
$$

Months watching and viewing hours come from the survey. We add up every respondent and report revenue per 100 respondents.

**Optimisation.** The choice rule gives a **simulated market share**: the share of respondents who pick each plan, or none. We use it as our proxy for demand, and the revenue formula turns it into dollars. For every combination of prices: build the menu → simulate the market share (utility + choice rule) → apply the revenue formula → keep the prices that bring in the most. We try every combination on a grid (exhaustive search), because revenue jumps when people switch plans and linear programming can't handle that.

**Assumptions**
1. Each person picks at most one plan, and only subscribes if it scores 50 or more.
2. Prices stay within \$9.99-\$21.99, the range we tested.
3. The annual plan is paid for 12 months; monthly plans for the months they'd watch.
4. Ads earn \$0.24 per viewing hour (4 ad minutes per hour, 30-second ads, \$30 CPM), only on ad plans.
5. Hulu costs the same upcharge on both tiers.
6. **Revenue, not profit:** we have no cost data.

The steps below give the detail behind each piece.

### Step 1. One regression per respondent (Krishna, S5, slides 13-17)

$$
R_{ij} = a_i + \beta_{1i}\,\text{Hulu}_j + \beta_{2i}\,\text{NoAds}_j + \beta_{3i}\,\text{Annual}_j + \beta_{4i}\,P^{9.99}_j + \beta_{5i}\,P^{13.99}_j + \beta_{6i}\,P^{17.99}_j + \varepsilon_{ij}
$$

- $R_{ij}$ = rating of respondent $i$ for card $j$. Each feature is a 0/1 dummy; the base plan is all zeros.
- Each $\beta$ = **rating points** that feature adds for **that** person, holding everything else fixed.
- We run it per person, not pooled: averaging people with opposite tastes hides both (S5, slide 17).

### Step 2. The price curve, and points → dollars

**Person $i$'s price curve** $f_i(P)$ gives their price part-worths at the tested prices, joined by straight lines:

$$
f_i(\$9.99) = \beta_{4i}, \quad f_i(\$13.99) = \beta_{5i}, \quad f_i(\$17.99) = \beta_{6i}, \quad f_i(\$21.99) = 0
$$

$$
f_i(P) = (1-w)\,f_i(P_k) + w\,f_i(P_{k+1}), \qquad w = \frac{P - P_k}{P_{k+1} - P_k}, \qquad P_k \le P \le P_{k+1}
$$

**How the curve is read, like for like.** The design is balanced, so the regression's price part-worth equals a simple difference of averages (checked in the data):

$$
\beta_{4i} = \overline{R}_i(\text{4 cards at } \$9.99) - \overline{R}_i(\text{4 cards at } \$21.99)
$$

Both groups of 4 cards contain the same mix of Hulu, ads and commitment, so only price differs. The **average curve** in the deck weights every respondent equally.

**Preliminary average curve (n = 19)**

| Price step | Points lost per \$1 | 1 point is worth |
|---|---|---|
| \$9.99 → \$13.99 | 5.0 | \$0.20 |
| \$13.99 → \$17.99 | 3.1 | \$0.32 |
| \$17.99 → \$21.99 | 2.1 | \$0.47 |

A single slope (the class shortcut, $\lambda_i = \beta_{4i}/12$) would say 3.4 points per dollar everywhere. That is too low at cheap prices and too high at dear ones, so **we don't use it anywhere**.

**WTP for feature $k$, read off the curve.** Starting from $P_0$ = \$13.99 (`wtp_from` in `config.toml`), WTP is how far the price can rise before the rating drops by as many points as the feature adds:

$$
WTP_{ik} = \Delta P \quad \text{such that} \quad f_i(P_0) - f_i(P_0 + \Delta P) = \beta_{ik}
$$

- **If $\beta_{ik} < 0$:** WTP is negative. It's how far the price must **fall** to win those points back (for annual: the discount needed to commit).
- **We never go outside \$9.99-\$21.99**, so from \$13.99 WTP is capped at +\$8 / −\$4. People at the cap value the feature **at least** that much; we report their share (`wtp_*_beyond_range`). Medians stay valid while fewer than half are at the cap.
- **Everyone gets a WTP.** People with a flat price curve (R04, R19) simply end up at the cap.

**Attribute importance**

$$
I_{ik} = \frac{\text{range}_{ik}}{\sum_{m} \text{range}_{im}}
$$

$\text{range}_{ik}$ = gap between the best and worst level of attribute $k$ for person $i$ (for price, the spread of its 4 levels).

### Step 3. Predict the rating of any plan

$$
U_i(\text{plan}) = a_i + \beta_{1i}\,\text{Hulu} + \beta_{2i}\,\text{NoAds} + \beta_{3i}\,\text{Annual} + f_i(P)
$$

### Step 4. Choice rule and simulated market share

Each person picks the plan they'd rate highest; if even that one is below 50, they don't subscribe.

$$
\text{choice}_i =
\begin{cases}
\arg\max_{p \in \mathcal{L}} U_i(p) & \text{if } \max_{p \in \mathcal{L}} U_i(p) \ge 50 \\
\text{no subscription} & \text{otherwise}
\end{cases}
$$

where $\mathcal{L}$ is the line-up of plans on offer.

**Simulated market share.** Applying the choice rule to every respondent gives the share who pick each plan, and the share who pick none:

$$
\text{share}(p) = \frac{\#\{i : \text{choice}_i = p\}}{\text{respondents}}, \qquad p \in \mathcal{L} \cup \{\text{none}\}
$$

This is our **proxy for demand**: how many would buy each plan at those prices. The revenue formula (step 5) turns it into dollars.

### Step 5. Revenue (yearly, per respondent, so all cases add up)

**Built on what we asked in the survey**, plus one market number (what an ad viewing hour is worth):

$$
\text{Yearly revenue per person} = \text{monthly price of their plan} \times \text{months paid} \;+\; \text{ad revenue per month} \times \text{months watching} \times \mathbb{1}[\text{plan has ads}]
$$

Written plan by plan, in terms of the four prices we set:

$$
\text{Yearly revenue from a person} =
\begin{cases}
\text{ad plan price} \times \text{months watching} \;+\; \text{ad revenue per month} \times \text{months watching} & \text{Ads monthly} \\[4pt]
\text{premium price} \times \text{months watching} & \text{Premium monthly} \\[4pt]
\text{premium price} \times (1 - \text{annual discount}) \times 12 & \text{Premium annual} \\[4pt]
(\text{premium price} + \text{Hulu upcharge}) \times \text{months watching} & \text{Disney+ \& Hulu} \\[4pt]
(\text{ad plan price} + \text{Hulu upcharge}) \times \text{months watching} \;+\; \text{ad revenue per month} \times \text{months watching} & \text{Disney+ \& Hulu with ads} \\[4pt]
0 & \text{no subscription}
\end{cases}
$$

- **Monthly plans** pay for the months the person would actually watch.
- **The annual plan** pays 12 months at the discounted price, whatever the person would have watched: that is what locking in buys.
- **Hulu** adds its upcharge to the price of the plan it goes with.
- **Ads** add revenue only on plans with ads, and only in months the person watches.

$$
\text{Ad revenue per month} = \text{weekly viewing hours} \times 4.33 \;\text{weeks per month} \times \underbrace{\text{ad minutes per hour} \times \text{ads per minute} \times \frac{\text{CPM}}{1{,}000}}_{\text{ad revenue per viewing hour} \;=\; 4 \times 2 \times \$30 / 1{,}000 \;=\; \$0.24}
$$

$$
\text{Revenue per 100 respondents} = \frac{100}{\text{number of respondents}} \times \sum_{\text{respondents}} \text{yearly revenue per person}
$$

| Term | Where it comes from |
|---|---|
| **Monthly price of their plan** | The plan the person picks in the simulation (choice rule). Nothing picked → \$0 |
| **Months watching** | Survey: *"If you subscribed month to month, how many months a year would you keep paying?"* |
| **Months paid** | Monthly plan: the same as months watching. Annual plan: 12, because they're locked in even in months they don't watch |
| **Ad revenue per month** | Only on plans with ads, and only in months they watch |
| **Weekly viewing hours** | Survey: weekly hours on *the streaming service you watch the most*. Asked that way on purpose so it also covers people without Disney+; we take it as the hours they'd watch Disney+ if they subscribed. Answer bands → midpoints (e.g. "5-9 hours" → 7) |
| **Ad minutes per hour** | 4: Disney's stated ad load (assumption) |
| **Ads per minute** | 2 (30-second spots) |
| **CPM** | \$30 per 1,000 ad views (assumption, trade press) |

**Example: someone who streams 7 hours a week and would pay 4 months a year**

| Plan they pick | Yearly revenue |
|---|---|
| Ad plan at \$11.99 | \$11.99 × 4 + (7 × 4.33 × \$0.24 = \$7.27 of ads) × 4 = **\$77** |
| 30%-off annual plan at \$12.59/month (no ads) | \$12.59 × 12 = **\$151** |
| Nothing rated 50+ | **\$0** |

**No costs:** we have no data on them, so every case maximises revenue.

**Stress test of the formula (6 Dec):**

| Test | Result |
|---|---|
| **Units** | hours/week × weeks/month = hours/month; × \$ per hour = \$/month; × months = \$/year ✓ |
| **Rebuilt by hand** from the raw survey answers for the 4-plan line-up, person by person | \$11,963 per 100: matches the code to the cent ✓ |
| **Decomposition adds up** (case 1, today's line-up): won + price lost + ads recovered = total gain | \$4,433 − \$947 + \$273 = \$3,759 ✓ |
| **Edge cases** | "I don't watch any streaming service" → \$0 of ads ✓. Nobody used in the analysis answered 0 months (R17, who did, is excluded) ✓. Annual plan: pays 12 months, ads only while watching ✓. "30+ hours" → 35 (nobody picked it) |
| **Fixed: units error in the ad price** | We had counted "4 minutes of ads per hour" as 4 ads. It's 8 thirty-second ads → \$0.24 per hour, not \$0.12 |
| **Fixed: no made-up Disney+ share** | We had multiplied hours by an assumed 50% "share on Disney+". The survey question already asks for hours on the service they watch most, so the 50% is gone |
| **Sanity** | The median respondent would bring \$3.12 a month of ads if on an ad plan. The heaviest viewer (24.5 h/week) would bring \$25, but they are ad-averse and pick no ads |
| **Does the ad price change the answer?** | Not between \$0 and \$0.24 per hour: the ad plans still pay off and the recommended prices stay the same; only revenue moves (−8% at \$0). At almost double (\$0.45) the line-up shifts to a cheaper ad plan and a dearer no-ads plan (table below) |

| Ad revenue per viewing hour | \$0 (ads earn nothing) | \$0.12 (half) | **\$0.24 (base)** | \$0.45 (7.5 ad min/hour, Ampere 2025) |
|---|---|---|---|---|
| Case 1, today's line-up: gain from its ad plans, per 100 / year | +\$2,545 | +\$3,152 | **+\$3,759** | +\$4,821 |
| Full line-up: best prices (ads · no ads · annual · Hulu) | \$11.99 · \$17.99 · −30% · +\$2 | same | **same** | \$9.99 · \$20.99 · 0% · +\$1 |
| Full line-up: Hulu on both tiers? | yes | yes | **yes** | yes |
| Full line-up: revenue per 100 / year | \$11,642 | \$12,167 | **\$12,692** | \$14,464 |

### How the best prices are found

- **Exhaustive search:** try every price combination on a grid and keep the best. Cases 2 and 3 scan one lever at today's prices (discount in 2.5% steps, Hulu upcharge in \$0.50 steps); the full line-up uses \$1 steps.
- **Why not linear programming:** revenue jumps when people switch plans at a price threshold. It isn't a straight-line function, so LP or Solver would get stuck.
- The search is exact within the grid and takes seconds.

---

## 4. Block A: what do customers value? (basic conjoint, as taught in class)

| Output | What it answers | How |
|---|---|---|
| **Data quality** | Can we trust each person's answers? | $R^2$ of each individual regression (median 0.85); who was dropped and why |
| **Average utilities** | How many points does each level add? (S5, slides 14 and 16) | Mean and median of each $\beta$, and the share of people with $\beta > 0$ |
| **Price curve** | What is a rating point worth at each price? | Average of the individual curves, equal weights (§3, step 2). Chart A1 in [data visualization](data-visualization.md) |
| **Importance** | Which attribute drives the choice? (S5, slide 20) | Mean $I_{ik}$ per attribute |
| **WTP** | What is each feature worth in \$ per month? | Median $WTP_{ik}$ from \$13.99, plus the share beyond the tested prices |
| **Demand curves** | What share would subscribe to each plan at each price? | Share with $U_i \ge 50$ at every price, plan by plan |
| **Share with today's line-up** | What does today's line-up get? (S5, slides 49-50) | Choice rule on today's 5 plans at today's prices: Basic \$12.49 · Premium \$21.49 · annual \$17.92/month · Disney+ & Hulu \$12.99 / \$21.99 |

**Preliminary results (n = 19)**

| | Hulu | No ads | Annual | \$9.99 vs \$21.99 |
|---|---|---|---|---|
| Mean utility (points) | +11.2 | +15.0 | +0.5 | +40.8 |
| Share who like it | 84% | 89% | 32% | 100% |
| Median WTP from \$13.99 (\$/month) | \$2.82 | \$6.31 | −\$0.26 | |
| Share beyond the tested prices | 32% | 42% | 16% | |

- **Price drives half of the decision.** Importance: price 50%, Hulu 21%, ads 20%, commitment 10%.
- **No ads is worth more than Hulu in dollars** (\$6.31 vs \$2.82), although both add a similar number of points. Above \$13.99 points are cheap (1 point ≈ \$0.32-0.47), no ads adds a few more points, and 42% of people value it beyond +\$8.
- **Commitment barely matters**: the median person needs only a \$0.26 discount to lock in for 12 months. That is the survey bias of §7, not a real preference.
- **Demand falls fast with price**: Disney+ only with ads goes from 53% subscribing at \$9.99 to 16% at \$13.99.
- **Today's line-up** gets 68% of respondents to subscribe, \$10,163 per 100 a year. The Hulu bundle with ads at \$12.99 (only \$0.50 over Basic) takes 37%; the annual plan 16%, Basic 11%, the bundle without ads 5%; nobody picks Premium monthly at \$21.49.

---

## 5. Block B: who are our customers? (segments)

**Rule.** Each respondent joins the group of the attribute that drives most of their choice:

$$
\text{segment}_i = \arg\max_k \; I_{ik} \qquad k \in \{\text{Price},\ \text{Ads},\ \text{Hulu},\ \text{Commitment}\}
$$

- **Commitment** can drive a choice either way, so that group is split into "annual lovers" and "annual haters".
- **Then one pooled regression per segment:** all its members' ratings go into one regression (S5, slides 29-30 and 57), which gives the segment's utilities, WTP (same curve method) and importances.

**Why not k-means (first try).** We tried it (k = 2-4, chosen by silhouette). The best silhouette is at k = 2, which only separates the three people who don't care about price from everyone else.

### Planned approach (open: to confirm with the final sample)

**k-means on the importance matrix** (19 people × 4 importances: price, ads, Hulu, commitment; raw shares, not standardised), **with 3 groups**. It is the standard conjoint segmentation (cluster people on what drives their choice), and with 3 groups it splits the big price group in two:

| Group | n | Price | Ads | Hulu | Commitment | Who |
|---|---|---|---|---|---|---|
| **Value seekers** (price, but Hulu matters too) | 9 | 44% | 17% | **31%** | 8% | R01, R05, R07, R09, R10, R13, R16, R18, R20 |
| **Pure price** | 7 | **70%** | 12% | 12% | 6% | R02, R03, R06, R08, R11, R12, R14 |
| **Ad-averse** (price matters little) | 3 | 21% | **50%** | 8% | 21% | R04, R15, R19 |

*Average importance in each group (k-means run by hand on 6 Dec, not yet in the code).*

- **Watch-outs:** the structure is weak (silhouette 0.29 at k = 3 vs 0.45 at k = 2), and standardising the importances moves a few people. With 19 respondents the groups may reshuffle as responses come in.
- **When the final data is in:** rerun k = 2-5, keep 3 groups if they still make business sense, then the same outputs as today (pooled regression per group, profile, group × case, group × plan in the recommended line-up).

**What the code does today** (until the final sample) is the top-attribute rule above:

**Preliminary results**

| Segment | n | Who | What stands out |
|---|---|---|---|
| **Price-first** | 15 | Most of the sample | Price 65% of the decision; WTP no ads \$3.12, Hulu \$3.27 |
| **Ad-averse** | 2 | R15, R19 | Would pay more than \$8 extra to avoid ads; price matters little |
| **Hulu fans** | 1 | R13 | Would pay more than \$8 extra for Hulu |
| **Annual lovers** | 1 | R04 | The only person who strongly prefers the 12-month plan |

**Read:** the market is **price-driven**, with a small tail willing to pay a lot for no ads (and single cases for Hulu and annual). Groups of 1-2 people are examples, not segments; with more responses they may grow into real ones.

Segment × business case and segment × plan come with the business cases (§6).

---

## 6. Block C: business cases (all revenue)

| Case | What we offer | What we look at | Output |
|---|---|---|---|
| **1. Ad tier** (supporting) | Today's line-up without its two ad plans vs today's full line-up | Today's prices | Market share and revenue of each menu; acquired vs cannibalised |
| **2. Annual** (supporting) | Today's full line-up, annual plan at \$21.49 × (1 − $d$) | Today's 16.6% vs every discount from 0% to 40% | Is today's discount well set? Where the change comes from |
| **3. Hulu** (supporting) | Disney+ at \$12.49 vs Disney+ & Hulu at \$12.49 + $x$ | Today's +\$0.50 vs every upcharge up to the \$21.99 ceiling | Reservation-price cascade: who pays, revenue |
| **4. Full line-up** | Ads monthly · premium monthly · premium annual · bundle monthly · (bundle with ads) | All four prices + Hulu placement at once (2 × 2,732 combinations) | **The recommendation**, compared with today's line-up |

Every case is the same loop with a different menu: simulated market share → revenue formula (→ exhaustive search, where there is something to search).

**Cases 1-3 use today's prices** (Disney+ US price list after the Sept 2026 increase: Basic with ads \$12.49, Premium \$21.49, annual \$214.99 a year = \$17.92 a month, Disney+ & Hulu \$12.99 with ads / \$21.99 without). Each looks at one decision with everything else as Disney sells it today. **Only case 4 sets final prices**: it moves every price at once.

**Which plan vs how long.** The conjoint says which plan each person would pick (or none), and the plan sets how they pay: **annual = 12 months; monthly = the months they'd keep it** ("months watching", from the survey). Without months, someone who'd pay 3 months a year would count the same as someone who'd pay 12, and the annual plan's lock-in would be worth nothing. We use the plan each person picks in the simulation, not the plan they have today: only 2 respondents are current subscribers with a plan the conjoint covers (D4 compares the two for them).

### Case 1 (supporting). Ad plans in today's line-up: acquired vs cannibalised

We simulate today's line-up at today's prices with and without its two ad plans, everything else as Disney sells it today:

| Plan | Today's price | Menu A (no ad plans) | Menu B (today's line-up) |
|---|---|---|---|
| Basic, with ads | \$12.49 | | ✓ |
| Disney+ & Hulu, with ads | \$12.99 | | ✓ |
| Premium monthly | \$21.49 | ✓ | ✓ |
| Premium annual | \$214.99 a year = \$17.92 a month | ✓ | ✓ |
| Disney+ & Hulu, no ads | \$21.99 | ✓ | ✓ |

**Each person gets the plan the conjoint picks, paid the way that plan is paid:** the annual plan pays 12 months at \$17.92; monthly plans pay the months they'd keep it (survey); ads earn only on the ad plans, in the months they watch.

Each person falls into one group:

| In menu A | In menu B | Group |
|---|---|---|
| none | an ad plan | **acquired** (new subscriber) |
| a plan without ads | an ad plan | **cannibalised** (moves down to ads) |
| a plan without ads | the same plan | stays |

$$
\Delta\text{Revenue} = \underbrace{\text{acquired's revenue}}_{\text{won}} \;+\; \underbrace{\text{cannibalised} \times \big(\text{what they pay on the ad plan} - \text{what they paid before}\big)}_{\text{price lost}} \;+\; \underbrace{\text{cannibalised's ad revenue}}_{\text{ads recovered}}
$$

**Preliminary result** (`case1_today_menus`, `case1_today_gain`)

| | Subscribe | Basic with ads | D+ & Hulu with ads | Premium annual | D+ & Hulu no ads | None | Revenue per 100 / year |
|---|---|---|---|---|---|---|---|
| Menu A: no ad plans | 42% | | | 16% | 26% | 58% | \$6,405 |
| Menu B: today's line-up | 68% | 11% | 37% | 16% | 5% | 32% | **\$10,163 (+59%)** |

- **Acquired: 5** (R03, R10, R20 on Disney+ & Hulu with ads; R06, R11 on Basic with ads; all price-first): +\$4,433
- **Cannibalised: 4**, all from Disney+ & Hulu without ads to the same bundle with ads (R05, R08, R13, R18): −\$947 of price, +\$273 back in ads. Nobody leaves premium or the annual plan.
- **Stay: 4** (R04, R15, R19 on the annual plan; R07 on the bundle without ads)
- **Read:** in today's line-up the ad plans add \$3,759 per 100 a year (+59%). The cannibalisation is real but small, and it all comes from the \$12.99 bundle with ads sitting only \$0.50 above Basic: the four who move would rather have Hulu with ads at \$12.99 than without ads at \$21.99.

### Case 2 (supporting). Annual plan: is today's discount well set?

**What we test: the price of the annual plan, nothing else.** Each discount is a candidate annual price, \$21.49 × (1 − discount). Lowering it does three things at once: people who'd pay for premium anyway pay less (lose); people who'd quit a monthly plan after a few months pay 12 (gain); people who wouldn't pay \$21.49 come in (gain).

**Menu: today's full line-up at today's prices; only the annual price moves.** We try every discount from 0% to 40% (2.5% steps) plus today's 16.6% (\$214.99 a year = \$17.92 a month). 40% puts the annual plan at \$12.89, next to the ad plan; below \$9.99 (the lowest tested price) the model can't go. Revenue is compared with the same line-up with no annual plan.

> Why not a cut-down menu (premium monthly vs annual only)? We tried it first. With no cheap plan on the menu, the annual plan is the only way to pay less than \$21.49, so every discount wins new people and the "best" discount runs to the edge of the grid. That menu doesn't exist; today's line-up does.

**Preliminary result** (`case2_annual_grid`; selected rows)

| Discount | Annual price / month | Take the annual (of 19) | Revenue per 100 / year | vs no annual plan | From new subscribers | From switchers |
|---|---|---|---|---|---|---|
| 0% | \$21.49 | 2 | **\$10,871** | +\$1,357 | +\$1,357 | \$0 |
| 12.5% | \$18.80 | 3 | \$10,330 | +\$816 | +\$1,187 | −\$371 |
| **16.6% (today)** | **\$17.92** | **3** | **\$10,163** | **+\$649** | +\$1,132 | −\$483 |
| 25% | \$16.12 | 4 | \$10,840 | +\$1,326 | +\$2,036 | −\$710 |
| 30% | \$15.04 | 4 | \$10,568 | +\$1,053 | +\$1,900 | −\$846 |
| 40% (deepest tested) | \$12.89 | 5 | \$9,984 | +\$470 | +\$1,628 | −\$1,158 |

- **The discount barely moves revenue:** \$9,923-\$10,871 per 100 a year at any discount, ±5% around today's. Only 2-5 people take the annual plan: the price-first viewers are already on the \$12.99 Disney+ & Hulu with ads.
- **Today's 16.6% takers:** R04 (an "annual lover" who'd watch 3 months: pays 12), R15 and R19 (12-month payers who now get the discount).
- **Today's discount is on a low step:** 0% (same price, the lock-in alone) or 25% both earn about \$700 more, but the differences are one or two people each. Read it as "the annual discount is not a revenue lever in today's line-up", not as a number to set. The discount we recommend comes from case 4, where every price moves.

### Case 3 (supporting). Hulu: is today's +\$0.50 the right upcharge? (reservation-price cascade)

A person pays $+x$ for Hulu if Hulu adds at least as many points as they lose going from \$12.49 to \$12.49 + $x$ on their own price curve (their **reservation price**). Equivalently, they rate Disney+ & Hulu at \$12.49 + $x$ at least as high as Disney+ alone at \$12.49. As $x$ rises, people drop out one by one: the **cascade**.

$$
\text{Hulu revenue per month} = \text{Hulu upcharge} \times \text{people for whom}\;\big(\text{Hulu points} \ge \text{points lost going from } \$12.49 \text{ to } \$12.49 + \text{upcharge}\big)
$$

Simplified on purpose: no 50 bar and no months, just who would pay the extra each month.

**Each person's reservation price** (`case3_reservation_prices`): the most they'd pay for Hulu on top of \$12.49, to the cent. Today 3 of 19 would pay the full +\$9.50 we can test (R13, R18, R20), 2 more \$7.45-8.50 (R07, R10), and 3 would pay nothing (R01, R16, R19). The cascade below is this list sorted.

**Why on the ad plan:** from \$12.49 there is room to test up to +\$9.50 before the \$21.99 ceiling (the top tested price). From Premium at \$21.49 only today's +\$0.50 fits, so there we can only check who pays it: **16 of 19**.

**Preliminary result** (`case3_hulu_cascade`; selected rows)

| Hulu upcharge | Bundle price | Would pay it (of 19) | Hulu revenue per 100 / month |
|---|---|---|---|
| **+\$0.50 (today)** | **\$12.99** | **14** | **\$37** |
| +\$1.50 | \$13.99 | 12 | \$95 |
| +\$3.00 | \$15.49 | 8 | \$126 |
| +\$4.50 | \$16.99 | 6 | \$142 |
| **+\$7.00 (best)** | **\$19.49** | **5** | **\$184** |
| +\$9.50 | \$21.99 | 3 | \$150 |

- **Today's +\$0.50 leaves money on the table if Hulu is sold on its own:** 14 of 19 would pay it, and at +\$1.50 12 still would, for 2.5× the Hulu revenue.
- **The revenue-maximising upcharge is +\$7 (bundle at \$19.49)**, paid by the 5 Hulu lovers. Beyond +\$3 the cascade flattens: the people left value Hulu a lot, so charging them more costs few sign-ups.
- **But this ignores the rest of the menu.** A cheap Hulu bundle also pulls people into subscribing at all (in today's line-up the \$12.99 bundle with ads is the most chosen plan, §4). Case 4 weighs both.

**Revenue, not profit**: we have no data on what Hulu costs Disney or on standalone Hulu subscribers the bundle would cannibalise.

### Case 4. Full line-up: all prices at once

$$
\max_{P_{\text{ads}},\,P_{\text{prem}},\,d,\,x,\;\text{Hulu placement}} \; \text{Revenue per 100}
\quad \text{s.t.} \quad
P_{\text{prem}} > P_{\text{ads}}, \quad
P_{\text{prem}}(1-d) \ge \$9.99, \quad
P_{\text{prem}} + x \le \$21.99
$$

**The menu, built from the four prices:**

| Plan | Monthly price | Hulu | No ads | Annual |
|---|---|---|---|---|
| Ads monthly | ad plan price | | | |
| Premium monthly | premium price | | ✓ | |
| Premium annual | premium price × (1 − annual discount) | | ✓ | ✓ |
| Disney+ & Hulu | premium price + Hulu upcharge | ✓ | ✓ | |
| Disney+ & Hulu with ads (if Hulu goes on both tiers) | ad plan price + Hulu upcharge | ✓ | | |

**How it runs:**
1. **Grid:**
   - $P_{\text{ads}}$ and $P_{\text{prem}}$: \$9.99-\$21.99 in \$1 steps
   - $d$: 0-40% in 5% steps
   - $x$: from \$0 in \$1 steps
   - Hulu placement: **only with premium** (4 plans) or **with premium and with ads** (5 plans; the Hulu-with-ads bundle costs $P_{\text{ads}} + x$, same upcharge)
   - after the constraints, **2,732 combinations per placement, 5,464 in all**
2. **Simulate each combination:** each respondent sees the plans and picks with the choice rule (simulated market share); the revenue formula turns those choices into yearly revenue.
3. **Keep the best.**
4. **Benchmark: today's line-up** in the same 5-plan menu (ads \$12.49 · premium \$21.49 · annual 16.6% off · Hulu +\$0.50 on both tiers). The gap is what re-pricing everything together would add.

**Why we compare two menus:** the model scores Hulu with ads like any other combination (orthogonal design, §2). The open question is not what people think of it but **whether Disney should sell it**: a menu decision. So we run the search once with Hulu only on premium and once with Hulu on both tiers, and compare.

**Where should Hulu go?** (`hulu_placement` sheet)

| Version | Ads | No ads | Annual | Hulu | Revenue per 100 / year | Subscribe |
|---|---|---|---|---|---|---|
| Hulu only with premium (4 plans) | \$11.99 | \$18.99 | −25% | +\$1 | \$11,963 | 74% |
| **Hulu with premium and with ads (5 plans)** | \$11.99 | \$17.99 | −30% | +\$2 | **\$12,692 (+6%)** | 79% |

Hulu only with premium does **not** upsell enough people from the ad plan: a \$13.99 Hulu-with-ads bundle wins more price-first viewers than it loses from premium.

**Preliminary result (recommended line-up).**

| Plan | Price | Share of respondents |
|---|---|---|
| Ads monthly | \$11.99 | 11% |
| Bundle with ads | +\$2 → \$13.99 | 11% |
| Premium monthly | \$17.99 | 0% |
| Premium annual | −30% → \$12.59/month | 42% |
| Bundle monthly (no ads) | +\$2 → \$19.99 | 16% |
| No subscription | | 21% |

- **Recommended vs today** (`joint_vs_today`): **\$12,692** per 100 respondents a year, vs **\$10,163** with today's line-up: **+25%**, and 79% subscribe vs 68%.

| | Ads | Premium | Annual | Hulu upcharge | Revenue per 100 / year | Subscribe |
|---|---|---|---|---|---|---|
| Today's line-up | \$12.49 | \$21.49 | −16.6% (\$17.92) | +\$0.50 | \$10,163 | 68% |
| **Recommended** | **\$11.99** | **\$17.99** | **−30% (\$12.59)** | **+\$2** | **\$12,692 (+25%)** | **79%** |

- **Where the gain comes from:** a much cheaper annual plan (42% take it vs 16% today) and a dearer Hulu upcharge (+\$2 vs +\$0.50). The bundle with ads falls from 37% to 11%: today it is so close to Basic that it soaks up most viewers at almost Basic's price.
- **The premium monthly plan is an anchor:** nobody buys it, and it makes the annual plan and the bundles look cheap.
- **Hulu goes in cheap (+\$2):** in the full line-up its job is to win subscribers on both tiers, not to be sold on its own.

**Is the optimum robust?** (`joint_near_optimal`, `joint_finer_grid`; charts C4f, C4g)
- With 19 people revenue moves in steps (it jumps each time one person changes plan), so there is no smooth hill and no "continuous" maximum to prove. We check how much revenue we lose around the optimum and whether a finer grid moves it.
- **Ads price and the Hulu upcharge matter most:** the \$11.99 ad column and the +\$2 Hulu row are a ridge in the heatmaps. **Premium and the annual discount can move with little loss.**
- **Finer grid** (\$0.25 and 2.5% steps, ±\$2 and ±10 points around the optimum): best line-up ads \$12.24 · premium \$17.74 · annual −25% · Hulu +\$2.25 → \$13,426 per 100 a year (+6% over the \$1 grid, from trying more prices on the same people). Same picture, prices within 25 cents.
- **Global check on the finer grid** (`scripts/check_global_optimum.py`): all 550,224 line-ups on the \$0.25 / 2.5% grid, both Hulu placements, every price \$9.99-\$21.99. The best one is the same as the local search's (\$12.24 · \$17.74 · −25% · +\$2.25, \$13,426): **the optimum is global** on that grid, not a local peak.
- **Line-ups within 5% of the best on the finer grid:** ads \$9.99-\$12.24, premium \$16.24-\$19.74, annual 20-37.5% off, Hulu +\$1.75-\$4. Read the recommendation as a zone (ads about \$12, premium \$17-18, annual 25-30% off, Hulu about +\$2), not to the cent.

**Which segment picks which plan:**
- the Hulu fan takes the bundle without ads
- the annual lover and both ad-averse take the annual plan
- the price-first spread across annual (33%), ads (13%), bundle with ads (13%), bundle without ads (13%) and none (27%)

---

## 7. Block D: can we trust it? (5 checks)

| Question | Check | What it does | Preliminary result |
|---|---|---|---|
| **Is the data good?** | **D1. Price sanity** | All else equal, does each person's rating fall at every price step? | 68% at every step; **100%** prefer \$9.99 to \$21.99. Flagged: R02, R04, R12, R14, R16, R19 (bumps in the middle; R16 fits worst, $R^2$ = 0.2). Kept and flagged: in a real study we'd review or drop them |
| | **D2. Annual consistency** | Do people who'd pay only 1-3 months still take the 12-month plan? (at today's 16.6% off) | 2 of 5 do (R04, R18), and at deeper discounts more join (R05 at 2 months, R03 at 4) → case 2 and the annual share in the line-up are a best case |
| **Does the model predict?** | **D3. Holdout card** | Training / test: fit on 15 cards, predict the 16th, for every card and person | Average error 14.5 points vs 23.2 for a naive guess (the person's average); 82% on the right side of 50 |
| | **D4. Current subscribers** | At today's prices, do they get the plan they have? If their price rose \$2, does the model predict what they said? | Only 2 subscribers covered (R01, R02, both on Disney+ & Hulu with ads at \$12.99). Plan today: 0 of 2 (the model says neither would subscribe at today's prices). +\$2 reaction: 1 of 2 right. Direction right: those who'd keep their plan care least about price (price importance 25% vs 68% for those who'd downgrade) |
| **Do the results hold?** | **D5. Threshold 70** | Raise the "would subscribe" bar from 50 to 70 (people overstate intent) and rerun the cases | Prices drop: line-up premium \$17.99 → \$15.99, ads \$11.99 → \$10.99, revenue −32%. **Read our prices as the top of the range** |

$$
\text{MAE} = \frac{1}{\#\text{predictions}} \sum_{i,j} \big|\hat{R}_{ij} - R_{ij}\big|
\qquad\qquad
\text{Hit rate} = \frac{1}{n}\sum_{i} \mathbb{1}[\hat{y}_i = y_i]
$$

**D4 prediction** for a subscriber on plan $p$:
- **keep** if $U_i(p, P^{\text{now}}_p + 2) \ge 50$ and it beats the next plan down
- **cheaper plan** if the next plan down at today's price scores higher and at least 50 (drop "no ads" first, then Hulu)
- **cancel** if both are below 50

**Dropped on 6 Dec** (simplicity): good-price range, bootstrap, Hulu cost grid, tornado of cost assumptions.

### The survey explains most of what looks off

It was a class survey: low stakes, answered quickly, no consequence for a careless answer. Two biases follow:

- **Annual commitment underweighted (D2).** The annual cards showed "\$X/mo, 12-month plan", not the total ($12X$ up front). Median utility of annual is −1 point; people who'd pay 2-5 months take a 12-month plan for \$2.70 off. We keep the conjoint as it is (no ad-hoc corrections) and present annual results as a **best case**.
- **Stated intent (D5).** A 50 on a card costs nothing; paying every month does. With a stricter bar, prices fall.

### How we'd run a stronger survey next time

| Fix | What it solves |
|---|---|
| Price the annual plan as the real commitment ("\$183 charged today", with the monthly equivalent) | Annual bias (D2) |
| **Incentive-aligned conjoint**: raffle a year of the plan each respondent picks | Careless answers, stated-intent bias (D5) |
| **Choice-based conjoint**: 3 plans + "none of these" per screen, instead of 1-100 ratings | Closer to the real decision; no arbitrary 50-point threshold |
| Ask about **behaviour**: "months you actually paid last year", and check the answers are saved | Optimistic months; three questions came back empty here |
| Attention check, minimum completion time, one card shown twice (retest) | Respondents flagged in D1 |
| Bigger sample beyond Ross students | Price-sensitive sample; segments of 1-2 people |
| Gold standard: a live **A/B price test** on the sign-up page | Everything a survey can't capture |

---

## 8. Assumptions

**Numbers not from the survey**

| What | | Value for now | Source |
|---|---|---|---|
| Objective | | **Revenue** (subscriptions + ads), no costs | No cost data |
| Ad minutes per hour | | 4 | Disney's stated ad load at launch (Ampere estimates ~7.5 in 2025: stress-tested) |
| CPM (\$ per 1,000 ad views) | | \$30 | Trade press (\$50-60 at launch, lower since) |
| → Ad revenue per viewing hour | | \$0.24 = 4 min × 2 thirty-second ads × \$30 / 1,000 | Derived |
| Starting price for WTP | $P_0$ | \$13.99 | Middle of the tested range (WTP only; the cases start from today's prices) |
| Hulu with ads, if offered | | ad plan price + the same Hulu upcharge as premium | Our choice: one Hulu price rule, easy to explain |
| Today's prices (status quo, cases 1-3, D4) | $P^{\text{now}}$ | Basic with ads \$12.49 · Premium \$21.49 · annual \$214.99/yr (\$17.92/month, 16.6% off) · Disney+ & Hulu \$12.99 / \$21.99 (+\$0.50) | Disney+ US price list after the Sept 2026 increase (team EVC doc; checked against press coverage) |
| "Would subscribe" bar | | 50 (70 as a check) | Survey design |

**Survey biases we take as given (and report):** the annual plan was shown as a monthly price, and stated intent overstates real sign-ups (§7).

---

## 9. Watch-outs

- **Sample** = mostly Ross students, so price-sensitive. Report **%** and **per 100 respondents**, not \$ millions.
- **Months and viewing hours are self-reported**, so optimistic. Viewing hours are for the service they watch most, which may be Netflix rather than Disney+. That only affects ad revenue, and the stress test shows the prices hold unless ad revenue nearly doubles.
- **Small n**: single respondents move results (R13 is the Hulu fan, R04 part of the annual gain).
- **WTP is capped at the tested prices**: for features many people love (no ads, Hulu), the median is a floor, not the full value.
- **Revenue is not profit**: a plan that wins revenue could still lose money if its costs are high (Krishna, S5, slide 52).

## 10. Next steps

1. **More responses**, then rerun everything (`scripts/run_all.py` and `scripts/execute_notebooks.py`).
2. **Segments (Block B), open:** with the final sample, run k-means on the importances with 3 groups (value seekers, pure price, ad-averse; §5) and move the code to it if the groups hold.
3. **Charts:** build the ones in [data visualization](data-visualization.md) (the price curve is done).
4. **Check why three form questions come back empty** (§2).
