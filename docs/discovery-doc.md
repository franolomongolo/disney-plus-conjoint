# Discovery doc: Disney+ conjoint analysis

> **Status:** working draft (last updated 6 Dec 2026). The method is simplified and frozen; numbers are **preliminary** (19 usable responses) and will move as responses come in.
> **Code:** `src/conjoint/` (one module per step), one notebook per block in `notebooks/`, every assumed number in `config.toml`. `python scripts/run_all.py` writes all tables to `outputs/results.xlsx`.
> Plain-language version: [executive summary](executive-summary.md). Chart specs: [data visualization](data-visualization.md). Repo guide: [README](../README.md).

---

## 0. Decision log

| Date | Decision | Why |
|---|---|---|
| 6 Dec | Order of the story: **A** basic read → **B** segments → **C** business cases → **D** checks | First what customers value and who they are, then the pricing decisions built on both |
| 6 Dec | **Segments by top attribute** instead of k-means | With ~20 answers k-means only isolated 3 outliers. "You're in the price group because price drives most of your choice" is easier to explain and gives the same insight |
| 6 Dec | **Each person's own price curve everywhere**, never one "points per dollar" for the whole range | A dollar costs 5 points between \$9.99 and \$13.99 but only 2 between \$17.99 and \$21.99. One slope gets every step wrong. The simulator already followed the curve; now WTP and the Hulu case do too. Bonus: no respondent is left out of WTP any more |
| 6 Dec | **Revenue formula built on the survey data and stress-tested** | Viewing hours and months come straight from the survey (no assumed 50% Disney+ share); the ad price per hour was corrected (4 ad minutes = 8 ads → \$0.24/hour); every variable is named in plain English. Rebuilt by hand: matches to the cent |
| 6 Dec | **Revenue only, in every case** (subscriptions + ads) | We have no cost data: not the cost per subscriber, not Hulu's content cost, not cannibalised Hulu subscribers. The \$2/month cost we had was our own guess |
| 6 Dec | **Hulu case = revenue from reservation prices** | Same reason: no Hulu cost or cannibalisation data |
| 6 Dec | **Only the full line-up (case 4) sets final prices; cases 2 and 3 explain behaviour** | One recommendation, from the one simulation where every plan competes. Case 2 shows who takes an annual plan and why (premium monthly vs annual only, to isolate that choice); case 3 shows how much Hulu is worth (reservation prices) |
| 6 Dec | **Full line-up also tests where Hulu goes:** only with premium (4 plans) or with premium and with ads (5 plans, same upcharge) | The model can already score Hulu with ads (orthogonal design: every combination is predictable). What changes is the menu Disney sells, so we compare both menus. Tests the idea that Hulu-only-with-premium upsells people from the ad plan |
| 6 Dec | **Cases 2 and 3 repeated at every price level**, and kept as supporting cases | With one fixed base price (\$17.99, \$13.99) the answer depended on a number we picked: the price curve isn't straight, so people react differently at each price. Sweeping the base price shows how behaviour changes with the price level. The weight of the analysis stays on case 4 |
| 6 Dec | **Simulated market share is the demand proxy** in every optimisation | The choice rule says who picks each plan; that share, through the revenue formula, gives revenue. Standard conjoint market simulation (Krishna, S5) |
| 6 Dec | **Executive summary = objectives, survey, model, analyses, next steps; no results** | The exec says what we do and why; results and calculation detail live here, charts in [data visualization](data-visualization.md) |
| 6 Dec | **Checks cut from 10 to 5** (dropped: good-price range, bootstrap, Hulu cost grid, tornado) | Keep only what the team can explain to the professor in one sentence each |
| 6 Dec | **Survey weaknesses explained in Block D, with a proposal for a stronger survey** | Most odd results (annual, stated intent) trace back to a low-stakes class survey |
| 6 Dec | Respondents whose rating barely moves with price (R04, R19) **count as valid** | They may simply not care about price. With the curve method their WTP is just "beyond what we tested" |
| 6 Dec | Fixed check D4: a subscriber on the bundle **with ads** can now "move to a cheaper plan" (Disney+ only with ads) | Before, that answer could never match |

---

