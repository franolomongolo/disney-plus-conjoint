# Discovery doc: Disney+ conjoint analysis

> **Status:** draft for the team (last updated 6 Dec 2026). The method is set and the script is ready; we only need the final responses and the assumption numbers (§8).
> **Code:** the analysis lives in `src/conjoint/` (one module per step) with one notebook per block in `notebooks/`. `python scripts/run_all.py` runs every step below and writes all results as tables to `outputs/results.xlsx` (one sheet per analysis, explained in the README sheet). Every assumed number is in `config.toml`. Repo guide: [`README.md`](../README.md).

---

## Executive summary (read this first)

**What we did.** Each respondent rated 16 Disney+ plans from 1 to 100 ("how likely would you subscribe?"). Every plan mixes 4 features: **Content** (Disney+ only or with Hulu), **Ads** (with or without), **Commitment** (month to month or 12-month), and **Price** (\$9.99 to \$21.99).

**What we get from it.** From each person's own ratings we learn how much they value each feature, in **dollars per month**. That lets us "show" them any line-up of plans and prices, even ones that weren't in the survey, and predict what they'd buy.

**The one rule behind everything.** Each person picks the plan they'd rate highest. If even that plan scores below **50**, they don't subscribe.

**The one formula behind everything.** For every line-up we test, we add up what Disney earns in a year:

$$
\text{Yearly profit} = \sum_{\text{people}} \big(\text{price} + \text{ad revenue} - \text{cost}\big) \times \text{months they pay}
$$

The best line-up is the one with the highest yearly profit. We report it **per 100 respondents**, so the business cases can be compared and added up.

The analysis has **4 blocks**: A tells us what customers value, B tells us who our customers are (segments), C turns that into pricing decisions and shows which segment drives each one, and D checks whether we can trust it.

### Block A. What do customers value? (basic conjoint, as taught in class)

| | Question | What we show |
|---|---|---|
| **A1. Utilities** | How many rating points does each feature add? (no ads, Hulu, annual, each price) | Average and median per feature, and the % of people who like it |
| **A2. Importance** | Which attribute drives the choice most: price, ads, Hulu or commitment? | % of the decision each attribute explains |
| **A3. Willingness to pay** | How many dollars a month is each feature worth? | Median WTP for no ads, Hulu and annual |
| **A4. Demand** | At each price, what % would subscribe to each plan? | Demand curve per plan |
| **A5. Today's market** | What share do Disney's current plans get at today's prices? | Share per plan (and % who don't subscribe): the **status quo** for Block C |

*The simple formulas*

$$
\text{Value of a feature in \$} = \frac{\text{points the feature adds}}{\text{points one dollar is worth}}
\qquad
\text{Importance} = \frac{\text{range of points of the attribute}}{\text{sum of the ranges of all attributes}}
$$

*Example:* if removing ads adds 15 points and \$1 is worth 3 points to that person, they'd pay \$5 a month for no ads.

### Block B. Who are our customers? (segments)

Not everyone wants the same thing: some care mostly about price, others hate ads, others want Hulu. Averages hide this, so before pricing anything we split respondents into groups.

| | Question | What we show |
|---|---|---|
| **B1. Segments** | What groups exist, and how big is each? | 2-4 groups named after what drives them (e.g. "price-driven", "ad-averse", "Hulu fans"), with their % of the sample |
| **B2. Profile** | Who is in each group? | Students, kids at home, hours watched, months a year, Disney+ status |
| **B3. Segment WTP** | How much would each group pay for no ads, Hulu and annual? | WTP per segment: room for targeted offers (e.g. students) |

*How* (Krishna, S5, slide 57): (1) one regression per person, (2) group people with similar importances (k-means clustering), (3) one regression per group to get its utilities and WTP.

### Block C. Four business cases (pricing decisions)

