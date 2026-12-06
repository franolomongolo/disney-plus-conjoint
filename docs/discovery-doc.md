# Discovery doc: Disney+ conjoint analysis

> **Status:** working draft (last updated 6 Dec 2026). Method simplified and frozen; numbers are **preliminary** (19 usable responses) and will move as responses come in.
> **Code:** `src/conjoint/` (one module per step), one notebook per block in `notebooks/`, every assumed number in `config.toml`. `python scripts/run_all.py` writes all tables to `outputs/results.xlsx`. Plain-language version: [executive summary](executive-summary.md). Repo guide: [README](../README.md).

---

## 0. Decision log

| Date | Decision | Why |
|---|---|---|
| 6 Dec | Order of the story: **A** basic read → **B** segments → **C** business cases → **D** checks | First what customers value and who they are, then the pricing decisions built on both |
| 6 Dec | **Segments by top attribute** instead of k-means | With ~20 answers k-means only isolated 3 outliers. "You're in the price group because price drives most of your choice" is easier to explain and gives the same insight |
| 6 Dec | **Hulu case maximises revenue from reservation prices** (no profit) | We have no data on Hulu's cost to Disney or on standalone Hulu subscribers the bundle would cannibalise. Saying so beats inventing a cost |
| 6 Dec | **Annual plan: report one discount** and where the gain comes from | The profit curve is flat beyond the best discount; a range confused more than it helped |
| 6 Dec | **Checks cut from 10 to 5** (dropped: good-price range, bootstrap, Hulu cost grid, tornado) | Keep only what the team can explain to the professor in one sentence each |
| 6 Dec | Respondents whose rating barely moves with price (R04, R19) **count as valid** | They may simply not care about price. They are in every simulation; we only skip their dollar WTP because dividing by a near-zero price sensitivity gives nonsense |
| 6 Dec | Fixed check D4: a subscriber on the bundle **with ads** can now "move to a cheaper plan" (Disney+ only with ads) | Before, that answer could never match |

---

## 1. Objectives

| # | Question | Hypothesis | Output |
|---|---|---|---|
| **A** | What do customers value? | Price matters most; ads and Hulu are worth a few dollars a month | Utilities, importance, WTP, demand curves, share at today's prices |
| **B** | Who are our customers? | A price-driven majority plus smaller groups who pay to avoid ads or to get Hulu | Segment sizes, profiles and WTP |
| **C1** | Ad tier vs. premium vs. no subscription | The ad tier **acquires** more than it **cannibalises** | Best ad and premium prices; who it wins |
| **C2** | Monthly vs. annual | An annual plan locks in on-and-off subscribers without overpaying loyal ones | Best annual discount $d$; where the gain comes from |
| **C3** | Hulu bundle | Hulu is worth a few dollars a month on top of Disney+ | Revenue-maximising upcharge $x$ |
| **C4** | Full line-up | Plans steal from each other, so prices must be set **together** | Final line-up and prices; which segment picks which plan |
| **D** | Can we trust it? | | 5 checks: data, model, results |

---

## 2. Data

- **16 cards** rated **1-100**; **50 = would subscribe**. 20 responses, 19 usable (R17 gave every card the same rating).
- Attributes: Content (D+ only / D+ & Hulu) · Ads (with / without) · Commitment (monthly / 12-month) · Price (\$9.99 / \$13.99 / \$17.99 / \$21.99). Base plan: D+ only, with ads, monthly, \$21.99.
- Profile questions used: **months a year** they'd pay for a Disney+-like service ($M_i$) · **weekly hours** on their most-watched service ($h_i$) · reaction to **+\$2** · student · kids under 13 · Disney+ status and current plan.
- Questions in the form with **no answers** in the export (checked 6 Dec): months actually subscribed last year, weekly hours on Disney+/Hulu, other streaming services paid. The code falls back to the stated months and the most-watched-service hours. Worth checking the form is saving them.
- Respondents are dropped only if they rated fewer than 12 cards or gave every card the same rating.
- The anonymised file (no timestamps) is in `data/`; the raw export stays out of git.

