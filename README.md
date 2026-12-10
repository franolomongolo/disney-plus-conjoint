# How should Disney+ price its plans? A conjoint study

MKT 608 Pricing Analytics & Strategy (Prof. Krishna) · Michigan Ross · Group 9 · Fall 2026

> **Status: final (9 Dec 2026).** The survey is closed: 26 responses, 25 used. This repository backs our final report; every number in it comes from the code here.

## The recommendation

Revenue per 100 respondents a year; today's line-up earns \$9,324 in the simulation.

- **Now: the short-term move.** Ad plan \$12.49 → \$11.99 and Disney+ & Hulu with ads \$12.99 → \$13.49; Premium, the ad-free bundle and the annual plan unchanged. +\$767 (+8%), above today under every stress test, beats today in 92% of 1,000 resamples.
- **2027, after a market test: one \$9.99 ad plan with Hulu included** ("C's ad tier"), replacing both ad plans; the rest of the menu unchanged. +\$1,338 (+14%), at least +\$868 under every stress test, beats today in 88% of resamples. Test \$8.99 / \$9.99 / \$10.99 first, because \$9.99 is the edge of the tested range.
- **Not B. Annual lock-in** (+25% on paper): 88% of its gain comes from people who watch six months or less prepaying a year, and at bar 75 (one of the two bars that bracket the real 24% subscribing) it falls below today.

Where each number comes from: scenarios A, B and C and the short-term move in [notebook 08](notebooks/08_scenarios.ipynb) and `outputs/summary.md`; C's ad tier, the Hulu-price and two-plan variants in [`scripts/report_checks/`](scripts/report_checks/), with their saved output in [`docs/report-checks/`](docs/report-checks/).

## The question

Disney+ sells plans that differ on four things: **content** (Disney+ alone or with Hulu), **ads** (with or without), **commitment** (month to month or a 12-month plan) and **price**. We want to know which line-up of plans, at which prices, makes Disney the most money, and who each plan is for.

## What we did

1. **Survey (ratings-based conjoint).** Each respondent rated 16 plan cards from 1 to 100, where 50 means "I would subscribe". The cards cover the four attributes in a balanced design, with prices of \$9.99, \$13.99, \$17.99 and \$21.99.
2. **One regression per person** (Krishna, Session 5). It turns each person's 16 ratings into utilities: how many points Hulu, no ads, the annual plan and each price level are worth *to them*. Each person's own **price curve** (the points each tested price is worth, joined by straight lines) converts utilities into **willingness to pay in dollars**. A dollar matters more at low prices, so we never use one "points per dollar" for the whole range.
3. **Market simulator.** Show every respondent a line-up of plans. Each person picks the plan they rate highest, if that rating is at least 50. Then add up the revenue (we have no cost data, so every case maximises revenue):

$$
\text{Yearly revenue per person} = \text{monthly price} \times \text{months paid} + \text{ad revenue per month} \times \text{months watching}
$$

   Months watching and weekly viewing hours come from the survey. Months paid = months watching on a monthly plan, 12 on the annual plan. Ad revenue per month = weekly viewing hours × 4.33 × \$0.24 per viewing hour (4 ad minutes × 2 ads × \$30 CPM / 1,000).
