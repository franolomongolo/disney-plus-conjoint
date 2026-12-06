# Executive summary: how should Disney+ price its plans?

> MKT 608 · Group 9 · **Preliminary** (6 Dec 2026): 19 usable responses. The method is final; the numbers will move as more responses come in. Full method and every formula: [discovery doc](discovery-doc.md).

## The answer so far

1. **Price drives half of every decision.** Hulu and no ads are worth about **\$3 a month each** to the typical respondent.
2. **Launch the ad tier.** A cheaper plan with ads (\$11.49) plus a premium plan (\$16.49) makes **18% more** than selling one plan. It wins 5 new subscribers for every 1 premium subscriber it moves down.
3. **An annual plan at 15% off adds profit, but treat it as a best case.** Almost all of the gain comes from people who'd only pay a few months a year committing for 12. The survey made that commitment look easier than it is.
4. **Hulu: either charge a lot to a few or a little to almost everyone.** +\$6.50 to the few who love Hulu, or +\$2 that 3 out of 4 would pay.
5. **Set all prices together.** Doing so beats setting them one at a time by **6.5%**. Recommended line-up: ads **\$11.99** · premium **\$18.99** · annual **25% off** (\$14.24/month) · Disney+ & Hulu **\$19.99**.
6. **Read every price as the top of the range.** If people overstate how likely they are to subscribe, the best prices drop by \$1-4.

---

## How we did it (in one paragraph)

Each respondent rated 16 Disney+ plans from 1 to 100 (50 = "I would subscribe"). The plans varied on content (Disney+ alone or with Hulu), ads, commitment (monthly or 12 months) and price (\$9.99-\$21.99). One regression per person tells us how many points each feature is worth to **that** person; dividing by how many points a dollar is worth turns that into **dollars a month**. With everyone's preferences in hand we build a **market simulator**: show any line-up of plans, each person picks their favourite if it scores at least 50, and add up the money. Then we try every price combination and keep the most profitable.

---

## A. What do customers value?

| | Hulu | No ads | 12-month plan |
|---|---|---|---|
| Share who like it | 84% | 89% | 32% |
| Worth to the typical person | **\$2.85/month** | **\$3.05/month** | needs a \$0.41 discount |

- **What drives the choice:** price 50% · Hulu 21% · ads 20% · commitment 10%.
- **Demand is very price-sensitive.** Disney+ with ads: 53% would subscribe at \$9.99, only 16% at \$13.99.
- **Commitment barely matters to respondents**, which is not realistic. See "Biases" below.

## B. Who are our customers?

We put each person in the group of the attribute that matters most to them.

| Group | People | What they are like |
|---|---|---|
| **Price-first** | 15 of 19 | Price is 65% of their decision; Hulu and no ads worth ~\$3 each |
| **Ad-averse** | 2 | Would pay ~\$26 a month to avoid ads |
| **Hulu fans** | 1 | Hulu worth ~\$30 a month to them |
| **Annual lovers** | 1 | The only one who clearly prefers the 12-month plan |

**So what:** a **price-driven** market with a small premium tail. The 1-2 person groups are illustrations; more responses will tell us whether they are real segments.

*Why not k-means (a statistical clustering method)?* With 19 people it only grouped 3 outliers together. The rule above is simpler and tells the same story.

## C. Business cases

### 1. Should Disney+ offer a cheaper plan with ads?

**Yes.** Best pair: ads **\$11.49** + premium **\$16.49** → **\$6,496** a year per 100 respondents, vs \$5,495 with premium alone (best at \$12.99). **+18%.**

- Gain from **new subscribers** (5, all price-first) far outweighs the loss from the **1 subscriber who downgrades**.
- Bonus: once price-sensitive customers have a cheaper option, premium can be priced **higher** (\$16.49 vs \$12.99).

### 2. Should Disney+ offer an annual plan, and at what discount?

**Yes, at 15% off** (\$15.29/month instead of \$17.99) → **+\$4,190** a year per 100 respondents. Deeper discounts don't add more: 25% gives +\$4,006, 35% gives +\$3,810.

**Where the money comes from (and why a 15-35% discount can still make money):**