---

## 3. Method (one engine for everything)

**Step 1. One regression per respondent** (Krishna, S5, slides 13-17)

$$
R_{ij} = a_i + \beta_{1i}\,\text{Hulu}_j + \beta_{2i}\,\text{NoAds}_j + \beta_{3i}\,\text{Annual}_j + \beta_{4i}\,P^{9.99}_j + \beta_{5i}\,P^{13.99}_j + \beta_{6i}\,P^{17.99}_j + \varepsilon_{ij}
$$

- $R_{ij}$ = rating of respondent $i$ for card $j$. Each feature is a 0/1 dummy; the base plan is all zeros.
- Each $\beta$ = **rating points** that feature adds for **that** person, holding everything else fixed.
- Per person, not pooled: averaging people with opposite tastes hides both (S5, slide 17).

**Step 2. Points → dollars**

$$
\lambda_i = \frac{\beta_{4i}}{\$21.99 - \$9.99} = \frac{\beta_{4i}}{12} \qquad\qquad WTP_{ik} = \frac{\beta_{ik}}{\lambda_i}
$$

- $\lambda_i$ = rating points one dollar is worth to person $i$ (median ≈ 3).
- $WTP_{ik}$ = dollars per month person $i$ would pay for feature $k$. A negative $WTP_{\text{Annual}}$ is the discount they need to commit.
- If $\lambda_i \le 0.5$ (a \$12 price cut moves their rating less than 6 points) we don't compute their WTP. Example: R19 gives "no ads" 40 points and $\lambda = 0.42$, which would mean \$96 a month to remove ads. They stay in every simulation; only the dollar figure is skipped. The 0.5 cut-off is our choice and we state it.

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

**Step 4. Choice rule.** Each person picks the plan they'd rate highest; if even that one is below 50, they don't subscribe.

$$
\text{choice}_i =
\begin{cases}
\arg\max_{p \in \mathcal{L}} U_i(p) & \text{if } \max_{p \in \mathcal{L}} U_i(p) \ge 50 \\
\text{no subscription} & \text{otherwise}
\end{cases}
$$

where $\mathcal{L}$ is the line-up of plans on offer.

**Step 5. Money** (yearly, per respondent, so all cases add up)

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

- $P_p$ = monthly price of the chosen plan · $c$ = variable cost per subscriber-month · $c_H$ = extra Hulu cost (\$0, only used in the full line-up).
- $h_i$ = weekly hours · $4.33$ = weeks per month · $s$ = share of those hours on Disney+ · $r$ = ad revenue per hour.
- No subscription → $\pi_i = 0$.

**How the best prices are found.** Exhaustive search: we try every price combination on a grid (\$0.50 steps one by one, \$1 steps for the full line-up) and keep the best. Not linear programming: profit jumps when people switch plans at a price threshold, so it isn't a straight-line function and LP or Solver would get stuck. The search is exact within the grid and takes seconds.

---

## 4. Block A: what do customers value? (basic conjoint, as taught in class)

| Output | What it answers | How |
|---|---|---|
| **Data quality** | Can we trust each person's answers? | $R^2$ of each individual regression (median 0.85); who was dropped and why |
| **Average utilities** | How many points does each level add? (S5, slides 14 and 16) | Mean and median of each $\beta$, and the share of people with $\beta > 0$ |
| **Importance** | Which attribute drives the choice? (S5, slide 20) | Mean $I_{ik}$ per attribute |
| **WTP** | What is each feature worth in \$ per month? | Median $WTP_{ik}$ |
| **Demand curves** | What share would subscribe to each plan at each price? | Share with $U_i \ge 50$ at every price, plan by plan |
| **Share at today's prices** | What does today's line-up get? (S5, slides 49-50) | Choice rule on today's plans and prices (placeholders until we check Disney's price list) |

**Preliminary results (n = 19)**

| | Hulu | No ads | Annual | \$9.99 vs \$21.99 |
|---|---|---|---|---|
| Mean utility (points) | +11.2 | +15.0 | +0.5 | +40.8 |
| Share who like it | 84% | 89% | 32% | 100% |
| Median WTP (\$/month) | \$2.85 | \$3.05 | −\$0.41 | |

