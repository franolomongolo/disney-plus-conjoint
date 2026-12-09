"""Numbers the brief needs that the repo does not print (computed with the repo's own code):
  1. Q3 second half: new annual plans Disney does not sell today (annual Disney+ & Hulu, annual with ads),
     added to today's line-up at today's 16.6% discount.
  2. Variants of scenario C that keep the short-term move's logic (Hulu +$1.50 on the ad tier; today's annual discount).
  3. Sample facts on the 25 used respondents (months, churn-and-return, +$2 reaction, kids).
Every line-up gets the repo's scorecard: gain vs today, bootstrap odds (same seed, 1,000 resamples), bars 50-80,
ad revenue $0.12/$0.45, gain from <=6-month viewers, gain if annual plans were paid only for months watched.
Run:  python scripts/report_checks/check_extra_scenarios.py
"""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src")); os.chdir(REPO / "notebooks")
import numpy as np, pandas as pd
from conjoint import load_study
from conjoint.scenarios import (menu, today_menu, short_term_menu, revenue_vector, menu_revenue, STRESS, N_BOOT, SEED,
                                CALIBRATION_BARS, who_moves)
st = load_study(); E = st.E; rid = st.ok["rid"].to_numpy()
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, E.n, E.n), minlength=E.n) for _ in range(N_BOOT)])
today = today_menu(); t_rev, t_c = revenue_vector(E, today)
ANNUAL = lambda name: "annual" in name.lower()

def paid_months_watched(c, plans, r):
    r = r.copy()
    for k, (h, na, an, P) in plans.items():
        if an:
            i = c == k; r[i] = P * E.M[i]
    return r

def card(name, plans):
    r, c = revenue_vector(E, plans)
    g = W @ (r - t_rev) * 100 / E.n
    short = E.M <= 6
    ann = np.array([ANNUAL(x) for x in c])
    row = dict(lineup=name, revenue=E.per100(r), gain=E.per100(r) - E.per100(t_rev),
               pct=E.per100(r) / E.per100(t_rev) - 1, subscribing=(c != "none").mean(),
               beats_today=(g > 0).mean(), p10=np.percentile(g, 10), p90=np.percentile(g, 90))
    for k in ("ads_0.12", "ads_0.45"):
        row[k] = menu_revenue(E, plans, k) - menu_revenue(E, today, k)
    for T in CALIBRATION_BARS[1:]:
        rt, _ = revenue_vector(E, today, T); rs, _ = revenue_vector(E, plans, T)
        row[f"bar{T}"] = E.per100(rs) - E.per100(rt)
    row["from_short_stay"] = (r - t_rev)[short].sum() * 100 / E.n
    row["annual_subs"] = int(ann.sum()); row["annual_short"] = int((ann & short).sum())
    row["gain_months_watched"] = E.per100(paid_months_watched(c, plans, r)) - E.per100(paid_months_watched(t_c, today, t_rev))
    return row, c

pa, pp, d = 12.49, 21.49, 0.1663
lineups = {}
# 1. Q3: new annual plans at today's prices and today's discount
base = dict(today)
a_bundle = dict(base); a_bundle["Bundle annual (no ads)"] = (1, 1, 1, round(21.99 * (1 - d), 2))
a_ads = dict(base); a_ads["Ads annual"] = (0, 0, 1, round(12.49 * (1 - d), 2)); a_ads["Bundle with ads annual"] = (1, 0, 1, round(12.99 * (1 - d), 2))
a_all = dict(a_bundle); a_all.update({k: v for k, v in a_ads.items() if k not in base})
lineups["Q3 + annual D+&Hulu no ads"] = a_bundle
lineups["Q3 + annual ad plans (both)"] = a_ads
lineups["Q3 + all three new annual plans"] = a_all
# 2. reference scenarios and C variants
lineups["Short-term move"] = short_term_menu()
lineups["S0: ad plan $11.99 only (Hulu +0.50 kept)"] = menu(11.99, 21.49, d, 1.0, 0.5)
lineups["S1: Hulu +1.50 on ad plan only (A without the annual change)"] = menu(12.49, 21.49, d, 1.5, 0.5)
lineups["C. Cheap ads (repo)"] = menu(9.99, 21.99, 0.0, 0.0, 0.0)
lineups["C1: C + today's annual discount (premium 21.49, 16.6%)"] = menu(9.99, 21.49, d, 0.0, 0.5)
lineups["C2: C + Hulu +1.50 on ads (prem 21.49, 16.6%, Hulu prem +0.50)"] = menu(9.99, 21.49, d, 1.5, 0.5)
lineups["C3: C + Hulu +1.50 on ads (prem 21.99, 0%)"] = menu(9.99, 21.99, 0.0, 1.5, 0.0)
lineups["C4: ads 9.99 + Hulu +1.00 on ads (prem 21.49, 16.6%)"] = menu(9.99, 21.49, d, 1.0, 0.5)

rows, choices = [], {}
for k, v in lineups.items():
    row, c = card(k, v); rows.append(row); choices[k] = c
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
df = pd.DataFrame(rows).set_index("lineup")
print(df.round(3).T.to_string())
for k in ["Q3 + annual D+&Hulu no ads", "Q3 + all three new annual plans", "C2: C + Hulu +1.50 on ads (prem 21.49, 16.6%, Hulu prem +0.50)"]:
    print("\n### who moves:", k)
    print(who_moves(E, today, lineups[k], rid)[1].to_string())

# 3. sample facts on the 25 used
ok = st.ok
print("\n### sample facts (25 used)")
print("months <=6:", int((E.M <= 6).sum()), " months==12:", int((E.M == 12).sum()), " months NaN (imputed median):", int(ok["months"].isna().sum()))
