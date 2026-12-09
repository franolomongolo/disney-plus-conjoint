"""Invariant tests: things that must hold for ANY survey data, so they run on the live file in config.toml.

    python -m unittest discover tests

If one fails after new responses come in, the data (or the code) has a problem the numbers alone would hide.
"""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from conjoint import block_a, block_c, block_s, load_study  # noqa: E402
from conjoint.cases import lineup, today_lineup  # noqa: E402
from conjoint.config import DATA_FILE, PRICE_LEVELS, THRESHOLD  # noqa: E402

TOL = 1e-6


class TestData(unittest.TestCase):
    """The anonymised file is safe to commit and has the survey design we analyse."""

    @classmethod
    def setUpClass(cls):
        cls.raw = pd.read_csv(DATA_FILE, dtype=str)
        cls.st = load_study()

    def test_no_timestamps_or_emails(self):
        for c in self.raw.columns:
            self.assertNotIn(c.strip().lower(), {"timestamp", "marca temporal"}, "timestamp column in the data")
            self.assertFalse(self.raw[c].str.contains(r"@[\w-]+\.\w", na=False).any(), f"e-mail address in column {c[:40]}")

    def test_sixteen_balanced_cards(self):
        self.assertEqual(self.st.n_cards, 16)
        cards = self.st.long.drop_duplicates(["hulu", "noads", "annual", "price"])
        self.assertEqual(len(cards), 16, "two card columns describe the same plan")
        self.assertEqual(sorted(cards["price"].unique()), sorted(PRICE_LEVELS))
        for attr in ("hulu", "noads", "annual"):
            self.assertEqual(int(cards[attr].sum()), 8, f"{attr} is not on exactly half of the cards")
        for p, g in cards.groupby("price"):     # balance: each price with the same mix of the other attributes
            self.assertEqual(len(g), 4)
            for attr in ("hulu", "noads", "annual"):
                self.assertEqual(int(g[attr].sum()), 2, f"price {p}: {attr} unbalanced")

    def test_ratings_and_profile_in_range(self):
        r = self.st.long["rating"].dropna()
        self.assertTrue(((r >= 1) & (r <= 100)).all())
        m = self.st.ok["months"].dropna()
        self.assertTrue(((m >= 0) & (m <= 12)).all())
        self.assertGreater(len(self.st.ok), 0)

    def test_every_usable_respondent_has_a_full_regression(self):
        cols = ["a", "hulu", "noads", "annual", "p9.99", "p13.99", "p17.99"]
        self.assertFalse(self.st.ok[cols].isna().any().any(), "a usable respondent has a missing part-worth")


class TestEngineAndCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.st = load_study()
        cls.E = cls.st.E
        cls.C = block_c(cls.st)

    def test_choice_rule(self):
        """Everyone who subscribes picks their top-rated plan, and it scores at least the threshold."""
        plans = lineup(*today_lineup()[:4], hulu_on_ads=today_lineup()[4])
        choice = self.E.choose(plans)
        U = np.column_stack([self.E.U(*plans[p]) for p in plans])
        names = np.array(list(plans))
        sub = choice != "none"
        self.assertTrue((U.max(axis=1)[sub] >= THRESHOLD).all())
        self.assertTrue((U.max(axis=1)[~sub] < THRESHOLD).all())
        self.assertTrue((names[U.argmax(axis=1)][sub] == choice[sub]).all())

    def test_revenue_by_hand(self):
        """Engine revenue = price x months (12 on the annual plan) + ads x months on ad plans, person by person."""
        plans = lineup(*today_lineup()[:4], hulu_on_ads=today_lineup()[4])
        choice = self.E.choose(plans)
        rev = self.E.revenue(choice, plans)
        for i, c in enumerate(choice):
            if c == "none":
                self.assertEqual(rev[i], 0)
                continue
            hulu, noads, annual, price = plans[c]
            months = self.E.M[i]
            expected = price * (12 if annual else months) + (0 if noads else self.E.ad[i] * months)
            self.assertAlmostEqual(rev[i], expected, places=6)
        self.assertAlmostEqual(self.E.per100(rev), self.C["today_revenue"], places=6)

    def test_case1_decomposition_adds_up(self):
        g = self.C["c1_gain"]
        self.assertAlmostEqual(g.acquisition + g.price_lost + g.ads_recovered, g.delta, places=4)
        m = self.C["c1_menus"]
        self.assertAlmostEqual(m.revenue_per_100.iloc[1] - m.revenue_per_100.iloc[0], g.delta, places=4)

    def test_shares_sum_to_one(self):
        share_cols = [c for c in self.C["jg"].columns if c.startswith("share_")]
        totals = self.C["jg"][share_cols].fillna(0).sum(axis=1)
        self.assertTrue(np.allclose(totals, 1.0))

    def test_search_finds_the_best(self):
        jg, jb = self.C["jg"], self.C["jb"]
        self.assertAlmostEqual(jb.revenue, jg["revenue"].max(), places=6)
        self.assertGreaterEqual(self.C["jfine_best"].revenue, jb.revenue - TOL, "finer grid lost the coarse optimum")

    def test_lineups_respect_constraints(self):
        jg = self.C["jg"]
        self.assertTrue((jg["p_premium"] > jg["p_ads"]).all())
        self.assertTrue((jg["p_premium"] * (1 - jg["annual_discount"]) >= min(PRICE_LEVELS) - 0.01).all())
        self.assertTrue((jg["p_premium"] + jg["bundle_upcharge"] <= max(PRICE_LEVELS) + 0.01).all())

    def test_case2_today_is_on_the_grid(self):
        self.assertEqual(int(self.C["c2"]["is_today"].sum()), 1)

    def test_case1_split_adds_up(self):
        """Waterfall bars: acquired subscription + acquired ads + subscription lost + ads gained = the gain."""
        g = self.C["c1_gain"]
        self.assertAlmostEqual(g.acquisition_subscription + g.acquisition_ads, g.acquisition, places=4)
        self.assertAlmostEqual(g.acquisition_subscription + g.acquisition_ads + g.price_lost + g.ads_recovered, g.delta,
                               places=4)

    def test_case1_flow_groups_cover_everyone(self):
        g, n = self.C["c1_gain"], self.E.n
        p = self.C["c1_people"]
        none_both = int(((p.choice_without_ad_plans == "none") & (p.choice_today == "none")).sum())
        self.assertEqual(int(g.n_acquired + g.n_cannibalized + g.n_stay) + none_both, n)

    def test_case3_full_menu_today_matches_today(self):
        self.assertAlmostEqual(self.C["c3_full_today"].revenue_per_100, self.C["today_revenue"], places=6)


class TestQ4Scenarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.st = load_study()
        cls.S = block_s(cls.st)
        cls.A = block_a(cls.st)

    def test_today_row_matches_and_gains_are_vs_today(self):
        card = self.S["scorecard"].set_index("scenario")
        self.assertAlmostEqual(card.loc["Today", "gain_vs_today"], 0, places=6)
        for s, r in card.iterrows():
            self.assertAlmostEqual(r.revenue_per_100 - card.loc["Today", "revenue_per_100"], r.gain_vs_today, places=6)

    def test_zone_lineups_are_near_the_best_often(self):
        g = self.S["grid"]
        z = g[g.zone != ""]
        self.assertGreater(len(z), 0, "no stable zone found")
        self.assertTrue((z.share_near_best >= 0.25).all())
        self.assertTrue(set(z.zone) <= {"Z1", "Z2"})

    def test_moves_add_up_to_the_gain(self):
        card = self.S["scorecard"].set_index("scenario")
        for k, m in self.S["moves"].items():
            self.assertAlmostEqual(m.change_per_100.sum(), card.loc[k, "gain_vs_today"], places=4)
            self.assertEqual(int(m.people.sum()), self.st.E.n)

    def test_extra_checks_match_the_scorecard(self):
        card = self.S["scorecard"].set_index("scenario")
        cal = self.S["calibration"].set_index("bar")
        mc = self.S["months_check"].set_index("scenario")
        for k in ("A. Fine-tune", "B. Annual lock-in", "C. Cheap ads"):
            self.assertAlmostEqual(cal.loc[50, f"gain_{k}"], card.loc[k, "gain_vs_today"], places=4)
            self.assertAlmostEqual(mc.loc[k, "gain_vs_today"], card.loc[k, "gain_vs_today"], places=4)
        self.assertTrue(cal.share_subscribing_today.is_monotonic_decreasing)

    def test_scenario_prices_stay_in_the_tested_range(self):
        card = self.S["scorecard"]
        for c in ("p_ads", "p_premium", "p_annual_month", "p_bundle_with_ads", "p_bundle_no_ads"):
            self.assertTrue(card[c].between(min(PRICE_LEVELS) - 0.01, max(PRICE_LEVELS) + 0.01).all(), c)

    def test_intervals_contain_the_estimate(self):
        ci = self.A["ci"]
        self.assertTrue(((ci.ci_low <= ci.estimate + TOL) & (ci.estimate <= ci.ci_high + TOL)).all())


if __name__ == "__main__":
    unittest.main()
