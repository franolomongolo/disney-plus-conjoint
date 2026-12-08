# Executive summary: how should Disney+ price its plans?

> MKT 608 · Group 9 · Working draft (6 Dec 2026). Full method, every calculation and the results: [discovery doc](discovery-doc.md).
>
> **Update 8 Dec 2026:** the data is final (25 respondents used) and the recommendation now comes from three scenarios tested against today's line-up ([notebook 08](../notebooks/08_scenarios.ipynb), numbers in `outputs/summary.md`). Numbers below are the 6 Dec snapshot until this summary is rewritten.

## 1. Objectives

**Business question:** which plans should Disney+ sell, at which prices, to bring in the most revenue, and who is each plan for?

| # | Question | What we deliver |
|---|---|---|
| **A** | What do customers value? | What each feature is worth in \$ and what drives the choice |
| **B** | Who are our customers? | Customer groups, their size and what each one wants |
| **C1** | In today's line-up, do the plans with ads pay off? | Market share with and without the ad plans, and how many they win vs take from plans without ads |
| **C2** | Is today's annual discount well set? | Today's discount vs every other one: who takes it and where the extra revenue comes from |
| **C3** | Is today's Hulu upcharge right? | How many would pay each Hulu upcharge (reservation prices), today's included |
| **C4** | What is the best full line-up? | **The recommended plans and prices** vs today's, including whether Hulu goes only with premium or with ads too |
| **D** | Can we trust it? | Checks on the data, the model and the results, and how to run a stronger survey |

## 2. The survey

- **Ratings-based conjoint.** Each respondent rated 16 Disney+ plans from 1 to 100 (**50 = "I would subscribe"**).
- **Four attributes:** content (Disney+ alone or with Hulu) · ads (with or without) · commitment (monthly or 12-month) · price (\$9.99 / \$13.99 / \$17.99 / \$21.99).
- **Orthogonal design:** 16 of the 32 possible plans, so the model can score all 32.
- **Profile questions:** months a year they'd pay, weekly viewing hours, reaction to a +\$2 rise, student, kids, current plan.
- **Sample:** 25 usable responses so far (7 Dec), mostly Ross students. We report shares and revenue per 100 respondents.

## 3. The model

One engine answers every question. It has two outputs: **utility** (what each person would choose) and **revenue** (what Disney makes from those choices).

### Utility: what each person would choose

One regression per person turns their 16 ratings into points for each feature and each price. Prices are read off each person's own price curve, because a dollar weighs more at low prices than at high ones.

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

### Revenue: what Disney makes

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

### Optimisation

The choice rule gives a **simulated market share**: the share of respondents who pick each plan, or none. We use it as our proxy for demand, and the revenue formula turns it into dollars.

For every combination of prices: build the menu → simulate the market share (utility + choice rule) → apply the revenue formula → keep the prices that bring in the most. We try every combination on a grid (exhaustive search), because revenue jumps when people switch plans and linear programming can't handle that.

### Assumptions

1. Each person picks at most one plan, and only subscribes if it scores 50 or more.
2. Prices stay within \$9.99-\$21.99, the range we tested.
3. The annual plan is paid for 12 months; monthly plans for the months they'd watch.
4. Ads earn \$0.24 per viewing hour (4 ad minutes per hour, 30-second ads, \$30 CPM), only on ad plans.
5. Hulu costs the same upcharge on both tiers.
6. **Revenue, not profit:** we have no cost data.

## 4. The analyses

### A. What customers value

Average points per feature and price, the price curve, what each feature is worth in \$ (WTP), what drives the choice (importance), demand at each price, and market share with today's line-up.

### B. Who our customers are

We cluster respondents on what drives their choice: k-means on each person's importance of price, ads, Hulu and commitment. The working hypothesis is three groups (value seekers, pure price, ad-averse), to be confirmed with the final sample. For each group: size, profile, what they'd pay for and which plan they pick.

### C. Business cases

Each case is the same model with a different menu. Cases 1-3 start from **today's Disney+ prices** (the US price list after the Sept 2026 increase) and look at one decision each; case 4 moves every price at once.

| Case | Menu | What we look at | Role |
|---|---|---|---|
| **1. Ad tier** (supporting) | Today's line-up with vs without its two ad plans, at today's prices | Market share of each menu | How many new subscribers the ad plans win vs how many they take from plans without ads |
| **2. Annual** (supporting) | Today's line-up at today's prices; only the annual price moves | Today's discount vs every other discount | Is today's discount well set, or would another bring more? |
| **3. Hulu** (supporting) | Disney+ alone vs Disney+ & Hulu, at today's price | Today's upcharge vs every other upcharge | How many would pay each upcharge (reservation prices): could Disney charge more for Hulu? |
| **4. Full line-up** | Every plan at once; Hulu only with premium, or with ads too | All four prices + where Hulu goes | **The recommendation**, compared with today's line-up |

**Only case 4 sets final prices.** Cases 1-3 explain behaviour around today's set-up; their answers ignore the other plans. Case 4 compares the recommended line-up with today's and shows which customer group picks which plan.

The conjoint says which plan each person would pick, and the plan sets how they pay: 12 months on the annual plan, the months they'd watch on a monthly one (from the survey). We use the simulated plan rather than each person's current plan, because only 2 respondents are current subscribers.

### D. Can we trust it?

| Check | What it tests |
|---|---|
| **D1. Price sanity** | Does each person's rating fall as price rises? |
| **D2. Annual consistency** | Do people who'd pay only a few months still take a 12-month plan? |
| **D3. Holdout card** | Hide one card, predict it from the other 15 |
| **D4. Current subscribers** | Does the model predict what subscribers said they'd do after a +\$2 rise? |
| **D5. Stricter bar** | Do the prices hold if "would subscribe" means 70 instead of 50? |

The revenue formula is also stress-tested: rebuilt by hand, and rerun with ads worth \$0 to \$0.45 per viewing hour.

We close with the survey's limits (a low-stakes class survey) and how we'd run a stronger one: show the annual plan as the real 12-month charge, incentive-aligned and choice-based questions, behaviour instead of intention, careless-answer filters, a bigger sample, and a live A/B price test.

## 5. Next steps

1. More responses, especially current subscribers, then rerun everything.
2. Confirm the customer groups (k-means on importances) with the final sample.
3. A better ad-revenue estimate.
4. Build the charts for the deck.
