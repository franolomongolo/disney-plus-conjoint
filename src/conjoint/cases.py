"""Block C: the four business cases.

Every case maximises or reports REVENUE (subscriptions + ads): we have no cost data.
Cases 1-3 start from TODAY'S Disney+ prices (config.toml [current_prices]) and each answer one question:
  1. ad tier: at today's prices, how many does the ad plan win, and how many does it pull down from premium?
  2. annual: is today's annual discount well set, or would another discount bring in more?
  3. Hulu: reading each person's reservation price for Hulu, could the bundle upcharge be set better?
Case 4 then optimises every price at once and is the only one that sets the recommended prices.
"""
import numpy as np
import pandas as pd

from .config import (CURRENT_ANNUAL_DISCOUNT, CURRENT_HULU_UPCHARGE, CURRENT_PRICE, DISC_CASE, DISC_JOINT, PMAX,
                     PMIN, STEP_CASE, STEP_JOINT, THRESHOLD)
from .engine import price_grid

P_ADS_NOW, P_PREM_NOW = CURRENT_PRICE[(0, 0)], CURRENT_PRICE[(0, 1)]


# CASE 1: ad tier at today's prices (Disney+ only, monthly): premium alone vs ads + premium
def case1(E, T=THRESHOLD, p_ads=P_ADS_NOW, p_prem=P_PREM_NOW, d=CURRENT_ANNUAL_DISCOUNT):
    """Market share and revenue at today's prices without the ad plan (menu A: premium monthly + premium annual)
    and with it (menu B: ads + premium monthly + premium annual). Each person gets the plan the conjoint picks:
    an annual pays 12 months, a monthly plan the months they'd watch.
    Returns (menus table, decomposition of the gain, choices per person)."""
    p_ann = round(p_prem * (1 - d), 2)
    A = {"premium monthly": (0, 1, 0, p_prem), "premium annual": (0, 1, 1, p_ann)}
    B = {"ads": (0, 0, 0, p_ads), **A}
    ca, cb = E.choose(A, T), E.choose(B, T)
    ra, rb = E.revenue(ca, A), E.revenue(cb, B)
    def row(menu, c, r, pa):
        return dict(menu=menu, p_ads=pa, p_premium=p_prem, p_annual=p_ann, share_ads=(c == "ads").mean(),
                    share_premium_monthly=(c == "premium monthly").mean(), share_premium_annual=(c == "premium annual").mean(),
                    share_none=(c == "none").mean(), revenue_per_100=E.per100(r))
    menus = pd.DataFrame([row("A: premium only (monthly + annual)", ca, ra, np.nan),
                          row("B: ads + premium (monthly + annual)", cb, rb, p_ads)])
    acq = (cb == "ads") & (ca == "none")                 # new subscribers won by the ad tier
    can = (cb == "ads") & (ca != "none")                 # premium subscribers (monthly or annual) who move down
    gain = pd.Series(dict(
        n_acquired=int(acq.sum()), n_cannibalized=int(can.sum()),
        n_cannibalized_from_monthly=int((can & (ca == "premium monthly")).sum()),
        n_cannibalized_from_annual=int((can & (ca == "premium annual")).sum()),
        n_stay_premium=int(((cb != "ads") & (ca != "none")).sum()),
        acquisition=E.per100(rb * acq), price_lost=E.per100((p_ads * E.M - ra) * can),
        ads_recovered=E.per100(E.ad * E.M * can), delta=E.per100(rb - ra)))
    people = pd.DataFrame({"choice_premium_only": ca, "choice_ads_and_premium": cb})
    return menus, gain, people


