"""Full report: runs every block and writes outputs/results.xlsx (one sheet per table) + outputs/summary.md.

    python -P scripts/run_all.py [data/<responses>.csv]
"""
import pandas as pd

from .blocks import block_a, block_b, block_c, block_d, block_s, load_study
from .config import (AD_MINUTES_PER_HOUR, AD_REV_PER_HOUR, ADS_PER_MINUTE, CPM, CURRENT_ANNUAL_DISCOUNT,
                     CURRENT_HULU_UPCHARGE, CURRENT_PRICE,
                     DATA_FILE, OUTPUTS,
                     STEP_CASE, STEP_JOINT, THRESHOLD, THRESHOLD_ALT, WTP_FROM)

README = [
    ("design", "Conjoint design: attributes, levels and the base case"),
    ("sample", "Sample: responses, exclusions, fit, who answered"),
    ("importance", "Block A: importance of each attribute (mean, median, quartiles) and for how many people it is the top one"),
    ("partworth_ci", "Block A: 95% bootstrap intervals of mean part-worths and importances, and of median WTP"),
    ("wtp_vs_today", "Block A: median WTP per feature next to what Disney charges for it today"),
    ("respondents", "One row per respondent: answers, part-worths (beta), WTP ($/mo, read off their price curve), importance, segment, flags"),
    ("basic_partworths", "Block A: mean / median / sd / share positive of each utility, importance and WTP"),
    ("price_curve", "Block A: average price curve (points vs $21.99) and what a point is worth in each price step"),
    ("card_means", "Block A: mean rating per card"),
    ("demand_by_price", "Block A: share rating >= threshold at each monthly price, per plan (each plan on its own)"),
    ("status_quo", "Block A: share and revenue per 100 with today's Disney+ line-up (5 plans, Sept 2026 prices)"),
    ("seg_members", "Block B: each respondent's segment (= attribute with the highest importance)"),
    ("seg_partworths", "Block B: pooled regression per segment: utilities, WTP, importance"),
    ("seg_profile", "Block B: size and profile (months, hours, student, kids, Disney+ status)"),
    ("case1_today_menus", "Block C case 1: market share and revenue, today's line-up without its ad plans (A) vs today's line-up (B)"),
    ("case1_today_gain", "Block C case 1: people acquired vs cannibalised by the ad plans, and the revenue each brings or costs"),
    ("case2_annual_grid", "Block C case 2: today's line-up, revenue per annual discount (today's flagged) vs no annual plan, by source"),
    ("case2_people", "Block C case 2: months a year, liking for annual and choice per person, today's discount vs best"),
    ("case3_reservation_prices", "Block C case 3: each person's reservation price for Hulu on top of today's $12.49 ad plan"),
    ("case3_hulu_cascade", "Block C case 3: reservation-price cascade on today's ad plan: who pays each Hulu upcharge, revenue"),
    ("case3_premium_tier", "Block C case 3: the same on today's premium plan (only +$0.50 fits under the $21.99 ceiling)"),
    ("case3_full_menu", "Block C case 3: whole-menu yearly revenue at today's other prices, per Hulu upcharge on the ad plan"),
    ("joint_top", "Block C case 4: top 25 line-ups (all prices + Hulu placement at once) with plan shares"),
    ("hulu_placement", "Block C case 4: best line-up with Hulu only on premium vs Hulu on premium and on ads"),
    ("joint_near_optimal", "Block C case 4: range of each lever among line-ups within 5% of the best, $1 grid and finer grid"),
    ("joint_finer_grid", "Block C case 4: top 25 line-ups on a finer grid ($0.25, 2.5%) around the optimum"),
    ("revenue_stress_test", "Block C: case 1 and the joint optimum if an ad viewing hour is worth $0 / 0.12 / 0.24 / 0.45"),
    ("joint_vs_today", "Block C case 4: recommended line-up vs today's line-up: prices, plan shares, revenue"),
    ("seg_x_case", "Block C: who is acquired / downgrades (case 1), takes today's annual (case 2), pays the best Hulu upcharge (case 3)"),
    ("seg_x_plan", "Block C: share of each segment choosing each plan in the best line-up"),
    ("check_d1_price_sanity", "Block D, D1: share of people whose rating falls at every price step (flagged ones listed)"),
    ("check_d1_people", "Block D, D1: per respondent"),
    ("check_d2_annual", "Block D, D2: who takes today's annual plan by months-a-year band (size of the annual bias)"),
    ("check_d3_holdout", "Block D, D3: leave-one-card-out prediction error vs a naive benchmark"),
    ("check_d3_people", "Block D, D3: holdout error per respondent"),
    ("check_d4_subscribers", "Block D, D4: current subscribers: plan today and reaction to +$2, predicted vs stated"),
    ("check_d4_price_importance", "Block D, D4: median price importance by stated reaction to +$2"),
    ("check_d5_threshold70", "Block D, D5: key results with the 'would subscribe' bar at 50 vs 70"),
    ("assumptions", "Every parameter not taken from the survey"),
    ("q4_zones", "Q4: the two stable zones (near the best in >= 25% of 1,000 bootstrap resamples): ranges and stress results"),
    ("q4_zone_grid", "Q4: every line-up on the $0.50 / 5-point grid with revenue under each stress and bootstrap scores (zone ones first)"),
    ("q4_scenarios", "Q4: the three scenarios (A fine-tune, B annual lock-in, C cheap ads) and today: lever settings and logic"),
    ("q4_scorecard", "Q4: same scorecard for each scenario vs today: revenue, plan shares, bootstrap, stress tests, neighbours, edges"),
    ("q4_moves", "Q4: who moves from today's line-up to each scenario, grouped (from plan, to plan), with the revenue change"),
    ("q4_calibration", "Q4: gain vs today at each 'would subscribe' bar (50-80), incl. the short-term move; compare share_subscribing_today with the real 24%"),
    ("q4_months_check", "Q4: gain from people who watch 6 months or less, annual subscribers, and the gain if annual plans were paid only for months watched"),
]


