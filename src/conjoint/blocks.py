"""The four blocks of the analysis as functions. Notebooks and the full report both call these,
so every number is computed in exactly one place.

    st = load_study()        # data + individual regressions + simulation engine
    A  = block_a(st)         # what do customers value?
    B  = block_b(st)         # who are they? segments (adds a `segment` column)
    C  = block_c(st)         # business cases 1-4 (+ which segment drives each, if B ran first)
    D  = block_d(st, C)      # checks D1-D10 (D8 bootstrap takes ~1.5 min)
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .cases import case1, case2, case3, evaluate_lineup, heavy_viewer_check, joint
from .checks import (check_annual_consistency, check_bootstrap, check_current_plan, check_holdout,
                     check_price_sanity, check_tornado, validation)
from .config import (CASE2_MONTHLY, CASE3_BASE, CURRENT_PRICE, DATA_FILE, HULU_COST, HULU_COST_GRID, PMAX, PMIN,
                     STEP_CASE, TERMS, THRESHOLD, THRESHOLD_ALT)
from .engine import Engine, good_range, price_grid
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
def block_a(st):
    ok, long, E = st.ok, st.long, st.E
    card_means = (long[long["rid"].isin(ok["rid"])].groupby(["hulu", "noads", "annual", "price"])["rating"]
                  .agg(["mean", "std", "count"]).reset_index().sort_values("mean", ascending=False))
    demand = pd.DataFrame([{"price": p, **{plan_name(h, na): (E.U(h, na, 0, p) >= THRESHOLD).mean()
                                             for h in (0, 1) for na in (0, 1)}}
                           for p in price_grid(PMIN, PMAX, STEP_CASE)])
    basic_cols = ["a"] + TERMS + [c for c in ok.columns if c.startswith(("imp_", "wtp_"))] + ["r2"]
    basic = pd.DataFrame({
        "mean": ok[basic_cols].mean(), "median": ok[basic_cols].median(), "sd": ok[basic_cols].std(),
        "share_positive": (ok[basic_cols] > 0).mean(), "n": ok[basic_cols].notna().sum(),
    }).rename_axis("measure").reset_index()
    # Share at today's prices (status quo, all monthly). CURRENT_PRICE is a placeholder in config.toml.
    sq_plans = {plan_name(h, na): (h, na, 0, P) for (h, na), P in CURRENT_PRICE.items()}
    sq_choice = E.choose(sq_plans)
    sq_margin = E.margin(sq_choice, sq_plans)
    status_quo = pd.DataFrame([{"plan": k, "price": v[3] if k != "none" else np.nan,
                                "share": (sq_choice == k).mean(),
                                "margin_per_100": E.per100(sq_margin * (sq_choice == k))}
                               for k, v in [*sq_plans.items(), ("none", None)]])
    return dict(card_means=card_means, demand_by_price=demand, basic_partworths=basic, status_quo=status_quo)


# -----------------------------------------------------------------------------
# Block B: segments (adds a `segment` column to st.ok and st.pw)
# -----------------------------------------------------------------------------
def block_b(st):
    ok = st.ok
    B = {}
    seg, B["seg_k"], B["seg_pw"], B["seg_note"] = segments(ok, st.long)
    ok["segment"] = seg.values
    if "segment" not in st.pw:
        st.pw = st.pw.merge(ok[["rid", "segment"]], on="rid", how="left")
    B["profile"] = ok.groupby("segment").agg(
        n=("rid", "size"), share=("rid", lambda s: len(s) / len(ok)), months=("months", "mean"),
        hours=("hours", "mean"), student=("student", lambda s: (s == "Yes").mean()),
        kids=("kids", lambda s: (s == "Yes").mean()),
        current_subs=("status", lambda s: (s == "Subscribe now").mean())).reset_index()
    return B


# -----------------------------------------------------------------------------
# Block C: business cases, one by one and joint
# -----------------------------------------------------------------------------
def block_c(st):
    ok, E = st.ok, st.E
    C = {}
    C["c1"], C["c1b"], C["c1_prem_p"], C["c1_prem_m"] = case1(E)
    c1b = C["c1b"]
    C["heavy_viewers"] = heavy_viewer_check(E, c1b.p_ads, c1b.p_premium).assign(rid=ok["rid"].to_numpy())
    C["c2"], C["c2b"] = case2(E)
    C["c2_people"] = pd.DataFrame({"rid": ok["rid"], "months": E.M, "wtp_annual": ok["wtp_annual"],
                                   "choice_at_best": E.choose({"monthly": (0, 1, 0, CASE2_MONTHLY),
                                                               "annual": (0, 1, 1, C["c2b"].p_annual)})})
    C["c3"], C["c3b"] = case3(E)
    wtp_h = ok["wtp_hulu"].dropna()
    addon = pd.DataFrame({"x": price_grid(0, 15, 0.5)})
    addon["share_wtp_at_least_x"] = [(wtp_h >= x).mean() for x in addon["x"]]
    C["addon"] = addon

    C["jg"], C["jb"] = jg, jb = joint(E)
    obo = (c1b.p_ads, c1b.p_premium, C["c2b"].discount, min(C["c3b"].upcharge, PMAX - c1b.p_premium))
    C["obo_margin"], _ = evaluate_lineup(E, *obo)
    j_best_margin, C["j_choice"] = evaluate_lineup(E, jb.p_ads, jb.p_premium, jb.annual_discount, jb.bundle_upcharge)
    C["jvo"] = pd.DataFrame([
        dict(version="one-by-one optima", p_ads=obo[0], p_premium=obo[1], annual_discount=obo[2],
             bundle_upcharge=obo[3], margin=C["obo_margin"]),
        dict(version="joint optimum", p_ads=jb.p_ads, p_premium=jb.p_premium, annual_discount=jb.annual_discount,
             bundle_upcharge=jb.bundle_upcharge, margin=j_best_margin)])
    C["jrange"] = good_range(jg, "margin")[["p_ads", "p_premium", "annual_discount", "bundle_upcharge"]].agg(
        ["min", "max"]).T
    if "segment" in ok:
        C.update(segments_by_case(st, C))
    return C


def segments_by_case(st, C):
    """Which segment drives each business case, and which plan each segment picks in the best line-up."""
    ok, E = st.ok, st.E
    c1b, c2b, c3b = C["c1b"], C["c2b"], C["c3b"]
    c1_both = {"ads": (0, 0, 0, c1b.p_ads), "premium": (0, 1, 0, c1b.p_premium)}
    c1_cb, c1_co = E.choose(c1_both), E.choose({"premium": c1_both["premium"]})
    c2_c = E.choose({"monthly": (0, 1, 0, CASE2_MONTHLY), "annual": (0, 1, 1, c2b.p_annual)})
    c3_only = {"disney": (0, 1, 0, CASE3_BASE)}
    c3_c0 = E.choose(c3_only)
    c3_c = E.choose({**c3_only, "bundle": (1, 1, 0, c3b.bundle_price)})
    seg_case = pd.DataFrame({
        "segment": ok["segment"],
        "case1_acquired_by_ads_tier": (c1_cb == "ads") & (c1_co == "none"),
        "case1_downgraded_to_ads": (c1_cb == "ads") & (c1_co == "premium"),
        "case2_takes_annual": c2_c == "annual",
        "case2_annual_but_months_lt_breakeven": (c2_c == "annual") & (E.M < 12 * (1 - c2b.discount)),
        "case3_upsold_to_bundle": (c3_c == "bundle") & (c3_c0 == "disney"),
        "case3_new_via_bundle": (c3_c == "bundle") & (c3_c0 == "none"),
    }).groupby("segment").sum().reset_index()
    seg_plan = pd.crosstab(ok["segment"], C["j_choice"], normalize="index").reset_index()
    return dict(seg_case=seg_case, seg_plan=seg_plan)


# -----------------------------------------------------------------------------
# Block D: checks
# -----------------------------------------------------------------------------
def hulu_cost_sensitivity(st, C):
    """D9. Best bundle upcharge (case 3) and joint line-up for each Hulu cost in config."""
    E, rows = st.E, []
    for ch in HULU_COST_GRID:
        E.hulu_cost = ch
        _, b3 = case3(E)
        _, bj = joint(E)
        g3 = case3(E)[0]
        at_base = g3.loc[np.isclose(g3["upcharge"], C["c3b"].upcharge)].iloc[0]
        rows.append(dict(hulu_cost=ch, case3_best_upcharge=b3.upcharge, case3_best_net=b3.net,
                         case3_net_at_base_upcharge=at_base.net, case3_share_bundle=b3.share_bundle,
                         joint_bundle_upcharge=bj.bundle_upcharge, joint_share_bundle=bj["share_Bundle monthly"],
                         joint_margin=bj.margin))
    E.hulu_cost = HULU_COST
    return pd.DataFrame(rows)


def threshold_sensitivity(st, C):
    """D6. Key results with the "would subscribe" bar at 50 vs 70."""
    E = st.E
    c1b, c2b, c3b, jb = C["c1b"], C["c2b"], C["c3b"], C["jb"]
    _, c1b70, _, _ = case1(E, THRESHOLD_ALT)
    _, c2b70 = case2(E, THRESHOLD_ALT)
    _, c3b70 = case3(E, THRESHOLD_ALT)
    _, jb70 = joint(E, THRESHOLD_ALT)
    return pd.DataFrame({
        "result": ["Case 1 best P_ads", "Case 1 best P_premium", "Case 1 margin (both plans)",
                   "Case 2 best discount", "Case 2 net gain", "Case 3 best upcharge", "Case 3 net gain",
                   "Joint P_ads", "Joint P_premium", "Joint annual discount", "Joint bundle upcharge", "Joint margin"],
        f"threshold_{THRESHOLD}": [c1b.p_ads, c1b.p_premium, c1b.margin_both, c2b.discount, c2b.net, c3b.upcharge,
                                   c3b.net, jb.p_ads, jb.p_premium, jb.annual_discount, jb.bundle_upcharge, jb.margin],
        f"threshold_{THRESHOLD_ALT}": [c1b70.p_ads, c1b70.p_premium, c1b70.margin_both, c2b70.discount, c2b70.net,
                                       c3b70.upcharge, c3b70.net, jb70.p_ads, jb70.p_premium, jb70.annual_discount,
                                       jb70.bundle_upcharge, jb70.margin]})


def block_d(st, C, bootstrap=True):
    ok, E = st.ok, st.E
    D = {}
    D["val"], D["val_lam"] = validation(ok, E)                       # D5
    D["d1"], D["d1_people"] = check_price_sanity(ok)                 # D1
    D["d2"] = check_annual_consistency(E, ok, C["c2b"].discount)     # D2
    D["d3"], D["d3_people"] = check_holdout(ok, st.long)            # D3
    D["d4"] = check_current_plan(ok, E)                              # D4
    if bootstrap:
        D["d8"], D["d8_draws"] = check_bootstrap(ok)                 # D8
    D["d10"] = check_tornado(ok, C["jb"].margin)                     # D10
    D["hulu_sens"] = hulu_cost_sensitivity(st, C)                    # D9
    D["sens"] = threshold_sensitivity(st, C)                         # D6 (D7 = C["jrange"])
    return D