- **Price drives half of the decision** (importance: price 50%, Hulu 21%, ads 20%, commitment 10%).
- Hulu and no ads are each worth **about \$3 a month** to the median person.
- **Commitment barely matters**: locking in for 12 months costs the median person only 1 point (−\$0.41). This is the annual bias of §8, not a real preference.
- Demand falls fast with price: Disney+ only with ads goes from 53% subscribing at \$9.99 to 16% at \$13.99.

---

## 5. Block B: who are our customers? (segments)

**Rule.** Each respondent joins the group of the attribute that drives most of their choice:

$$
\text{segment}_i = \arg\max_k \; I_{ik} \qquad k \in \{\text{Price},\ \text{Ads},\ \text{Hulu},\ \text{Commitment}\}
$$

Commitment can drive a choice either way, so that group is split into "annual lovers" and "annual haters". Then **one pooled regression per segment** (all its members' ratings in one regression, S5 slides 29-30 and 57) gives each segment's utilities, WTP and importances.

**Why not k-means.** We tried it (k = 2-4, silhouette): with 19 people no solution had segments of 5+, and the "segments" it found were three outliers grouped only because none of them cared about price. The rule above says the same thing in a sentence anyone can repeat.

**Preliminary results**

| Segment | n | Who | What stands out |
|---|---|---|---|
| **Price-first** | 15 | Most of the sample | Price 65% of the decision; WTP no ads \$2.86, Hulu \$3.01 |
| **Ad-averse** | 2 | R15, R19 | Would pay ~\$26 a month to avoid ads; price matters little |
| **Hulu fans** | 1 | R13 | Hulu worth ~\$30 a month |
| **Annual lovers** | 1 | R04 | The only person who strongly prefers the 12-month plan |

**Read:** the market is **price-driven**, with a small tail willing to pay a lot for no ads (and single cases for Hulu and annual). Groups of 1-2 people are examples, not segments; with more responses they may grow into real ones.

Segment × business case and segment × plan come with the business cases (§6).

---

## 6. Block C: business cases

| Case | What we offer | What we optimise | Output |
|---|---|---|---|
| **1. Ad tier** | Ad plan + premium (D+ only, monthly) | Ad price × premium price (premium always dearer) | Profit; new subscribers vs downgraders |
| **2. Annual** | Monthly at \$17.99 + annual at $17.99\,(1-d)$ (no ads) | Discount $d$ from 0% to 40% | Profit gain and where it comes from |
| **3. Hulu** | Add Hulu to Disney+ (\$13.99) for $+x$ | Upcharge $x$ up to \$8 (bundle ≤ \$21.99) | Revenue from reservation prices |
| **4. Full line-up** | Ads monthly · premium monthly · premium annual · bundle monthly | All four prices at once (~2,700 combinations) | Final recommendation |

### Case 1. Ad tier

$$
\Delta\text{Profit} = \underbrace{\text{new subs} \times \text{margin}_{\text{ads}}}_{\text{won}} \;-\; \underbrace{\text{downgraders} \times \big(P_{\text{prem}} - P_{\text{ads}}\big)}_{\text{price lost}} \;+\; \underbrace{\text{downgraders} \times \text{ad revenue}}_{\text{ads recovered}}
$$

Each term is per month, times the months each person pays.

**Preliminary result.** Ads at **\$11.49** + premium at **\$16.49** → **\$6,496** per 100 respondents a year, vs **\$5,495** selling premium only (best at \$12.99): **+18%**. The ad tier wins 5 new subscribers and moves only 1 premium subscriber down. It also lets premium be priced higher (\$16.49 vs \$12.99) because the price-sensitive people now have somewhere to go. All 5 new subscribers are price-first.

### Case 2. Annual plan

For each person, with $P$ = \$17.99 and $c$ = variable cost:

$$
\text{gain}_i = \underbrace{\big(P(1-d) - c\big) \times 12}_{\text{on the annual plan}} \;-\; \underbrace{(P - c) \times M_i}_{\text{before (0 if not subscribed)}}
$$

The gain comes from three groups: **new subscribers** (didn't subscribe monthly, take the annual), **switchers who pay more** (paid fewer than $12(1-d)$ months before) and **switchers who pay less** (12-month payers who now get the discount).

**Preliminary result.** Best discount **15%** (annual at \$15.29/month) → **+\$4,190** per 100 a year. Beyond 15% the curve is flat (between \$3,500 and \$4,200 up to 40%): more discount wins a few more people but gives more away to the loyal ones. **Recommendation: 15%, the smallest discount that captures the gain.**

Where the \$4,190 comes from (worked by hand, person by person):

| Group | People | Gain per 100 |
|---|---|---|
| New subscribers | R04, R05, R06, R09 | +\$3,357 |
| Switchers paying more | R08 (5 months → 12), R18 (1 → 12) | +\$1,174 |
| Switchers paying less | R13, R15 (12 months, now with discount) | −\$341 |

**Watch-out.** 80% of the gain comes from new subscribers, and three of them (R04, R05, R09) say they would only pay 2-5 months a year, yet take a 12-month plan for a \$2.70 discount. That only happens because the survey showed the annual plan as a monthly price (§8). **The annual result is an upper bound.**

### Case 3. Hulu: how much extra can we charge?

Each person's $WTP_{\text{Hulu}}$ is their **reservation price** for adding Hulu to Disney+. At an upcharge $x$, everyone whose WTP is at least $x$ buys it:

$$
\text{Revenue}(x) = x \times \#\{i : WTP_{i,\text{Hulu}} \ge x\}, \qquad x \le \$21.99 - \$13.99
$$

**Revenue, not profit**: we have no data on what Hulu costs Disney or on standalone Hulu subscribers the bundle would cannibalise.

**Preliminary result.** Median WTP for Hulu **\$2.85/month**. Revenue peaks at **+\$6.50** (bundle \$20.49): 5 of 17 people pay it, \$191 a month per 100 respondents. A softer option, **+\$2.00**, keeps 13 of 17 (76%) and brings \$153. The curve is bumpy because a few people value Hulu a lot (R13: \$30): with more responses the peak will move. The trade-off to present: **charge a lot to the few Hulu fans, or a little to almost everyone.**

### Case 4. Full line-up: all prices at once

$$
\max_{P_{\text{ads}},\,P_{\text{prem}},\,d,\,x} \; \Pi
\quad \text{s.t.} \quad
P_{\text{prem}} > P_{\text{ads}}, \quad
P_{\text{prem}}(1-d) \ge \$9.99, \quad
P_{\text{prem}} + x \le \$21.99
$$

We also plug the one-by-one optimal prices into the same line-up: if the joint optimum beats them, setting prices together matters.

**Preliminary result.**

| Plan | Price | Share of respondents |
|---|---|---|
| Ads monthly | \$11.99 | 21% |
| Premium monthly | \$18.99 | 5% |
| Premium annual | −25% → \$14.24/month | 26% |
| Bundle monthly | +\$1 → \$19.99 | 21% |
| No subscription | | 26% |

**\$10,097** per 100 respondents a year, vs **\$9,477** with the one-by-one prices: **+6.5% from setting prices together**. The premium monthly plan works mainly as an anchor: almost nobody buys it, and it makes the annual and the bundle look cheap. Hulu goes in almost for free (+\$1), because in the full line-up its job is to win and keep subscribers, not to be sold on its own.

**Which segment picks which plan:** the Hulu fan takes the bundle, the annual lover the annual plan, the ad-averse split between premium and annual, and the price-first spread across ads (27%), bundle, annual and none (33%).

---

## 7. Block D: can we trust it? (5 checks)

| Question | Check | What it does | Preliminary result |
|---|---|---|---|
| **Is the data good?** | **D1. Price sanity** | All else equal, does each person's rating fall at every price step? | 68% at every step; **100%** prefer \$9.99 to \$21.99. Flagged: R02, R04, R12, R14, R16, R19 (bumps in the middle; R16 fits worst, $R^2$ = 0.2). Kept and flagged: in a real study we'd review or drop them |
| | **D2. Annual consistency** | Do people who'd pay only 1-3 months still take the 12-month plan? | 3 of 5 do → the annual bias is real; case 2 is an upper bound |
| **Does the model predict?** | **D3. Holdout card** | Training / test: fit on 15 cards, predict the 16th, for every card and person | Average error 14.5 points vs 23.2 for a naive guess (the person's average); 82% on the right side of 50 |
| | **D4. Current subscribers** | At today's prices, do they get the plan they have? If their price rose \$2, does the model predict what they said? | Only 2 subscribers covered. +\$2 reaction: 2 of 2 right. Plan today: 0 of 2 (today's prices are placeholders). Direction right: those who'd keep their plan are the least price-sensitive ($\lambda$ = 1.0 vs 5.4 for those who'd downgrade) |
| **Do the results hold?** | **D5. Threshold 70** | Raise the "would subscribe" bar from 50 to 70 (people overstate intent) and rerun the cases | Prices drop: joint premium \$18.99 → \$14.99, ad tier \$11.99 → \$10.99, profit −35%. **Read our prices as the top of the range** |

$$
\text{MAE} = \frac{1}{\#\text{predictions}} \sum_{i,j} \big|\hat{R}_{ij} - R_{ij}\big|
\qquad\qquad
\text{Hit rate} = \frac{1}{n}\sum_{i} \mathbb{1}[\hat{y}_i = y_i]
$$

D4 prediction for a subscriber on plan $p$: **keep** if $U_i(p, P^{\text{now}}_p + 2)$ is at least 50 and beats the next plan down; **cheaper plan** if the next plan down (drop "no ads" first, then Hulu) at today's price scores higher and at least 50; **cancel** if both are below 50.

**Dropped on 6 Dec** (simplicity): good-price range, bootstrap, Hulu cost grid, tornado of cost assumptions.

---

## 8. Assumptions

**Numbers not from the survey**

| What | Symbol | Value for now | Source |
|---|---|---|---|
| Variable cost per subscriber-month | $c$ | \$2.00 | Estimate |
| Ad revenue per hour watched | $r$ | \$0.12 (4 ads per hour × \$30 CPM) | Ad-tier launch press |
| Share of streaming hours on Disney+ | $s$ | 50% | Nielsen *The Gauge* |
| Extra Hulu cost per bundle subscriber-month | $c_H$ | \$0 (full line-up only) | Unknown: case 3 maximises revenue instead |
| Today's price of each plan (status quo, D4) | $P^{\text{now}}$ | Placeholders | Disney+ website |
| "Would subscribe" bar | | 50 (70 as a check) | Survey design |
| Price sensitivity below which we skip dollar WTP | $\lambda$ | 0.5 points per \$ | Our choice |

**Survey biases we take as given (and report)**

- **Annual plan shown as a monthly price.** The annual cards showed "\$X/mo, 12-month plan", not the total commitment ($12X$ up front). Respondents underweighted the commitment (median utility −1 point). So the annual plan's appeal, and the gains in case 2, are **overstated**. We keep the conjoint as it is (no ad-hoc corrections) and present the annual results as an **upper bound**.
- **Stated intent.** Ratings above 50 overstate real sign-ups; check D5 shows prices would be lower with a stricter bar.

---

## 9. Watch-outs

- **Sample** = mostly Ross students, so price-sensitive. Report **%** and **per 100 respondents**, not \$ millions.
- **$M_i$ is self-reported**, so optimistic.
- **Small n**: single respondents move results (R13 drives the Hulu peak, R04 part of the annual gain).
- **Conjoint ignores costs** (Krishna, S5, slide 52): profits depend on §8.

## 10. Next steps

1. More responses, then rerun everything (`scripts/run_all.py` and `scripts/execute_notebooks.py`).
2. Replace the §8 placeholders with desk research, starting with today's Disney+ prices.
3. Charts per notebook (ideas listed at the end of each one).
4. Check why three form questions come back empty (§2).