4. **Search for the best prices**, first one decision at a time (Q1-Q3, at today's prices) and then all prices together.
5. **Three scenarios instead of one lucky peak (Q4).** With 25 respondents one person moves revenue by \$400-600 per 100, so we bootstrap the respondents (1,000 resamples), keep the line-ups that stay near the best (two stable zones), and compare three scenarios with today's line-up on one scorecard: fine-tune, annual lock-in (zone Z1), cheap ads (zone Z2).

## The analysis in four blocks

First what customers value (A), then who they are (B), then the pricing decisions built on both (C), and finally whether we can trust the results (D).

| Block | Question | Notebook |
|---|---|---|
| **Data** | Who answered, and can we trust each answer? | [00 Data and quality](notebooks/00_data_quality.ipynb) |
| **A. Basic conjoint** | What do customers value, and what is each feature worth in \$? | [01 What customers value](notebooks/01_what_customers_value.ipynb) |
| **B. Segments** | What customer groups exist, who is in each, and what would each pay for? (each person goes to the attribute that matters most to them) | [02 Segments](notebooks/02_segments.ipynb) |
| **C. Business cases** | Ad tier at today's prices: how many does it win, how many does it cannibalise? (supporting) | [03 Ad tier](notebooks/03_ad_tier.ipynb) |
| | Annual plan: is today's 16.6% discount well set? (supporting) | [04 Annual](notebooks/04_annual.ipynb) |
| | Hulu bundle: is today's +\$0.50 upcharge right? (reservation-price cascade; supporting) | [05 Bundle](notebooks/05_bundle.ipynb) |
| | Full line-up (the search): all prices at once, Hulu only with premium or on both tiers, how flat is the top? | [06 Full line-up](notebooks/06_full_lineup.ipynb) |
| **D. Checks** | Is the data good, does the model predict, do the results hold? (D1–D5) | [07 Can we trust it?](notebooks/07_can_we_trust_it.ipynb) |
| **Q4. Recommendation** | Stable zones (bootstrap) → three scenarios on one scorecard vs today → who moves, risks, proposed recommendation | [08 Scenarios](notebooks/08_scenarios.ipynb) |

Each notebook starts with its business question, its formula and the assumptions it uses, so it can be read on its own. Outputs are saved in the notebooks, so GitHub shows the results without running anything.

Every assumption is in `config.toml`, and each notebook states the equations and assumptions it uses.

## Repository map

```
├── config.toml          every number we assumed (ad revenue, today's prices, grids) in one place
├── data/                survey responses, anonymized
├── docs/                figures/ (charts), report-checks/ (saved output of scripts/report_checks/)
├── notebooks/           one notebook per block: the story, tables and charts
├── src/conjoint/        the analysis code; every number is computed here, once
│   ├── load.py          read the survey export, parse the 16 cards
│   ├── model.py         one OLS per respondent: utilities, WTP (off each price curve), importance
│   ├── engine.py        market simulator: utility of any plan, choice rule, yearly revenue
│   ├── segments.py      segment = attribute with the highest importance, then one pooled regression per segment
│   ├── cases.py         business cases 1–4 (cases 1-3 at today's prices; case 3 = Hulu reservation-price cascade; case 4 = exhaustive grid search, Hulu placement, vs today's line-up)
│   ├── checks.py        checks D1–D4 (price sanity, annual consistency, holdout card, current subscribers); D5 lives in blocks.py
│   ├── scenarios.py     Q4: zone grid + bootstrap, the three scenarios, scorecard, who moves
│   ├── blocks.py        the blocks as functions (A-D, and S for the Q4 scenarios); the notebooks and the report call these
│   ├── charts.py        charts for the deck (price curve → docs/figures/)
│   └── report.py        full run → outputs/results.xlsx + outputs/summary.md
├── scripts/
│   ├── anonymize_export.py      raw Google Forms export -> anonymised file in data/
│   ├── run_all.py               full report in one command
│   ├── execute_notebooks.py     re-run every notebook and save its outputs
│   ├── check_global_optimum.py  one-off exhaustive check of the case 4 optimum (~30 s)
│   └── report_checks/           extra line-ups in the final report (short-term move, C's ad tier,
│                                Hulu price on the ad tier, two-plan C, new annual plans, Hulu dislike)
└── tests/               test_regression.py: key results on a frozen copy of the data (tests/fixtures/) must not
                         change by accident · test_invariants.py: what must hold for any data
```

## How to run it

Requires Python 3.11 or newer. Results are identical on numpy 1.26 / pandas 2.3 and numpy 2.5 / pandas 3.1: predicted ratings are rounded to 9 decimals before the bar of 50 is applied, so float noise can't flip a rating that sits exactly at 50.

```bash
pip install -r requirements.txt
python scripts/run_all.py              # full report (a few seconds)
python scripts/execute_notebooks.py    # refresh the outputs stored in the notebooks
python -m unittest discover tests      # check that the key results still match
python scripts/report_checks/check_hulu_price_ad_tier.py   # e.g. C's ad tier and the short-term move
```

**New survey responses:** save the raw export in `data/raw/` (git ignores it), run `python scripts/anonymize_export.py data/raw/<file>.csv data/<date>_responses.csv`, point `[data] responses` in `config.toml` to the new file, then run the three commands above. The regression test keeps passing (it uses frozen data); the invariant tests check the new data.

To explore the analysis interactively, open any notebook in Jupyter or VS Code. To change an assumption, edit `config.toml` and re-run.

## Assumptions and caveats

- **Revenue, not profit.** We have no cost data (cost per subscriber, Hulu's content cost, cannibalised Hulu subscribers), so every case maximises revenue. The price of an ad viewing hour is the only outside number (in `config.toml`); the stress test in notebook 03 shows no recommended price changes between \$0 and \$0.24 per viewing hour.
- **The annual plan is an upper bound.** The survey showed the 12-month plan as a monthly price, so some people may have rated it as if they could still cancel. Check D2 measures how much this matters.
- **Small sample.** With about 25 respondents, segments of 1-2 people are illustrations, not segments, and single respondents move results.
- **Stated intent.** People overstate whether they'd subscribe; check D5 (bar at 70 instead of 50) shows prices would be lower, so read ours as the top of the range.
