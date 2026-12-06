# Executive summary: how should Disney+ price its plans?

> MKT 608 · Group 9 · **Preliminary** (6 Dec 2026): 19 usable responses. The method is final; the numbers will move as more responses come in. Full method and every formula: [discovery doc](discovery-doc.md). Chart specs: [data visualization](data-visualization.md).

Each section stands on its own: what it covers, how we do it (formula and assumptions), and what we found.

---

## 1. The survey

*In this section: what we asked, how the plan cards were built, and who answered.*

- **The task.** Each respondent rated 16 Disney+ plans from 1 to 100, where **50 = "I would subscribe"**.
- **The attributes on each card:**
  - Content: Disney+ alone or Disney+ & Hulu
  - Ads: with or without
  - Commitment: monthly or 12-month plan
  - Price: \$9.99 / \$13.99 / \$17.99 / \$21.99
- **Orthogonal design.** The attributes give 2 × 2 × 2 × 4 = 32 possible plans; each person rated 16 of them. Because the attributes vary independently of each other, the model can still score **all 32**, including combinations nobody saw on a card.
- **Balanced on price.** Each price appears on 4 cards, always with the same mix of Hulu / ads / commitment. This is what lets us read the effect of price like for like (section 2).
- **Profile questions we use:**
  - **months watching:** how many months a year they'd keep paying, month to month
  - **weekly viewing hours** on the streaming service they watch most (asked to everyone, including people without Disney+)
  - reaction to a **+\$2** price rise, student, kids, Disney+ status and current plan
- **Who answered.** 20 responses, 19 usable (one person gave every card the same rating). Mostly Ross students, so more price-sensitive than the average subscriber. We report **shares** and **revenue per 100 respondents**, not \$ millions.

## 2. The conjoint model: what customers value and what they'd choose

*In this section: how we turn each person's 16 ratings into points for each feature and price, the price curve, what each feature is worth in dollars, what drives the choice, and the rule that turns points into a choice. Ratings only: no money yet.*

### One regression per person

$$
\text{Rating} = \text{baseline} + \text{Hulu points} \cdot \mathbb{1}[\text{Hulu}] + \text{no-ads points} \cdot \mathbb{1}[\text{no ads}] + \text{annual points} \cdot \mathbb{1}[\text{annual}] + \text{points for each price} \cdot \mathbb{1}[\text{that price}] + \text{error}
$$

- $\mathbb{1}[\cdot]$ = 1 if the card has that feature (or price), 0 if not. Prices: \$9.99, \$13.99 and \$17.99, each measured against \$21.99. The baseline is the plan with none of them: Disney+ alone, with ads, monthly, \$21.99.
- Each "points" number is how much that feature or price moves **that person's** rating, everything else equal.
- One regression per person, not one for everybody: averaging people with opposite tastes hides both.

### The price curve: a dollar matters more at low prices

**How we get it.**
- **Like for like.** Because each price sits on 4 cards with the same mix of the other attributes, a person's points at \$9.99 equal the average of their 4 cards at \$9.99 minus the average of their 4 cards at \$21.99. The gap is the pure price effect.
- **Between tested prices** we join the points with straight lines. We never go outside \$9.99-\$21.99.
- **One curve per person.** The average curve (chart A1) weights everyone equally.

**What we found (average curve):**

| Price step | Points lost per \$1 | 1 point is worth |
|---|---|---|
| \$9.99 → \$13.99 | 5.0 | \$0.20 |
| \$13.99 → \$17.99 | 3.1 | \$0.32 |
| \$17.99 → \$21.99 | 2.1 | \$0.47 |

A dollar hurts more than twice as much at low prices as at high ones, so a single "points per dollar" for the whole range would get every step wrong. **Everything uses each person's own curve.**

### What each feature is worth, and what drives the choice

**How we compute WTP.** We start from \$13.99: how far can the price rise before the rating drops by as many points as the feature adds? Measured on each person's own curve.

| | Hulu | No ads | 12-month plan |
|---|---|---|---|
| Share who like it | 84% | 89% | 32% |
| Worth to the typical person (median) | **\$2.82/month** | **\$6.31/month** | needs a \$0.26 discount |
| Value it beyond what we tested (> +\$8) | 32% | 42% | |

