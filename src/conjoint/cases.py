"""Block B: the four business cases (ad tier, annual, Hulu bundle, joint line-up), all by grid search."""
import numpy as np
import pandas as pd

from .config import (CASE2_MONTHLY, CASE3_BASE, DISC_CASE, DISC_JOINT, PMAX, PMIN, STEP_CASE, STEP_JOINT,
                     THRESHOLD)
from .engine import price_grid


# 2. CASE 1: ad tier vs premium vs nothing (Disney+ only, monthly)
def case1(E, T=THRESHOLD):
    rows = []
    for pa in price_grid(PMIN, PMAX, STEP_CASE):
        for pp in price_grid(PMIN, PMAX, STEP_CASE):
            if pp <= pa:
                continue
            both = {"ads": (0, 0, 0, pa), "premium": (0, 1, 0, pp)}
            only = {"premium": (0, 1, 0, pp)}
            cb, co = E.choose(both, T), E.choose(only, T)
            acq = (cb == "ads") & (co == "none")
            can = (cb == "ads") & (co == "premium")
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


def heavy_viewer_check(E, pa, pp, T=THRESHOLD):
    """Who Disney wants on the ad tier (a_i*M > (pp-pa)*M, i.e. a_i > pp-pa) vs where they go."""
    both = {"ads": (0, 0, 0, pa), "premium": (0, 1, 0, pp)}
    ch = E.choose(both, T)
    disney_prefers_ads = E.ad > (pp - pa)
    return pd.DataFrame({"ad_rev_month": E.ad, "choice": ch, "disney_prefers_ads": disney_prefers_ads})


# 3. CASE 2: monthly vs annual (no ads)
def case2(E, T=THRESHOLD, pm=CASE2_MONTHLY, discounts=DISC_CASE):
    only = {"monthly": (0, 1, 0, pm)}
    c0 = E.choose(only, T)
    m0 = E.margin(c0, only)
    rows = []
    for d in discounts:
        plans = {"monthly": (0, 1, 0, pm), "annual": (0, 1, 1, round(pm * (1 - d), 2))}
        c = E.choose(plans, T)
        delta = E.margin(c, plans) - m0
        rows.append(dict(discount=d, p_annual=round(pm * (1 - d), 2), net=E.per100(delta),
                         gains=E.per100(delta.clip(min=0)), losses=E.per100(delta.clip(max=0)),
                         n_annual=int((c == "annual").sum()),
                         n_switch_from_monthly=int(((c == "annual") & (c0 == "monthly")).sum()),
                         n_new_subs=int(((c == "annual") & (c0 == "none")).sum()),
                         breakeven_months=round(12 * (1 - d), 2)))
    g = pd.DataFrame(rows)
    return g, g.loc[g["net"].idxmax()]


# 4. CASE 3: Hulu bundle (no ads, monthly)
def case3(E, T=THRESHOLD, pd_=CASE3_BASE):
    only = {"disney": (0, 1, 0, pd_)}
    c0 = E.choose(only, T)
    m0 = E.margin(c0, only)
    rows = []
    for x in price_grid(0, PMAX - pd_, STEP_CASE):
        plans = {"disney": (0, 1, 0, pd_), "bundle": (1, 1, 0, round(pd_ + x, 2))}
        c = E.choose(plans, T)
        delta = E.margin(c, plans) - m0
        up = (c == "bundle") & (c0 == "disney")
        new = (c == "bundle") & (c0 == "none")
        rows.append(dict(upcharge=x, bundle_price=round(pd_ + x, 2), net=E.per100(delta),
                         upsell=E.per100(delta * up), acquisition=E.per100(delta * new),
                         n_upsell=int(up.sum()), n_new_subs=int(new.sum()), share_bundle=(c == "bundle").mean()))
    g = pd.DataFrame(rows)
    return g, g.loc[g["net"].idxmax()]


# 5. JOINT: full line-up, all prices at once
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
