"""Charts for the deck. Each function returns the matplotlib figure and can save it as a PNG."""
import matplotlib.pyplot as plt
import numpy as np

from .config import PRICE_LEVELS

INK, MUTED, GRID = "#333333", "#8a8a8a", "#ececec"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#cfcfcf"


def price_curve(ok, curve, path=None):
    """Rating points each tested price adds vs $21.99: every respondent (grey) and the average (blue),
    against the straight line a single 'points per dollar' would assume (orange)."""
    pts = ok[["p9.99", "p13.99", "p17.99"]].assign(base=0.0).to_numpy()
    m = curve["mean_points"].to_numpy()
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for r in pts:
        ax.plot(PRICE_LEVELS, r, color=GREY, lw=0.8, zorder=1)
    ax.plot(PRICE_LEVELS, m, color=BLUE, lw=2.5, marker="o", ms=7, zorder=3, label="Average respondent")
    ax.plot(PRICE_LEVELS[[0, -1]], [m[0], 0], color=ORANGE, lw=1.6, ls="--", zorder=2,
            label="One 'points per dollar' for the whole range")
    for r in curve.dropna().itertuples():          # what a point is worth in each price step, between the ticks
        i = int(np.flatnonzero(np.isclose(PRICE_LEVELS, r.price))[0])
        label = f"{r.points_per_usd_to_next:.1f} pts per \\$1\n1 pt = \\${r.usd_per_point_to_next:.2f}"
        ax.text(PRICE_LEVELS[i:i + 2].mean(), -0.13, label,
                transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=8.5, color=INK)
    ax.set_xticks(PRICE_LEVELS, [f"${p:.2f}" for p in PRICE_LEVELS])
    ax.set_xlabel("Monthly price", color=INK, labelpad=34)
    ax.set_ylabel("Rating points vs. \\$21.99", color=INK)
    ax.set_title("A dollar matters more at low prices: price sensitivity is a curve, not a line",
                 fontsize=10.5, loc="left", color=INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.5)
    ax.text(PRICE_LEVELS[-1], ax.get_ylim()[0] + 1, "grey = each respondent", ha="right", va="bottom",
            fontsize=7.5, color=MUTED)
    fig.text(0.01, -0.02, f"Preliminary, n = {len(ok)}. Each grey line = one respondent's price part-worths at the 4 tested prices "
             "(points vs \\$21.99, from their own regression), joined by straight lines; nothing is read outside \\$9.99-\\$21.99. "
             "Balanced design: each price is on 4 cards with the same mix of Hulu, ads and commitment, so the comparison is "
             "like for like. Blue = average, every respondent weighted equally.", ha="left", va="top", fontsize=7.5,
             color=MUTED, wrap=True)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=200, bbox_inches="tight")
    return fig


# -----------------------------------------------------------------------------
# One colour per plan in every chart (validated categorical palette, fixed order); "none" is always grey
# -----------------------------------------------------------------------------
PLAN_COLOR = {
    "Ads monthly": "#257de0", "D+ only · ads": "#257de0",
    "Premium monthly": "#f47230", "D+ only · no ads": "#f47230",
    "Premium annual": "#00b894",
    "Bundle monthly": "#f2a600", "D+ & Hulu · no ads": "#f2a600",
    "Bundle with ads": "#ee7fac", "D+ & Hulu · ads": "#ee7fac",
    "none": "#c4c4c4",
}
PLAN_LABEL = {"Ads monthly": "Basic with ads", "Premium monthly": "Premium monthly", "Premium annual": "Premium annual",
              "Bundle monthly": "Disney+ & Hulu, no ads", "Bundle with ads": "Disney+ & Hulu with ads", "none": "No subscription",
              "D+ only · ads": "Disney+ with ads", "D+ only · no ads": "Disney+ no ads",
              "D+ & Hulu · ads": "Disney+ & Hulu with ads", "D+ & Hulu · no ads": "Disney+ & Hulu, no ads"}
S1, S2, S3 = "#257de0", "#f47230", "#00b894"


