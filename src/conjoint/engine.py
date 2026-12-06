"""Steps 3-5 of the method: predict any plan's rating, apply the choice rule, compute yearly margin."""
import numpy as np

from .config import GOOD_RANGE, HULU_COST, PMAX, PMIN, PRICE_LEVELS, THRESHOLD, VAR_COST


class Engine:
    """Predicts each respondent's rating of any plan and turns choices into yearly margin."""

    def __init__(self, pw):
        self.n = len(pw)
        self.a, self.bh, self.bn, self.ba = (pw[c].to_numpy() for c in ("a", "hulu", "noads", "annual"))
        self.price_pw = np.column_stack([pw["p9.99"], pw["p13.99"], pw["p17.99"], np.zeros(self.n)])
        self.M = pw["months"].fillna(pw["months"].median()).to_numpy()
        self.ad = pw["ad_rev_month"].to_numpy()
        self.hulu_cost = HULU_COST
        self.var_cost = VAR_COST

    def f_price(self, P):
        if not PMIN - 1e-6 <= P <= PMAX + 1e-6:
            raise ValueError(f"${P:.2f} is outside the tested range: no extrapolation")
        k = min(int(np.searchsorted(PRICE_LEVELS, P, side="right")) - 1, 2)
        w = (P - PRICE_LEVELS[k]) / (PRICE_LEVELS[k + 1] - PRICE_LEVELS[k])
        return self.price_pw[:, k] * (1 - w) + self.price_pw[:, k + 1] * w

    def U(self, hulu, noads, annual, P):
        return self.a + self.bh * hulu + self.bn * noads + self.ba * annual + self.f_price(P)

    def choose(self, plans, T=THRESHOLD):
        """plans: {name: (hulu, noads, annual, price)} -> chosen plan name per respondent ('none' if < T)."""
        names = list(plans)
        Um = np.column_stack([self.U(*plans[p]) for p in names])
        out = np.array(names, dtype=object)[Um.argmax(axis=1)]
        out[Um.max(axis=1) < T] = "none"
        return out

    def margin(self, choice, plans):
        """Yearly margin per respondent: monthly plans pay M_i months, annual plans pay 12."""
        m = np.zeros(self.n)
        for name, (h, na, an, P) in plans.items():
            sel = choice == name
            months = 12 if an else self.M[sel]
            ads = 0.0 if na else self.ad[sel]
            m[sel] = (P + ads - self.var_cost - self.hulu_cost * h) * months
        return m

    def per100(self, x):
        return x.sum() * 100 / self.n


def price_grid(lo, hi, step):
    return np.round(np.arange(lo, hi + 1e-6, step), 2)


def good_range(df, col):
    top = df[col].max()
    return df[df[col] >= GOOD_RANGE * top]
