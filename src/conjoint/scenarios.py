"""Q4: from one lever at a time (cases 1-3) to three scenarios, each tested against today's line-up.

  A. Fine-tune      today's line-up with the best single-lever moves of cases 2 and 3 (each found at today's other prices)
  B. Annual lock-in the most robust line-up of stable zone Z1
  C. Cheap ads      the most robust line-up of stable zone Z2

Why zones and not the single top line-up: with 25 respondents one person is worth $400-600 per 100, so the top of a
grid can be 2-4 people crossing a line. Instead:
  1. every line-up on a $0.50 / 5-point grid (Hulu on both tiers, same upcharge) is priced for every respondent;
  2. 1,000 bootstrap resamples of the respondents: in each one, a line-up is "near the best" if it is within 5% of
     that resample's best line-up;
  3. stable zone = line-ups near the best in at least 25% of resamples. They fall in two groups, split by the ad price:
     Z2 = ads at the bottom of the tested range ($9.99), Z1 = the rest;
  4. each zone's representative = its line-up that is near the best most often.
Every scenario then gets the same scorecard: revenue, gain vs today, bootstrap odds of beating today, the same gain
with a stricter bar (70) and with ads worth $0.12 or $0.45 an hour, the worst one-step neighbour, and plans at the edge
of the tested prices.
"""
import numpy as np
import pandas as pd

from .cases import case2, case3_full_menu, today_lineup
from .config import AD_REV_PER_HOUR, PMAX, PMIN, THRESHOLD, THRESHOLD_ALT

STRESS = {"base": (THRESHOLD, 1.0), "threshold_70": (THRESHOLD_ALT, 1.0),
          "ads_0.12": (THRESHOLD, 0.12 / AD_REV_PER_HOUR), "ads_0.45": (THRESHOLD, 0.45 / AD_REV_PER_HOUR)}
ZONE_NAME = {"Z1": "Z1 annual lock-in", "Z2": "Z2 cheap ads"}
STEP, DSTEP, DMAX, N_BOOT, TOL, MIN_FREQ, SEED = 0.5, 0.05, 0.40, 1000, 0.05, 0.25, 11


def menu(pa, pp, d, xa, xp):
    """Five-plan menu with its own Hulu upcharge on each tier: (hulu, noads, annual, monthly price)."""
    return {"Ads monthly": (0, 0, 0, round(pa, 2)), "Premium monthly": (0, 1, 0, round(pp, 2)),
            "Premium annual": (0, 1, 1, round(pp * (1 - d), 2)), "Bundle monthly": (1, 1, 0, round(pp + xp, 2)),
            "Bundle with ads": (1, 0, 0, round(pa + xa, 2))}


def revenue_vector(E, plans, T=THRESHOLD, ad_factor=1.0):
    """Yearly revenue per respondent (and choices) under a stress: another bar T, ads worth ad_factor x the base."""
    ad = E.ad
    try:
        E.ad = ad * ad_factor
        c = E.choose(plans, T)
        return E.revenue(c, plans), c
    finally:
        E.ad = ad


def _valid(pa, pp, d, xa, xp):
    return (PMIN - 1e-9 <= pa < pp <= PMAX + 1e-9 and 0 <= d <= DMAX + 1e-9 and pp * (1 - d) >= PMIN - 1e-9
            and xa >= 0 and xp >= 0 and pa + xa <= PMAX + 1e-9 and pp + xp <= PMAX + 1e-9)


def zone_grid(E, n_boot=N_BOOT, seed=SEED):
    """Every line-up on the zone grid with its revenue under each stress and its bootstrap scores.
    Returns (grid table, bootstrap revenue of today's line-up per resample, the resample weights)."""
    P = np.round(np.arange(PMIN, PMAX + 1e-9, STEP), 2)
    D = np.round(np.arange(0, DMAX + 1e-9, DSTEP), 2)
    rows, R = [], {s: [] for s in STRESS}
    for pa in P:
        for pp in P[P > pa]:
            for d in D:
                for x in np.round(np.arange(0, PMAX - pp + 1e-9, STEP), 2):
                    if not _valid(pa, pp, d, x, x):
                        continue
                    plans = menu(pa, pp, d, x, x)
                    rows.append((pa, pp, d, x))
                    for s, (T, f) in STRESS.items():
                        R[s].append(revenue_vector(E, plans, T, f)[0])
    g = pd.DataFrame(rows, columns=["p_ads", "p_premium", "annual_discount", "hulu_upcharge"])
    R = {s: np.array(v) for s, v in R.items()}
    for s in STRESS:
        g[f"revenue_{s}"] = R[s].sum(1) * 100 / E.n
    rng = np.random.default_rng(seed)
    W = np.stack([np.bincount(rng.integers(0, E.n, E.n), minlength=E.n) for _ in range(n_boot)])   # people x times drawn
    BR = W @ R["base"].T * 100 / E.n                                    # resample x line-up revenue per 100
    today_rev, _ = revenue_vector(E, today_menu())
    TB = W @ today_rev * 100 / E.n
    g["share_near_best"] = (BR >= (1 - TOL) * BR.max(1, keepdims=True)).mean(0)
    g["share_best"] = np.bincount(BR.argmax(1), minlength=len(g)) / n_boot
    g["share_beats_today"] = (BR > TB[:, None]).mean(0)
    g["zone"] = np.where(g.share_near_best >= MIN_FREQ, np.where(g.p_ads <= PMIN + 1e-9, "Z2", "Z1"), "")
    return g


