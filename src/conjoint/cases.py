"""Block C: the four business cases.

Every case maximises REVENUE (subscriptions + ads) by grid search: we have no cost data.
Cases 1, 2 and 4 use the simulator (who picks which plan). Case 3 (Hulu) reads each person's
reservation price for Hulu off their own price curve.
Cases 2 and 3 are supporting cases: they explain behaviour and are repeated at every price level
(case2_by_price, case3_by_price). Only case 4 sets the recommended prices.
"""
import numpy as np
import pandas as pd

from .config import CASE2_MONTHLY, DISC_CASE, DISC_JOINT, PMAX, PMIN, STEP_CASE, STEP_JOINT, THRESHOLD, WTP_FROM
from .engine import price_grid


# CASE 1: ad tier vs premium vs nothing (Disney+ only, monthly)
def case1(E, T=THRESHOLD):
    rows = []
    for pa in price_grid(PMIN, PMAX, STEP_CASE):
        for pp in price_grid(PMIN, PMAX, STEP_CASE):
            if pp <= pa:
                continue
            both = {"ads": (0, 0, 0, pa), "premium": (0, 1, 0, pp)}
            only = {"premium": (0, 1, 0, pp)}
            cb, co = E.choose(both, T), E.choose(only, T)
            acq = (cb == "ads") & (co == "none")          # new subscribers won by the ad tier
            can = (cb == "ads") & (co == "premium")       # premium subscribers who move down
            rows.append(dict(
                p_ads=pa, p_premium=pp,
                revenue_both=E.per100(E.revenue(cb, both)), revenue_premium_only=E.per100(E.revenue(co, only)),
                n_acquired=int(acq.sum()), n_cannibalized=int(can.sum()),
                acquisition=E.per100(E.revenue(cb, both) * acq),
                price_lost=-E.per100((pp - pa) * E.M * can),
                ads_recovered=E.per100(E.ad * E.M * can)))
    g = pd.DataFrame(rows)
    g["delta_vs_premium_only"] = g["revenue_both"] - g["revenue_premium_only"]
    best = g.loc[g["revenue_both"].idxmax()]
    prem = g.groupby("p_premium")["revenue_premium_only"].first()
    return g, best, prem.idxmax(), prem.max()


# CASE 2: monthly vs annual (no ads)
def case2(E, T=THRESHOLD, pm=CASE2_MONTHLY, discounts=DISC_CASE):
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
        rows.append(dict(discount=d, p_annual=pa, net=E.per100(delta),
                         from_new_subscribers=E.per100(delta * new),
                         from_switchers_gaining=E.per100((delta * switch).clip(min=0)),
                         from_switchers_losing=E.per100((delta * switch).clip(max=0)),
                         n_annual=int((c == "annual").sum()), n_new_subs=int(new.sum()),
                         n_switch_from_monthly=int(switch.sum()), breakeven_months=round(12 * (1 - d), 2)))
    g = pd.DataFrame(rows)
    return g, g.loc[g["net"].idxmax()]


def case2_by_price(E, T=THRESHOLD, step=STEP_CASE):
    """Case 2 repeated at every premium price: the best discount and its gain at each price level.
    The annual plan never goes below the lowest tested price."""
    rows = []
    for pm in price_grid(PMIN, PMAX, step):
        discounts = [d for d in DISC_CASE if pm * (1 - d) >= PMIN - 1e-9]
        _, b = case2(E, T, pm, discounts)
        rows.append(dict(premium_price=pm, best_discount=b.discount, p_annual=b.p_annual, net=b.net,
                         from_new_subscribers=b.from_new_subscribers, n_annual=int(b.n_annual),
                         n_new_subs=int(b.n_new_subs), max_discount_allowed=max(discounts)))
    return pd.DataFrame(rows)


# CASE 3: how much extra can we charge for Hulu? (reservation prices, revenue only)
def hulu_willing(E, x, base=WTP_FROM):
    """Who pays +$x for Hulu: the points Hulu adds are at least the points lost going from $base to $base + x
    on their own price curve (= they rate D+ & Hulu at base + x at least as high as D+ alone at base)."""
    return E.bh >= E.f_price(base) - E.f_price(round(base + x, 2)) - 1e-9


def case3(E, base=WTP_FROM, step=STEP_CASE):
    """Revenue from the Hulu add-on at each upcharge x = x times the people willing to pay it."""
    rows = []
    for x in price_grid(step, PMAX - base, step):          # bundle stays within the tested prices
        willing = hulu_willing(E, x, base)
        rows.append(dict(upcharge=x, bundle_price=round(base + x, 2), n_willing=int(willing.sum()),
                         share_willing=willing.mean(), revenue_per_100_month=100 * x * willing.mean()))
    g = pd.DataFrame(rows)
    return g, g.loc[g["revenue_per_100_month"].idxmax()]


def case3_by_price(E, step=STEP_CASE):
    """Case 3 repeated at every Disney+ price: the best Hulu upcharge at each price level.
    at_cap = the best upcharge is the most the $21.99 ceiling allows (the cap, not behaviour, binds)."""
    rows = []
    for base in price_grid(PMIN, PMAX - step, step):
        _, b = case3(E, base, step)
        room = round(PMAX - base, 2)
        rows.append(dict(disney_price=base, best_upcharge=b.upcharge, bundle_price=b.bundle_price,
                         n_willing=int(b.n_willing), share_willing=b.share_willing,
                         revenue_per_100_month=b.revenue_per_100_month, room_to_cap=room,
                         at_cap=bool(np.isclose(b.upcharge, room))))
    return pd.DataFrame(rows)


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