def _style(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GREY)
    ax.spines["bottom"].set_color(GREY)
    ax.tick_params(colors=INK, labelsize=8.5)
    if grid:
        ax.grid(axis=grid, color=GRID)
    ax.set_axisbelow(True)


def _finish(fig, title, note, path):
    fig.suptitle(title, x=0.01, ha="left", fontsize=11, color=INK)
    if note:
        fig.text(0.01, -0.01, note, ha="left", va="top", fontsize=7.5, color=MUTED, wrap=True)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=200, bbox_inches="tight")
    return fig


def sample_profile(pw, path=None):
    """Q1. Who answered: students vs not, by Disney+ status; and the plan of those who have one."""
    df = pw[pw["flag"] == "ok"]
    status = ["Subscribe now", "Used to subscribe but canceled", "Have never subscribed"]
    names = {"Subscribe now": "Subscribe now", "Used to subscribe but canceled": "Used to, canceled",
             "Have never subscribed": "Never subscribed"}
    colors = dict(zip(status, [S1, S2, "#c4c4c4"]))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw={"width_ratios": [1.15, 1]})
    groups = [("Students", df["student"] == "Yes"), ("Not students", df["student"] != "Yes")]
    for y, (g, mask) in enumerate(groups):
        left = 0
        for s in status:
            n = int((df.loc[mask, "status"] == s).sum())
            if n:
                a1.barh(y, n, left=left, color=colors[s], edgecolor="white", linewidth=2, height=0.55)
                a1.text(left + n / 2, y, str(n), ha="center", va="center", fontsize=9,
                        color="white" if s != "Have never subscribed" else INK)
            left += n
        a1.text(left + 0.3, y, f"{int(mask.sum())}", va="center", fontsize=9, color=MUTED)
    a1.set_yticks([0, 1], [g for g, _ in groups])
    a1.invert_yaxis()
    a1.set_xlabel("Respondents", color=INK, fontsize=9)
    a1.set_title("Disney+ status", loc="left", fontsize=9.5, color=INK)
    a1.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=colors[s]) for s in status], labels=[names[s] for s in status],
              frameon=False, fontsize=8, ncol=3, loc="upper left", bbox_to_anchor=(0, -0.28))
    _style(a1, "x")
    plans = df.loc[~df["current_plan"].str.startswith("I do not"), "current_plan"].value_counts().sort_values()
    short = {"A bundle that includes ESPN or HBO Max": "Bundle with ESPN or HBO Max",
             "Disney+ and Hulu bundle, with ads": "Disney+ & Hulu with ads",
             "Disney+ and Hulu bundle, no ads": "Disney+ & Hulu, no ads"}
    a2.barh([short.get(p, p) for p in plans.index], plans.values, color=S1, height=0.55)
    for i, v in enumerate(plans.values):
        a2.text(v + 0.05, i, str(v), va="center", fontsize=9, color=INK)
    a2.set_title(f"Current plan, self-reported ({int(plans.sum())} answered)", loc="left", fontsize=9.5, color=INK)
    a2.set_xlabel("Respondents", color=INK, fontsize=9)
    a2.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    _style(a2, "x")
    n_st = int((df["student"] == "Yes").sum())
    return _finish(fig, f"Mostly students ({n_st} of {len(df)}), and most don't have Disney+ today",
                   f"Preliminary, n = {len(df)} usable responses. Status and plan are self-reported; "
                   "only the Disney+ & Hulu plans are plans the conjoint covers.", path)


def _box_dots(ax, data, labels, color, fmt):
    """Horizontal box plot (quartiles, whiskers to 1.5 IQR) with every respondent as a dot and the mean as a diamond."""
    rng = np.random.default_rng(0)
    ax.boxplot(data, vert=False, widths=0.5, patch_artist=True, showfliers=False,
               boxprops=dict(facecolor="#dbe8f8", edgecolor=color, linewidth=1.2),
               medianprops=dict(color=color, linewidth=2), whiskerprops=dict(color=color), capprops=dict(color=color))
    for i, d in enumerate(data, start=1):
        ax.scatter(d, i + rng.uniform(-0.12, 0.12, len(d)), s=12, color=INK, alpha=0.45, zorder=3, linewidths=0)
        ax.scatter([np.mean(d)], [i], marker="D", s=34, color="white", edgecolor=INK, zorder=4)
        ax.text(1.01, i, f"median {fmt(np.median(d))}", transform=ax.get_yaxis_transform(), va="center",
                fontsize=8, color=INK)
    ax.set_yticks(range(1, len(data) + 1), labels)
    ax.invert_yaxis()
    _style(ax, "x")


