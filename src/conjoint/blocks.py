"""The four blocks of the analysis as functions. Notebooks and the full report both call these,
so every number is computed in exactly one place.

    st = load_study()        # data + individual regressions + simulation engine
    A  = block_a(st)         # what do customers value?
    B  = block_b(st)         # who are they? segments (adds a `segment` column)
    C  = block_c(st)         # business cases 1-4 (+ which segment drives each, if B ran first)
    D  = block_d(st, C)      # checks D1-D5
    S  = block_s(st)         # Q4: stable zones (bootstrap) and the three scenarios vs today
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .cases import (AD_PLANS, P_ADS_NOW, P_PREM_NOW, case1, case2, case3, case3_full_menu, evaluate_lineup, hulu_placement, hulu_reservation_prices, hulu_willing,
                    joint, lineup, near_optimal, refine_joint, today_lineup)
from .checks import check_annual_consistency, check_current_subscribers, check_holdout, check_price_sanity
from .config import (AD_REV_PER_HOUR, CURRENT_ANNUAL_DISCOUNT, CURRENT_PRICE, DATA_FILE, PMAX, PMIN, PRICE_LEVELS, STEP_CASE, TERMS, THRESHOLD,
                     THRESHOLD_ALT)
from .engine import Engine, price_grid
from .load import load
from .model import fit_individuals
from . import scenarios as sc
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
    from . import charts
    charts.SAMPLE_N = len(ok)          # chart footnotes show the real sample size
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


ATTRIBUTES = [("Price", "imp_Price"), ("Ads", "imp_Ads"), ("Hulu", "imp_Hulu"), ("Commitment", "imp_Commitment")]


def design_table():
    """The conjoint design: attributes, levels and the base case every part-worth is measured against."""
    return pd.DataFrame([
        ("Content", "Disney+ only · Disney+ & Hulu", "Disney+ only"),
        ("Ads", "With ads · No ads", "With ads"),
        ("Commitment", "Monthly · Annual (shown as a monthly price)", "Monthly"),
        ("Monthly price", " · ".join(f"${p:.2f}" for p in PRICE_LEVELS), f"${PRICE_LEVELS[-1]:.2f}"),
    ], columns=["attribute", "levels", "base case"])


def sample_table(st):
    """Who answered and who is used."""
    ok, pw = st.ok, st.pw
    excl = pw.loc[~pw["flag"].str.startswith("ok"), ["rid", "flag"]]
    rows = [("Responses", len(pw)), ("Used in the analysis", len(ok)),
            ("Excluded", "; ".join(f"{r.rid} ({r.flag})" for r in excl.itertuples()) or "none"),
            ("Cards rated per person", st.n_cards),
            ("Parameters per person (no overfitting)", f"7 from {st.n_cards} ratings ({st.n_cards - 7} left over)"),
            ("Median fit of each person's regression (R²)", f"{ok['r2'].median():.2f}"),
            ("Students", f"{(ok['student'] == 'Yes').sum()} of {len(ok)}"),
            ("Disney+ today", " · ".join(f"{k}: {v}" for k, v in ok["status"].value_counts().items())),
            ("Age", " · ".join(f"{k}: {v}" for k, v in ok["age"].value_counts().sort_index().items())),
            ("Months a year they'd keep a service like Disney+ (median)", f"{ok['months'].median():.0f}"),
            ("Streaming hours a week (median)", f"{ok['hours'].median():.1f}")]
    return pd.DataFrame(rows, columns=["item", "value"]).astype({"value": str})


def importance_table(ok):
    """Importance of each attribute: mean, median, and for how many people it is the top attribute."""
    imp = ok[[c for _, c in ATTRIBUTES]]
    top = imp.idxmax(axis=1).value_counts()
    t = pd.DataFrame([dict(attribute=a, mean=imp[c].mean(), median=imp[c].median(),
                           q25=imp[c].quantile(0.25), q75=imp[c].quantile(0.75), n_top_attribute=int(top.get(c, 0)))
                      for a, c in ATTRIBUTES])
    return t.sort_values("mean", ascending=False).reset_index(drop=True)


def partworth_ci(ok, n_boot=2000, seed=3):
    """95% bootstrap intervals (resampling respondents): mean part-worths and importances, median WTP.
    A claim only stands if its interval does not cross the line that would reverse it (0 for part-worths and WTP)."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(ok), size=(n_boot, len(ok)))
    items = ([(c, "mean", c) for c in ("noads", "hulu", "annual", "p9.99", "p13.99", "p17.99")]
             + [(c, "mean", c) for _, c in ATTRIBUTES] + [(c, "median", c) for c in ("wtp_noads", "wtp_hulu", "wtp_annual")])
    rows = []
    for name, stat, col in items:
        v = ok[col].to_numpy()
        f = np.mean if stat == "mean" else np.median
        b = f(v[idx], axis=1)
        lo, hi = np.percentile(b, [2.5, 97.5])
        rows.append(dict(measure=name, statistic=stat, estimate=f(v), ci_low=lo, ci_high=hi,
                         crosses_zero=bool(lo < 0 < hi)))
    return pd.DataFrame(rows)


