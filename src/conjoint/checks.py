"""Block D: can we trust it? Validation against the +$2 question and checks D1-D10."""
import numpy as np
import pandas as pd

from .cases import case1, case2, case3, joint
from .config import BOOT_N, BOOT_SEED, CASE2_MONTHLY, CURRENT_PRICE, PMAX, THRESHOLD, VAR_COST
from .engine import Engine
from .model import design


def validation(ok, E, T=THRESHOLD):
    rows = []
    for i, r in ok.reset_index(drop=True).iterrows():
        stated = str(r["price_up_reaction"]).lower()
        plan = str(r["current_plan"]).lower()
        if r["status"] != "Subscribe now" or "subscribe" in stated and "not" in stated:
            continue
        if "hulu" not in plan and "disney+" not in plan:
            continue                                            # e.g. ESPN / HBO Max bundles: not in the conjoint
        hulu = int("hulu" in plan)
        noads = int("no ads" in plan or "premium" in plan)
        p_now = CURRENT_PRICE[(hulu, noads)]
        keep = E.U(hulu, noads, 0, min(p_now + 2, PMAX))[i]
        switch = E.U(hulu, 0, 0, CURRENT_PRICE[(hulu, 0)])[i] if noads else -np.inf
        pred = "cancel" if max(keep, switch) < T else ("switch to ads" if switch > keep else "keep")
        stated_m = ("keep" if "keep" in stated else "switch to ads" if "switch" in stated else "cancel")
        rows.append(dict(rid=r["rid"], current_plan=r["current_plan"], stated=r["price_up_reaction"],
                         stated_group=stated_m, predicted=pred, match=pred == stated_m,
                         rating_keep_at_plus2=round(keep, 1)))
    v = pd.DataFrame(rows)
    lam = (ok[~ok["price_up_reaction"].str.contains("do not subscribe", case=False, na=True)]
           .groupby("price_up_reaction")["lambda_pts_per_usd"].agg(["count", "median"]).reset_index())
    return v, lam


# BLOCK D. CHECKS: can we trust it?
def check_price_sanity(ok):
    """D1. Does each person's rating fall as price rises ($9.99 >= $13.99 >= $17.99 >= $21.99 = 0)?"""
    p = ok[["p9.99", "p13.99", "p17.99"]].assign(base=0.0).to_numpy()
    monotone = (np.diff(p, axis=1) <= 0).all(axis=1)
    cheap_beats_dear = p[:, 0] > 0
    per = pd.DataFrame({"rid": ok["rid"], "monotone": monotone, "cheapest_rated_higher": cheap_beats_dear})
    summ = pd.DataFrame([dict(n=len(ok), share_monotone=monotone.mean(),
                              share_cheapest_rated_higher=cheap_beats_dear.mean(),
                              not_monotone=", ".join(ok.loc[~monotone, "rid"]))])
    return summ, per


def check_annual_consistency(E, ok, discount):
    """D2. Do people who'd pay only a few months still prefer the annual plan?"""
    ch = E.choose({"monthly": (0, 1, 0, CASE2_MONTHLY), "annual": (0, 1, 1, round(CASE2_MONTHLY * (1 - discount), 2))})
    band = pd.cut(E.M, [0, 3, 9, 12], labels=["1-3 months", "4-9 months", "10-12 months"], include_lowest=True)
    df = pd.DataFrame({"months_band": band, "annual": ch == "annual", "beta_annual_positive": ok["annual"].to_numpy() > 0,
                       "wtp_annual": ok["wtp_annual"].to_numpy()})
    return (df.groupby("months_band", observed=False)
              .agg(n=("annual", "size"), n_take_annual=("annual", "sum"),
                   n_like_annual_at_same_price=("beta_annual_positive", "sum"),
                   median_wtp_annual=("wtp_annual", "median")).reset_index()
              .assign(discount=discount))


