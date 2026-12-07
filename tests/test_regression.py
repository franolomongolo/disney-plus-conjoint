"""Regression test: the key results must not change by accident when the code is edited.

    python -m unittest discover tests                # check
    python tests/test_regression.py --update         # accept new numbers (new data or a deliberate change)

Runs in a few seconds.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from conjoint import block_a, block_b, block_c, load_study  # noqa: E402
from conjoint.checks import check_holdout, check_price_sanity  # noqa: E402

EXPECTED = Path(__file__).with_name("expected_key_results.json")


def key_results():
    st = load_study()
    A = block_a(st)
    B = block_b(st)
    C = block_c(st)
    basic = A["basic_partworths"].set_index("measure")
    d1, _ = check_price_sanity(st.ok)
    d3, _, _ = check_holdout(st.ok, st.long)
    c1b, c2b, c3b, jb = C["c1b"], C["c2b"], C["c3b"], C["jb"]
    return {
        "n_used": len(st.ok),
        "mean_partworth_hulu": basic.loc["hulu", "mean"],
        "mean_partworth_noads": basic.loc["noads", "mean"],
        "mean_importance_price": basic.loc["imp_Price", "mean"],
        "median_wtp_noads": basic.loc["wtp_noads", "median"],
        "case1_p_ads": c1b.p_ads, "case1_p_premium": c1b.p_premium, "case1_revenue": c1b.revenue_both,
        "case2_discount": c2b.discount, "case2_net": c2b.net,
        "case3_upcharge": c3b.upcharge, "case3_revenue": c3b.revenue_per_100_month,
        "joint_hulu_on_ads": float(jb.hulu_on_ads), "joint_p_ads": jb.p_ads, "joint_p_premium": jb.p_premium,
        "joint_discount": jb.annual_discount, "joint_upcharge": jb.bundle_upcharge, "joint_revenue": jb.revenue,
        "one_by_one_revenue": C["obo_revenue"],
        "case2_sweep_net_sum": float(C["c2_sweep"].net.sum()), "case3_sweep_revenue_sum": float(C["c3_sweep"].revenue_per_100_month.sum()),
        "n_segments": int(B["profile"]["segment"].nunique()),
        "d1_share_monotone": d1.share_monotone[0],
        "d3_mae_model": d3.mae_model[0],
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