def zone_summary(E, g):
    """Ranges and stress results of each stable zone."""
    today = {s: menu_revenue(E, today_menu(), s) for s in STRESS}
    out = []
    for z, t in g[g.zone != ""].groupby("zone"):
        out.append(dict(zone=ZONE_NAME[z], n_lineups=len(t),
                        ads=f"${t.p_ads.min():.2f}-{t.p_ads.max():.2f}", premium=f"${t.p_premium.min():.2f}-{t.p_premium.max():.2f}",
                        annual_discount=f"{t.annual_discount.min():.0%}-{t.annual_discount.max():.0%}",
                        hulu_upcharge=f"+${t.hulu_upcharge.min():.2f}-{t.hulu_upcharge.max():.2f}",
                        revenue_min=t.revenue_base.min(), revenue_mean=t.revenue_base.mean(), revenue_max=t.revenue_base.max(),
                        share_beats_today=t.share_beats_today.mean(),
                        **{f"gain_{s}": (t[f"revenue_{s}"] - today[s]).mean() for s in STRESS if s != "base"},
                        worst_gain_threshold_70=(t.revenue_threshold_70 - today["threshold_70"]).min()))
    return pd.DataFrame(out)


def menu_revenue(E, plans, stress="base"):
    """Revenue per 100 of a menu under one of the STRESS settings."""
    T, f = STRESS[stress]
    return E.per100(revenue_vector(E, plans, T, f)[0])


def today_menu():
    pa, pp, d, x, _ = today_lineup()
    return menu(pa, pp, d, x, x)


def build_scenarios(E, g):
    """The three scenarios (plus today) as lever settings."""
    pa, pp, d0, x0, _ = today_lineup()
    _, c2b, _ = case2(E)
    _, c3b, _ = case3_full_menu(E)
    rep = {z: g[g.zone == z].sort_values(["share_near_best", "revenue_base"], ascending=False).iloc[0] for z in ("Z1", "Z2")}
    rows = [dict(scenario="Today", p_ads=pa, p_premium=pp, annual_discount=d0, hulu_ads=x0, hulu_premium=x0,
                 logic="Today's Disney+ line-up (Sept 2026 prices)"),
            dict(scenario="A. Fine-tune", p_ads=pa, p_premium=pp, annual_discount=c2b.discount, hulu_ads=c3b.upcharge_on_ads,
                 hulu_premium=x0, logic="Today's structure + the best single moves: annual discount from case 2, "
                                         "Hulu on the ad plan from case 3 (full menu)")]
    for z, lab in (("Z1", "B. Annual lock-in"), ("Z2", "C. Cheap ads")):
        r = rep[z]
        rows.append(dict(scenario=lab, p_ads=r.p_ads, p_premium=r.p_premium, annual_discount=r.annual_discount,
                         hulu_ads=r.hulu_upcharge, hulu_premium=r.hulu_upcharge,
                         logic=f"Most robust line-up of zone {ZONE_NAME[z]} (near the best in {r.share_near_best:.0%} of resamples)"))
    return pd.DataFrame(rows)


def scenario_menu(s):
    return menu(s.p_ads, s.p_premium, s.annual_discount, s.hulu_ads, s.hulu_premium)


def _neighbours(s):
    base = (s.p_ads, s.p_premium, s.annual_discount, s.hulu_ads, s.hulu_premium)
    for i, st in enumerate((STEP, STEP, DSTEP, STEP)):
        for sgn in (-1, 1):
            q = list(base)
            q[i] = round(q[i] + sgn * st, 3)
            if i == 3:                                        # one Hulu step moves both tiers' upcharge
                q[4] = round(q[4] + sgn * st, 3)
            if _valid(*q):
                yield q