def assumptions_table():
    return pd.DataFrame({
        "parameter": ["OBJECTIVE", "THRESHOLD", "THRESHOLD_ALT", "AD_MINUTES_PER_HOUR", "ADS_PER_MINUTE", "CPM",
                      "AD_REV_PER_HOUR (derived)", "WTP_FROM", "CURRENT_PRICE", "CURRENT_ANNUAL_DISCOUNT",
                      "CURRENT_HULU_UPCHARGE", "STEP_CASE / STEP_JOINT"],
        "value": ["revenue (no cost data)", THRESHOLD, THRESHOLD_ALT, AD_MINUTES_PER_HOUR, ADS_PER_MINUTE, CPM,
                  round(AD_REV_PER_HOUR, 3), WTP_FROM, str(CURRENT_PRICE), CURRENT_ANNUAL_DISCOUNT,
                  CURRENT_HULU_UPCHARGE, f"{STEP_CASE} / {STEP_JOINT}"],
        "source": ["our choice", "survey design", "check D5", "ASSUMPTION (Disney's stated ad load)", "30-second spots",
                   "ASSUMPTION (trade press)", "minutes x ads per minute x CPM / 1000", "reference price (WTP)",
                   "Disney+ US prices after the Sept 2026 increase (team EVC doc, press)",
                   "$214.99/yr vs 12 x $21.49", "$12.99 - $12.49 = $21.99 - $21.49", "grid resolution"]})


def _q4_lines(card):
    out = []
    for _, r in card.iterrows():
        line = (f"- {r.scenario}: ads ${r.p_ads:.2f} · premium ${r.p_premium:.2f} · annual -{r.annual_discount:.0%} "
                f"(${r.p_annual_month:.2f}/mo) · D+ & Hulu with ads ${r.p_bundle_with_ads:.2f} -> ${r.revenue_per_100:,.0f}/yr per 100")
        if r.scenario != "Today":
            line += (f" ({r.gain_pct:+.0%}) · beats today in {r.share_beats_today:.0%} of resamples · gain with bar 70 "
                     f"{r['gain_threshold_70']:+,.0f} · ads $0.12/h {r['gain_ads_0.12']:+,.0f} · ads $0.45/h {r['gain_ads_0.45']:+,.0f}")
        out.append(line)
    return out


def _extra_lines(S):
    cal, mc = S["calibration"], S["months_check"].set_index("scenario")
    names = [c[5:] for c in cal.columns if c.startswith("gain_")]
    out = [f"- Calibration (real share subscribing {S['real_share_subscribing']:.0%}): gain vs today by bar"]
    for _, r in cal.iterrows():
        out.append(f"  - bar {int(r.bar)} (model: {r.share_subscribing_today:.0%} subscribe today): "
                   + " · ".join(f"{k} {r[f'gain_{k}']:+,.0f}" for k in names))
    for k, r in mc.iterrows():
        out.append(f"- {k}: {r.gain_from_short_stay:+,.0f} of {r.gain_vs_today:+,.0f} from people watching <= 6 months · "
                   f"{int(r.annual_subscribers)} annual ({int(r.annual_subscribers_short_stay)} watch <= 6 months) · "
                   f"if annual paid only months watched {r.gain_if_annual_paid_months_watched:+,.0f}")
    return out


