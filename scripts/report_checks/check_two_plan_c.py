"""Does scenario C still hold when written as the two-plan menu we recommend? (repo code)
The repo's C keeps five plans: Disney+ with ads $9.99 and Disney+ & Hulu with ads $9.99 (same price), Premium and
the ad-free bundle at $21.99, and an annual plan at $21.99 a month (0% off). Variants:
  free-disposal: Hulu included at no extra cost, so a person who rated Hulu below zero is scored without it
                 (same as offering both at one price); no annual plan
  forced Hulu:   only two plans, everyone scored with Hulu (a negative Hulu rating counts against the plan)
Run:  python scripts/report_checks/check_two_plan_c.py
"""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src")); os.chdir(REPO / "notebooks")
import numpy as np, pandas as pd
from conjoint import load_study
from conjoint.scenarios import menu, today_menu, revenue_vector, menu_revenue, N_BOOT, SEED, CALIBRATION_BARS, who_moves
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
    row = dict(lineup=name, gain=E.per100(r) - E.per100(t_rev), pct=E.per100(r) / E.per100(t_rev) - 1,
               subscribing=(c != "none").mean(), beats=(g > 0).mean())
    for T in CALIBRATION_BARS[1:]:
        rt, _ = revenue_vector(E, today, T); rs, _ = revenue_vector(E, plans, T)
        row[f"bar{T}"] = E.per100(rs) - E.per100(rt)
    for k in ("ads_0.12", "ads_0.45"):
        row[k] = menu_revenue(E, plans, k) - menu_revenue(E, today, k)
    row["months_watched"] = E.per100(paid_months_watched(c, plans, r)) - E.per100(paid_months_watched(t_c, today, t_rev))
    return row

C_repo = menu(9.99, 21.99, 0.0, 0.0, 0.0)
C_free = {"Ads monthly": (0, 0, 0, 9.99), "Bundle with ads": (1, 0, 0, 9.99),
          "Premium monthly": (0, 1, 0, 21.99), "Bundle monthly": (1, 1, 0, 21.99)}
C_forced = {"Bundle with ads": (1, 0, 0, 9.99), "Bundle monthly": (1, 1, 0, 21.99)}
C_forced_annual = dict(C_forced); C_forced_annual["Bundle annual"] = (1, 1, 1, 21.99)
rows = [card("C repo (5 plans, annual at 0%)", C_repo),
        card("C two plans, Hulu free to ignore, no annual", C_free),
        card("C two plans, Hulu forced, no annual", C_forced),
        card("C two plans + annual at 0%, Hulu forced", C_forced_annual)]
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).set_index("lineup").round(3).T.to_string())
neg = (st.ok["hulu"].to_numpy() < 0).sum() if "hulu" in st.ok else None
print("\nrespondents with a negative Hulu part-worth:", neg, "of", E.n)
for nm, pl in [("free", C_free), ("forced", C_forced)]:
    print(f"\nwho moves, {nm}:"); print(who_moves(E, today, pl, rid)[1].to_string())

# Stage 1 of C (ad tier only): $9.99 ad plan with Hulu, ad-free side and annual plan as today
d = 0.1663
S1_free = menu(9.99, 21.49, d, 0.0, 0.5)                       # Disney+ with ads and Disney+ & Hulu with ads both $9.99
S1_forced = {k: v for k, v in S1_free.items() if k != "Ads monthly"}   # only Disney+ & Hulu with ads at $9.99
rows2 = [card("Stage 1: $9.99 ad plan with Hulu (free to ignore)", S1_free),
         card("Stage 1: $9.99 ad plan, Hulu forced", S1_forced)]
print("\n" + pd.DataFrame(rows2).set_index("lineup").round(3).T.to_string())
for nm, pl in [("stage 1 free", S1_free), ("stage 1 forced", S1_forced)]:
    print(f"\nwho moves, {nm}:"); print(who_moves(E, today, pl, rid)[1].to_string())
