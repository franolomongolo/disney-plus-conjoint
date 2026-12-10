"""Steps 3-5 of the method: predict any plan's rating, apply the choice rule, compute yearly revenue."""
import numpy as np

from .config import PMAX, PMIN, PRICE_LEVELS, THRESHOLD


class Engine:
    """Predicts each respondent's rating of any plan and turns choices into yearly revenue."""

    def __init__(self, pw):
        self.n = len(pw)
        self.a, self.bh, self.bn, self.ba = (pw[c].to_numpy() for c in ("a", "hulu", "noads", "annual"))
        self.price_pw = np.column_stack([pw["p9.99"], pw["p13.99"], pw["p17.99"], np.zeros(self.n)])
        self.M = pw["months"].fillna(pw["months"].median()).to_numpy()
        self.ad = pw["ad_revenue_per_month"].to_numpy()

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
        # Rounded so that float noise (which differs across numpy versions) can't flip a rating that is exactly
        # at the bar of 50, or a tie between two plans: ties go to the first plan listed, on every machine.
        Um = np.round(np.column_stack([self.U(*plans[p]) for p in names]), 9)
        out = np.array(names, dtype=object)[Um.argmax(axis=1)]
        out[Um.max(axis=1) < T] = "none"
        return out

    def revenue(self, choice, plans):
        """Yearly revenue per respondent = price x months paid + ad revenue per month x months watching.

        Months watching = the months the person said they'd keep a service like Disney+ (survey).
        Months paid = the same on a monthly plan; 12 on an annual plan (locked in, even if they stop watching).
        Ads only earn money while they watch. Nothing chosen = $0.
        """
        m = np.zeros(self.n)
        for name, (h, na, an, P) in plans.items():
            sel = choice == name
            months_watching = self.M[sel]
            months_paid = 12 if an else months_watching
            ads = 0.0 if na else self.ad[sel]
            m[sel] = P * months_paid + ads * months_watching
        return m

    def per100(self, x):
        return x.sum() * 100 / self.n


def price_grid(lo, hi, step):
    return np.round(np.arange(lo, hi + 1e-6, step), 2)

