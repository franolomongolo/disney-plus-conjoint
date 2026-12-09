"""Is the dislike of Hulu real? Per-person OLS standard error and t for the Hulu part-worth (16 ratings, 7 parameters,
9 residual degrees of freedom), with the repo's own design and data. Used to judge whether the ad tier can
be one plan with Hulu included (no Disney+-only ad plan).   Run:  python scripts/report_checks/check_hulu_dislike.py
"""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src")); os.chdir(REPO / "notebooks")
import numpy as np, pandas as pd
T05, T10 = 2.262, 1.833        # two-sided t critical values, 9 degrees of freedom
from conjoint import load_study
from conjoint.model import design
st = load_study()
rows = []
for rid, g in st.long.dropna(subset=["rating"]).groupby("rid"):
    if rid not in set(st.ok.rid): continue
    X, y = design(g), g["rating"].to_numpy(float)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    dof = len(y) - X.shape[1]; s2 = ((y - X @ b) ** 2).sum() / dof
    se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    rows.append(dict(rid=rid, hulu=b[1], se=se, t=b[1] / se,
                     wtp_hulu=st.ok.set_index("rid").loc[rid, "wtp_hulu"], plan=st.ok.set_index("rid").loc[rid, "current_plan"]))
d = pd.DataFrame(rows).sort_values("hulu")
pd.set_option("display.width", 200)
print(d.round(2).to_string(index=False))
neg = d[d.hulu < 0]
print(f"\nnegative Hulu part-worth: {len(neg)} of {len(d)}; significant at 5%: {(neg.t.abs() > T05).sum()}; at 10%: {(neg.t.abs() > T10).sum()}")
print("new joiners who need a Disney+-only plan (R01, R16, R26):")
print(d[d.rid.isin(["R01", "R16", "R26"])].round(2).to_string(index=False))