# CASE 2: annual plan at today's premium price (no ads): is today's discount well set?
def case2(E, T=THRESHOLD, pm=P_PREM_NOW, discounts=None):
    """Monthly at pm vs annual at pm x (1 - discount), for every discount on the grid plus today's.
    net = revenue gain vs offering monthly only. Returns (grid, best row, today's row)."""
    if discounts is None:
        discounts = sorted({*DISC_CASE.tolist(), CURRENT_ANNUAL_DISCOUNT})
    discounts = [d for d in discounts if pm * (1 - d) >= PMIN - 1e-9]    # annual never below the tested range
    only = {"monthly": (0, 1, 0, pm)}
    c0 = E.choose(only, T)
    m0 = E.revenue(c0, only)
    rows = []
    for d in discounts:
        pa = round(pm * (1 - d), 2)
        plans = {"monthly": (0, 1, 0, pm), "annual": (0, 1, 1, pa)}
        c = E.choose(plans, T)
        delta = E.revenue(c, plans) - m0
        new = (c == "annual") & (c0 == "none")
        switch = (c == "annual") & (c0 == "monthly")
        rows.append(dict(discount=d, is_today=bool(np.isclose(d, CURRENT_ANNUAL_DISCOUNT)), p_annual=pa,
                         revenue_per_100=E.per100(m0 + delta), monthly_only_revenue_per_100=E.per100(m0),
                         net=E.per100(delta), from_new_subscribers=E.per100(delta * new),
                         from_switchers_gaining=E.per100((delta * switch).clip(min=0)),
                         from_switchers_losing=E.per100((delta * switch).clip(max=0)),
                         n_annual=int((c == "annual").sum()), n_new_subs=int(new.sum()),
                         n_switch_from_monthly=int(switch.sum()), breakeven_months=round(12 * (1 - d), 2)))
    g = pd.DataFrame(rows)
    return g, g.loc[g["net"].idxmax()], g.loc[g["is_today"]].iloc[0]


# CASE 3: Hulu upcharge from reservation prices, starting from today's prices
def hulu_willing(E, x, base=P_ADS_NOW):
    """Who pays +$x for Hulu: the points Hulu adds are at least the points lost going from $base to $base + x
    on their own price curve (= they rate D+ & Hulu at base + x at least as high as D+ alone at base)."""
    return E.bh >= E.f_price(base) - E.f_price(round(base + x, 2)) - 1e-9


def hulu_reservation_prices(E, rid, base=P_ADS_NOW):
    """Each person's reservation price for Hulu: the highest upcharge (in cents) they'd still pay on top of $base,
    capped by the $21.99 ceiling. at_cap = they'd pay even more than we can test."""
    room = round(PMAX - base, 2)
    xs = np.round(np.arange(0, room + 1e-9, 0.01), 2)
    W = np.column_stack([hulu_willing(E, x, base) for x in xs])
    rp = np.where(W.any(axis=1), xs[W.shape[1] - 1 - np.argmax(W[:, ::-1], axis=1)], np.nan)
    rp = np.where(W[:, 0], rp, 0.0)                       # doesn't value Hulu at all
    return (pd.DataFrame({"rid": rid, "hulu_points": E.bh, "reservation_price": rp, "at_cap": rp >= room - 1e-9})
            .sort_values("reservation_price", ascending=False).reset_index(drop=True))


def case3(E, base=P_ADS_NOW, step=STEP_CASE):
    """Reservation-price cascade: as the upcharge rises, people drop out one by one.
    Revenue from the Hulu add-on at each upcharge = upcharge x people still willing. Today's upcharge is flagged.
    Returns (grid, best row, today's row)."""
    ups = sorted({*price_grid(step, PMAX - base, step).tolist(), CURRENT_HULU_UPCHARGE})
    ups = [x for x in ups if base + x <= PMAX + 1e-9]          # bundle stays within the tested prices
    rows = []
    for x in ups:
        willing = hulu_willing(E, x, base)
        rows.append(dict(upcharge=x, is_today=bool(np.isclose(x, CURRENT_HULU_UPCHARGE)), bundle_price=round(base + x, 2),
                         n_willing=int(willing.sum()), share_willing=willing.mean(),
                         revenue_per_100_month=100 * x * willing.mean()))
    g = pd.DataFrame(rows)
    return g, g.loc[g["revenue_per_100_month"].idxmax()], g.loc[g["is_today"]].iloc[0]


# CASE 4: full line-up, all prices at once
def lineup(pa, pp, d, x, hulu_on_ads=False):
    """Plans in the joint line-up: (hulu, noads, annual, monthly price). Edit here to change it.
    hulu_on_ads=False: Hulu only as an add-on to premium (4 plans).
    hulu_on_ads=True: Hulu also on the ad plan, same upcharge (5 plans)."""
    plans = {"Ads monthly": (0, 0, 0, pa), "Premium monthly": (0, 1, 0, pp),
             "Premium annual": (0, 1, 1, round(pp * (1 - d), 2)), "Bundle monthly": (1, 1, 0, round(pp + x, 2))}
    if hulu_on_ads:
        plans["Bundle with ads"] = (1, 0, 0, round(pa + x, 2))
    return plans


