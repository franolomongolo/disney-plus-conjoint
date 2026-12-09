"""Is Hulu worth more as a free hook or as a charge on the ad tier? And does the short-term move work with the ad
bundle held at $12.99 (no zigzag before a free-Hulu 2027)? Same scorecard as Exhibit 6, repo code.
Every menu keeps Premium $21.49, Disney+ & Hulu without ads $21.99 and the annual plan at 16.6% off, as today.
Run:  python scripts/report_checks/check_hulu_price_ad_tier.py
"""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src")); os.chdir(REPO / "notebooks")
import numpy as np, pandas as pd
from conjoint import load_study
from conjoint.scenarios import menu, today_menu, short_term_menu, revenue_vector, menu_revenue, N_BOOT, SEED, CALIBRATION_BARS, who_moves
st = load_study(); E = st.E; rid = st.ok["rid"].to_numpy()
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, E.n, E.n), minlength=E.n) for _ in range(N_BOOT)])
today = today_menu(); t_rev, t_c = revenue_vector(E, today)

def paid_months_watched(c, plans, r):
    r = r.copy()
    for k, (h, na, an, P) in plans.items():
        if an:
            i = c == k; r[i] = P * E.M[i]
    return r

def card(name, plans):
    r, c = revenue_vector(E, plans)
    g = W @ (r - t_rev) * 100 / E.n
    row = dict(lineup=name, revenue=E.per100(r), gain=E.per100(r) - E.per100(t_rev), pct=E.per100(r) / E.per100(t_rev) - 1,
               subscribing=(c != "none").mean(), beats=(g > 0).mean())
    for T in CALIBRATION_BARS[1:]:
        rt, _ = revenue_vector(E, today, T); rs, _ = revenue_vector(E, plans, T)
        row[f"bar{T}"] = E.per100(rs) - E.per100(rt)
    for k in ("ads_0.12", "ads_0.45"):
        row[k] = menu_revenue(E, plans, k) - menu_revenue(E, today, k)
    row["months_watched"] = E.per100(paid_months_watched(c, plans, r)) - E.per100(paid_months_watched(t_c, today, t_rev))
    stress = [row[k] for k in row if k.startswith("bar") or k.startswith("ads_") or k == "months_watched"] + [row["gain"]]
    row["lowest"] = min(stress)
    return row

d = 0.1663
print("short_term_menu() =", short_term_menu())
V = [("Short-term move as reported: $11.99, ad bundle $13.49 (Hulu +$1.50)", short_term_menu()),
     ("Short-term, ad bundle held at $12.99 (Hulu +$1.00)", menu(11.99, 21.49, d, 1.00, 0.5)),
     ("Short-term, ad bundle $12.49 (Hulu +$0.50)", menu(11.99, 21.49, d, 0.50, 0.5)),
     ("$9.99 ad plan, Hulu free (C's ad tier)", menu(9.99, 21.49, d, 0.00, 0.5)),
     ("$9.99 ad plan, Hulu +$0.50 (bundle $10.49)", menu(9.99, 21.49, d, 0.50, 0.5)),
     ("$9.99 ad plan, Hulu +$1.00 (bundle $10.99)", menu(9.99, 21.49, d, 1.00, 0.5)),
     ("$9.99 ad plan, Hulu +$1.50 (bundle $11.49)", menu(9.99, 21.49, d, 1.50, 0.5)),
     ("$9.99 ad plan, Hulu +$2.00 (bundle $11.99)", menu(9.99, 21.49, d, 2.00, 0.5)),
     ("$9.99 ad plan, Hulu +$3.00 (bundle held at $12.99)", menu(9.99, 21.49, d, 3.00, 0.5))]
pd.set_option("display.width", 250)
tab = pd.DataFrame([card(n, p) for n, p in V]).set_index("lineup")
print(tab.round(3).to_string())
for n, p in V[3:5] + V[6:7]:
    print(f"\nwho moves, {n}:"); print(who_moves(E, today, p, rid)[1].to_string())