def main(path=DATA_FILE):
    OUTPUTS.mkdir(exist_ok=True)
    st = load_study(path)
    A = block_a(st)
    B = block_b(st)
    C = block_c(st)
    D = block_d(st, C)
    S = block_s(st)
    pw = st.pw

    sheets = {
        "README": pd.DataFrame(README, columns=["sheet", "content"]),
        "design": A["design"], "sample": A["sample"], "importance": A["importance"], "partworth_ci": A["ci"],
        "wtp_vs_today": A["wtp_vs_today"],
        "respondents": pw.drop(columns=["hours_raw"]),
        # Block A
        "basic_partworths": A["basic_partworths"], "price_curve": A["price_curve"], "card_means": A["card_means"],
        "demand_by_price": A["demand_by_price"], "status_quo": A["status_quo"],
        # Block B
        "seg_members": B["members"], "seg_partworths": B["seg_pw"], "seg_profile": B["profile"],
        # Block C
        "case1_today_menus": C["c1_menus"], "case1_today_gain": C["c1_gain"].rename("value").rename_axis("item").reset_index(),
        "case2_annual_grid": C["c2"], "case2_people": C["c2_people"],
        "case3_reservation_prices": C["c3_rp"], "case3_hulu_cascade": C["c3"], "case3_premium_tier": C["c3_premium"],
        "case3_full_menu": C["c3_full"],
        "joint_top": C["jg"].head(25), "hulu_placement": C["hulu_placement"], "joint_near_optimal": pd.concat({"case4_grid": C["j_near"], "finer_grid": C["jfine_near"]}).reset_index(level=0).rename(columns={"level_0": "grid"}), "joint_finer_grid": C["jfine"].head(25), "revenue_stress_test": C["ad_stress"],
        "joint_vs_today": C["jvo"],
        "seg_x_case": C["seg_case"], "seg_x_plan": C["seg_plan"],
        # Block D
        "check_d1_price_sanity": D["d1"], "check_d1_people": D["d1_people"], "check_d2_annual": D["d2"],
        "check_d3_holdout": D["d3"], "check_d3_people": D["d3_people"], "check_d4_subscribers": D["d4"],
        "check_d4_price_importance": D["d4_price_importance"], "check_d5_threshold70": D["d5"], "assumptions": assumptions_table(),
        # Q4 scenarios
        "q4_zones": S["zones"],
        "q4_zone_grid": S["grid"].sort_values(["zone", "share_near_best"], ascending=[False, False]).head(500),
        "q4_scenarios": S["scenarios"], "q4_scorecard": S["scorecard"],
        "q4_moves": pd.concat({k: v for k, v in S["moves"].items()}).reset_index(level=0).rename(columns={"level_0": "scenario"}),
        "q4_calibration": S["calibration"], "q4_months_check": S["months_check"],
    }
    assert [s for s, _ in README] == [s for s in sheets if s != "README"]
    with pd.ExcelWriter(OUTPUTS / "results.xlsx") as xw:
        for name, df in sheets.items():
            df.round(3).to_excel(xw, sheet_name=name[:31], index=False)

    ok, m, g, jb = st.ok, C["c1_menus"], C["c1_gain"], C["jb"]
    c2b, c2t, c3b, c3t = C["c2b"], C["c2_today"], C["c3b"], C["c3_today"]
    p3 = C["c3_premium"].iloc[0]
    flags = pw.loc[pw["flag"] != "ok", ["rid", "flag"]]
    d4, d5 = D["d4"], D["d5"].set_index("result")
    lines = [
        "# Disney+ conjoint: run summary", "",
        f"- Responses {len(pw)} · used {len(ok)} · cards {st.n_cards} · threshold {THRESHOLD} (check {THRESHOLD_ALT})",
        *[f"- {r.rid}: {r.flag}" for r in flags.itertuples()],
        f"- Median R² of individual regressions: {ok['r2'].median():.2f}", "",
        "## A. What customers value",
        f"- Importance: price {ok['imp_Price'].mean():.0%} (top attribute for {int(A['importance'].n_top_attribute.iloc[0])} of {len(ok)}) · ads {ok['imp_Ads'].mean():.0%} · "
        f"Hulu {ok['imp_Hulu'].mean():.0%} · commitment {ok['imp_Commitment'].mean():.0%}",
        f"- Median WTP: no ads ${ok['wtp_noads'].median():.2f} · Hulu ${ok['wtp_hulu'].median():.2f} · "
        f"annual ${ok['wtp_annual'].median():.2f} per month (read off each price curve from ${WTP_FROM})",
        "- A point is worth " + " · ".join(f"${r.usd_per_point_to_next:.2f} from ${r.price}" for r in
                                         A["price_curve"].dropna().itertuples()), "",
        "## B. Segments (attribute with the highest importance)",
        *[f"- {r.segment}: n={r.n}" for r in B["profile"].itertuples()], "",
        "## C. Business cases",
        f"- Case 1 (ad plans in today's line-up): without them {m.share_subscribing[0]:.0%} subscribe -> "
        f"${m.revenue_per_100[0]:,.0f}/yr per 100 · with them (today) {m.share_subscribing[1]:.0%} -> "
        f"${m.revenue_per_100[1]:,.0f} · acquired {int(g.n_acquired)}, cannibalised {int(g.n_cannibalized)}, net {g.delta:+,.0f}",
        f"- Case 2 (annual discount in today's line-up): today's {c2t.discount:.1%} (${c2t.p_annual:.2f}/mo) -> "
        f"${c2t.revenue_per_100:,.0f}/yr per 100 · best {c2b.discount:.1%} (${c2b.p_annual:.2f}/mo) -> ${c2b.revenue_per_100:,.0f} · "
        f"range ${C['c2'].revenue_per_100.min():,.0f}-${C['c2'].revenue_per_100.max():,.0f}",
        f"- Case 3 (Hulu cascade on today's ${C['c3'].bundle_price[0] - C['c3'].upcharge[0]:.2f} ad plan): today's "
        f"+${c3t.upcharge:.2f} -> {int(c3t.n_willing)} pay, ${c3t.revenue_per_100_month:,.0f}/month per 100 · best "
        f"+${c3b.upcharge:.2f} -> {int(c3b.n_willing)} pay, ${c3b.revenue_per_100_month:,.0f} · premium tier: "
        f"+${p3.upcharge:.2f} (all that fits) -> {int(p3.n_willing)} pay",
        f"- Case 3 on the whole menu: best Hulu upcharge on the ad plan +${C['c3_full_best'].upcharge_on_ads:.2f} -> "
        f"${C['c3_full_best'].revenue_per_100:,.0f}/yr per 100 (today +${C['c3_full_today'].upcharge_on_ads:.2f}: "
        f"${C['c3_full_today'].revenue_per_100:,.0f})",
        f"- Case 4 (joint): Hulu {'on premium and ads' if jb.hulu_on_ads else 'only on premium'} · ads ${jb.p_ads:.2f} · premium ${jb.p_premium:.2f} · annual -{jb.annual_discount:.0%} · "
        f"bundle +${jb.bundle_upcharge:.2f} -> ${jb.revenue:,.0f}/yr per 100 "
        f"(today's line-up: ${C['today_revenue']:,.0f})", "",
        "## Q4. Three scenarios vs today (same scorecard)",
        *_q4_lines(S["scorecard"]),
        *_extra_lines(S), "",
        "## D. Checks",
        f"- D1 price sanity: {D['d1'].share_monotone[0]:.0%} fall at every price step; flagged: {D['d1'].flagged[0] or 'none'}",
        f"- D2 annual (today's {CURRENT_ANNUAL_DISCOUNT:.1%} off): of people paying 1-3 months a year, {int(D['d2'].n_take_annual[0])} of {int(D['d2'].n[0])} "
        f"take the annual plan",
        f"- D3 holdout: avg error {D['d3'].mae_model[0]:.1f} pts vs {D['d3'].mae_naive[0]:.1f} naive · "
        f"{D['d3'].share_same_side_of_50[0]:.0%} on the right side of 50",
        (f"- D4 current subscribers ({len(d4)}): plan today {d4['plan_match'].mean():.0%} match · "
         f"+$2 reaction {d4['plus2_match'].mean():.0%} match") if len(d4) else
        "- D4: no current subscriber with a plan the conjoint covers",
        f"- D5 threshold 70: joint premium ${d5.loc['Joint P_premium'].iloc[0]:.2f} -> ${d5.loc['Joint P_premium'].iloc[1]:.2f}, "
        f"revenue ${d5.loc['Joint revenue'].iloc[0]:,.0f} -> ${d5.loc['Joint revenue'].iloc[1]:,.0f}",
        "", "All tables: outputs/results.xlsx (see README sheet).",
    ]
    (OUTPUTS / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
