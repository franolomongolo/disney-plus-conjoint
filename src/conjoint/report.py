"""Full report: runs every block and writes outputs/results.xlsx (one sheet per table) + outputs/summary.md.

    python -P scripts/run_all.py [data/<responses>.csv]
"""
import numpy as np
import pandas as pd

from .blocks import block_a, block_b, block_c, block_d, load_study
from .config import (CASE2_MONTHLY, CASE3_BASE, CURRENT_PRICE, DATA_FILE, DISNEY_HOURS_SHARE, AD_REV_PER_HOUR,
                     HULU_COST, OUTPUTS, STEP_CASE, STEP_JOINT, THRESHOLD, THRESHOLD_ALT, VAR_COST)
from .engine import good_range

README = [
    ("respondents", "One row per respondent: answers, part-worths (beta), lambda, WTP ($/mo), importance, segment, flags"),
    ("basic_partworths", "Block A: mean / median / sd / share positive of each utility, importance and WTP"),
    ("status_quo", "Block A: share and margin per 100 at today's prices (CURRENT_PRICE placeholders)"),
    ("card_means", "Block A: mean rating per card"),
    ("demand_by_price", "Block A: share rating >= threshold at each monthly price, per plan (each plan on its own)"),
    ("seg_choose_k", "Block B segments: inertia and silhouette for each k"),
    ("seg_partworths", "Block B segments: pooled regression per segment, lambda, WTP, importance"),
    ("seg_profile", "Block B segments: size and profile (months, hours, student, kids, Disney+ status)"),
    ("case1_ads_grid", "Block C case 1: yearly margin per 100 respondents for every P_ads x P_premium, plus decomposition"),
    ("case1_good_range", "Block C case 1: price pairs within 95% of the best margin"),
    ("case1_heavy_viewers", "Block C case 1 at best prices: ad revenue per person vs where they go"),
    ("case2_annual_grid", "Block C case 2: net / gains / losses per annual discount"),
    ("case2_people", "Block C case 2 at best discount: months/year, WTP for annual and choice per person"),
    ("case3_hulu_grid", "Block C case 3: net / upsell / acquisition per bundle upcharge"),
    ("case3_addon_demand", "Block C case 3: share of respondents with WTP_Hulu >= x"),
    ("joint_top", "Block C joint: top 25 line-ups (all prices at once) with plan shares"),
    ("joint_vs_one_by_one", "Block C joint best vs plugging the one-by-one optima into the same line-up"),
    ("joint_good_range", "Block C joint: min/max of each price among line-ups within 95% of the best"),
    ("seg_x_case", "Block C, segment x case: who is acquired / downgrades (case 1), takes annual (case 2), buys the bundle (case 3)"),
    ("seg_x_plan", "Block C, segment x plan: share choosing each plan in the joint best line-up"),
    ("case3_hulu_cost_sens", "Block D (D9): case 3 + joint, best bundle upcharge, net gain and bundle share for Hulu cost $0-$5/sub-month"),
    ("check_d1_price_sanity", "Block D, D1: share of people whose rating falls as price rises"),
    ("check_d2_annual", "Block D, D2: who takes the annual plan by months/year band (quantifies the annual bias)"),
    ("check_d3_holdout", "Block D, D3: leave-one-card-out prediction error vs a naive benchmark"),
    ("check_d3_holdout_people", "Block D, D3: holdout error per respondent"),
    ("check_d4_current_plan", "Block D, D4: predicted vs actual plan for current subscribers at today's prices"),
    ("check_d8_bootstrap", "Block D, D8: mean / 5th / median / 95th percentile of every optimum over the bootstrap draws"),
    ("check_d8_bootstrap_draws", "Block D, D8: every bootstrap draw"),
    ("check_d10_tornado", "Block D, D10: joint optimum with each cost assumption at -50% / +50%"),
    ("validation_2usd", "Block D (D5): conjoint prediction vs stated reaction to +$2, per current subscriber"),
    ("validation_lambda", "Block D (D5): median price sensitivity by stated reaction to +$2"),
    ("sensitivity", "Block D (D6): key results with threshold 50 vs 70"),
    ("assumptions", "Every parameter not taken from the survey"),
]