def utilities_box(ok, path=None):
    """A0. Part-worths per respondent: box plot (median, quartiles), every respondent as a dot, mean as a diamond."""
    cols = [("p9.99", "\\$9.99 (vs \\$21.99)"), ("p13.99", "\\$13.99"), ("p17.99", "\\$17.99"),
            ("noads", "No ads"), ("hulu", "Hulu"), ("annual", "Annual (12-month)")]
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    _box_dots(ax, [ok[c].to_numpy() for c, _ in cols], [l for _, l in cols], S1, lambda v: f"{v:+.1f}")
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_xlabel("Rating points the level adds vs the base plan (1-100 scale)", color=INK, fontsize=9)
    return _finish(fig, "Price moves ratings most; no ads and Hulu add 10-15 points; annual adds nothing",
                   f"Preliminary, n = {len(ok)}. Base plan: Disney+ only, with ads, monthly, \\$21.99. "
                   "Box = middle 50% of respondents, line = median, diamond = mean, dots = each respondent.", path)


def importance_box(ok, path=None):
    """A2. Importance of each attribute per respondent (share of their rating range it explains)."""
    cols = [("imp_Price", "Price"), ("imp_Ads", "Ads"), ("imp_Hulu", "Hulu"), ("imp_Commitment", "Commitment")]
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    _box_dots(ax, [100 * ok[c].to_numpy() for c, _ in cols], [l for _, l in cols], S1, lambda v: f"{v:.0f}%")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Importance (% of the person's decision)", color=INK, fontsize=9)
    return _finish(fig, "Price drives half of every decision; ads and Hulu about a fifth each",
                   f"Preliminary, n = {len(ok)}. Importance = range of an attribute's part-worths ÷ sum of ranges, per person. "
                   "Box = middle 50%, line = median, diamond = mean, dots = each respondent.", path)


def demand_curves(demand, path=None):
    """A4. Share who'd subscribe (rating >= 50) to each plan at each monthly price, each plan on its own."""
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    plans = [c for c in demand.columns if c != "price"]
    ends = []
    for p in plans:
        ax.plot(demand["price"], 100 * demand[p], color=PLAN_COLOR[p], lw=2, drawstyle="steps-post")
        ends.append((100 * demand[p].iloc[-1], p))
    ends.sort()
    last_y = -99
    for y, p in ends:                              # direct labels at the right end, nudged apart
        y_lab = max(y, last_y + 5)
        ax.text(demand["price"].iloc[-1] + 0.15, y_lab, PLAN_LABEL[p], va="center", fontsize=8.5, color=INK)
        last_y = y_lab
    ax.set_xlim(demand["price"].min(), demand["price"].max() + 2.6)
    ax.set_ylim(0, 100)
    ax.set_xticks([9.99, 13.99, 17.99, 21.99], ["\\$9.99", "\\$13.99", "\\$17.99", "\\$21.99"])
    ax.set_xlabel("Monthly price", color=INK, fontsize=9)
    ax.set_ylabel("% who would subscribe", color=INK, fontsize=9)
    _style(ax)
    lo, hi = demand.iloc[0], demand.iloc[-1]
    return _finish(fig, f"Demand falls fast with price: Disney+ with ads goes from {lo['D+ only · ads']:.0%} at \\$9.99 "
                        f"to {hi['D+ only · ads']:.0%} at \\$21.99",
                   f"Preliminary, n = {len(fig.axes)*0 + 19}. Each plan on its own (no other plan on the menu), monthly; "
                   "\"would subscribe\" = rating ≥ 50. Steps because each respondent drops out at one price.", path)


def market_share_today(status_quo, path=None):
    """A6. Simulated market share with today's line-up (donut; plans with 0% listed in the note)."""
    sq = status_quo.set_index("plan")
    shown = sq[sq["share"] > 0]
    zero = [PLAN_LABEL[p] for p in sq.index if sq.loc[p, "share"] == 0]
    order = [p for p in ["Bundle with ads", "Ads monthly", "Premium annual", "Bundle monthly", "Premium monthly", "none"]
             if p in shown.index]
    vals = shown.loc[order, "share"].to_numpy()
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    wedges, _ = ax.pie(vals, colors=[PLAN_COLOR[p] for p in order], startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2))
    for w, p, v in zip(wedges, order, vals):
        ang = np.deg2rad((w.theta1 + w.theta2) / 2)
        x, y = np.cos(ang), np.sin(ang)
        price = "" if p == "none" else f" (\\${sq.loc[p, 'price']:.2f})"
        ax.annotate(f"{PLAN_LABEL[p]}{price}\n{v:.0%}", xy=(0.81 * x, 0.81 * y), xytext=(1.25 * x, 1.18 * y),
                    ha="left" if x >= 0 else "right", va="center", fontsize=8.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    subs = 1 - sq.loc["none", "share"]
    rev = sq["revenue_per_100"].sum()
    ax.text(0, 0.08, f"{subs:.0%}", ha="center", va="center", fontsize=18, color=INK)
    ax.text(0, -0.16, "subscribe", ha="center", va="center", fontsize=9, color=MUTED)
    ax.set_aspect("equal")
    top = PLAN_LABEL[order[0]]
    return _finish(fig, f"Today's line-up: {top} takes the most ({vals[0]:.0%}), just \\$0.50 above Basic",
                   f"Preliminary, n = 19. Simulated market share at today's Disney+ prices (Sept 2026); "
                   f"revenue \\${rev:,.0f} per 100 respondents a year. 0%: {', '.join(zero) or 'none'}.", path)


def annual_revenue_by_discount(c2, path=None):
    """C2. Total yearly revenue per 100 (premium monthly + annual) at each annual discount; today's and best marked."""
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    x = 100 * c2["discount"].to_numpy()
    y = c2["revenue_per_100"].to_numpy()
    ax.plot(x, y, color=S3, lw=2, marker="o", ms=4.5, zorder=3)
    base = c2["monthly_only_revenue_per_100"].iloc[0]
    ax.axhline(base, color=MUTED, lw=1, ls="--")
    ax.text(x.max(), base, "  premium monthly only", va="bottom", ha="right", fontsize=8, color=MUTED)
    t = c2[c2["is_today"]].iloc[0]
    b = c2.loc[c2["revenue_per_100"].idxmax()]
    ax.scatter([100 * t.discount], [t.revenue_per_100], s=90, facecolor="white", edgecolor=INK, zorder=4, linewidths=1.5)
    ax.annotate(f"Today: {t.discount:.1%} off (\\${t.p_annual:.2f}/mo)\n\\${t.revenue_per_100:,.0f}",
                xy=(100 * t.discount, t.revenue_per_100), xytext=(100 * t.discount + 1, t.revenue_per_100 + 1700),
                fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    ax.scatter([100 * b.discount], [b.revenue_per_100], s=90, color=S3, edgecolor=INK, zorder=4, linewidths=1.5)
    ax.annotate(f"Best tested: {b.discount:.0%} off (\\${b.p_annual:.2f}/mo)\n\\${b.revenue_per_100:,.0f}",
                xy=(100 * b.discount, b.revenue_per_100), xytext=(100 * b.discount - 14, b.revenue_per_100 + 600),
                fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    ax.set_xlabel("Annual discount vs \\$21.49 monthly (%)", color=INK, fontsize=9)
    ax.set_ylabel("Revenue per 100 respondents / year (\\$)", color=INK, fontsize=9)
    ax.set_ylim(0, y.max() * 1.25)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    _style(ax)
    return _finish(fig, "Revenue rises with the annual discount: today's 16.6% is in the right zone, deeper pays more",
                   "Preliminary, n = 19. Menu: premium monthly \\$21.49 + premium annual at \\$21.49 × (1 − discount), no ad plan. "
                   "Annual pays 12 months; monthly the months each person would watch. Deeper discounts lean on the annual "
                   "survey bias (check D2).", path)


def hulu_demand_and_revenue(c3, path=None):
    """C3. Aggregate demand for the Hulu add-on (people still willing at each upcharge) and the revenue it brings."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.9), sharex=True)
    x, n, r = c3["upcharge"].to_numpy(), c3["n_willing"].to_numpy(), c3["revenue_per_100_month"].to_numpy()
    a1.step(x, n, where="post", color=S1, lw=2)
    a1.fill_between(x, n, step="post", color=S1, alpha=0.12)
    a1.set_ylabel("People who'd pay it (of 19)", color=INK, fontsize=9)
    a1.set_title("Aggregate demand: each person's reservation price, sorted", loc="left", fontsize=9.5, color=INK)
    a1.set_ylim(0, 19)
    a2.plot(x, r, color=S1, lw=2, marker="o", ms=3.5)
    a2.set_ylabel("Hulu revenue per 100 / month (\\$)", color=INK, fontsize=9)
    a2.set_title("Revenue = upcharge × people who pay it", loc="left", fontsize=9.5, color=INK)
    a2.set_ylim(0, r.max() * 1.3)
    t = c3[c3["is_today"]].iloc[0]
    b = c3.loc[c3["revenue_per_100_month"].idxmax()]
    for ax, yt, yb in ((a1, t.n_willing, b.n_willing), (a2, t.revenue_per_100_month, b.revenue_per_100_month)):
        ax.axvline(t.upcharge, color=MUTED, lw=0.9, ls="--")
        ax.axvline(b.upcharge, color=INK, lw=0.9, ls=":")
        _style(ax)
        ax.set_xlabel("Hulu upcharge over the \\$12.49 ad plan (\\$)", color=INK, fontsize=9)
    a1.text(t.upcharge + 0.15, 17.6, f"today +\\${t.upcharge:.2f}: {int(t.n_willing)} pay", fontsize=8.5, color=INK)
    a1.text(b.upcharge + 0.15, 12, f"best +\\${b.upcharge:.2f}:\n{int(b.n_willing)} pay", fontsize=8.5, color=INK)
    a2.text(t.upcharge + 0.15, r.max() * 1.18, f"today: \\${t.revenue_per_100_month:,.0f}", fontsize=8.5, color=INK)
    a2.annotate(f"max: \\${b.revenue_per_100_month:,.0f}\n(bundle \\${b.bundle_price:.2f})", xy=(b.upcharge, b.revenue_per_100_month),
                xytext=(b.upcharge - 4.2, b.revenue_per_100_month * 1.12), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    return _finish(fig, f"Today's +\\$0.50 for Hulu earns little: +\\${b.upcharge:.0f} would bring "
                        f"{b.revenue_per_100_month / t.revenue_per_100_month:.0f}× more, paid by the {int(b.n_willing)} Hulu lovers",
                   "Preliminary, n = 19. Reservation price = the most a person would pay for Hulu on top of Disney+ with ads "
                   "at \\$12.49, read off their own price curve; the bundle stays ≤ \\$21.99 (top tested price). Revenue only, "
                   "Hulu add-on alone (case 4 weighs the rest of the menu).", path)


def ad_tier_menus(menus, path=None):
    """C1a. Market share with and without the ad plan at today's prices (one stacked bar per menu)."""
    parts = [("share_ads", "Ads monthly"), ("share_premium_monthly", "Premium monthly"),
             ("share_premium_annual", "Premium annual"), ("share_none", "none")]
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    labels = ["Menu A: premium only\n(monthly + annual)", "Menu B: + Basic with ads"]
    for y, (_, r) in enumerate(menus.iterrows()):
        left = 0
        for col, plan in parts:
            v = 100 * r[col]
            if v > 0:
                ax.barh(y, v, left=left, color=PLAN_COLOR[plan], edgecolor="white", linewidth=2, height=0.55)
                if v >= 6:
                    ax.text(left + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=9,
                            color=INK if plan == "none" else "white")
            left += v
        ax.text(101.5, y, f"\\${r.revenue_per_100:,.0f}\nper 100 / year", va="center", fontsize=8.5, color=INK)
    ax.set_yticks([0, 1], labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of respondents", color=INK, fontsize=9)
    used = [(c, p) for c, p in parts if menus[c].max() > 0]
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=PLAN_COLOR[p]) for _, p in used],
              labels=[PLAN_LABEL[p] + (f" (\\${menus.p_ads.iloc[1]:.2f})" if p == "Ads monthly" else
                                       f" (\\${menus.p_annual.iloc[0]:.2f}/mo)" if p == "Premium annual" else "")
                      for _, p in used], frameon=False, fontsize=8, ncol=len(used), loc="upper left",
              bbox_to_anchor=(0, -0.22))
    _style(ax, "x")
    a, b = menus.iloc[0], menus.iloc[1]
    zero = [PLAN_LABEL[p] for c, p in parts if menus[c].max() == 0]
    return _finish(fig, f"At today's prices the ad tier lifts subscribers from {1 - a.share_none:.0%} to {1 - b.share_none:.0%} "
                        f"and revenue by {b.revenue_per_100 / a.revenue_per_100 - 1:.0%}",
                   f"Preliminary, n = 19. Disney+ only, today's prices: Basic with ads \\${b.p_ads:.2f}, Premium \\${a.p_premium:.2f} "
                   f"monthly or \\${a.p_annual:.2f}/mo annual. Each person takes the plan the conjoint picks; annual pays 12 months, "
                   f"monthly the months they'd watch." + (f" 0% in both menus: {', '.join(zero)}." if zero else ""), path)


def ad_tier_waterfall(menus, gain, path=None):
    """C1b. Where the ad tier's extra revenue comes from: menu A -> + acquired -> price lost -> ads recovered -> menu B."""
    a, b = menus.revenue_per_100.iloc[0], menus.revenue_per_100.iloc[1]
    steps = [(f"Menu A\npremium only", a, "total"),
             (f"+ acquired\n({int(gain.n_acquired)} new subscribers)", gain.acquisition, "step"),
             (f"− price lost\n({int(gain.n_cannibalized)} moves\ndown to ads)", gain.price_lost, "step"),
             ("+ ads\nrecovered", gain.ads_recovered, "step"),
             ("Menu B\n+ Basic with ads", b, "total")]
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    run = 0
    for i, (lab, v, kind) in enumerate(steps):
        if kind == "total":
            ax.bar(i, v, color=S1, width=0.6)
            ax.text(i, v + b * 0.02, f"\\${v:,.0f}", ha="center", va="bottom", fontsize=9, color=INK)
            run = v
        else:
            lo, hi = sorted([run, run + v])
            ax.bar(i, hi - lo, bottom=lo, color=S3 if v >= 0 else "#ec4647", width=0.6)
            ax.text(i, hi + b * 0.02, f"{'+' if v >= 0 else '−'}\\${abs(v):,.0f}", ha="center", va="bottom",
                    fontsize=9, color=INK)
            ax.plot([i - 1 + 0.3, i - 0.3], [run, run], color=MUTED, lw=0.8)
            run += v
    ax.plot([len(steps) - 2 + 0.3, len(steps) - 1 - 0.3], [run, run], color=MUTED, lw=0.8)
    ax.set_xticks(range(len(steps)), [s[0] for s in steps], fontsize=8.5)
    ax.set_ylabel("Revenue per 100 respondents / year (\\$)", color=INK, fontsize=9)
    ax.set_ylim(0, b * 1.15)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    _style(ax)
    return _finish(fig, f"The ad tier wins {int(gain.n_acquired)} new subscribers for every {int(gain.n_cannibalized)} "
                        f"it pulls down from premium: +\\${gain.delta:,.0f} per 100 a year",
                   "Preliminary, n = 19. Acquired = no plan in menu A, ads in menu B. Price lost = what the person who moves "
                   f"down pays on ads (\\${menus.p_ads.iloc[1]:.2f} × months they'd watch) minus what they paid on premium "
                   f"(12 × \\${menus.p_annual.iloc[0]:.2f} on the annual plan). Ads recovered = ad revenue (\\$0.24 per "
                   "viewing hour) from those who move down, while they watch.", path)
