"""Block C: the four business cases.

Cases 1, 2 and 4 use the simulator (who picks which plan) and maximise yearly profit by grid search.
Case 3 (Hulu) maximises revenue from each person's willingness to pay for Hulu: we have no data on
what Hulu costs Disney or on cannibalisation of standalone Hulu.
"""
import numpy as np
import pandas as pd

from .config import CASE2_MONTHLY, CASE3_BASE, DISC_CASE, DISC_JOINT, PMAX, PMIN, STEP_CASE, STEP_JOINT, THRESHOLD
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
                margin_both=E.per100(E.margin(cb, both)), margin_premium_only=E.per100(E.margin(co, only)),
                n_acquired=int(acq.sum()), n_cannibalized=int(can.sum()),
                acquisition=E.per100(E.margin(cb, both) * acq),
                price_lost=-E.per100((pp - pa) * E.M * can),
                ads_recovered=E.per100(E.ad * E.M * can)))
    g = pd.DataFrame(rows)
    g["delta_vs_premium_only"] = g["margin_both"] - g["margin_premium_only"]
    best = g.loc[g["margin_both"].idxmax()]
    prem = g.groupby("p_premium")["margin_premium_only"].first()
    return g, best, prem.idxmax(), prem.max()


# CASE 2: monthly vs annual (no ads)
def case2(E, T=THRESHOLD, pm=CASE2_MONTHLY, discounts=DISC_CASE):
    only = {"monthly": (0, 1, 0, pm)}
    c0 = E.choose(only, T)
    m0 = E.margin(c0, only)
    rows = []
    for d in discounts:
        pa = round(pm * (1 - d), 2)
        plans = {"monthly": (0, 1, 0, pm), "annual": (0, 1, 1, pa)}
        c = E.choose(plans, T)
        delta = E.margin(c, plans) - m0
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


# CASE 3: how much extra can we charge for Hulu? (reservation prices, revenue only)
def case3(ok, base=CASE3_BASE, step=STEP_CASE):
    """Each person's WTP for Hulu is their reservation price for the add-on. Revenue = upcharge x people willing."""
    wtp = ok["wtp_hulu"].dropna().to_numpy()
    rows = []
    for x in price_grid(step, PMAX - base, step):          # bundle stays within the tested prices
        willing = wtp >= x - 1e-9
        rows.append(dict(upcharge=x, bundle_price=round(base + x, 2), n_willing=int(willing.sum()),
                         share_willing=willing.mean(), revenue_per_100_month=100 * x * willing.mean()))
    g = pd.DataFrame(rows)
    return g, g.loc[g["revenue_per_100_month"].idxmax()]


# CASE 4: full line-up, all prices at once
def lineup(pa, pp, d, x):
    """Plans in the joint line-up: (hulu, noads, annual, monthly price). Edit here to change it."""
    return {"Ads monthly": (0, 0, 0, pa), "Premium monthly": (0, 1, 0, pp),
            "Premium annual": (0, 1, 1, round(pp * (1 - d), 2)), "Bundle monthly": (1, 1, 0, round(pp + x, 2))}


def joint(E, T=THRESHOLD):
    rows = []
    for pa in price_grid(PMIN, PMAX, STEP_JOINT):
        for pp in price_grid(PMIN, PMAX, STEP_JOINT):
            if pp <= pa:
                continue
            for d in DISC_JOINT:
                if pp * (1 - d) < PMIN:
                    continue
                for x in price_grid(0, PMAX - pp, STEP_JOINT):
                    plans = lineup(pa, pp, d, x)
                    c = E.choose(plans, T)
                    rows.append(dict(p_ads=pa, p_premium=pp, annual_discount=d, bundle_upcharge=x,
                                     margin=E.per100(E.margin(c, plans)),
                                     **{f"share_{k}": (c == k).mean() for k in [*plans, "none"]}))
    g = pd.DataFrame(rows).sort_values("margin", ascending=False).reset_index(drop=True)
    return g, g.iloc[0]


def evaluate_lineup(E, pa, pp, d, x, T=THRESHOLD):
    plans = lineup(pa, pp, d, x)
    c = E.choose(plans, T)
    return E.per100(E.margin(c, plans)), c
