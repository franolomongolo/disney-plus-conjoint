"""Full report: runs every block and writes outputs/results.xlsx (one sheet per table) + outputs/summary.md.

    python -P scripts/run_all.py [data/<responses>.csv]
"""
import pandas as pd

from .blocks import block_a, block_b, block_c, block_d, load_study
from .config import (AD_MINUTES_PER_HOUR, AD_REV_PER_HOUR, ADS_PER_MINUTE, CASE2_MONTHLY, CPM, CURRENT_PRICE,
                     DATA_FILE, OUTPUTS,
                     STEP_CASE, STEP_JOINT, THRESHOLD, THRESHOLD_ALT, WTP_FROM)

README = [
    ("respondents", "One row per respondent: answers, part-worths (beta), WTP ($/mo, read off their price curve), importance, segment, flags"),
    ("basic_partworths", "Block A: mean / median / sd / share positive of each utility, importance and WTP"),
    ("price_curve", "Block A: average price curve (points vs $21.99) and what a point is worth in each price step"),
    ("card_means", "Block A: mean rating per card"),
    ("demand_by_price", "Block A: share rating >= threshold at each monthly price, per plan (each plan on its own)"),
    ("status_quo", "Block A: share and revenue per 100 at today's prices (CURRENT_PRICE placeholders)"),
    ("seg_members", "Block B: each respondent's segment (= attribute with the highest importance)"),
    ("seg_partworths", "Block B: pooled regression per segment: utilities, WTP, importance"),
    ("seg_profile", "Block B: size and profile (months, hours, student, kids, Disney+ status)"),
    ("case1_ads_grid", "Block C case 1: yearly revenue per 100 for every P_ads x P_premium, plus where it comes from"),
    ("case2_annual_grid", "Block C case 2: net revenue gain per annual discount, split into new subscribers / switchers"),
    ("case2_people", "Block C case 2 at the best discount: months a year, liking for annual and choice per person"),
    ("case2_annual_by_price", "Block C case 2 at every premium price: best discount, gain and who takes the annual"),
    ("case3_hulu_revenue", "Block C case 3: people willing to pay each Hulu upcharge and monthly revenue per 100"),
    ("case3_hulu_by_price", "Block C case 3 at every Disney+ price: best Hulu upcharge, who pays it, cap reached?"),
    ("joint_top", "Block C case 4: top 25 line-ups (all prices + Hulu placement at once) with plan shares"),
    ("hulu_placement", "Block C case 4: best line-up with Hulu only on premium vs Hulu on premium and on ads"),
    ("revenue_stress_test", "Block C: recommended prices and revenue if an ad viewing hour is worth $0 / 0.12 / 0.24 / 0.45"),
    ("joint_vs_one_by_one", "Block C case 4: joint best vs plugging the one-by-one optima into the same line-up"),
    ("seg_x_case", "Block C: who is acquired / downgrades (case 1), takes annual (case 2), pays the Hulu upcharge (case 3)"),
    ("seg_x_plan", "Block C: share of each segment choosing each plan in the best line-up"),
    ("check_d1_price_sanity", "Block D, D1: share of people whose rating falls at every price step (flagged ones listed)"),
    ("check_d1_people", "Block D, D1: per respondent"),
    ("check_d2_annual", "Block D, D2: who takes the annual plan by months-a-year band (size of the annual bias)"),
    ("check_d3_holdout", "Block D, D3: leave-one-card-out prediction error vs a naive benchmark"),
    ("check_d3_people", "Block D, D3: holdout error per respondent"),
    ("check_d4_subscribers", "Block D, D4: current subscribers: plan today and reaction to +$2, predicted vs stated"),
    ("check_d4_price_importance", "Block D, D4: median price importance by stated reaction to +$2"),
    ("check_d5_threshold70", "Block D, D5: key results with the 'would subscribe' bar at 50 vs 70"),
    ("assumptions", "Every parameter not taken from the survey"),
]


def assumptions_table():
    return pd.DataFrame({
        "parameter": ["OBJECTIVE", "THRESHOLD", "THRESHOLD_ALT", "AD_MINUTES_PER_HOUR", "ADS_PER_MINUTE", "CPM",
                      "AD_REV_PER_HOUR (derived)", "WTP_FROM", "CASE2_MONTHLY", "CURRENT_PRICE", "STEP_CASE / STEP_JOINT"],
        "value": ["revenue (no cost data)", THRESHOLD, THRESHOLD_ALT, AD_MINUTES_PER_HOUR, ADS_PER_MINUTE, CPM,
                  round(AD_REV_PER_HOUR, 3), WTP_FROM, CASE2_MONTHLY, str(CURRENT_PRICE), f"{STEP_CASE} / {STEP_JOINT}"],
        "source": ["our choice", "survey design", "check D5", "ASSUMPTION (Disney's stated ad load)", "30-second spots",
                   "ASSUMPTION (trade press)", "minutes x ads per minute x CPM / 1000", "reference price (WTP and case 3)",
                   "reference price", "ASSUMPTION placeholders", "grid resolution"]})


