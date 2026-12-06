"""Block B: segments. Each respondent joins the group of the attribute that matters most to them,
then one pooled regression per segment gives its utilities and WTP (Krishna S5, slide 57).

Simple on purpose: with ~20 responses a clustering algorithm only finds outliers, and a rule
anyone can explain ("you are in the price group because price drives most of your choice") reads better.
"""
import numpy as np
import pandas as pd

from .config import TERMS
from .model import add_derived, ols

ATTRIBUTES = ["Price", "Ads", "Hulu", "Commitment"]
NAMES = {"Price": "Price-first", "Ads": "Ad-averse", "Hulu": "Hulu fans", "Commitment": "Commitment-driven"}


def segments(ok, long):
    imp = ok[[f"imp_{a}" for a in ATTRIBUTES]]
    top = imp.idxmax(axis=1).str.replace("imp_", "")
    seg = top.map(NAMES)
    # Commitment can drive a choice either way: say which
    likes = ok["annual"] > 0
    seg = seg.where(top != "Commitment", np.where(likes, "Annual lovers", "Annual haters"))

    rows = []
    for name, ids in ok.groupby(seg)["rid"]:
        beta, r2 = ols(long[long["rid"].isin(ids)].dropna(subset=["rating"]))
        rows.append({"segment": name, "n": len(ids), "r2": r2, **dict(zip(["a"] + TERMS, beta))})
    seg_pw = add_derived(pd.DataFrame(rows))
    seg_pw = seg_pw.sort_values("n", ascending=False).reset_index(drop=True)
    return seg, seg_pw