def assumptions_table():
    return pd.DataFrame({
        "parameter": ["THRESHOLD", "THRESHOLD_ALT", "VAR_COST", "AD_REV_PER_HOUR", "DISNEY_HOURS_SHARE", "HULU_COST",
                      "CASE2_MONTHLY", "CASE3_BASE", "CURRENT_PRICE (validation)", "STEP_CASE / STEP_JOINT"],
        "value": [THRESHOLD, THRESHOLD_ALT, VAR_COST, AD_REV_PER_HOUR, DISNEY_HOURS_SHARE, HULU_COST, CASE2_MONTHLY,
                  CASE3_BASE, str(CURRENT_PRICE), f"{STEP_CASE} / {STEP_JOINT}"],
        "source": ["survey design", "sensitivity", "ASSUMPTION", "ASSUMPTION (CPM x ad load)", "ASSUMPTION (Nielsen)",
                   "ASSUMPTION", "reference price", "reference price", "ASSUMPTION placeholders", "grid resolution"]})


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
        "basic_partworths": A["basic_partworths"], "status_quo": A["status_quo"], "card_means": A["card_means"],
        "demand_by_price": A["demand_by_price"],
        # Block B
        "seg_choose_k": B["seg_k"], "seg_partworths": B["seg_pw"], "seg_profile": B["profile"],
        # Block C
        "case1_ads_grid": C["c1"], "case1_good_range": good_range(C["c1"], "margin_both"),
        "case1_heavy_viewers": C["heavy_viewers"],
        "case2_annual_grid": C["c2"], "case2_people": C["c2_people"], "case3_hulu_grid": C["c3"],
        "case3_addon_demand": C["addon"],
        "joint_top": C["jg"].head(25), "joint_vs_one_by_one": C["jvo"], "joint_good_range": C["jrange"].reset_index(),
        "seg_x_case": C["seg_case"], "seg_x_plan": C["seg_plan"],
        # Block D
        "case3_hulu_cost_sens": D["hulu_sens"],
        "check_d1_price_sanity": D["d1"], "check_d2_annual": D["d2"], "check_d3_holdout": D["d3"],
        "check_d3_holdout_people": D["d3_people"], "check_d4_current_plan": D["d4"], "check_d8_bootstrap": D["d8"],
        "check_d8_bootstrap_draws": D["d8_draws"], "check_d10_tornado": D["d10"], "validation_2usd": D["val"],
        "validation_lambda": D["val_lam"], "sensitivity": D["sens"], "assumptions": assumptions_table(),
    }
    with pd.ExcelWriter(OUTPUTS / "results.xlsx") as xw:
        for name, df in sheets.items():
            df.round(3).to_excel(xw, sheet_name=name[:31], index=False)

    flags = pw.loc[pw["flag"] != "ok", ["rid", "flag"]]
    lines = [
        "# Disney+ conjoint: run summary (preliminary)", "",
        f"- Responses {len(st.pw)} · used {len(st.ok)} · cards {st.n_cards} · threshold {THRESHOLD} (check {THRESHOLD_ALT})",
        *[f"- {r.rid}: {r.flag}" for r in flags.itertuples()],
        f"- Median R² of individual regressions: {st.ok['r2'].median():.2f}", "",
        "## Global",
        f"- Importance: price {st.ok['imp_Price'].mean():.0%} · ads {st.ok['imp_Ads'].mean():.0%} · "
        f"Hulu {st.ok['imp_Hulu'].mean():.0%} · commitment {st.ok['imp_Commitment'].mean():.0%}",
        f"- Median WTP: no ads ${st.ok['wtp_noads'].median():.2f} · Hulu ${st.ok['wtp_hulu'].median():.2f} · "
        f"annual ${st.ok['wtp_annual'].median():.2f} per month", "",
        "## Segments", f"- {B['seg_note']}",
        *[f"- {r.segment}: n={r.n}" for r in B['profile'].itertuples()], "",
        "## Business cases one by one (yearly margin per 100 respondents)",
        f"- Case 1: ads ${C['c1b'].p_ads:.2f} + premium ${C['c1b'].p_premium:.2f} -> ${C['c1b'].margin_both:,.0f} "
        f"vs ${C['c1_prem_m']:,.0f} premium only (${C['c1_prem_p']:.2f}) · acquired {int(C['c1b'].n_acquired)}, "
        f"cannibalized {int(C['c1b'].n_cannibalized)}",
        f"- Case 2: best discount {C['c2b'].discount:.1%} (${C['c2b'].p_annual:.2f}/mo) -> net ${C['c2b'].net:,.0f} · "
        f"corr(months, WTP annual) = {pd.Series(st.E.M).corr(st.ok['wtp_annual']):+.2f}",
        f"- Case 3: best upcharge +${C['c3b'].upcharge:.2f} -> net ${C['c3b'].net:,.0f} · "
        f"corr(months, WTP Hulu) = {pd.Series(st.E.M).corr(st.ok['wtp_hulu']):+.2f}", "",
        "## Joint",
        f"- Best line-up: ads ${C['jb'].p_ads:.2f} · premium ${C['jb'].p_premium:.2f} · annual -{C['jb'].annual_discount:.0%} · "
        f"bundle +${C['jb'].bundle_upcharge:.2f} -> ${C['jb'].margin:,.0f}",
        f"- One-by-one optima in the same line-up -> ${C['obo_margin']:,.0f}", "",
        "## Validation (+$2 question)",
        f"- Current subscribers checked: {len(D['val'])} · conjoint matches stated reaction: "
        f"{D['val']['match'].mean():.0%}" if len(D['val']) else "- No current subscriber with a plan the conjoint covers.",
        "", "## Checks (Block D)",
        f"- D1 price sanity: {D['d1'].share_monotone[0]:.0%} rate cheaper plans higher at every step ({D['d1'].not_monotone[0] or 'all'} not)",
        f"- D2 annual: of people paying 1-3 months/yr, {int(D['d2'].n_take_annual[0])} of {int(D['d2'].n[0])} take the annual plan",
        f"- D3 holdout: avg error {D['d3'].mae_model[0]:.1f} pts vs {D['d3'].mae_naive[0]:.1f} naive · {D['d3'].share_same_side_of_50[0]:.0%} on the right side of 50",
        f"- D4 current plan: {D['d4']['match'].mean():.0%} match ({len(D['d4'])} subscribers)" if len(D['d4']) else "- D4 current plan: no subscriber with a plan the conjoint covers",
        "- D8 bootstrap (5th-95th pct): " + ", ".join(
            f"{r.result} {r.p05:.2f}-{r.p95:.2f}" for r in D['d8'].itertuples()
            if r.result in ("joint_p_ads", "joint_p_premium", "joint_discount", "joint_upcharge")),
        f"- D10 tornado: biggest margin swing {D['d10'].margin_change_vs_base.abs().max():,.0f} per 100 "
        f"({D['d10'].loc[D['d10'].margin_change_vs_base.abs().idxmax(), 'assumption']})",
        "", "All tables: outputs/results.xlsx (see README sheet).",
    ]
    (OUTPUTS / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