def scorecard(E, sc, n_boot=N_BOOT, seed=SEED):
    """Same scorecard for every scenario: data, stress tests and robustness, all vs today's line-up."""
    rng = np.random.default_rng(seed)
    W = np.stack([np.bincount(rng.integers(0, E.n, E.n), minlength=E.n) for _ in range(n_boot)])
    t_rev, _ = revenue_vector(E, today_menu())
    today = {s: menu_revenue(E, today_menu(), s) for s in STRESS}
    rows = []
    for s in sc.itertuples():
        plans = scenario_menu(s)
        r, c = revenue_vector(E, plans)
        gain_boot = W @ (r - t_rev) * 100 / E.n
        nb = [E.per100(revenue_vector(E, menu(*q))[0]) for q in _neighbours(s)]
        edge = [k for k, v in plans.items() if np.isclose(v[3], PMIN) or np.isclose(v[3], PMAX)]
        rows.append(dict(
            scenario=s.scenario, p_ads=s.p_ads, p_premium=s.p_premium, p_annual_month=plans["Premium annual"][3],
            annual_discount=s.annual_discount, p_bundle_with_ads=plans["Bundle with ads"][3],
            p_bundle_no_ads=plans["Bundle monthly"][3], revenue_per_100=E.per100(r),
            gain_vs_today=E.per100(r) - today["base"], gain_pct=E.per100(r) / today["base"] - 1,
            share_subscribing=(c != "none").mean(), **{f"share_{k}": (c == k).mean() for k in [*plans, "none"]},
            share_beats_today=(gain_boot > 0).mean() if s.scenario != "Today" else np.nan,
            gain_p10=np.percentile(gain_boot, 10), gain_p90=np.percentile(gain_boot, 90),
            **{f"gain_{k}": menu_revenue(E, plans, k) - today[k] for k in STRESS if k != "base"},
            worst_neighbour=min(nb) if nb else np.nan, worst_neighbour_gain=(min(nb) - today["base"]) if nb else np.nan,
            plans_at_edge_of_tested_prices=", ".join(edge) or "none", logic=s.logic))
    return pd.DataFrame(rows)


def who_moves(E, plans_from, plans_to, rid):
    """Person by person: plan and yearly revenue before and after. Plus the moves grouped (from, to)."""
    r0, c0 = revenue_vector(E, plans_from)
    r1, c1 = revenue_vector(E, plans_to)
    people = pd.DataFrame({"rid": rid, "months": E.M, "plan_before": c0, "plan_after": c1,
                           "revenue_before": r0, "revenue_after": r1, "change": r1 - r0})
    moves = (people.groupby(["plan_before", "plan_after"])
             .agg(people=("rid", "size"), rids=("rid", lambda s: ", ".join(s)), change_per_100=("change", "sum"))
             .reset_index())
    moves["change_per_100"] *= 100 / E.n
    moves["move"] = np.where(moves.plan_before == moves.plan_after, "stays",
                             np.where(moves.plan_before == "none", "new subscriber",
                                      np.where(moves.plan_after == "none", "leaves", "switches")))
    return people, moves.sort_values("change_per_100", ascending=False).reset_index(drop=True)


# -----------------------------------------------------------------------------
# Extra checks: a bar calibrated to reality, and where the annual money comes from
# -----------------------------------------------------------------------------
CALIBRATION_BARS = (50, 60, 70, 75, 80)
SHORT_TERM = "Short-term move"


def short_term_menu():
    """The no-regret short-term move: today's line-up with the ad plan at $11.99 and Hulu +$1.50 on the ad bundle only."""
    _, pp, d, x, _ = today_lineup()
    return menu(11.99, pp, d, 1.5, x)


def _menus(scen):
    out = {s.scenario: scenario_menu(s) for s in scen.itertuples() if s.scenario != "Today"}
    out[SHORT_TERM] = short_term_menu()
    return out


def calibration(E, scen, bars=CALIBRATION_BARS):
    """Gain vs today at each 'would subscribe' bar. The model's share subscribing today at each bar can be compared
    with the real share in the sample (status 'Subscribe now'): the bar that matches reality is the calibrated one."""
    today, rows = today_menu(), []
    for T in bars:
        rt, ct = revenue_vector(E, today, T)
        row = dict(bar=T, share_subscribing_today=(ct != "none").mean())
        for k, m in _menus(scen).items():
            row[f"gain_{k}"] = E.per100(revenue_vector(E, m, T)[0]) - E.per100(rt)
        rows.append(row)
    return pd.DataFrame(rows)


def _annual_paid_months_watched(E, c, plans, r):
    r = r.copy()
    i = c == "Premium annual"
    r[i] = plans["Premium annual"][3] * E.M[i]
    return r


def months_watched_check(E, scen, short_stay=6):
    """Where each scenario's gain comes from by months watched, and a sensitivity: the gain if annual subscribers paid
    only the months they watch (applied to today and to the scenario alike). The base case keeps 12 months paid."""
    today = today_menu()
    rt, ct = revenue_vector(E, today)
    rt2 = _annual_paid_months_watched(E, ct, today, rt)
    short = E.M <= short_stay
    rows = []
    for k, m in _menus(scen).items():
        r, c = revenue_vector(E, m)
        ann = c == "Premium annual"
        rows.append(dict(scenario=k, gain_vs_today=E.per100(r) - E.per100(rt),
                         gain_from_short_stay=(r - rt)[short].sum() * 100 / E.n,
                         annual_subscribers=int(ann.sum()), annual_subscribers_short_stay=int((ann & short).sum()),
                         gain_if_annual_paid_months_watched=E.per100(_annual_paid_months_watched(E, c, m, r)) - E.per100(rt2)))
    return pd.DataFrame(rows)