| | Business question | The trade-off we measure |
|---|---|---|
| **1. Ad tier** | Does a cheaper plan with ads win more **new** subscribers than it **steals** from premium? | New subscribers won vs. premium subscribers who downgrade |
| **2. Annual plan** | What discount gets **on-and-off** subscribers to commit for 12 months, without giving money away to people who'd pay all year anyway? | Extra months from on-and-off subscribers vs. discount given to loyal ones |
| **3. Hulu bundle** | How much **extra** can we charge for Disney+ & Hulu? | Upgraders paying more vs. new subscribers won, net of what Hulu costs Disney |
| **4. Full line-up** | What are the best prices when **all plans are on sale together**, since they steal from each other? | Same yearly-profit formula, testing every price combination at once |

*The simple formulas* (amounts per month, multiplied by the months each person pays: their own answer $M$ for monthly plans, 12 for annual)

*1. Ad tier*

$$
\Delta\text{Profit} = \underbrace{\text{new subs} \times \text{margin}_{\text{ads}}}_{\text{won}} \;-\; \underbrace{\text{downgraders} \times \big(P_{\text{prem}} - P_{\text{ads}} - \text{ad revenue}\big)}_{\text{lost}}
$$

*2. Annual plan* (with $d$ = annual discount): a person who'd pay $M$ months a year is worth more on the annual plan when

$$
12\,(1-d) > M
$$

*3. Hulu bundle* (with $x$ = bundle upcharge)

$$
\Delta\text{Profit} = \underbrace{\text{upgraders} \times (x - \text{Hulu cost})}_{\text{upsell}} \;+\; \underbrace{\text{new subs} \times \text{margin}_{\text{bundle}}}_{\text{won}}
$$

*Who drives each case.* With the segments from Block B, each case also shows **which group** it wins (who the ad tier acquires, who takes the annual plan, who buys the bundle), and the full line-up shows whether **each group picks its own plan**. One plan per segment means the versioning works.

### Block D. Can we trust it? (checks)

| | Question | How |
|---|---|---|
| **Data · D1. Price sanity** | Does each person's rating fall as the price rises? | % of people whose ratings go down from \$9.99 to \$21.99; the rest likely answered at random |
| **Data · D2. Annual consistency** | Do people who'd pay only 1-3 months a year still prefer the annual plan? | Counts them: puts a number on the annual bias below |
| **Model · D3. Holdout card** | Does the model predict a card it hasn't seen? | Estimate on 15 cards, predict the 16th; average error in rating points |
| **Model · D4. Current plan** | Does the conjoint give current subscribers the plan they actually have? | % match |
| **Model · D5. +\$2 reality check** | Does the conjoint agree with what subscribers say they'd do if their price went up by \$2? | Predicted (keep / switch to ads / cancel) vs. stated; % match |
| **Results · D6. Threshold 70** | Do the results hold if "would subscribe" means 70+ instead of 50+? | Rerun everything |
| **Results · D7. Good-price range** | How precise is the optimum? | Every price combination within 95% of the best profit |
| **Results · D8. Bootstrap** | Would the optimal prices change with a different sample? | Redo the analysis 300 times on resampled respondents; range of optimal prices |
| **Results · D9. Hulu cost** | Does the bundle still pay if Hulu costs Disney \$0-\$5 per subscriber per month? | Rerun case 3 and the full line-up |
| **Results · D10. Assumptions** | Which assumption moves the recommendation most? | Variable cost, ad revenue and Disney+ viewing hours ±50% (tornado) |

**Known bias (annual plan).** The survey showed the annual plan as a **monthly** price ("\$15.29/mo"), not as the 12-month commitment it really is (\$183 up front). People probably underweighted the commitment, so the appeal of the annual plan is likely **overstated**. We keep the conjoint as it is, treat the annual results as an **upper bound** and say so in the report.

### What comes out

1. **What customers value** (Block A): importance and dollar value of ads, Hulu and commitment.
2. **Who our customers are** (Block B): the customer segments, who is in each and what each would pay for.
3. **A recommended line-up** (Block C): prices for ads, premium, annual and bundle, how many people each plan wins or steals, and which segment buys each plan.
4. **How much to trust it** (Block D): accuracy of the model and how stable the recommended prices are.

---

## 1. Objectives and hypotheses