- **What drives the choice (importance):** price 50% · Hulu 21% · ads 20% · commitment 10%.
- **No ads is worth more than Hulu** in dollars, even though both add a similar number of points. Points are cheap above \$13.99 (1 point ≈ \$0.32-0.47), and no ads adds a few more points.
- **Commitment barely matters to respondents**, which is not realistic (see section 6, D2).

### Utility of any plan, and the choice

The same formula scores **any** plan, at any price in the range, whether or not it was on a card:

$$
\text{Utility of a plan} = \text{baseline} + \text{Hulu points} \cdot \mathbb{1}[\text{Hulu}] + \text{no-ads points} \cdot \mathbb{1}[\text{no ads}] + \text{annual points} \cdot \mathbb{1}[\text{annual}] + \text{price points}(\text{plan price})
$$

Price points are read off the person's own price curve. Shown a menu of plans, each person chooses:

$$
\text{Choice} =
\begin{cases}
\text{the plan with the highest utility} & \text{if that utility} \ge 50 \\
\text{no subscription} & \text{otherwise}
\end{cases}
$$

**Assumptions**
1. Each person picks at most **one** plan: the one with the highest utility.
2. They only subscribe if it scores **at least 50** ("would subscribe" on the survey scale). We check 70 too (D5).
3. Prices stay within **\$9.99-\$21.99**, the range we tested.

## 3. Who are our customers?

*In this section: the groups of customers, how we form them and what each one is like.*

**How:** we put each person in the group of the attribute that matters most to them (highest importance, section 2).

| Group | People | What they are like |
|---|---|---|
| **Price-first** | 15 of 19 | Price is 65% of their decision; Hulu and no ads worth ~\$3 each |
| **Ad-averse** | 2 | Would pay more than \$8 extra to avoid ads |
| **Hulu fans** | 1 | Would pay more than \$8 extra for Hulu |
| **Annual lovers** | 1 | The only one who clearly prefers the 12-month plan |

**So what:** a **price-driven** market with a small premium tail. The 1-2 person groups are illustrations; more responses will tell us whether they are real segments.

*Why not k-means (a statistical clustering method)?* With 19 people it only grouped 3 outliers together. The rule above is simpler and tells the same story.

## 4. The revenue formula: what Disney makes

*In this section: how each person's choice becomes dollars, plan by plan, as a function of the prices we set. This is the number every business case maximises. It is **revenue, not profit**: we have no cost data.*

### The formula, plan by plan

The prices we set are the **ad plan price**, the **premium price**, the **annual discount** and the **Hulu upcharge**. What a person brings in a year depends on the plan they choose (section 2):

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

$$
\text{Revenue per 100 respondents} = \frac{100}{\text{respondents}} \times \sum_{\text{respondents}} \text{yearly revenue from each person}
$$

Read across the rows:
- **Monthly plans** pay for the months the person would actually watch.
- **The annual plan** pays 12 months at the discounted price, whatever the person would have watched: that is what locking in buys.
- **Hulu** adds its upcharge to the price of the plan it goes with.
- **Ads** add revenue only on plans with ads, and only in months the person watches.

| Term | Where it comes from |
|---|---|
| **The four prices** | We decide them; the search tries every combination (section 5) |
| **Months watching** | Survey: months a year they'd keep paying, month to month |
| **Weekly viewing hours** | Survey: hours on the streaming service they watch most |
| **\$0.24 per viewing hour** | 4 ad minutes per hour × 2 thirty-second ads × \$30 CPM / 1,000 (assumption) |

**Assumptions**
1. Monthly plans are paid for the months watching; the annual plan for **12**.
2. **Ads earn \$0.24 per viewing hour**, only on plans with ads and only in months they watch.
3. **Revenue, not profit:** no cost per subscriber, no Hulu content cost, no cannibalised Hulu subscribers.

### Example: one respondent who streams 7 hours a week and would pay 4 months a year

| What they pick | What Disney gets in a year |
|---|---|
| Ad plan at \$11.99 | \$11.99 × 4 months + (7 h × 4.33 × \$0.24 = \$7.27 of ads) × 4 months = **\$77** |
| Annual plan at \$12.59/month (no ads) | \$12.59 × 12 months = **\$151** |
| Nothing they'd rate 50+ | **\$0** |

Locking someone like this into 12 months almost doubles what they pay. That is why the annual plan looks so good, and why the survey bias matters (D2).

### Stress test