def today_lineup():
    """Today's Disney+ line-up in the same 5-plan menu: Basic, Premium, annual, Hulu bundle on both tiers."""
    return (P_ADS_NOW, P_PREM_NOW, CURRENT_ANNUAL_DISCOUNT, CURRENT_HULU_UPCHARGE, True)


def joint(E, T=THRESHOLD):
    """Exhaustive search over the 4 prices AND the Hulu placement (premium only vs premium + ads).
    Returns every line-up sorted by revenue and the best one."""
    rows = []
    for hulu_on_ads in (False, True):
        for pa in price_grid(PMIN, PMAX, STEP_JOINT):
            for pp in price_grid(PMIN, PMAX, STEP_JOINT):
                if pp <= pa:
                    continue
                for d in DISC_JOINT:
                    if pp * (1 - d) < PMIN:
                        continue
                    for x in price_grid(0, PMAX - pp, STEP_JOINT):
                        plans = lineup(pa, pp, d, x, hulu_on_ads)
                        c = E.choose(plans, T)
                        rows.append(dict(hulu_on_ads=hulu_on_ads, p_ads=pa, p_premium=pp, annual_discount=d,
                                         bundle_upcharge=x, revenue=E.per100(E.revenue(c, plans)),
                                         **{f"share_{k}": (c == k).mean() for k in [*plans, "none"]}))
    g = pd.DataFrame(rows).fillna({"share_Bundle with ads": 0.0})
    g = g.sort_values("revenue", ascending=False).reset_index(drop=True)
    return g, g.iloc[0]


def hulu_placement(g):
    """Best line-up of each Hulu placement, side by side."""
    best = g.loc[g.groupby("hulu_on_ads")["revenue"].idxmax()].copy()
    best.insert(0, "version", best["hulu_on_ads"].map({False: "Hulu only with premium (4 plans)",
                                                        True: "Hulu with premium and with ads (5 plans)"}))
    return best.sort_values("hulu_on_ads").reset_index(drop=True)


def evaluate_lineup(E, pa, pp, d, x, T=THRESHOLD, hulu_on_ads=False):
    plans = lineup(pa, pp, d, x, hulu_on_ads)
    c = E.choose(plans, T)
    return E.per100(E.revenue(c, plans)), c


def refine_joint(E, jb, span=2.0, step=0.25, dspan=0.10, dstep=0.025, T=THRESHOLD):
    """Robustness of the case 4 optimum: search again on a finer grid ($0.25 and 2.5% steps) in a window around it
    (±$2 on each price, ±10 points of discount), same Hulu placement. Revenue is a step function with n respondents,
    so the question is whether the optimum moves or the revenue jumps when the grid gets finer.
    Returns the fine grid sorted by revenue and its best line-up."""
    hoa = bool(jb.hulu_on_ads)

    def around(c, lo, hi):
        return [v for v in price_grid(c - span, c + span, step) if lo - 1e-9 <= v <= hi + 1e-9]

    discs = [d for d in np.round(np.arange(jb.annual_discount - dspan, jb.annual_discount + dspan + 1e-9, dstep), 3)
             if 0 <= d <= DISC_JOINT[-1] + 1e-9]
    rows = []
    for pa in around(jb.p_ads, PMIN, PMAX):
        for pp in around(jb.p_premium, PMIN, PMAX):
            if pp <= pa:
                continue
            for d in discs:
                if pp * (1 - d) < PMIN:
                    continue
                for x in around(jb.bundle_upcharge, 0, PMAX - pp):
                    rev, _ = evaluate_lineup(E, pa, pp, d, x, T, hoa)
                    rows.append(dict(hulu_on_ads=hoa, p_ads=pa, p_premium=pp, annual_discount=d, bundle_upcharge=x,
                                     revenue=rev))
    g = pd.DataFrame(rows).sort_values("revenue", ascending=False).reset_index(drop=True)
    return g, g.iloc[0]


def near_optimal(g, tol=0.05):
    """Range of each lever among the line-ups within `tol` of the best revenue in grid g: a wide range = a flat top
    (the exact price matters little), a single value = a sharp peak."""
    top = g[g["revenue"] >= (1 - tol) * g["revenue"].max()]
    best = g.iloc[0]
    return pd.DataFrame([dict(lever=c, best=best[c], low=top[c].min(), high=top[c].max())
                         for c in ("p_ads", "p_premium", "annual_discount", "bundle_upcharge")]).assign(
        n_lineups_within=len(top), n_lineups_tested=len(g))