| Who | Example | Effect per 100 respondents |
|---|---|---|
| **New subscribers**: didn't subscribe monthly, take the annual | 4 people. Each now pays 12 × (\$15.29 − \$2 cost) = **\$159** a year, vs \$0 before | **+\$3,357** |
| **On-and-off subscribers** now locked in for 12 months | R18 went from 1 month to 12; R08 from 5 to 12 | **+\$1,174** |
| **Loyal subscribers** who already paid 12 months and now get the discount | 2 people, each paying \$2.70 a month less | **−\$341** |

A deeper discount wins a few more people, but each is worth less and the loyal ones get a bigger discount, so profit stays flat.

**⚠ Best case.** Most of the gain relies on people who say they'd pay only 2-5 months a year signing up for 12 months to save \$2.70 a month. In real life, few would do that. The survey showed the annual plan as "\$X/month", not "\$12X up front", so people didn't feel the commitment.

### 3. How much extra can Disney+ charge for Hulu?

Each person's value for Hulu is the **most they'd pay** to add it. At an extra charge of $x$, everyone who values Hulu at $x$ or more buys it. We maximise **revenue only**: we don't know what Hulu costs Disney, or how many standalone Hulu subscribers the bundle would cannibalise.

| Extra for Hulu | Bundle price | Would pay | Revenue per 100 / month |
|---|---|---|---|
| **+\$6.50** (revenue max) | \$20.49 | 5 of 17 | **\$191** |
| **+\$2.00** | \$15.99 | 13 of 17 (76%) | \$153 |

**So what:** a small group values Hulu a lot. The choice is between **charging them a lot** and **charging almost everyone a little**. The peak is driven by a few people and will move with more responses.

### 4. The full line-up: all prices at once

| Plan | Price | Who picks it |
|---|---|---|
| Disney+ with ads | **\$11.99** | 21% (price-first) |
| Disney+ no ads, monthly | **\$18.99** | 5% |
| Disney+ no ads, annual | **25% off → \$14.24/month** | 26% (annual lover, ad-averse) |
| Disney+ & Hulu | **\$19.99** (+\$1) | 21% (Hulu fan, price-first) |
| Don't subscribe | | 26% |

- **\$10,097** a year per 100 respondents, vs \$9,477 using the prices from cases 1-3 separately. **+6.5% from pricing the plans together**, because plans steal customers from each other.
- **Premium monthly is mainly an anchor**: few buy it, but it makes the annual plan and the bundle look like a deal.
- **Hulu goes in almost free (+\$1)**: in a full line-up its job is to win and keep subscribers.
- **Each segment picks its own plan**, which is what a good line-up should do.

## D. Can we trust it?

| Question | Check | Result | Verdict |
|---|---|---|---|
| Is the data good? | **D1.** Does each person's rating fall as price rises? | Everyone prefers \$9.99 to \$21.99; 68% fall at every step. 6 people have bumps in the middle | ✅ Kept and flagged; a real study would review them |
| | **D2.** Do people who'd pay 1-3 months still take a 12-month plan? | 3 of 5 do | ⚠ Annual bias confirmed: case 2 is a best case |
| Does the model predict? | **D3.** Hide one card, predict it from the other 15 | Off by 14.5 points on average vs 23.2 for a naive guess; 82% correct on subscribe / not | ✅ |
| | **D4.** Does it predict what current subscribers said they'd do if their price went up \$2? | 2 of 2 correct (only 2 subscribers so far) | ✅ (tiny sample) |
| Do the results hold? | **D5.** Raise the "would subscribe" bar from 50 to 70 | Prices drop \$1-4, profit −35% | ⚠ Our prices are the top of the range |

## Biases and assumptions to state upfront

- **Sample**: mostly Ross students, more price-sensitive than the average subscriber. We report **shares** and **per 100 respondents**, not \$ millions.
- **The annual plan was shown as a monthly price**, so respondents underweighted the 12-month commitment. Annual results are a **best case**.
- **Stated intent**: people overstate whether they'd subscribe (see D5).
- **Numbers not from the survey** (to be replaced with research): \$2 cost per subscriber per month, \$0.12 ad revenue per hour watched, 50% of streaming time on Disney+, today's Disney+ prices.

## What we need next

1. **More responses**, especially current subscribers. Then rerun everything (one command).
2. **Today's Disney+ prices** and better cost and ad-revenue numbers.
3. **Charts** for the deck.