| # | Question | Hypothesis | Output |
|---|---|---|---|
| **A** | Basic read: what do customers value? | Price matters most; ads and Hulu are worth a few dollars a month | Utilities, importance, WTP, share at today's prices |
| **B** | Segments | Distinct segments exist (price-driven, ad-averse, Hulu fans) | Segment sizes, profiles and WTP |
| **C1** | Ad tier vs. premium vs. no sub | The ad tier **acquires** more than it **cannibalizes** | Optimal ad and premium prices; which segment it wins |
| **C2** | Monthly vs. annual | An annual plan locks in **spike subscribers** without overpaying loyal ones | Optimal annual discount $d$; who takes it |
| **C3** | Hulu bundle | The bundle adds margin via **upsell + new subs** | Optimal bundle upcharge $x$; who buys it |
| **C4** | **Joint** | Plans cannibalize each other, so prices must be set **together**; each segment self-selects into a different plan | Final line-up and prices; segment × plan |

---

## 2. Data

- **16 cards** rated **1-100**. **50 = would subscribe.**
- Attributes: Content (D+ only / D+ & Hulu) · Ads (with / without) · Commitment (monthly / 12-month) · Price (\$9.99 / \$13.99 / \$17.99 / \$21.99).
- Base plan: D+ only, with ads, monthly, \$21.99.
- Extra questions: **months per year** they'd pay ($M_i$) · **weekly hours** of streaming ($h_i$) · reaction to **+\$2** · student · kids under 13 · Disney+ status.
- Respondents are dropped if they rated fewer than 12 cards or gave every card the same rating.
- In the report we state $n$, who the respondents are and how the data was collected (Krishna, S5, slide 56).

---

## 3. Method (one engine for everything)

**Step 1. One regression per respondent** (Krishna, S5, slides 13-17)

$$
R_{ij} = a_i + \beta_{1i}\,\text{Hulu}_j + \beta_{2i}\,\text{NoAds}_j + \beta_{3i}\,\text{Annual}_j + \beta_{4i}\,P^{9.99}_j + \beta_{5i}\,P^{13.99}_j + \beta_{6i}\,P^{17.99}_j + \varepsilon_{ij}
$$

- $R_{ij}$ = rating of respondent $i$ for card $j$. Each feature is a 0/1 dummy; the base plan is all zeros.
- Each $\beta$ = **rating points** that feature adds for **that** person (its utility, or part-worth).
- Per person, not pooled: averaging people with opposite tastes hides both (S5, slide 17).

**Step 2. Points → dollars**

$$
\lambda_i = \frac{\beta_{4i}}{\$21.99 - \$9.99} = \frac{\beta_{4i}}{12} \qquad\qquad WTP_{ik} = \frac{\beta_{ik}}{\lambda_i}
$$

- $\lambda_i$ = rating points one dollar is worth to person $i$.
- $WTP_{ik}$ = dollars per month person $i$ would pay for feature $k$. A negative $WTP_{\text{Annual}}$ is the discount they need to commit.
- If $\lambda_i \le 0.5$ (rating barely falls with price), we don't compute their WTP.

**Attribute importance**

$$
I_{ik} = \frac{\text{range}_{ik}}{\sum_{m} \text{range}_{im}}
$$

where $\text{range}_{ik}$ is the gap between the best and worst level of attribute $k$ for person $i$ (for price, the spread of its 4 levels).

**Step 3. Predict the rating of any plan**

$$
U_i(\text{plan}) = a_i + \beta_{1i}\,\text{Hulu} + \beta_{2i}\,\text{NoAds} + \beta_{3i}\,\text{Annual} + f_i(P)
$$

Prices between two tested levels $P_k < P < P_{k+1}$ are interpolated in a straight line:

$$
f_i(P) = (1-w)\,f_i(P_k) + w\,f_i(P_{k+1}), \qquad w = \frac{P - P_k}{P_{k+1} - P_k}
$$

**We never go outside \$9.99-\$21.99.**