## 1. Objectives

| # | Question | Hypothesis | Output |
|---|---|---|---|
| **A** | What do customers value? | Price matters most; ads and Hulu are worth a few dollars a month | Utilities, price curve, importance, WTP, demand curves, share at today's prices |
| **B** | Who are our customers? | A price-driven majority plus smaller groups who pay to avoid ads or to get Hulu | Segment sizes, profiles and WTP |
| **C1** | Ad tier vs. premium vs. no subscription | The ad tier **acquires** more than it **cannibalises** | Best ad and premium prices; who it wins |
| **C2** | Monthly vs. annual (supporting: behaviour) | An annual plan locks in on-and-off subscribers without giving too much away to loyal ones | Best discount and revenue gain **at each premium price**; where the gain comes from |
| **C3** | Hulu bundle (supporting: behaviour) | Hulu is worth a few dollars a month on top of Disney+ | Best upcharge and how many would pay it **at each Disney+ price** (reservation prices) |
| **C4** | What is the best full line-up? (**the recommendation**) | Plans steal from each other, so prices must be set **together**; Hulu-only-with-premium upsells from the ad plan | Final line-up and prices; where Hulu goes; which segment picks which plan |
| **D** | Can we trust it? | | 5 checks covering the data, the model and the results, plus how to run a stronger survey |

---

## 2. Data

- **16 cards** rated **1-100**; **50 = would subscribe**. 20 responses, 19 usable (R17 gave every card the same rating).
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
- **Questions in the form with no answers in the export** (checked 6 Dec): months actually subscribed last year, weekly hours on Disney+/Hulu, other streaming services paid. The code falls back to the stated months and the most-watched-service hours. Worth checking that the form is saving them.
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
| **Decomposition adds up** (case 1): won + price lost + ads recovered = total gain | \$3,823 − \$132 + \$191 = \$3,883 ✓ |
| **Edge cases** | "I don't watch any streaming service" → \$0 of ads ✓. Nobody used in the analysis answered 0 months (R17, who did, is excluded) ✓. Annual plan: pays 12 months, ads only while watching ✓. "30+ hours" → 35 (nobody picked it) |
| **Fixed: units error in the ad price** | We had counted "4 minutes of ads per hour" as 4 ads. It's 8 thirty-second ads → \$0.24 per hour, not \$0.12 |
| **Fixed: no made-up Disney+ share** | We had multiplied hours by an assumed 50% "share on Disney+". The survey question already asks for hours on the service they watch most, so the 50% is gone |
| **Sanity** | The median respondent would bring \$3.12 a month of ads if on an ad plan. The heaviest viewer (24.5 h/week) would bring \$25, but they are ad-averse and pick no ads |
| **Does the ad price change the answer?** | Not between \$0 and \$0.24 per hour: the prices stay the same and only revenue moves (−8% at \$0). At almost double (\$0.45) the line-up shifts to a cheaper ad plan and a dearer no-ads plan (table below) |

| Ad revenue per viewing hour | \$0 (ads earn nothing) | \$0.12 (half) | **\$0.24 (base)** | \$0.45 (7.5 ad min/hour, Ampere 2025) |
|---|---|---|---|---|
| Ad tier: best prices | \$11.49 / \$16.49 | \$11.49 / \$16.49 | **\$11.49 / \$16.49** | \$11.49 / \$16.49 |
| Full line-up: best prices (ads · no ads · annual · Hulu) | \$11.99 · \$17.99 · −30% · +\$2 | same | **same** | \$9.99 · \$20.99 · 0% · +\$1 |
| Full line-up: Hulu on both tiers? | yes | yes | **yes** | yes |
| Full line-up: revenue per 100 / year | \$11,642 | \$12,167 | **\$12,692** | \$14,464 |

### How the best prices are found

- **Exhaustive search:** try every price combination on a grid and keep the best. The grid uses \$0.50 steps one case at a time, and \$1 steps for the full line-up.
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
| **Share at today's prices** | What does today's line-up get? (S5, slides 49-50) | Choice rule on today's plans and prices (placeholders until we check Disney's price list) |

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

---

## 5. Block B: who are our customers? (segments)