- **Rebuilt by hand.** We recomputed it person by person from the raw survey answers, and it matches the model to the cent.
- **Units add up:** hours per week → per month → \$ per month → \$ per year.
- **Edge cases behave:** someone who streams 0 hours brings \$0 of ads; annual subscribers pay 12 months but only see ads while they watch.
- **The ad price barely matters.** With ads worth \$0, \$0.12 or \$0.24 per hour, every recommended price stays the same; only revenue moves (−8% at \$0). Only if ads were worth almost double (\$0.45) would the line-up change: a cheaper ad plan (\$9.99) and a dearer no-ads plan (\$20.99).

## 5. Business cases

*In this section: how we search for the best prices, then the four cases one by one, each with its menu, its formula and its result. Cases 1-3 each answer one question; case 4 puts every plan on sale at once and gives the recommended prices.*

### How every case works

Every case runs the same loop with a different menu (slide candidate):

**prices we set** → **menu** of plans → **utility** of each plan for each person (section 2) → **choice** (highest utility, if ≥ 50) → **revenue** (section 4) → sum over people → **keep the prices with the highest revenue.**

- **Exhaustive search.** We try every price combination on a grid and keep the best. Exact on the grid, and it takes seconds.
- **Why not linear programming:** revenue jumps when people switch plans at a price threshold. It isn't a straight-line function, so LP or Solver would get stuck.

| Case | Menu | What we search | Role |
|---|---|---|---|
| 1. Ad tier | Ads monthly + premium monthly | ad plan price, premium price | Should the ad tier exist? |
| 2. Annual | Premium monthly (\$17.99) + premium annual | annual discount | Explains behaviour: who takes the annual plan and why |
| 3. Hulu | Disney+ alone (\$13.99) vs Disney+ & Hulu | Hulu upcharge | Explains behaviour: how much Hulu is worth |
| 4. Full line-up | All plans, Hulu on premium only or on both tiers | all four prices + Hulu placement at once | **The recommendation** |

**Only case 4 sets final prices.** Cases 2 and 3 each isolate one decision to show how people behave; their "best" prices ignore the other plans, so we don't recommend them.

### Case 1. Should Disney+ offer a cheaper plan with ads?

**Menu:** premium monthly alone vs ads monthly + premium monthly. We search both prices (premium always dearer).

**Formula:** the gain from adding the ad plan splits into three parts:

$$
\Delta\text{Revenue} = \underbrace{\text{new subscribers' revenue}}_{\text{won}} \;-\; \underbrace{\text{downgraders} \times (\text{premium price} - \text{ad plan price}) \times \text{months}}_{\text{price lost}} \;+\; \underbrace{\text{downgraders' ad revenue}}_{\text{ads recovered}}
$$

**Result: yes.** Best pair: ads **\$11.49** + premium **\$16.49** → **\$8,222** a year per 100 respondents, vs \$6,495 with premium alone (best at \$12.99). **+27%.**

- Gain from **new subscribers** (5 people, all price-first: +\$3,823) far outweighs the loss from the **1 subscriber who downgrades** (−\$132 of price, +\$191 back in ads).
- Bonus: once price-sensitive customers have a cheaper option, premium can be priced **higher** (\$16.49 vs \$12.99).

### Case 2. How do people react to an annual plan?

*This case explains behaviour; the discount we recommend comes from the full line-up (case 4).*

**Menu:** premium monthly at \$17.99 vs premium annual at \$17.99 × (1 − discount), for discounts from 0% to 40%. No ad plan, on purpose: it isolates the monthly-vs-annual decision. With the ad plan on the menu, the effect mixes with downgrading, which case 4 handles.

**Formula:** no ads on either plan, so the revenue formula (section 4) reduces to price × months paid. For each person:

$$
\text{gain per person} = \underbrace{\$17.99 \times (1 - \text{discount}) \times 12}_{\text{on the annual plan}} \;-\; \underbrace{\$17.99 \times \text{months watching}}_{\text{on the monthly plan (0 if not subscribed)}}
$$

**Result:** an annual plan adds revenue at almost any discount. 15% off (\$15.29/month) already brings **+\$4,885** a year per 100 respondents; the curve is almost flat from 15% to 40% (max +\$5,252 at 37.5%). The extra from deeper discounts comes from even more people signing up for 12 months, exactly what the survey overstates.