**Step 4. Choice rule** (no extra survey questions: we just compare each person's own predicted ratings)

$$
\text{choice}_i =
\begin{cases}
\arg\max_{p \in \mathcal{L}} U_i(p) & \text{if } \max_{p \in \mathcal{L}} U_i(p) \ge 50 \\
\text{no subscription} & \text{otherwise}
\end{cases}
$$

where $\mathcal{L}$ is the line-up of plans on offer.

**Step 5. Money** (always **yearly margin per respondent**, so all cases add up)

$$
\pi_i = \big(P_p + A_i\,\mathbb{1}[\text{ads}] - c - c_H\,\mathbb{1}[\text{Hulu}]\big) \times T_i,
\qquad
T_i =
\begin{cases}
M_i & \text{monthly plan} \\
12 & \text{annual plan}
\end{cases}
$$

$$
A_i = h_i \times 4.33 \times s \times r \quad \text{(monthly ad revenue)}
\qquad\qquad
\Pi = \frac{100}{N} \sum_{i=1}^{N} \pi_i \quad \text{(profit per 100 respondents)}
$$

- $P_p$ = monthly price of the chosen plan · $c$ = variable cost per subscriber-month · $c_H$ = extra Hulu cost.
- $h_i$ = weekly hours · $4.33$ = weeks per month · $s$ = share of those hours on Disney+ · $r$ = ad revenue per hour.
- No subscription → $\pi_i = 0$.

---

## 4. Block A: basic conjoint read (as taught in class)

The standard outputs from S5, before any pricing decision.

| Output | What it answers | How |
|---|---|---|
| **Data quality** | Can we trust each person's answers? | $R^2$ of each individual regression; who was dropped and why |
| **Average utilities** | How many points does each level add, on average? (S5, slides 14 and 16) | Mean of each $\beta$ across people, plus the median and the share of people with $\beta > 0$ |
| **Trade-offs** | "No ads at \$17.99 or ads at \$13.99?" (S5, slide 15) | Compare total utilities of the two plans |
| **Importance** | Which attribute drives the choice? (S5, slide 20) | Mean $I_{ik}$ per attribute |
| **WTP** | What is each feature worth in \$ per month? | Median and spread of $WTP_{ik}$ |
| **Demand curves** | What share would subscribe to each plan at each price? | Share with $U_i \ge 50$ at every price, plan by plan |
| **Share at today's prices** | What does today's Disney+ line-up get? (S5, slides 49-50) | Choice rule on today's plans and prices; share = % of people choosing each plan (or none) |

Share of each plan (or of "no subscription") at today's prices:

$$
\text{Share}(p) = \frac{1}{N}\sum_{i=1}^{N} \mathbb{1}[\text{choice}_i = p]
$$

This is also the **status quo** we compare every business case against.

---

## 5. Block B: customer segments

Following S5, slide 57: individual regressions → cluster on the part-worths → one regression per segment.

**Step 1. What we cluster on.** Each person's part-worths, rescaled as **importances** so that someone who rates everything high isn't put in a group of their own. We add whether they like or dislike annual. Everything is standardized:

$$
z_i = \big(I_{i,\text{Price}},\; I_{i,\text{Ads}},\; I_{i,\text{Hulu}},\; I_{i,\text{Commit}} \cdot \operatorname{sign}(\beta_{3i})\big)
$$

We leave out the constant $a_i$ (general enthusiasm, not preferences).

**Step 2. k-means.** For $k = 2, 3, 4$ (50 random starts each), k-means finds the groups that minimize

$$
\sum_i \lVert z_i - \mu_{s(i)} \rVert^2
$$

We pick $k$ by **silhouette** score (how clearly separated the groups are), with **at least 5 people** per segment.

**Step 3. One regression per segment.** All the segment's ratings go into one regression (S5, slides 29-30 and 57). This gives each segment's utility equation, WTP and importances, like the "brand-conscious vs. price-conscious" Dell example (S5, slides 22-23).

**Step 4. Name and profile.** Each segment is named after its main driver (e.g. "price-driven", "ad-averse", "Hulu fans") and profiled: months per year, weekly hours, student, kids, Disney+ status.

**Step 5. So what.**

| Output | Question |
|---|---|
| **Segment size** | How big is each group (% of sample)? |
| **Segment WTP** | How much would each segment pay for no ads, Hulu and annual? Is there room for targeted offers (e.g. students)? |

Segment × business case and segment × plan come with the business cases (§6), once we have the prices.

> With the current $n$, segments are **not reliable** (the script warns when no $k$ gives 5+ people per segment). We need roughly **40+ responses**.

---

## 6. Block C: business cases (one by one, then joint)

**Why not linear programming:** profit moves in **steps** (people jump between plans at a price threshold), not in straight lines, so LP and Excel Solver get stuck.
**What we use:** **grid search.** We try every price combination (\$0.50 steps one by one, \$1 steps in the joint run) and keep the best. It's exact and takes seconds.

| Run | What we offer | What we optimize | Key read-out |
|---|---|---|---|
| **1. Ads** | Ad plan + premium (D+ only, monthly) | Ad price × premium price (premium always dearer) | Acquired vs. cannibalized; does ad revenue offset the price lost? |
| **2. Annual** | Monthly at \$17.99 + annual at $17.99\,(1-d)$ (no ads) | Discount $d \in [0, 40\%]$ | Gains (people with $M_i < 12(1-d)$) vs. losses (12-month payers). Upper bound (§8) |
| **3. Hulu** | D+ only at \$13.99 + D+ & Hulu at $13.99 + x$ (no ads, monthly) | Upcharge $x$, with $13.99 + x \le 21.99$ | Upsell ($+x$) vs. new subs; rerun for a Hulu cost of \$0-\$5 (§7) |
| **4. Joint** | Ads monthly · premium monthly · premium annual · bundle monthly | All four prices at once (~2,700 combos) | Final recommendation |

**Joint problem:**

$$
\max_{P_{\text{ads}},\,P_{\text{prem}},\,d,\,x} \; \Pi
\quad \text{s.t.} \quad
P_{\text{prem}} > P_{\text{ads}}, \quad
P_{\text{prem}}(1-d) \ge \$9.99, \quad
P_{\text{prem}} + x \le \$21.99
$$

We also plug the one-by-one optimal prices into the full line-up: if the joint optimum beats them, setting prices together matters.

**Which segment drives each case** (segments from §5), at the best prices of each case:

| Output | Question |
|---|---|
| **Segment × business case** | Who does the ad tier win and who downgrades? Who takes the annual plan (and how many of them pay fewer months than the break-even)? Who is upsold to the bundle, and who joins through it? |
| **Segment × plan** (optimal line-up) | Does each segment land in its own plan? If yes, the line-up works (versioning) |

---

## 7. Block D: checks (can we trust it?)

### Is the data good?

**D1. Price sanity.** A sensible respondent rates cheaper plans higher. We report the share of people for whom

$$
\beta_{4i} \ge \beta_{5i} \ge \beta_{6i} \ge 0 \qquad (\$9.99 \ge \$13.99 \ge \$17.99 \ge \$21.99)
$$

and list those who break it (likely random answers). We keep them, but we flag them.

**D2. Annual consistency.** Among people who say they'd pay only 1-3 months a year, how many still take the annual plan at the optimal discount (or like annual even at the same price, $\beta_{3i} > 0$)? This puts a number on the annual bias (§8).

### Does the model predict?

**D3. Holdout card.** For each person and each card $j$: estimate the regression on the other 15 cards, predict card $j$, compare with the real rating.

$$
\text{MAE} = \frac{1}{\#\text{predictions}} \sum_{i,j} \big|\hat{R}_{ij} - R_{ij}\big|
$$

Benchmark: predicting each card with the person's average rating. We also report the % of predictions on the right side of 50 (the subscribe / don't subscribe call).

**D4. Current plan.** At today's prices, does the choice rule give each current subscriber the plan they actually have? % match.

**D5. "+\$2" reality check.** For each current subscriber on plan $p$ at today's price $P^{\text{now}}_p$, the conjoint predicts:

$$
\hat{y}_i =
\begin{cases}
\text{keep} & \text{if } U_i(p,\, P^{\text{now}}_p + 2) \ge \max\!\big(U_i(p^{\text{ads}},\, P^{\text{now}}_{p^{\text{ads}}}),\, 50\big) \\
\text{switch to ads} & \text{if } U_i(p^{\text{ads}},\, P^{\text{now}}_{p^{\text{ads}}}) > U_i(p,\, P^{\text{now}}_p + 2) \text{ and } \ge 50 \\
\text{cancel} & \text{if both are below } 50
\end{cases}
\qquad
\text{Hit rate} = \frac{1}{n}\sum_{i} \mathbb{1}[\hat{y}_i = y_i]
$$

where $p^{\text{ads}}$ is the ad version of their plan and $y_i$ is what they said. Direction check: median $\lambda_i$ by stated answer ("keep my plan" should have the **lowest** $\lambda$). Bundles with ESPN or HBO Max are not in the conjoint, so they're skipped.

### Do the results hold?

| Check | What changes | Why |
|---|---|---|
| **D6. Threshold 70** | "Would subscribe" bar from 50 to 70 | Survey answers overstate purchase intent |
| **D7. Good-price range** | Report every price combination within 95% of the best profit | One exact optimum is too precise with a small sample |
| **D8. Bootstrap** | Resample the respondents with replacement 300 times and redo every optimization | Shows how much the optimal prices would move with a different sample: we report the 5th-95th percentile |
| **D9. Hulu cost** | Extra Hulu cost per bundle subscriber-month from \$0 to \$5 (case 3 and joint) | With a \$0 cost the bundle can never lose money |
| **D10. Tornado** | Variable cost and ad revenue (ad revenue per hour × Disney+ share of hours) each at -50% and +50% | Which cost assumption moves the recommendation most |

**Bootstrap, in one line:** draw $N$ respondents at random from our $N$ (some twice, some not at all), rerun everything, repeat 300 times. If the optimal premium price lands between \$17 and \$19 in 90% of the draws, it's solid; if it jumps between \$14 and \$22, we can't pin it down yet.

---

## 8. Assumptions

**Numbers not from the survey**

| What | Symbol | Value for now | Source |
|---|---|---|---|
| Variable cost per subscriber-month | $c$ | \$2.00 | Estimate |
| Ad revenue per hour watched | $r$ | \$0.12 (4 ads per hour × \$30 CPM) | Ad-tier launch press |
| Share of streaming hours on Disney+ | $s$ | 50% | Nielsen *The Gauge* |
| Extra Hulu cost per bundle subscriber-month | $c_H$ | \$0 (sensitivity \$0-\$5, §7) | Assumption: find Hulu's content cost per subscriber |
| Year-2 renewal of annual plans | n/a | TBD | Antenna |
| Today's price of each plan (§4, D4, D5) | $P^{\text{now}}$ | Placeholders | Disney+ website |

**Survey biases we take as given (and report)**

- **Annual plan shown as a monthly price.** The annual cards showed "\$X/mo, 12-month plan", not the total commitment ($12X$ up front). Respondents probably underweighted the commitment ($\beta_3 \approx 0$ so far: locking in for 12 months barely lowers ratings). So the annual plan's appeal, and the gains in case 2, are likely **overstated**. We keep the conjoint as it is (no ad-hoc corrections) and present the optimal annual discount as an **upper bound**, stated in the report's limitations.
- **Stated intent.** Ratings above 50 overstate real sign-ups, hence the threshold-70 check (§7).

---

## 9. Watch-outs

- **Sample** = mostly Ross students, so price-sensitive. Report **%** and **per 100 respondents**, not \$ millions.
- **$M_i$ is self-reported**, so optimistic. Cross-check with Antenna churn data.
- **Annual is an upper bound** (§8).
- **Conjoint ignores costs** (Krishna, S5, slide 52): margins depend on §8.

## 10. Open questions for the team

- Which plans go in the joint line-up? Annual with ads too?
- Who finds the §8 numbers (including today's Disney+ prices)?
- Target $n$ and survey close date? (Segments need ~40+.)
