"""Block D: can we trust it? Five checks, in three questions.

    Is the data good?        D1 price sanity · D2 annual consistency
    Does the model predict?  D3 holdout card · D4 reality check with current subscribers (+$2 question)
    Do the results hold?     D5 threshold 70 (in blocks.py: it reruns the business cases)
"""
import numpy as np
import pandas as pd

from .config import CURRENT_PRICE, PMAX, THRESHOLD
from .model import design


# ---- Is the data good? -------------------------------------------------------------------------
def check_price_sanity(ok):
    """D1. All else equal, does each person's rating fall at every price step ($9.99 >= 13.99 >= 17.99 >= 21.99)?"""
    p = ok[["p9.99", "p13.99", "p17.99"]].assign(base=0.0).to_numpy()
    monotone = (np.diff(p, axis=1) <= 0).all(axis=1)
    cheap_beats_dear = p[:, 0] > 0
    per = pd.DataFrame({"rid": ok["rid"].to_numpy(), "monotone": monotone, "cheapest_rated_higher": cheap_beats_dear,
                        "r2": ok["r2"].to_numpy()})
    summ = pd.DataFrame([dict(n=len(ok), share_monotone=monotone.mean(),
                              share_cheapest_rated_higher=cheap_beats_dear.mean(),
                              flagged=", ".join(ok.loc[~monotone, "rid"]))])
    return summ, per


def check_annual_consistency(E, ok, discount):
    """D2. Do people who'd pay only a few months a year still take the 12-month plan?"""
    pm = CURRENT_PRICE[(0, 1)]
    ch = E.choose({"monthly": (0, 1, 0, pm), "annual": (0, 1, 1, round(pm * (1 - discount), 2))})
    band = pd.cut(E.M, [0, 3, 9, 12], labels=["1-3 months", "4-9 months", "10-12 months"], include_lowest=True)
    df = pd.DataFrame({"months_band": band, "annual": ch == "annual", "beta_annual_positive": ok["annual"].to_numpy() > 0})
    return (df.groupby("months_band", observed=False)
              .agg(n=("annual", "size"), n_take_annual=("annual", "sum"),
                   n_like_annual_at_same_price=("beta_annual_positive", "sum")).reset_index()
              .assign(discount=discount))


# ---- Does the model predict? -------------------------------------------------------------------
def check_holdout(ok, long):
    """D3. Training / test: fit each person on 15 cards, predict the 16th; repeat for every card."""
    rows = []
    for rid in ok["rid"]:
        g = long[long["rid"] == rid].dropna(subset=["rating"]).reset_index(drop=True)
        for j in range(len(g)):
            train = g.drop(index=j)
            beta, *_ = np.linalg.lstsq(design(train), train["rating"].to_numpy(), rcond=None)
            pred = float((design(g.iloc[[j]]) @ beta)[0])
            rows.append(dict(rid=rid, actual=g.loc[j, "rating"], predicted=pred,
                             naive=train["rating"].mean()))   # benchmark: the person's average rating
    h = pd.DataFrame(rows)
    h["abs_err"], h["abs_err_naive"] = (h["predicted"] - h["actual"]).abs(), (h["naive"] - h["actual"]).abs()
    h["same_side_of_50"] = (h["predicted"].round(9) >= THRESHOLD) == (h["actual"] >= THRESHOLD)
    summ = pd.DataFrame([dict(predictions=len(h), mae_model=h["abs_err"].mean(), mae_naive=h["abs_err_naive"].mean(),
                              share_within_10pts=(h["abs_err"] <= 10).mean(),
                              share_same_side_of_50=h["same_side_of_50"].mean())])
    per = h.groupby("rid").agg(mae_model=("abs_err", "mean"), mae_naive=("abs_err_naive", "mean")).reset_index()
    return summ, per, h


def _plan_of(text):
    """'Disney+ and Hulu bundle, with ads' -> (hulu, noads). None if the plan is not in the conjoint."""
    t = str(text).lower()
    if "disney+" not in t or "espn" in t or "hbo" in t:
        return None
    return int("hulu" in t), int("no ads" in t or "premium" in t)


def _cheaper(plan):
    """The next plan down: drop 'no ads' first, then drop Hulu. None if already the cheapest."""
    hulu, noads = plan
    if noads:
        return (hulu, 0)
    if hulu:
        return (0, 0)
    return None


def check_current_subscribers(ok, E, T=THRESHOLD):
    """D4. Current Disney+ subscribers at today's prices:
    (a) does the conjoint give them the plan they have?
    (b) if their price went up $2, does it predict what they said (keep / cheaper plan / cancel)?
    (c) direction: do the people who'd keep their plan care least about price (lowest price importance)?
    """
    names = {k: f"{'D+ & Hulu' if k[0] else 'D+ only'} · {'no ads' if k[1] else 'ads'}" for k in CURRENT_PRICE}
    today = E.choose({names[k]: (k[0], k[1], 0, P) for k, P in CURRENT_PRICE.items()}, T)
    rows = []
    for i, r in ok.reset_index(drop=True).iterrows():
        plan = _plan_of(r["current_plan"])
        if r["status"] != "Subscribe now" or plan is None:
            continue
        keep = round(E.U(plan[0], plan[1], 0, min(CURRENT_PRICE[plan] + 2, PMAX))[i], 9)
        down = _cheaper(plan)
        cheaper = round(E.U(down[0], down[1], 0, CURRENT_PRICE[down])[i], 9) if down else -np.inf
        pred = "cancel" if max(keep, cheaper) < T else ("cheaper plan" if cheaper > keep else "keep")
        s = str(r["price_up_reaction"]).lower()
        stated = "keep" if "keep" in s else "cheaper plan" if "switch" in s or "cheaper" in s else "cancel"
        rows.append(dict(rid=r["rid"], current_plan=names[plan], predicted_plan_today=today[i],
                         plan_match=today[i] == names[plan], stated_if_plus2=stated, predicted_if_plus2=pred,
                         plus2_match=pred == stated))
    v = pd.DataFrame(rows, columns=["rid", "current_plan", "predicted_plan_today", "plan_match",
                                    "stated_if_plus2", "predicted_if_plus2", "plus2_match"])
    imp = (ok[~ok["price_up_reaction"].str.contains("do not subscribe", case=False, na=True)]
           .groupby("price_up_reaction")["imp_Price"].agg(["count", "median"]).reset_index()
           .sort_values("median"))
    return v, imp