**Where the money comes from at 15%:**

| Who | Who exactly | Effect per 100 respondents |
|---|---|---|
| **New subscribers**: didn't subscribe monthly, take the annual | 4 people. Each now pays 12 × \$15.29 = **\$183** a year, vs \$0 before | **+\$3,863** |
| **On-and-off subscribers** now locked in for 12 months | R18 went from 1 month to 12, R08 from 5 to 12 | **+\$1,363** |
| **Loyal subscribers** who already paid 12 months and now get the discount | 2 people, each paying \$2.70 a month less | **−\$341** |

**Why discounts of 15-35% still make money:** a few dollars off is a small price for turning a 0- or 5-month customer into a 12-month one. Beyond 15%, each extra point of discount wins a few more people but gives more away to the loyal ones, so revenue stays flat. **Best case only: see D2.**

### Case 3. How much is Hulu worth to people?

*This case explains behaviour; the upcharge we recommend comes from the full line-up (case 4).*

**Menu:** Disney+ alone at \$13.99 vs Disney+ & Hulu at \$13.99 + upcharge, for people already taking Disney+. Upcharge up to \$8, so the bundle stays within \$21.99.

**Formula:** a person pays the upcharge if Hulu adds at least as many points as they lose going from \$13.99 to \$13.99 + upcharge on their own price curve. That is their **reservation price**. Simplified on purpose: no 50 bar and no months, just who would pay the extra.

$$
\text{Hulu revenue per month} = \text{Hulu upcharge} \times \text{people for whom}\;\big(\text{Hulu points} \ge \text{points lost going from \$13.99 to \$13.99 + upcharge}\big)
$$

**Result:**

| Extra for Hulu | Bundle price | Would pay | Revenue per 100 / month |
|---|---|---|---|
| **+\$7.50** (revenue max) | \$21.49 | 7 of 19 | **\$276** |
| **+\$2.50** | \$16.49 | 12 of 19 (63%) | \$158 |

**So what:** a third of respondents value Hulu more than anything we tested, so revenue keeps rising up to the top of our price range. The real maximum could be even higher, but we can't go beyond prices we didn't test. Hulu splits people into **a few who'd pay a lot and most who'd pay a little**. Revenue only: we don't know what Hulu costs Disney or how many standalone Hulu subscribers the bundle would cannibalise.

### Case 4. The full line-up: all prices at once (the recommendation)

**Menu:** every plan on sale at the same time, built from the four prices:

| Plan | Monthly price | Hulu | No ads | Annual |
|---|---|---|---|---|
| Ads monthly | ad plan price | | | |
| Premium monthly | premium price | | ✓ | |
| Premium annual | premium price × (1 − annual discount) | | ✓ | ✓ |
| Disney+ & Hulu | premium price + Hulu upcharge | ✓ | ✓ | |
| Disney+ & Hulu with ads (if Hulu goes on both tiers) | ad plan price + Hulu upcharge | ✓ | | |

**What we search:**

| Decision | Range |
|---|---|
| **Ad plan price** | \$9.99-\$21.99, \$1 steps |
| **Premium price** | \$9.99-\$21.99, \$1 steps |
| **Annual discount** | 0-40%, 5% steps |
| **Hulu upcharge** | from \$0, \$1 steps, bundle ≤ \$21.99 |
| **Hulu placement** | only with premium, or with premium and with ads |

Two rules: premium costs more than the ad plan, and the annual plan never goes below \$9.99. That gives 2,732 price combinations per Hulu placement, 5,464 in all.

**Formula:** maximise the revenue formula (section 4) over all five decisions at once:

$$
\max_{\text{ad plan price},\ \text{premium price},\ \text{annual discount},\ \text{Hulu upcharge},\ \text{Hulu placement}} \; \text{Revenue per 100 respondents}
$$

**Assumption:** Hulu costs the **same upcharge on both tiers**, one price rule that's easy to explain.

**Where should Hulu go?** The model already knows what people think of Hulu with ads (it scores every combination). The question is whether Disney should **sell** it, so we compare two menus.

| Version | Best prices | Revenue per 100 / year | Subscribe |
|---|---|---|---|
| Hulu only with premium (4 plans) | ads \$11.99 · no ads \$18.99 · annual −25% · Hulu +\$1 | \$11,963 | 74% |
| **Hulu with premium and with ads (5 plans)** | ads \$11.99 · no ads \$17.99 · annual −30% · Hulu +\$2 | **\$12,692 (+6%)** | 79% |