def wtp_vs_today(ok):
    """Median WTP for each feature next to what Disney charges for it today."""
    a, pp = CURRENT_PRICE[(0, 0)], CURRENT_PRICE[(0, 1)]
    annual_off = pp * CURRENT_ANNUAL_DISCOUNT
    rows = [("No ads", "wtp_noads", pp - a, f"Premium ${pp:.2f} vs Basic with ads ${a:.2f}"),
            ("Hulu", "wtp_hulu", CURRENT_PRICE[(1, 0)] - a, "Disney+ & Hulu +$0.50 on both tiers"),
            ("Annual commitment", "wtp_annual", -annual_off, f"annual = ${pp - annual_off:.2f}/mo, ${annual_off:.2f} off monthly")]
    out = []
    for feat, col, today, how in rows:
        v = ok[col]
        out.append(dict(feature=feat, median_wtp=v.median(), wtp_q25=v.quantile(0.25), wtp_q75=v.quantile(0.75),
                        disney_today=today, gap=v.median() - today, how_disney_prices_it=how))
    return pd.DataFrame(out)


def block_a(st):
    ok, long, E = st.ok, st.long, st.E
    card_means = (long[long["rid"].isin(ok["rid"])].groupby(["hulu", "noads", "annual", "price"])["rating"]
                  .agg(["mean", "std", "count"]).reset_index().sort_values("mean", ascending=False))
    demand = pd.DataFrame([{"price": p, **{plan_name(h, na): (np.round(E.U(h, na, 0, p), 9) >= THRESHOLD).mean()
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
    # Share at today's prices: today's full line-up (Basic, Premium, annual, Hulu bundle on both tiers)
    tl = today_lineup()
    sq_plans = lineup(*tl[:4], hulu_on_ads=tl[4])
    sq_choice = E.choose(sq_plans)
    sq_revenue = E.revenue(sq_choice, sq_plans)
    status_quo = pd.DataFrame([{"plan": k, "price": v[3] if k != "none" else np.nan,
                                "share": (sq_choice == k).mean(),
                                "revenue_per_100": E.per100(sq_revenue * (sq_choice == k))}
                               for k, v in [*sq_plans.items(), ("none", None)]])
    return dict(card_means=card_means, demand_by_price=demand, basic_partworths=basic, status_quo=status_quo,
                price_curve=price_curve(ok), design=design_table(), sample=sample_table(st),
                importance=importance_table(ok), ci=partworth_ci(ok), wtp_vs_today=wtp_vs_today(ok))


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
    # Cases 1-3: today's prices, one question each
    C["c1_menus"], C["c1_gain"], C["c1_people"] = case1(E)
    C["c2"], C["c2b"], C["c2_today"] = case2(E)
    tl = today_lineup()
    C["c2_people"] = pd.DataFrame({"rid": ok["rid"], "months": E.M, "beta_annual": ok["annual"],
                                   "choice_today": E.choose(lineup(tl[0], tl[1], C["c2_today"].discount, tl[3], tl[4])),
                                   "choice_at_best": E.choose(lineup(tl[0], tl[1], C["c2b"].discount, tl[3], tl[4]))})
    C["c3"], C["c3b"], C["c3_today"] = case3(E)                       # Hulu on the ad tier (room up to $21.99)
    C["c3_rp"] = hulu_reservation_prices(E, ok["rid"].to_numpy())  # each person's reservation price (ad plan)
    C["c3_premium"], _, _ = case3(E, base=P_PREM_NOW)                 # Hulu on premium: only +$0.50 fits under $21.99
    C["c3_full"], C["c3_full_best"], C["c3_full_today"] = case3_full_menu(E)   # same lever, whole-menu revenue
    # Case 4: every price at once, compared with today's line-up
    C["jg"], C["jb"] = jg, jb = joint(E)
    C["hulu_placement"] = hulu_placement(jg)
    C["j_near"] = near_optimal(jg)                                     # how flat is the top on the $1 grid?
    C["jfine"], C["jfine_best"] = refine_joint(E, jb)                 # same search on a $0.25 / 2.5% grid around it
    C["jfine_near"] = near_optimal(C["jfine"])
    tl = today_lineup()
    C["today_revenue"], C["today_choice"] = evaluate_lineup(E, *tl[:4], hulu_on_ads=tl[4])
    j_best_revenue, C["j_choice"] = evaluate_lineup(E, jb.p_ads, jb.p_premium, jb.annual_discount, jb.bundle_upcharge,
                                                    hulu_on_ads=bool(jb.hulu_on_ads))
    plans = list(lineup(*tl[:4], hulu_on_ads=True))
    C["jvo"] = pd.DataFrame([
        dict(version="today's line-up", hulu_on_ads=True, p_ads=tl[0], p_premium=tl[1], annual_discount=tl[2],
             bundle_upcharge=tl[3], revenue=C["today_revenue"],
             **{f"share_{k}": (C["today_choice"] == k).mean() for k in [*plans, "none"]}),
        dict(version="joint optimum (case 4)", hulu_on_ads=bool(jb.hulu_on_ads), p_ads=jb.p_ads,
             p_premium=jb.p_premium, annual_discount=jb.annual_discount, bundle_upcharge=jb.bundle_upcharge,
             revenue=j_best_revenue, **{f"share_{k}": (C["j_choice"] == k).mean() for k in [*plans, "none"]})])
    C["ad_stress"] = ad_revenue_stress_test(st)
    if "segment" in ok:
        C.update(segments_by_case(st, C))
    return C


def ad_revenue_stress_test(st, ad_rev_per_hour=(0.0, 0.12, 0.24, 0.45)):
    """Stress test of the revenue formula: do the results move if an ad viewing hour is worth
    $0 (ads earn nothing), half, our base ($0.24 = 4 min x 2 ads x $30 CPM) or ~2x (7.5 min of ads per hour)?"""
    E, base = st.E, AD_REV_PER_HOUR
    rows = []
    try:
        for v in ad_rev_per_hour:
            E.ad = st.ok["ad_revenue_per_month"].to_numpy() * (v / base)
            menus, gain, _ = case1(E)
            _, jb = joint(E)
            rows.append({"ad_revenue_per_viewing_hour": v,
                         "median_ad_revenue_per_month_if_on_ads": float(np.median(E.ad)),
                         "case1_revenue_without_ad_plans": menus.revenue_per_100[0],
                         "case1_revenue_today_lineup": menus.revenue_per_100[1], "case1_gain": gain.delta,
                         "joint_hulu_on_ads": bool(jb.hulu_on_ads), "joint_p_ads": jb.p_ads, "joint_p_premium": jb.p_premium,
                         "joint_annual_discount": jb.annual_discount, "joint_bundle_upcharge": jb.bundle_upcharge,
                         "joint_revenue": jb.revenue, "joint_share_ads": jb["share_Ads monthly"]})
    finally:
        E.ad = st.ok["ad_revenue_per_month"].to_numpy()
    return pd.DataFrame(rows)


def segments_by_case(st, C):
    """Which segment drives each business case, and which plan each segment picks in the best line-up."""
    ok, E = st.ok, st.E
    ca, cb = C["c1_people"]["choice_without_ad_plans"].to_numpy(), C["c1_people"]["choice_today"].to_numpy()
    on_ads = np.isin(cb, AD_PLANS)
    c2_c = C["c2_people"]["choice_today"].to_numpy()
    seg_case = pd.DataFrame({
        "segment": ok["segment"],
        "case1_acquired_by_ad_plans": on_ads & (ca == "none"),
        "case1_moved_to_ad_plans": on_ads & (ca != "none"),
        "case2_takes_annual_today": c2_c == "Premium annual",
        "case2_annual_but_months_lt_breakeven": (c2_c == "Premium annual") & (E.M < 12 * (1 - CURRENT_ANNUAL_DISCOUNT)),
        "case3_would_pay_best_hulu_upcharge": hulu_willing(E, C["c3b"].upcharge),
    }).groupby("segment").sum().reset_index()
    seg_plan = pd.crosstab(ok["segment"], C["j_choice"], normalize="index").reset_index()
    return dict(seg_case=seg_case, seg_plan=seg_plan)


# -----------------------------------------------------------------------------
# Block D: checks
# -----------------------------------------------------------------------------
def threshold_sensitivity(st, C):
    """D5. Key results with the "would subscribe" bar at 50 vs 70. (Case 3 compares two plans, not the bar.)"""
    E = st.E
    out = {}
    for T in (THRESHOLD, THRESHOLD_ALT):
        menus, gain, _ = case1(E, T)
        _, c2b, _ = case2(E, T)
        _, jb = joint(E, T)
        out[f"threshold_{T}"] = [menus.revenue_per_100[0], menus.revenue_per_100[1], gain.n_acquired, gain.n_cannibalized,
                                 c2b.discount, c2b.net, bool(jb.hulu_on_ads), jb.p_ads, jb.p_premium,
                                 jb.annual_discount, jb.bundle_upcharge, jb.revenue, 1 - jb.share_none]
    return pd.DataFrame({
        "result": ["Case 1 revenue, today's line-up without ad plans", "Case 1 revenue, today's line-up",
                   "Case 1 new subscribers won", "Case 1 subscribers pulled down to an ad plan",
                   "Case 2 best discount", "Case 2 net revenue gain at best",
                   "Joint Hulu also on ads", "Joint P_ads", "Joint P_premium", "Joint annual discount",
                   "Joint bundle upcharge", "Joint revenue", "Joint share subscribing"], **out})


def block_d(st, C):
    ok, E = st.ok, st.E
    D = {}
    D["d1"], D["d1_people"] = check_price_sanity(ok)                       # D1
    D["d2"] = check_annual_consistency(E, ok, CURRENT_ANNUAL_DISCOUNT)     # D2 (today's annual plan)
    D["d3"], D["d3_people"], D["d3_predictions"] = check_holdout(ok, st.long)   # D3
    D["d4"], D["d4_price_importance"] = check_current_subscribers(ok, E)   # D4
    D["d5"] = threshold_sensitivity(st, C)                                 # D5
    return D


# -----------------------------------------------------------------------------
# Block S: Q4 scenarios (stable zones by bootstrap, three scenarios on one scorecard)
# -----------------------------------------------------------------------------
def block_s(st):
    E, rid = st.E, st.ok["rid"].to_numpy()
    S = {}
    S["grid"] = g = sc.zone_grid(E)
    S["zones"] = sc.zone_summary(E, g)
    S["scenarios"] = scen = sc.build_scenarios(E, g)
    S["scorecard"] = sc.scorecard(E, scen)
    S["calibration"] = sc.calibration(E, scen)
    S["real_share_subscribing"] = (st.ok["status"] == "Subscribe now").mean()
    S["months_check"] = sc.months_watched_check(E, scen)
    today = sc.today_menu()
    S["moves"], S["people"] = {}, {}
    for s_ in scen.itertuples():
        if s_.scenario == "Today":
            continue
        S["people"][s_.scenario], S["moves"][s_.scenario] = sc.who_moves(E, today, sc.scenario_menu(s_), rid)
    return S
