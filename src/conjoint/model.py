"""Step 1-2 of the method: one OLS regression per respondent, then WTP (read off each person's price curve)
and importance."""
import numpy as np
import pandas as pd

from .config import AD_REV_PER_HOUR, PMAX, PMIN, PRICE_LEVELS, TERMS, WEEKS_PER_MONTH, WTP_FROM


def design(df):
    X = np.column_stack([np.ones(len(df)), df["hulu"], df["noads"], df["annual"]]
                        + [np.isclose(df["price"], p).astype(float) for p in PRICE_LEVELS[:-1]])
    return X


def ols(df):
    X, y = design(df), df["rating"].to_numpy()
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    r2 = 1 - ((y - X @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return beta, r2


def wtp_on_curve(price_pw, beta, p0=WTP_FROM, step=0.01):
    """Dollars a feature is worth, read off each person's own price curve (straight lines between the tested prices).

    beta >= 0: how far the price can rise from p0 before the rating drops by beta points (what they'd pay for it).
    beta <  0: how far the price must fall from p0 to win those points back (returned negative: a discount).
    We never go outside $9.99-$21.99, so from $13.99 the answer is capped at +$8 / -$4; `beyond` marks those people.
    """
    up, down = np.arange(p0, PMAX + 1e-9, step), np.arange(p0, PMIN - 1e-9, -step)
    out, beyond = np.empty(len(beta)), np.zeros(len(beta), dtype=bool)
    for i, (f, b) in enumerate(zip(price_pw, beta)):
        f0 = np.interp(p0, PRICE_LEVELS, f)
        path = up if b >= 0 else down
        moved = (f0 - np.interp(path, PRICE_LEVELS, f)) if b >= 0 else (np.interp(path, PRICE_LEVELS, f) - f0)
        hit = np.nonzero(moved >= abs(b) - 1e-9)[0]
        out[i] = (path[hit[0]] if len(hit) else path[-1]) - p0
        beyond[i] = not len(hit)
    return out, beyond


def add_derived(pw):
    """WTP and importance from the part-worth columns (works for people and segments)."""
    pw = pw.copy()
    price_pw = pw[["p9.99", "p13.99", "p17.99"]].assign(base=0.0)
    for t in ("noads", "hulu", "annual"):
        pw[f"wtp_{t}"], pw[f"wtp_{t}_beyond_range"] = wtp_on_curve(price_pw.to_numpy(), pw[t].to_numpy())
    ranges = pd.DataFrame({"Price": price_pw.max(axis=1) - price_pw.min(axis=1), "Ads": pw["noads"].abs(),
                           "Hulu": pw["hulu"].abs(), "Commitment": pw["annual"].abs()})
    for c, v in ranges.div(ranges.sum(axis=1), axis=0).items():
        pw[f"imp_{c}"] = v
    return pw


def fit_individuals(resp, long):
    rows = []
    for rid, g in long.dropna(subset=["rating"]).groupby("rid"):
        rec = {"rid": rid, "n_cards": len(g), "rating_sd": g["rating"].std(ddof=0)}
        if len(g) < 12:
            rec["flag"] = "excluded: fewer than 12 ratings"
        elif rec["rating_sd"] == 0:
            rec["flag"] = "excluded: same rating on every card"
        else:
            beta, rec["r2"] = ols(g)
            rec.update(dict(zip(["a"] + TERMS, beta)))
            rec["flag"] = "ok"
        rows.append(rec)
    pw = resp.merge(pd.DataFrame(rows), on="rid", how="left")
    ok = pw["flag"] == "ok"
    derived = add_derived(pw[ok])
    pw = pw.join(derived.drop(columns=pw.columns.intersection(derived.columns)))
    # Ad revenue per month if they're on a plan with ads: survey hours per week x weeks per month x $ per hour
    pw["ad_revenue_per_month"] = pw["hours"].fillna(pw["hours"].median()) * WEEKS_PER_MONTH * AD_REV_PER_HOUR
    return pw