Hulu only with premium does **not** upsell enough people from the ad plan: a \$13.99 Hulu-with-ads bundle wins more price-first viewers than it loses from premium.

**Result: recommended line-up**

| Plan | Price | Who picks it |
|---|---|---|
| Disney+ with ads | **\$11.99** | 11% (price-first) |
| Disney+ & Hulu with ads | **\$13.99** (+\$2) | 11% (price-first) |
| Disney+ no ads, monthly | **\$17.99** | 0% |
| Disney+ no ads, annual | **30% off → \$12.59/month** | 42% (annual lover, ad-averse, some price-first) |
| Disney+ & Hulu, no ads | **\$19.99** (+\$2) | 16% (Hulu fan, some price-first) |
| Don't subscribe | | 21% |

- **\$12,692** a year per 100 respondents. Plugging cases 1-3's prices into the same menu gives \$10,241. **Pricing the plans together: +24%.**
- **Why:** each case on its own ignores the other plans. For example, case 2 assumed there was no ad plan. With all plans on sale, they steal customers from each other, and the prices have to account for that.
- **No-ads monthly is an anchor:** nobody buys it, but it makes the annual plan and the bundles look like a deal.
- **Hulu goes in cheap (+\$2):** in a full line-up its job is to win subscribers on both tiers.
- **Each segment picks its own plan**, which is what a good line-up should do.

## 6. Can we trust it?

*In this section: five checks on the data, the model and the results, why most warnings trace back to the survey, and how we'd run a stronger one.*

| Question | Check | Result | Verdict |
|---|---|---|---|
| Is the data good? | **D1.** Does each person's rating fall as price rises? | Everyone prefers \$9.99 to \$21.99; 68% fall at every step. 6 people have bumps in the middle | ✅ Kept and flagged; a real study would review them |
| | **D2.** Do people who'd pay 1-3 months still take a 12-month plan? | 3 of 5 do | ⚠ Survey bias: case 2 and the annual share in the line-up are a best case |
| Does the model predict? | **D3.** Hide one card, predict it from the other 15 | Off by 14.5 points on average vs 23.2 for a naive guess; 82% correct on subscribe / not | ✅ |
| | **D4.** Does it predict what current subscribers said they'd do if their price went up \$2? | 2 of 2 correct (only 2 subscribers so far). Those who'd keep their plan care least about price. Today's prices are placeholders until we check the price list | ✅ (tiny sample) |
| Do the results hold? | **D5.** Raise the "would subscribe" bar from 50 to 70 | Prices drop: line-up no-ads \$17.99 → \$15.99, ads \$11.99 → \$10.99; revenue −32% | ⚠ Our prices are the top of the range |

### Most of what looks off traces back to the survey

It was a class survey: low stakes, answered quickly, no consequence for a careless answer. That explains the two warnings above:

- **D2 (annual).** Three people who say they'd pay only 2-5 months a year take a 12-month plan for a \$2.70 discount. The annual cards said "\$X/month, 12-month plan", not "\$12X up front", so nobody felt the commitment.
- **D5 (stated intent).** A 50 on a card costs nothing; paying every month does.

### How we'd run a stronger survey next time

1. **Show the real commitment.** Price the annual plan as "\$183 charged today" next to the monthly equivalent.
2. **Make answers count (incentive-aligned conjoint).** Raffle a year of the plan each respondent picks, so choosing carelessly has a cost.
3. **Ask for choices, not ratings.** Show 3 plans plus "none of these" on every screen (choice-based conjoint). That's closer to the real decision and needs no 50-point threshold.
4. **Ask about behaviour, not intention.** "How many months did you actually pay last year?" instead of "would pay", and check those answers come through. Three questions came back empty in this export.
5. **Filter careless answers.** An attention check, a minimum completion time, and a retest card shown twice.
6. **A bigger, broader sample.** Beyond Ross students, and enough people to make segments real.
7. **The gold standard:** a live A/B price test on Disney+'s sign-up page.

## 7. What we need next

1. **More responses**, especially current subscribers. Then rerun everything (one command).
2. **Today's Disney+ prices** and a better ad-revenue estimate.
3. **Charts** for the deck: specs in the [data visualization doc](data-visualization.md).
