"""One-off check: is the case 4 optimum global? Searches EVERY line-up on the fine grid ($0.25 prices, 2.5% discount
steps, both Hulu placements; about 550,000 line-ups, ~30 s) and prints the best ones. Not part of the pipeline
(too slow to run in every notebook); the pipeline searches the $1 grid plus a fine window around its optimum.

    python -P scripts/check_global_optimum.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from conjoint import load_study  # noqa: E402
from conjoint.config import PMAX, PMIN, THRESHOLD  # noqa: E402
from conjoint.engine import price_grid  # noqa: E402

STEP, DSTEP, DMAX = 0.25, 0.025, 0.40


def main():
    E = load_study().E
    t0 = time.time()
    prices = price_grid(PMIN, PMAX, STEP)
    discs = np.round(np.arange(0, DMAX + 1e-9, DSTEP), 3)
    f = {p: E.f_price(p) for p in prices}
    rows = []
    for hoa in (False, True):
        for pa in prices:
            u_ads = E.a + f[pa]
            for pp in prices:
                if pp <= pa:
                    continue
                u_pm = E.a + E.bn + f[pp]
                for d in discs:
                    pan = round(pp * (1 - d), 2)
                    if pan < PMIN:
                        continue
                    u_pa = E.a + E.bn + E.ba + E.f_price(pan)
                    for x in price_grid(0, PMAX - pp, STEP):
                        # plans: (utility, monthly price, pays 12 months?, earns ads?) in the same order as cases.lineup
                        plans = [(u_ads, pa, False, True), (u_pm, pp, False, False), (u_pa, pan, True, False),
                                 (E.a + E.bh + E.bn + E.f_price(round(pp + x, 2)), round(pp + x, 2), False, False)]
                        if hoa:
                            plans.append((E.a + E.bh + E.f_price(round(pa + x, 2)), round(pa + x, 2), False, True))
                        um = np.column_stack([p[0] for p in plans])
                        k, ok = um.argmax(axis=1), um.max(axis=1) >= THRESHOLD
                        rev = 0.0
                        for j, (_, price, annual, ads) in enumerate(plans):
                            sel = ok & (k == j)
                            m = E.M[sel]
                            rev += (price * (np.full(m.size, 12.0) if annual else m)).sum() + (E.ad[sel] * m).sum() * ads
                        rows.append((hoa, pa, pp, d, x, rev * 100 / E.n))
    g = pd.DataFrame(rows, columns=["hulu_on_ads", "p_ads", "p_premium", "annual_discount", "bundle_upcharge", "revenue"])
    g = g.sort_values("revenue", ascending=False).reset_index(drop=True)
    top = g[g["revenue"] >= 0.95 * g["revenue"].iloc[0]]
    print(f"{len(g):,} line-ups in {time.time() - t0:.0f} s\n")
    print(g.head(10).round(2).to_string())
    print(f"\n{len(top)} line-ups within 5% of the best; range of each lever among them:")
    print(top.drop(columns="hulu_on_ads").agg(["min", "max"]).round(3).to_string())


if __name__ == "__main__":
    main()
