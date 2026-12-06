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
    ("card_means", "Mean rating per card"),
    ("demand_by_price", "Share rating >= threshold at each monthly price, per plan (each plan on its own)"),
    ("case1_ads_grid", "Case 1: yearly margin per 100 respondents for every P_ads x P_premium, plus decomposition"),
    ("case1_good_range", "Case 1: price pairs within 95% of the best margin"),
    ("case1_heavy_viewers", "Case 1 at best prices: ad revenue per person vs where they go"),
    ("case2_annual_grid", "Case 2: net / gains / losses per annual discount"),
    ("case2_people", "Case 2 at best discount: months/year, WTP for annual and choice per person"),
    ("case3_hulu_grid", "Case 3: net / upsell / acquisition per bundle upcharge"),
    ("case3_addon_demand", "Case 3: share of respondents with WTP_Hulu >= x"),
    ("joint_top", "Joint: top 25 line-ups (all prices at once) with plan shares"),
    ("joint_vs_one_by_one", "Joint best vs plugging the one-by-one optima into the same line-up"),
    ("joint_good_range", "Joint: min/max of each price among line-ups within 95% of the best"),
    ("seg_choose_k", "Segments: inertia and silhouette for each k"),
    ("seg_partworths", "Segments: pooled regression per segment, lambda, WTP, importance"),
    ("seg_profile", "Segments: size and profile (months, hours, student, kids, Disney+ status)"),
    ("seg_x_case", "Segments: who is acquired / downgrades (case 1), takes annual (case 2), buys the bundle (case 3)"),
    ("seg_x_plan", "Segments: share choosing each plan in the joint best line-up"),
    ("case3_hulu_cost_sens", "Case 3 + joint: best bundle upcharge, net gain and bundle share for Hulu cost $0-$5/sub-month"),
    ("check_d1_price_sanity", "D1: share of people whose rating falls as price rises"),
    ("check_d2_annual", "D2: who takes the annual plan by months/year band (quantifies the annual bias)"),
    ("check_d3_holdout", "D3: leave-one-card-out prediction error vs a naive benchmark"),
    ("check_d3_holdout_people", "D3: holdout error per respondent"),
    ("check_d4_current_plan", "D4: predicted vs actual plan for current subscribers at today's prices"),
    ("check_d8_bootstrap", "D8: mean / 5th / median / 95th percentile of every optimum over the bootstrap draws"),
    ("check_d8_bootstrap_draws", "D8: every bootstrap draw"),
    ("check_d10_tornado", "D10: joint optimum with each cost assumption at -50% / +50%"),
    ("validation_2usd", "Validation: conjoint prediction vs stated reaction to +$2, per current subscriber"),
    ("validation_lambda", "Validation: median price sensitivity by stated reaction to +$2"),
    ("sensitivity", "Key results with threshold 50 vs 70"),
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
    C = block_c(st, B)
    D = block_d(st, B)
    pw = st.pw

    sheets = {
        "README": pd.DataFrame(README, columns=["sheet", "content"]),
        "respondents": pw.drop(columns=["hours_raw"]), "basic_partworths": A["basic_partworths"],
        "status_quo": A["status_quo"], "card_means": A["card_means"], "demand_by_price": A["demand_by_price"],
        "case1_ads_grid": B["c1"], "case1_good_range": good_range(B["c1"], "margin_both"),
        "case1_heavy_viewers": B["heavy_viewers"],
        "case2_annual_grid": B["c2"], "case2_people": B["c2_people"], "case3_hulu_grid": B["c3"],
        "case3_addon_demand": B["addon"],
        "joint_top": B["jg"].head(25), "joint_vs_one_by_one": B["jvo"], "joint_good_range": B["jrange"].reset_index(),
        "seg_choose_k": C["seg_k"], "seg_partworths": C["seg_pw"], "seg_profile": C["profile"],
        "seg_x_case": C["seg_case"], "seg_x_plan": C["seg_plan"],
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
        "## One by one (yearly margin per 100 respondents)",
        f"- Case 1: ads ${B['c1b'].p_ads:.2f} + premium ${B['c1b'].p_premium:.2f} -> ${B['c1b'].margin_both:,.0f} "
        f"vs ${B['c1_prem_m']:,.0f} premium only (${B['c1_prem_p']:.2f}) · acquired {int(B['c1b'].n_acquired)}, "
        f"cannibalized {int(B['c1b'].n_cannibalized)}",
        f"- Case 2: best discount {B['c2b'].discount:.1%} (${B['c2b'].p_annual:.2f}/mo) -> net ${B['c2b'].net:,.0f} · "
        f"corr(months, WTP annual) = {pd.Series(st.E.M).corr(st.ok['wtp_annual']):+.2f}",
        f"- Case 3: best upcharge +${B['c3b'].upcharge:.2f} -> net ${B['c3b'].net:,.0f} · "
        f"corr(months, WTP Hulu) = {pd.Series(st.E.M).corr(st.ok['wtp_hulu']):+.2f}", "",
        "## Joint",
        f"- Best line-up: ads ${B['jb'].p_ads:.2f} · premium ${B['jb'].p_premium:.2f} · annual -{B['jb'].annual_discount:.0%} · "
        f"bundle +${B['jb'].bundle_upcharge:.2f} -> ${B['jb'].margin:,.0f}",
        f"- One-by-one optima in the same line-up -> ${B['obo_margin']:,.0f}", "",
        "## Segments", f"- {C['seg_note']}",
        *[f"- {r.segment}: n={r.n}" for r in C['profile'].itertuples()], "",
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