**Rule.** Each respondent joins the group of the attribute that drives most of their choice:

$$
\text{segment}_i = \arg\max_k \; I_{ik} \qquad k \in \{\text{Price},\ \text{Ads},\ \text{Hulu},\ \text{Commitment}\}
$$

- **Commitment** can drive a choice either way, so that group is split into "annual lovers" and "annual haters".
- **Then one pooled regression per segment:** all its members' ratings go into one regression (S5, slides 29-30 and 57), which gives the segment's utilities, WTP (same curve method) and importances.

**Why not k-means.** We tried it (k = 2-4, silhouette). With 19 people no solution had segments of 5+, and the "segments" it found were three outliers grouped only because none of them cared about price. The rule above says the same thing in a sentence anyone can repeat.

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

| Case | What we offer | What we optimise | Output |
|---|---|---|---|
| **1. Ad tier** | Ad plan + premium (D+ only, monthly) | Ad price × premium price (premium always dearer) | Revenue; new subscribers vs downgraders |
| **2. Annual** (supporting) | Monthly at premium price $P$ + annual at $P\,(1-d)$ (no ads) | Discount $d$ from 0% to 40%, **at every premium price** $P$ | Best discount and gain by price level; where the gain comes from |
| **3. Hulu** (supporting) | Disney+ at price $B$ vs Disney+ & Hulu at $B + x$ | Upcharge $x$ (bundle ≤ \$21.99), **at every Disney+ price** $B$ | Best upcharge and who'd pay it, by price level |
| **4. Full line-up** | Ads monthly · premium monthly · premium annual · bundle monthly · (bundle with ads) | All four prices + Hulu placement at once (2 × 2,732 combinations) | **The recommendation** |

Every case is the same loop with a different menu: simulated market share → revenue formula → exhaustive search.

**Only case 4 sets final prices.** Cases 2 and 3 are **supporting cases**: each isolates one decision and repeats it at every price level, to show how people behave and how that changes with price. Their "best" prices ignore the other plans, so we don't recommend them.

### Case 1. Ad tier

$$
\Delta\text{Revenue} = \underbrace{\text{new subscribers' revenue}}_{\text{won}} \;-\; \underbrace{\text{downgraders} \times \big(\text{premium price} - \text{ad price}\big) \times \text{months}}_{\text{price lost}} \;+\; \underbrace{\text{downgraders' ad revenue}}_{\text{ads recovered}}
$$

**Preliminary result.**
- **Best pair:** ads at **\$11.49** + premium at **\$16.49** → **\$8,222** per 100 respondents a year, vs **\$6,495** selling premium only (best at \$12.99): **+27%**.
- **Breakdown at the best pair:**
  - 5 new subscribers: +\$3,823
  - 1 downgrader: −\$132 of price, +\$191 back in ads
- **Bonus:** the ad tier lets premium be priced higher (\$16.49 vs \$12.99), because the price-sensitive people now have somewhere to go.
- All 5 new subscribers are price-first.

### Case 2 (supporting). Annual plan: how people react, at each price level

**Menu: premium monthly vs premium annual, no ad plan.** On purpose: it isolates the monthly-vs-annual decision. With the ad plan on the menu, the annual effect mixes with downgrading; case 4 handles that.

**Repeated at every premium price.** The price curve isn't straight, so how people react to a discount depends on where the price starts. We run the case for every premium price $P$ from \$9.99 to \$21.99 (\$0.50 steps), with the rule that the annual plan never goes below \$9.99, and for each $P$ find the best discount.

For each person (no ads on either plan, so the revenue formula is just price × months paid):

$$
\text{gain per person} = \underbrace{P \times (1 - \text{discount}) \times 12}_{\text{on the annual plan}} \;-\; \underbrace{P \times \text{months watching}}_{\text{on the monthly plan (0 if not subscribed)}}
$$

The gain comes from three groups:
- **new subscribers:** didn't subscribe monthly, take the annual
- **switchers who pay more:** paid fewer than 12 × (1 − discount) months before
- **switchers who pay less:** 12-month payers who now get the discount

**Output: sensitivity by price level** (`case2_annual_by_price`; every \$0.50 in the sheet, selected rows here)