def check_holdout(ok, long):
    """D3. Leave one card out: fit on the other cards, predict the hidden one."""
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
    h["same_side_of_50"] = (h["predicted"] >= THRESHOLD) == (h["actual"] >= THRESHOLD)
    summ = pd.DataFrame([dict(predictions=len(h), mae_model=h["abs_err"].mean(), mae_naive=h["abs_err_naive"].mean(),
                              share_within_10pts=(h["abs_err"] <= 10).mean(),
                              share_same_side_of_50=h["same_side_of_50"].mean())])
    per = h.groupby("rid").agg(mae_model=("abs_err", "mean"), mae_naive=("abs_err_naive", "mean")).reset_index()
    return summ, per


def check_current_plan(ok, E, T=THRESHOLD):
    """D4. At today's prices, does the conjoint give current subscribers the plan they actually have?"""
    plans = {(h, na): (h, na, 0, P) for (h, na), P in CURRENT_PRICE.items()}
    names = {k: f"{'D+ & Hulu' if k[0] else 'D+ only'} · {'no ads' if k[1] else 'ads'}" for k in plans}
    ch = E.choose({names[k]: v for k, v in plans.items()}, T)
    rows = []
    for i, r in ok.reset_index(drop=True).iterrows():
        plan = str(r["current_plan"]).lower()
        if r["status"] != "Subscribe now" or "disney+" not in plan or "espn" in plan or "hbo" in plan:
            continue
        actual = names[(int("hulu" in plan), int("no ads" in plan or "premium" in plan))]
        rows.append(dict(rid=r["rid"], actual_plan=actual, predicted_plan=ch[i], match=ch[i] == actual))
    return pd.DataFrame(rows, columns=["rid", "actual_plan", "predicted_plan", "match"])


def run_all_optima(E):
    """Optimal prices of the 3 cases and the joint line-up for one Engine (used by bootstrap and tornado)."""
    _, b1, _, _ = case1(E)
    _, b2 = case2(E)
    _, b3 = case3(E)
    _, bj = joint(E)
    return dict(case1_p_ads=b1.p_ads, case1_p_premium=b1.p_premium, case1_margin=b1.margin_both,
                case2_discount=b2.discount, case2_net=b2.net, case3_upcharge=b3.upcharge, case3_net=b3.net,
                joint_p_ads=bj.p_ads, joint_p_premium=bj.p_premium, joint_discount=bj.annual_discount,
                joint_upcharge=bj.bundle_upcharge, joint_margin=bj.margin)


def check_bootstrap(ok, n_boot=BOOT_N, seed=BOOT_SEED):
    """D8. Resample respondents with replacement and redo every optimization."""
    rng = np.random.default_rng(seed)
    draws = []
    for b in range(n_boot):
        sample = ok.iloc[rng.integers(0, len(ok), len(ok))].reset_index(drop=True)
        draws.append({"draw": b, **run_all_optima(Engine(sample))})
    d = pd.DataFrame(draws)
    summ = (d.drop(columns="draw").describe(percentiles=[0.05, 0.5, 0.95]).T
              [["mean", "5%", "50%", "95%"]].rename(columns={"5%": "p05", "50%": "median", "95%": "p95"})
              .rename_axis("result").reset_index())
    return summ, d


def check_tornado(ok, base):
    """D10. Move each cost assumption -50% / +50% and see how the joint recommendation changes."""
    rows = []
    for name, attr in [("VAR_COST", "var_cost"), ("AD revenue (r x s)", "ad")]:
        for f in (0.5, 1.5):
            E = Engine(ok)
            if attr == "var_cost":
                E.var_cost = VAR_COST * f
            else:
                E.ad = E.ad * f
            _, bj = joint(E)
            rows.append(dict(assumption=name, change=f"{f - 1:+.0%}", joint_p_ads=bj.p_ads, joint_p_premium=bj.p_premium,
                             joint_discount=bj.annual_discount, joint_upcharge=bj.bundle_upcharge,
                             joint_margin=bj.margin, margin_change_vs_base=bj.margin - base))
    return pd.DataFrame(rows)