def main(path=DATA_FILE):
    OUTPUTS.mkdir(exist_ok=True)
    st = load_study(path)
    A = block_a(st)
    B = block_b(st)
    C = block_c(st)
    D = block_d(st, C)
    pw = st.pw

    sheets = {
        "README": pd.DataFrame(README, columns=["sheet", "content"]),
        "respondents": pw.drop(columns=["hours_raw"]),
        # Block A
        "basic_partworths": A["basic_partworths"], "price_curve": A["price_curve"], "card_means": A["card_means"],
        "demand_by_price": A["demand_by_price"], "status_quo": A["status_quo"],
        # Block B
        "seg_members": B["members"], "seg_partworths": B["seg_pw"], "seg_profile": B["profile"],
        # Block C
        "case1_ads_grid": C["c1"], "case2_annual_grid": C["c2"], "case2_people": C["c2_people"],
        "case2_annual_by_price": C["c2_sweep"],
        "case3_hulu_revenue": C["c3"], "case3_hulu_by_price": C["c3_sweep"], "joint_top": C["jg"].head(25), "hulu_placement": C["hulu_placement"], "revenue_stress_test": C["ad_stress"], "joint_vs_one_by_one": C["jvo"],
        "seg_x_case": C["seg_case"], "seg_x_plan": C["seg_plan"],
        # Block D
        "check_d1_price_sanity": D["d1"], "check_d1_people": D["d1_people"], "check_d2_annual": D["d2"],
        "check_d3_holdout": D["d3"], "check_d3_people": D["d3_people"], "check_d4_subscribers": D["d4"],
        "check_d4_price_importance": D["d4_price_importance"], "check_d5_threshold70": D["d5"], "assumptions": assumptions_table(),
    }
    assert [s for s, _ in README] == [s for s in sheets if s != "README"]
    with pd.ExcelWriter(OUTPUTS / "results.xlsx") as xw:
        for name, df in sheets.items():
            df.round(3).to_excel(xw, sheet_name=name[:31], index=False)

    ok, c1b, c2b, c3b, jb = st.ok, C["c1b"], C["c2b"], C["c3b"], C["jb"]
    flags = pw.loc[pw["flag"] != "ok", ["rid", "flag"]]
    d4, d5 = D["d4"], D["d5"].set_index("result")
    lines = [
        "# Disney+ conjoint: run summary (preliminary)", "",
        f"- Responses {len(pw)} · used {len(ok)} · cards {st.n_cards} · threshold {THRESHOLD} (check {THRESHOLD_ALT})",
        *[f"- {r.rid}: {r.flag}" for r in flags.itertuples()],
        f"- Median R² of individual regressions: {ok['r2'].median():.2f}", "",
        "## A. What customers value",
        f"- Importance: price {ok['imp_Price'].mean():.0%} · ads {ok['imp_Ads'].mean():.0%} · "
        f"Hulu {ok['imp_Hulu'].mean():.0%} · commitment {ok['imp_Commitment'].mean():.0%}",
        f"- Median WTP: no ads ${ok['wtp_noads'].median():.2f} · Hulu ${ok['wtp_hulu'].median():.2f} · "
        f"annual ${ok['wtp_annual'].median():.2f} per month (read off each price curve from ${WTP_FROM})",
        "- A point is worth " + " · ".join(f"${r.usd_per_point_to_next:.2f} from ${r.price}" for r in
                                         A["price_curve"].dropna().itertuples()), "",
        "## B. Segments (attribute with the highest importance)",
        *[f"- {r.segment}: n={r.n}" for r in B["profile"].itertuples()], "",
        "## C. Business cases",
        f"- Case 1 (ad tier): ads ${c1b.p_ads:.2f} + premium ${c1b.p_premium:.2f} -> ${c1b.revenue_both:,.0f}/yr per 100 "
        f"vs ${C['c1_prem_m']:,.0f} premium only (${C['c1_prem_p']:.2f}) · acquired {int(c1b.n_acquired)}, "
        f"downgraded {int(c1b.n_cannibalized)}",
        f"- Case 2 (annual): best discount {c2b.discount:.1%} (${c2b.p_annual:.2f}/mo) -> net ${c2b.net:,.0f}/yr per 100, "
        f"${c2b.from_new_subscribers:,.0f} of it from new subscribers",
        f"- Case 3 (Hulu, revenue only): best upcharge +${c3b.upcharge:.2f} (bundle ${c3b.bundle_price:.2f}), "
        f"{int(c3b.n_willing)} willing -> ${c3b.revenue_per_100_month:,.0f}/month per 100",
        "- Case 2 by premium price (best discount): " + " · ".join(
            f"${r.premium_price:.2f}: {r.best_discount:.1%}" for r in C["c2_sweep"].iloc[::4].itertuples()),
        "- Case 3 by Disney+ price (best upcharge): " + " · ".join(
            f"${r.disney_price:.2f}: +${r.best_upcharge:.2f}{' (cap)' if r.at_cap else ''}"
            for r in C["c3_sweep"].iloc[::4].itertuples()),
        f"- Case 4 (joint): Hulu {'on premium and ads' if jb.hulu_on_ads else 'only on premium'} · ads ${jb.p_ads:.2f} · premium ${jb.p_premium:.2f} · annual -{jb.annual_discount:.0%} · "
        f"bundle +${jb.bundle_upcharge:.2f} -> ${jb.revenue:,.0f}/yr per 100 "
        f"(one-by-one optima in the same line-up: ${C['obo_revenue']:,.0f})", "",
        "## D. Checks",
        f"- D1 price sanity: {D['d1'].share_monotone[0]:.0%} fall at every price step; flagged: {D['d1'].flagged[0] or 'none'}",
        f"- D2 annual: of people paying 1-3 months a year, {int(D['d2'].n_take_annual[0])} of {int(D['d2'].n[0])} "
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
