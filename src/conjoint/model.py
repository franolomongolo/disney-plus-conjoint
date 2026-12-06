"""Step 1-2 of the method: one OLS regression per respondent, then lambda, WTP and importance."""
import numpy as np
import pandas as pd

from .config import AD_REV_PER_HOUR, DISNEY_HOURS_SHARE, PRICE_LEVELS, TERMS, WEEKS_PER_MONTH


def design(df):
    X = np.column_stack([np.ones(len(df)), df["hulu"], df["noads"], df["annual"]]
                        + [np.isclose(df["price"], p).astype(float) for p in PRICE_LEVELS[:-1]])
    return X


def ols(df):
    X, y = design(df), df["rating"].to_numpy()
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    r2 = 1 - ((y - X @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return beta, r2


def add_derived(pw):
    """lambda, WTP and importance from the part-worth columns (works for people and segments)."""
    pw = pw.copy()
    pw["lambda_pts_per_usd"] = pw["p9.99"] / (PRICE_LEVELS[-1] - PRICE_LEVELS[0])   # class method
    price_ok = pw["lambda_pts_per_usd"] > 0.5
    for t in ("noads", "hulu", "annual"):
        pw[f"wtp_{t}"] = np.where(price_ok, pw[t] / pw["lambda_pts_per_usd"], np.nan)
    price_pw = pw[["p9.99", "p13.99", "p17.99"]].assign(base=0.0)
    ranges = pd.DataFrame({"Price": price_pw.max(axis=1) - price_pw.min(axis=1), "Ads": pw["noads"].abs(),
                           "Hulu": pw["hulu"].abs(), "Commitment": pw["annual"].abs()})
    for c, v in ranges.div(ranges.sum(axis=1), axis=0).items():
        pw[f"imp_{c}"] = v
    return pw, price_ok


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
    derived, price_ok = add_derived(pw[ok])
    pw = pw.join(derived.drop(columns=pw.columns.intersection(derived.columns)))
    pw.loc[ok & ~price_ok.reindex(pw.index, fill_value=False), "flag"] = "ok, no $ WTP (rating does not fall with price)"
    pw["ad_rev_month"] = (pw["hours"].fillna(pw["hours"].median()) * WEEKS_PER_MONTH
                          * DISNEY_HOURS_SHARE * AD_REV_PER_HOUR)
    return pw
