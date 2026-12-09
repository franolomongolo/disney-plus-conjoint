"""Extra numbers for the report that the repo does not print: the short-term move on the same scorecard as A/B/C
(bootstrap odds of beating today, p10/p90 gain, ad-revenue stress, who moves), plus calibration-bar details.
Uses the repo's own code. Run:  python scripts/report_checks/check_short_term_move.py
"""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
os.chdir(REPO / "notebooks")          # load_study resolves paths relative to the repo layout
import numpy as np, pandas as pd
from conjoint import load_study
from conjoint.scenarios import (short_term_menu, today_menu, revenue_vector, menu_revenue, STRESS, who_moves,
                                N_BOOT, SEED)

st = load_study()
E = st.E
rid = st.ok["rid"].to_numpy()
today, stm = today_menu(), short_term_menu()
print("short-term menu:", stm)
t_rev, t_c = revenue_vector(E, today)
s_rev, s_c = revenue_vector(E, stm)
print(f"revenue today {E.per100(t_rev):,.1f}  short-term {E.per100(s_rev):,.1f}  gain {E.per100(s_rev)-E.per100(t_rev):,.1f}"
      f"  pct {E.per100(s_rev)/E.per100(t_rev)-1:.3%}")
print("share subscribing today", (t_c != 'none').mean(), " short-term", (s_c != 'none').mean())
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, E.n, E.n), minlength=E.n) for _ in range(N_BOOT)])
g = W @ (s_rev - t_rev) * 100 / E.n
print(f"bootstrap: beats today {(g>0).mean():.3f} · ties {(g==0).mean():.3f} · p10 {np.percentile(g,10):,.1f} · p90 {np.percentile(g,90):,.1f}")
for k in STRESS:
    if k == "base": continue
    print(f"stress {k}: gain {menu_revenue(E, stm, k) - menu_revenue(E, today, k):,.1f}")
people, moves = who_moves(E, today, stm, rid)
pd.set_option("display.width", 200)
print(moves.to_string())
print("plan shares short-term:", pd.Series(s_c).value_counts(normalize=True).round(2).to_dict())