| Premium price | Best discount | Annual price | Revenue gain per 100 / year | Take the annual (of 19) |
|---|---|---|---|---|
| \$9.99 | 0% (no room above the \$9.99 floor) | \$9.99 | +\$999 | 5 |
| \$11.99 | 15% (the most the floor allows) | \$10.19 | +\$2,750 | 13 |
| \$13.99 | 27.5% (the most the floor allows) | \$10.14 | +\$4,378 | 15 |
| \$15.99 | 37.5% (the most the floor allows) | \$9.99 | +\$5,256 | 15 |
| **\$17.99** | **37.5%** (flat from 15% to 40%) | **\$11.24** | **+\$5,252** | **13** |
| \$19.99 | 37.5% | \$12.49 | +\$5,047 | 12 |
| \$21.99 | 30% | \$15.39 | +\$5,970 | 9 |

**What it shows:**
- **Up to about \$16, the best discount is always the deepest one allowed:** the annual plan sinks to the \$9.99 floor. At low prices people want the annual plan as cheap as possible.
- **The dearer the monthly plan, the more an annual plan earns,** from about \$1,000 at \$9.99 to about \$5,000 from \$15 up. Above \$15 the gain plateaus at $4,800-6,200 and the best discount settles at 22.5-40%.
- **At high prices the gain comes almost all from new subscribers:** people priced out of the monthly plan come in through the annual one (at \$17.99, \$5,679 of the \$5,252 net; loyal subscribers' discounts take the rest back).

**Worked example at \$17.99 and 15% off** (by hand, person by person):

| Group | People | Gain per 100 |
|---|---|---|
| New subscribers (each now pays 12 × \$15.29 = \$183) | R04, R05, R06, R09 | +\$3,863 |
| Switchers paying more | R08 (5 months → 12), R18 (1 → 12) | +\$1,363 |
| Switchers paying less (12-month payers, now with discount) | R13, R15 | −\$341 |

- Deeper discounts add little: they win a few more people, give more away to the loyal ones, and lean harder on the survey bias (D2).
- **Not the recommendation:** with every plan on sale, the discount comes from case 4.

### Case 3 (supporting). Hulu: how much is it worth to people, at each price level

A person pays $+x$ for Hulu if Hulu adds at least as many points as they lose going from the Disney+ price $B$ to $B + x$ on their own price curve (their **reservation price**). Equivalently, they rate D+ & Hulu at $B + x$ at least as high as D+ alone at $B$:

$$
\text{Hulu revenue per month} = \text{Hulu upcharge} \times \text{people for whom}\;\big(\text{Hulu points} \ge \text{points lost going from } B \text{ to } B + \text{upcharge}\big)
$$

Simplified on purpose: no 50 bar and no months, just who would pay the extra.

**Repeated at every Disney+ price.** We run it for every base price $B$ from \$9.99 to \$21.49 (\$0.50 steps), with the upcharge up to \$21.99 − $B$, and for each $B$ find the upcharge that brings in the most.

**Two forces to read in the output:**
- **Points get cheaper at higher prices** (1 point ≈ \$0.20 at the bottom, \$0.47 at the top), so the same Hulu points are worth more dollars when Disney+ is dear.
- **The room to charge shrinks** at higher prices, because the bundle can't go above \$21.99, the top tested price. At high $B$ the cap, not behaviour, limits the upcharge.

**Output: sensitivity by price level** (`case3_hulu_by_price`; every \$0.50 in the sheet, selected rows here)

| Disney+ price | Best upcharge | Bundle price | Would pay it | Revenue per 100 / month | Cap binds? |
|---|---|---|---|---|---|
| \$9.99 | +\$6.50 | \$16.49 | 6 of 19 | \$205 | no |
| \$11.99 | +\$7.00 | \$18.99 | 5 of 19 | \$184 | no |
| **\$13.99** | **+\$7.50** | **\$21.49** | **7 of 19** | **\$276** | no |
| \$15.99 | +\$6.00 | \$21.99 | 8 of 19 | \$253 | yes |
| \$17.99 | +\$4.00 | \$21.99 | 11 of 19 | \$232 | yes |
| \$19.99 | +\$2.00 | \$21.99 | 15 of 19 | \$158 | yes |

**What it shows:**
- **Up to about \$14, a big upcharge (+\$6.50 to +\$7.50) paid by a few** (5-7 of 19, the Hulu lovers). Charging the fans a lot beats charging everyone a little.
- **From about $14.50 the $21.99 ceiling binds at almost every price:** the best upcharge is all the room left, and more people pay it (up to 15 of 19 at \$19.99), because points are cheap at high prices.
- **Hulu revenue peaks around \$15** (\$295 at \$14.99) and falls after, as the room under the ceiling shrinks. Above \$14.50 the read is limited by the prices we tested, not by what people would pay.
- At \$13.99, a softer +\$2.50 keeps 12 of 19 and brings \$158.

**Revenue, not profit**: we have no data on what Hulu costs Disney or on standalone Hulu subscribers the bundle would cannibalise.

**Not the recommendation:** in the full line-up the upcharge comes from case 4.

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
4. **Benchmark:** plug the one-by-one optima into the 4-plan line-up: case 1's ad and premium prices, plus the discount and upcharge that cases 2 and 3 find **at case 1's premium price**. If the joint optimum beats them, setting prices together matters.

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

- **Joint vs one-by-one:** **\$12,692** per 100 respondents a year, vs **\$10,781** with the one-by-one prices (ads \$11.49, premium \$16.49, the 22.5% discount and +\$4.50 Hulu that cases 2 and 3 give at \$16.49). That's **+18% from setting prices together**: +11% from pricing the 4 plans jointly and +6% more from putting Hulu on both tiers. Each case on its own ignores the other plans (e.g. case 2 assumed there was no ad plan).
- **The premium monthly plan is an anchor:** nobody buys it, and it makes the annual plan and the bundles look cheap.
- **Hulu goes in cheap (+\$2):** in the full line-up its job is to win subscribers on both tiers, not to be sold on its own.

**Which segment picks which plan:**
- the Hulu fan takes the bundle without ads
- the annual lover and both ad-averse take the annual plan
- the price-first spread across annual (33%), ads (13%), bundle with ads (13%), bundle without ads (13%) and none (27%)

---

## 7. Block D: can we trust it? (5 checks)

| Question | Check | What it does | Preliminary result |
|---|---|---|---|
| **Is the data good?** | **D1. Price sanity** | All else equal, does each person's rating fall at every price step? | 68% at every step; **100%** prefer \$9.99 to \$21.99. Flagged: R02, R04, R12, R14, R16, R19 (bumps in the middle; R16 fits worst, $R^2$ = 0.2). Kept and flagged: in a real study we'd review or drop them |
| | **D2. Annual consistency** | Do people who'd pay only 1-3 months still take the 12-month plan? | 3 of 5 do. Three people who say they'd pay 2-5 months a year (R04, R05, R09) take a 12-month plan → case 2 and the annual share in the line-up are a best case |
| **Does the model predict?** | **D3. Holdout card** | Training / test: fit on 15 cards, predict the 16th, for every card and person | Average error 14.5 points vs 23.2 for a naive guess (the person's average); 82% on the right side of 50 |
| | **D4. Current subscribers** | At today's prices, do they get the plan they have? If their price rose \$2, does the model predict what they said? | Only 2 subscribers covered. +\$2 reaction: 2 of 2 right. Plan today: 0 of 2 (today's prices are placeholders). Direction right: those who'd keep their plan care least about price (price importance 25% vs 68% for those who'd downgrade) |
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
| Starting price for WTP | $P_0$ | \$13.99 | Middle of the tested range (cases 2 and 3 no longer depend on one starting price: they sweep every level) |
| Hulu with ads, if offered | | ad plan price + the same Hulu upcharge as premium | Our choice: one Hulu price rule, easy to explain |
| Today's price of each plan (status quo, D4) | $P^{\text{now}}$ | Placeholders | Disney+ website |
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
2. **Replace the §8 placeholders** with desk research, starting with today's Disney+ prices.
3. **Charts:** build the ones in [data visualization](data-visualization.md) (the price curve is done).
4. **Check why three form questions come back empty** (§2).
