"""The four blocks of the analysis as functions. Notebooks and the full report both call these,
so every number is computed in exactly one place.

    st = load_study()        # data + individual regressions + simulation engine
    A  = block_a(st)         # what do customers value?
    B  = block_b(st)         # who are they? segments (adds a `segment` column)
    C  = block_c(st)         # business cases 1-4 (+ which segment drives each, if B ran first)
    D  = block_d(st, C)      # checks D1-D5
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .cases import (case1, case2, case2_by_price, case3, case3_by_price, evaluate_lineup, hulu_placement,
                    hulu_willing, joint)
from .checks import check_annual_consistency, check_current_subscribers, check_holdout, check_price_sanity
from .config import (AD_REV_PER_HOUR, CASE2_MONTHLY, CURRENT_PRICE, DATA_FILE, PMAX, PMIN, PRICE_LEVELS, STEP_CASE, TERMS, THRESHOLD,
                     THRESHOLD_ALT)
from .engine import Engine, price_grid
from .load import load
from .model import fit_individuals
from .segments import segments


@dataclass
class Study:
    resp: pd.DataFrame      # one row per respondent (answers)
    long: pd.DataFrame      # one row per respondent x card (rating + attributes)
    n_cards: int
    pw: pd.DataFrame        # every respondent: part-worths, WTP, importance, flags
    ok: pd.DataFrame        # respondents used in the analysis
    E: Engine               # simulation engine built on `ok`


def load_study(path=DATA_FILE):
    resp, long, n_cards = load(path)
    pw = fit_individuals(resp, long)
    ok = pw[pw["flag"].str.startswith("ok")].reset_index(drop=True)
    return Study(resp, long, n_cards, pw, ok, Engine(ok))


def plan_name(h, na):
    return f"{'D+ & Hulu' if h else 'D+ only'} · {'no ads' if na else 'ads'}"


# -----------------------------------------------------------------------------
# Block A: basic conjoint read (Krishna S5)
# -----------------------------------------------------------------------------
def price_curve(ok):
    """Average price curve: points each tested price adds vs $21.99, and what a point is worth in each step.

    The 16 cards are balanced: each price appears on 4 cards with the same mix of Hulu / ads / commitment,
    so a price part-worth = (average rating of its 4 cards) - (average of the 4 cards at $21.99): like for like.
    The average curve weights every respondent equally.
    """
    pts = ok[["p9.99", "p13.99", "p17.99"]].assign(**{"p21.99": 0.0})
    curve = pd.DataFrame({"price": PRICE_LEVELS, "mean_points": pts.mean().to_numpy(),
                          "median_points": pts.median().to_numpy()})
    drop = -curve["mean_points"].diff().shift(-1)                  # points lost going to the next price up
    step = pd.Series(PRICE_LEVELS).diff().shift(-1)
    curve["points_per_usd_to_next"] = drop / step
    curve["usd_per_point_to_next"] = step / drop
    return curve


def block_a(st):
    ok, long, E = st.ok, st.long, st.E
    card_means = (long[long["rid"].isin(ok["rid"])].groupby(["hulu", "noads", "annual", "price"])["rating"]
                  .agg(["mean", "std", "count"]).reset_index().sort_values("mean", ascending=False))
    demand = pd.DataFrame([{"price": p, **{plan_name(h, na): (E.U(h, na, 0, p) >= THRESHOLD).mean()
                                             for h in (0, 1) for na in (0, 1)}}
                           for p in price_grid(PMIN, PMAX, STEP_CASE)])
    basic_cols = ["a"] + TERMS + [c for c in ok.columns if c.startswith(("imp_", "wtp_"))
                                  and not c.endswith("_beyond_range")] + ["r2"]
    basic = pd.DataFrame({
        "mean": ok[basic_cols].mean(), "median": ok[basic_cols].median(), "sd": ok[basic_cols].std(),
        "share_positive": (ok[basic_cols] > 0).mean(), "n": ok[basic_cols].notna().sum(),
    }).rename_axis("measure")
    # WTP is capped at the tested prices: share of people whose value goes beyond (+$8 / -$4 from WTP_FROM)
    basic["share_beyond_tested_prices"] = pd.Series(
        {f"wtp_{t}": ok[f"wtp_{t}_beyond_range"].mean() for t in ("noads", "hulu", "annual")})
    basic = basic.reset_index()
    # Share at today's prices (status quo, all monthly). CURRENT_PRICE is a placeholder in config.toml.
    sq_plans = {plan_name(h, na): (h, na, 0, P) for (h, na), P in CURRENT_PRICE.items()}
    sq_choice = E.choose(sq_plans)
    sq_revenue = E.revenue(sq_choice, sq_plans)
    status_quo = pd.DataFrame([{"plan": k, "price": v[3] if k != "none" else np.nan,
                                "share": (sq_choice == k).mean(),
                                "revenue_per_100": E.per100(sq_revenue * (sq_choice == k))}
                               for k, v in [*sq_plans.items(), ("none", None)]])
    return dict(card_means=card_means, demand_by_price=demand, basic_partworths=basic, status_quo=status_quo,
                price_curve=price_curve(ok))


# -----------------------------------------------------------------------------
# Block B: segments by top attribute (adds a `segment` column to st.ok and st.pw)
# -----------------------------------------------------------------------------
def block_b(st):
    ok = st.ok
    B = {}
    seg, B["seg_pw"] = segments(ok, st.long)
    ok["segment"] = seg.values
    if "segment" not in st.pw:
        st.pw = st.pw.merge(ok[["rid", "segment"]], on="rid", how="left")
    B["members"] = ok[["rid", "segment", "imp_Price", "imp_Ads", "imp_Hulu", "imp_Commitment"]].sort_values(
        ["segment", "rid"]).reset_index(drop=True)
    B["profile"] = ok.groupby("segment").agg(
        n=("rid", "size"), share=("rid", lambda s: len(s) / len(ok)), months=("months", "mean"),
        hours=("hours", "mean"), student=("student", lambda s: (s == "Yes").mean()),
        kids=("kids", lambda s: (s == "Yes").mean()),
        current_subs=("status", lambda s: (s == "Subscribe now").mean())).reset_index().sort_values(
        "n", ascending=False)
    return B


# -----------------------------------------------------------------------------
# Block C: business cases
# -----------------------------------------------------------------------------
def block_c(st):
    ok, E = st.ok, st.E
    C = {}
    C["c1"], C["c1b"], C["c1_prem_p"], C["c1_prem_m"] = case1(E)
    C["c2"], C["c2b"] = case2(E)
    C["c2_people"] = pd.DataFrame({"rid": ok["rid"], "months": E.M, "beta_annual": ok["annual"],
                                   "choice_at_best": E.choose({"monthly": (0, 1, 0, CASE2_MONTHLY),
                                                               "annual": (0, 1, 1, C["c2b"].p_annual)})})
    C["c2_sweep"] = case2_by_price(E)
    C["c3"], C["c3b"] = case3(E)
    C["c3_sweep"] = case3_by_price(E)
    C["jg"], C["jb"] = jg, jb = joint(E)
    C["hulu_placement"] = hulu_placement(jg)
    c1b = C["c1b"]
    # one-by-one benchmark: case 1's prices + the discount and upcharge cases 2 and 3 find at case 1's premium price
    at = lambda sweep, col: sweep.loc[np.isclose(sweep[col], c1b.p_premium)].iloc[0]
    obo = (c1b.p_ads, c1b.p_premium, at(C["c2_sweep"], "premium_price").best_discount,
           at(C["c3_sweep"], "disney_price").best_upcharge)
    C["obo_revenue"], _ = evaluate_lineup(E, *obo)
    j_best_revenue, C["j_choice"] = evaluate_lineup(E, jb.p_ads, jb.p_premium, jb.annual_discount, jb.bundle_upcharge,
                                                    hulu_on_ads=bool(jb.hulu_on_ads))
    C["jvo"] = pd.DataFrame([
        dict(version="one-by-one optima", hulu_on_ads=False, p_ads=obo[0], p_premium=obo[1], annual_discount=obo[2],
             bundle_upcharge=obo[3], revenue=C["obo_revenue"]),
        dict(version="joint optimum", hulu_on_ads=bool(jb.hulu_on_ads), p_ads=jb.p_ads, p_premium=jb.p_premium,
             annual_discount=jb.annual_discount, bundle_upcharge=jb.bundle_upcharge, revenue=j_best_revenue)])
    C["ad_stress"] = ad_revenue_stress_test(st)
    if "segment" in ok:
        C.update(segments_by_case(st, C))
    return C


def ad_revenue_stress_test(st, ad_rev_per_hour=(0.0, 0.12, 0.24, 0.45)):
    """Stress test of the revenue formula: do the recommended prices move if an ad viewing hour is worth
    $0 (ads earn nothing), half, our base ($0.24 = 4 min x 2 ads x $30 CPM) or ~2x (7.5 min of ads per hour)?"""
    E, base = st.E, AD_REV_PER_HOUR
    rows = []
    try:
        for v in ad_rev_per_hour:
            E.ad = st.ok["ad_revenue_per_month"].to_numpy() * (v / base)
            _, c1b, _, _ = case1(E)
            _, jb = joint(E)
            rows.append({"ad_revenue_per_viewing_hour": v,
                         "median_ad_revenue_per_month_if_on_ads": float(np.median(E.ad)),
                         "case1_p_ads": c1b.p_ads, "case1_p_premium": c1b.p_premium, "case1_revenue": c1b.revenue_both,
                         "joint_hulu_on_ads": bool(jb.hulu_on_ads), "joint_p_ads": jb.p_ads, "joint_p_premium": jb.p_premium,
                         "joint_annual_discount": jb.annual_discount, "joint_bundle_upcharge": jb.bundle_upcharge,
                         "joint_revenue": jb.revenue, "joint_share_ads": jb["share_Ads monthly"]})
    finally:
        E.ad = st.ok["ad_revenue_per_month"].to_numpy()
    return pd.DataFrame(rows)


def segments_by_case(st, C):
    """Which segment drives each business case, and which plan each segment picks in the best line-up."""
    ok, E = st.ok, st.E
    c1b, c2b, c3b = C["c1b"], C["c2b"], C["c3b"]
    c1_both = {"ads": (0, 0, 0, c1b.p_ads), "premium": (0, 1, 0, c1b.p_premium)}
    c1_cb, c1_co = E.choose(c1_both), E.choose({"premium": c1_both["premium"]})
    c2_c = E.choose({"monthly": (0, 1, 0, CASE2_MONTHLY), "annual": (0, 1, 1, c2b.p_annual)})
    seg_case = pd.DataFrame({
        "segment": ok["segment"],
        "case1_acquired_by_ads_tier": (c1_cb == "ads") & (c1_co == "none"),
        "case1_downgraded_to_ads": (c1_cb == "ads") & (c1_co == "premium"),
        "case2_takes_annual": c2_c == "annual",
        "case2_annual_but_months_lt_breakeven": (c2_c == "annual") & (E.M < 12 * (1 - c2b.discount)),
        "case3_would_pay_hulu_upcharge": hulu_willing(E, c3b.upcharge),
    }).groupby("segment").sum().reset_index()
    seg_plan = pd.crosstab(ok["segment"], C["j_choice"], normalize="index").reset_index()
    return dict(seg_case=seg_case, seg_plan=seg_plan)


# -----------------------------------------------------------------------------
# Block D: checks
# -----------------------------------------------------------------------------
def threshold_sensitivity(st, C):
    """D5. Key results with the "would subscribe" bar at 50 vs 70. (Case 3 compares two plans, not the bar.)"""
    E = st.E
    c1b, c2b, jb = C["c1b"], C["c2b"], C["jb"]
    _, c1b70, _, _ = case1(E, THRESHOLD_ALT)
    _, c2b70 = case2(E, THRESHOLD_ALT)
    _, jb70 = joint(E, THRESHOLD_ALT)
    return pd.DataFrame({
        "result": ["Case 1 best P_ads", "Case 1 best P_premium", "Case 1 revenue (both plans)",
                   "Case 2 best discount", "Case 2 net revenue gain",
                   "Joint Hulu also on ads", "Joint P_ads", "Joint P_premium", "Joint annual discount", "Joint bundle upcharge", "Joint revenue",
                   "Joint share subscribing"],
        f"threshold_{THRESHOLD}": [c1b.p_ads, c1b.p_premium, c1b.revenue_both, c2b.discount, c2b.net,
                                   bool(jb.hulu_on_ads), jb.p_ads, jb.p_premium, jb.annual_discount, jb.bundle_upcharge, jb.revenue,
                                   1 - jb.share_none],
        f"threshold_{THRESHOLD_ALT}": [c1b70.p_ads, c1b70.p_premium, c1b70.revenue_both, c2b70.discount, c2b70.net,
                                       bool(jb70.hulu_on_ads), jb70.p_ads, jb70.p_premium, jb70.annual_discount, jb70.bundle_upcharge,
                                       jb70.revenue, 1 - jb70.share_none]})


def block_d(st, C):
    ok, E = st.ok, st.E
    D = {}
    D["d1"], D["d1_people"] = check_price_sanity(ok)                       # D1
    D["d2"] = check_annual_consistency(E, ok, C["c2b"].discount)           # D2
    D["d3"], D["d3_people"], D["d3_predictions"] = check_holdout(ok, st.long)   # D3
    D["d4"], D["d4_price_importance"] = check_current_subscribers(ok, E)   # D4
    D["d5"] = threshold_sensitivity(st, C)                                 # D5
    return D
