"""Regression test: the key results must not change by accident when the code is edited.

It always runs on a FROZEN copy of the survey data (tests/fixtures/), not on the file in config.toml, so new
survey responses never break it: if it fails, the code changed the results. Then either fix the code or, if the
change is deliberate, accept the new numbers:

    python -m unittest discover tests                # check
    python tests/test_regression.py --update         # accept new numbers after a deliberate method change

To move the frozen data forward (e.g. the final sample): copy the anonymised file into tests/fixtures/, point
FIXTURE below to it, run --update, and say so in the commit message.

Runs in a few seconds.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from conjoint import block_a, block_b, block_c, block_s, load_study  # noqa: E402
from conjoint.checks import check_holdout, check_price_sanity  # noqa: E402

EXPECTED = Path(__file__).with_name("expected_key_results.json")
FIXTURE = Path(__file__).parent / "fixtures" / "2026-12-07_responses.csv"


def key_results():
    st = load_study(FIXTURE)
    A = block_a(st)
    B = block_b(st)
    C = block_c(st)
    basic = A["basic_partworths"].set_index("measure")
    d1, _ = check_price_sanity(st.ok)
    d3, _, _ = check_holdout(st.ok, st.long)
    S = block_s(st)
    card = S["scorecard"].set_index("scenario")
    m, g, jb = C["c1_menus"], C["c1_gain"], C["jb"]
    return {
        "n_used": len(st.ok),
        "mean_partworth_hulu": basic.loc["hulu", "mean"],
        "mean_partworth_noads": basic.loc["noads", "mean"],
        "mean_importance_price": basic.loc["imp_Price", "mean"],
        "median_wtp_noads": basic.loc["wtp_noads", "median"],
        "case1_revenue_without_ad_plans": m.revenue_per_100[0], "case1_revenue_today_lineup": m.revenue_per_100[1],
        "case1_n_acquired": g.n_acquired, "case1_n_cannibalized": g.n_cannibalized,
        "case2_today_revenue": C["c2_today"].revenue_per_100, "case2_best_discount": C["c2b"].discount,
        "case2_best_revenue": C["c2b"].revenue_per_100,
        "case3_today_revenue": C["c3_today"].revenue_per_100_month, "case3_best_upcharge": C["c3b"].upcharge,
        "case3_best_revenue": C["c3b"].revenue_per_100_month,
        "joint_hulu_on_ads": float(jb.hulu_on_ads), "joint_p_ads": jb.p_ads, "joint_p_premium": jb.p_premium,
        "joint_discount": jb.annual_discount, "joint_upcharge": jb.bundle_upcharge, "joint_revenue": jb.revenue,
        "today_lineup_revenue": C["today_revenue"],
        "joint_fine_revenue": C["jfine_best"].revenue,
        "n_segments": int(B["profile"]["segment"].nunique()),
        "d1_share_monotone": d1.share_monotone[0],
        "d3_mae_model": d3.mae_model[0],
        "case1_acquisition_subscription": g.acquisition_subscription, "case1_acquisition_ads": g.acquisition_ads,
        "case3_full_best_upcharge": C["c3_full_best"].upcharge_on_ads, "case3_full_best_revenue": C["c3_full_best"].revenue_per_100,
        "importance_price_n_top": A["importance"].n_top_attribute.iloc[0],
        "q4_n_zone_lineups": int((S["grid"].zone != "").sum()),
        **{f"q4_revenue_{k[0]}": card.loc[k, "revenue_per_100"] for k in card.index if k != "Today"},
        **{f"q4_share_beats_today_{k[0]}": card.loc[k, "share_beats_today"] for k in card.index if k != "Today"},
    }


def as_float(d):
    return {k: float(v) for k, v in d.items()}


class TestKeyResults(unittest.TestCase):
    def test_key_results_unchanged(self):
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        actual = as_float(key_results())
        self.assertEqual(sorted(actual), sorted(expected), "set of key results changed")
        for k, v in expected.items():
            with self.subTest(result=k):
                self.assertAlmostEqual(actual[k], v, places=4)


if __name__ == "__main__":
    if "--update" in sys.argv:
        EXPECTED.write_text(json.dumps(as_float(key_results()), indent=2) + "\n", encoding="utf-8")
        print("updated", EXPECTED.name)
    else:
        unittest.main()
