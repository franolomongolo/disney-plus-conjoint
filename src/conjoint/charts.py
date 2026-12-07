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
    """Vertical box plot (quartiles, whiskers to 1.5 IQR) with every respondent as a dot and the mean as a diamond."""
    rng = np.random.default_rng(0)
    ax.boxplot(data, vert=True, widths=0.5, patch_artist=True, showfliers=False,
               boxprops=dict(facecolor="#dbe8f8", edgecolor=color, linewidth=1.2),
               medianprops=dict(color=color, linewidth=2), whiskerprops=dict(color=color), capprops=dict(color=color))
    for i, d in enumerate(data, start=1):
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(d)), d, s=12, color=INK, alpha=0.45, zorder=3, linewidths=0)
        ax.scatter([i], [np.mean(d)], marker="D", s=34, color="white", edgecolor=INK, zorder=4)
        ax.text(i, 1.01, f"median {fmt(np.median(d))}", transform=ax.get_xaxis_transform(), ha="center",
                va="bottom", fontsize=8, color=INK)
    ax.set_xticks(range(1, len(data) + 1), labels)
    _style(ax, "y")


def utilities_box(ok, path=None):
    """A0. Part-worths per respondent: box plot (median, quartiles), every respondent as a dot, mean as a diamond."""
    cols = [("p9.99", "\\$9.99\n(vs \\$21.99)"), ("p13.99", "\\$13.99"), ("p17.99", "\\$17.99"),
            ("noads", "No ads"), ("hulu", "Hulu"), ("annual", "Annual\n(12-month)")]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    _box_dots(ax, [ok[c].to_numpy() for c, _ in cols], [l for _, l in cols], S1, lambda v: f"{v:+.1f}")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_ylabel("Rating points vs the base plan (1-100 scale)", color=INK, fontsize=9)
    return _finish(fig, "Price moves ratings most; no ads and Hulu add 10-15 points; annual adds nothing",
                   f"Preliminary, n = {len(ok)}. Base plan: Disney+ only, with ads, monthly, \\$21.99. "
                   "Box = middle 50% of respondents, line = median, diamond = mean, dots = each respondent.", path)


def importance_box(ok, path=None):
    """A2. Importance of each attribute per respondent (share of their rating range it explains)."""
    cols = [("imp_Price", "Price"), ("imp_Ads", "Ads"), ("imp_Hulu", "Hulu"), ("imp_Commitment", "Commitment")]
    fig, ax = plt.subplots(figsize=(7, 4.4))
    _box_dots(ax, [100 * ok[c].to_numpy() for c, _ in cols], [l for _, l in cols], S1, lambda v: f"{v:.0f}%")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Importance (% of the person's decision)", color=INK, fontsize=9)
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
    """C2. Yearly revenue per 100 (premium monthly + annual) at each annual discount, one bar per discount, with the
    number of people on the annual plan above each bar: revenue jumps when a discount wins someone new."""
    fig, ax = plt.subplots(figsize=(9, 4.4))
    xs = np.arange(len(c2))
    y = c2["revenue_per_100"].to_numpy()
    t_i = int(np.flatnonzero(c2["is_today"].to_numpy())[0])
    b_i = int(np.argmax(y))
    colors = ["#a8e6d6"] * len(c2)                 # light aqua = other discounts tested
    colors[t_i], colors[b_i] = S3, S3
    ax.bar(xs, y, color=colors, width=0.7, edgecolor=[INK if i in (t_i, b_i) else "none" for i in xs], linewidth=1.2)
    for i, (v, n) in enumerate(zip(y, c2["n_annual"])):
        ax.text(i, v + y.max() * 0.015, str(int(n)), ha="center", va="bottom", fontsize=8, color=INK)
    base = c2["monthly_only_revenue_per_100"].iloc[0]
    ax.axhline(base, color=INK, lw=1, ls="--", zorder=4)
    ax.text(-0.4, base + y.max() * 0.015, "no annual plan (premium monthly only)", va="bottom", ha="left", fontsize=8,
            color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=1.5, alpha=0.9), zorder=5)
    t, b = c2.iloc[t_i], c2.iloc[b_i]
    ax.annotate(f"today: \\${t.revenue_per_100:,.0f}\n{int(t.n_annual)} on annual", xy=(t_i, t.revenue_per_100),
                xytext=(t_i - 2.6, y.max() * 1.12), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    ax.annotate(f"best tested: \\${b.revenue_per_100:,.0f}\n{int(b.n_annual)} on annual", xy=(b_i, b.revenue_per_100),
                xytext=(b_i - 3.2, y.max() * 1.16), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    ax.set_xticks(xs, [f"{100 * d:.1f}".rstrip("0").rstrip(".") + ("\ntoday" if i == t_i else "")
                       for i, d in enumerate(c2["discount"])], fontsize=8)
    ax.set_xlabel("Annual discount vs \\$21.49 monthly (%)  ·  number above each bar = people on the annual plan (of 19)",
                  color=INK, fontsize=9)
    ax.set_ylabel("Revenue per 100 respondents / year (\\$)", color=INK, fontsize=9)
    ax.set_ylim(0, y.max() * 1.32)
    ax.set_xlim(-0.6, len(c2) - 0.4)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    _style(ax)
    return _finish(fig, f"Every discount step that wins someone new pays: today's {t.discount:.1%} earns "
                        f"\\${t.revenue_per_100:,.0f}, {b.discount:.0%} would earn \\${b.revenue_per_100:,.0f}",
                   "Preliminary, n = 19. Menu: premium monthly \\$21.49 + premium annual at \\$21.49 × (1 − discount), no ad plan. "
                   "Annual pays 12 months; monthly pays the months each person would watch. Revenue rises when a step brings "
                   "someone new to the annual plan and dips when it only cuts the price for those already on it. Deeper "
                   "discounts lean on the survey's annual bias (check D2).", path)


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


_C1 = {"ads": "Ads monthly", "premium monthly": "Premium monthly", "premium annual": "Premium annual", "none": "none"}


def ad_tier_people(people, menus, path=None):
    """C1a. One square per respondent: what each picks without the ad plan (top row) and with it (bottom row),
    same person in the same column, grouped by what happens to them."""
    A, B = people["choice_premium_only"].to_numpy(), people["choice_ads_and_premium"].to_numpy()

    def group(x, y):
        if x != "none" and y == x:
            return 0, "stay on\npremium"
        if x != "none" and y == "ads":
            return 1, "leave premium\nfor ads"
        if x == "none" and y != "none":
            return 2, "new\nsubscribers"
        if x == "none" and y == "none":
            return 4, "don't subscribe\nin either"
        return 3, "switch\nplan"
    g = [group(x, y) for x, y in zip(A, B)]
    order = sorted(range(len(A)), key=lambda i: g[i][0])
    gap, pos, col, last = 1.0, [], 0.0, None
    for i in order:                                    # a small gap between groups
        if last is not None and g[i][0] != last:
            col += gap
        pos.append(col)
        col += 1
        last = g[i][0]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for x, i in zip(pos, order):
        for row, ch in ((1, A[i]), (0, B[i])):
            ax.add_patch(plt.Rectangle((x, row - 0.4), 0.84, 0.8, color=PLAN_COLOR[_C1[ch]], lw=0))
        if A[i] != B[i]:
            ax.annotate("", xy=(x + 0.42, 0.42), xytext=(x + 0.42, 0.58),
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.9, mutation_scale=8))
    for k in sorted({gg[0] for gg in g}):
        xs = [x for x, i in zip(pos, order) if g[i][0] == k]
        n = len(xs)
        lab = g[order[pos.index(xs[0])]][1]
        if n == 1:
            lab = lab.replace("stay ", "stays ").replace("leave ", "leaves ").replace("don't", "doesn't")
        ax.text((min(xs) + max(xs) + 0.84) / 2, -0.55, f"{n} {lab}", ha="center", va="top",
                fontsize=8, color=INK, linespacing=1.1)
    ra, rb = menus.revenue_per_100.iloc[0], menus.revenue_per_100.iloc[1]
    for row, r, sub in ((1, ra, 1 - menus.share_none.iloc[0]), (0, rb, 1 - menus.share_none.iloc[1])):
        ax.text(col + 0.4, row, f"{sub:.0%} subscribe\n\\${r:,.0f} per 100 / year", va="center", fontsize=8.5, color=INK)
    ax.set_yticks([1, 0], [f"Without the ad plan\n(premium only)", f"With Basic with ads\n(\\${menus.p_ads.iloc[1]:.2f})"])
    ax.set_xlim(-0.2, col + 3.4)
    ax.set_ylim(-1.2, 1.55)
    ax.set_xticks([])
    for s_ in ax.spines.values():
        s_.set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=9, colors=INK)
    used = [k for k in ("ads", "premium monthly", "premium annual", "none") if k in set(A) | set(B)]
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=PLAN_COLOR[_C1[k]]) for k in used],
              labels=[PLAN_LABEL[_C1[k]] + (f" (\\${menus.p_ads.iloc[1]:.2f})" if k == "ads" else
                                            f" (\\${menus.p_annual.iloc[0]:.2f}/mo)" if k == "premium annual" else
                                            f" (\\${menus.p_premium.iloc[0]:.2f})" if k == "premium monthly" else "")
                      for k in used], frameon=False, fontsize=8, ncol=len(used), loc="lower left",
              bbox_to_anchor=(0, 0.93))
    n_new = sum(1 for gg in g if gg[0] == 2)
    n_down = sum(1 for gg in g if gg[0] == 1)
    return _finish(fig, f"Adding the ad plan wins {n_new} people who wouldn't pay for premium and pulls down only {n_down}",
                   f"Preliminary, n = {len(A)}; each square is one respondent, same person in the same column. Today's prices, "
                   f"Disney+ only: Premium \\${menus.p_premium.iloc[0]:.2f} monthly or \\${menus.p_annual.iloc[0]:.2f}/mo on the "
                   f"annual plan, Basic with ads \\${menus.p_ads.iloc[1]:.2f}. Each person takes the plan the conjoint picks "
                   "(rating ≥ 50, else no subscription); annual pays 12 months, monthly the months they'd watch.", path)


def ad_tier_waterfall(menus, gain, path=None):
    """C1b. Where the ad plan's extra revenue comes from: without -> + new subscribers -> − who pays less -> + their ads -> with."""
    a, b = menus.revenue_per_100.iloc[0], menus.revenue_per_100.iloc[1]
    steps = [("Without\nthe ad plan", a, "total"),
             (f"{int(gain.n_acquired)} new\nsubscribers\npay for ads", gain.acquisition, "step"),
             (f"{int(gain.n_cannibalized)} leaves\npremium for ads:\npays less", gain.price_lost, "step"),
             ("ads shown\nto that\nperson", gain.ads_recovered, "step"),
             ("With\nthe ad plan", b, "total")]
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
                   "Preliminary, n = 19. New subscribers = no plan without the ad plan, ads with it. Pays less = what the "
                   f"person who leaves premium pays on ads (\\${menus.p_ads.iloc[1]:.2f} × months they'd watch) minus what they paid on premium "
                   f"(12 × \\${menus.p_annual.iloc[0]:.2f} on the annual plan). Ads shown = ad revenue (\\$0.24 per "
                   "viewing hour) from the person who leaves premium, while they watch.", path)


def _slice(jg, jb, rows, cols, fixed):
    """Revenue of the line-ups that keep `fixed` levers at the optimum, as a rows x cols table (NaN = not allowed)."""
    m = jg["hulu_on_ads"] == jb.hulu_on_ads
    for f in fixed:
        m &= np.isclose(jg[f], jb[f])
    return jg[m].pivot_table(index=rows, columns=cols, values="revenue")


def _heat(ax, t, best, near, xfmt, yfmt, norm):
    """One heatmap cell per line-up, revenue in $k in each cell, outline = within 5% of the best, star = the best."""
    from matplotlib.patches import Rectangle
    v = t.to_numpy()
    im = ax.imshow(np.ma.masked_invalid(v), cmap="Blues", norm=norm, origin="lower", aspect="auto")
    ax.set_facecolor("#f4f4f4")
    for (i, j), val in np.ndenumerate(v):
        if np.isnan(val):
            continue
        dark = norm(val) > 0.6
        ax.text(j, i, f"{val / 1000:.1f}", ha="center", va="center", fontsize=7, color="white" if dark else INK)
        if val >= near:
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, edgecolor=INK, lw=1.3))
    bi = list(t.index).index(best[0]) if best[0] in list(t.index) else None
    bj = list(t.columns).index(best[1]) if best[1] in list(t.columns) else None
    if bi is not None and bj is not None:
        ax.scatter([bj], [bi + 0.33], marker="*", s=70, color="#f2a600", edgecolor=INK, linewidths=0.6, zorder=5)
    ax.set_xticks(range(len(t.columns)), [xfmt(c) for c in t.columns], fontsize=7.5)
    ax.set_yticks(range(len(t.index)), [yfmt(r) for r in t.index], fontsize=7.5)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    ax.tick_params(length=0, colors=INK)
    return im


def revenue_heatmaps(jg, jb, near_table, path=None, tol=0.05):
    """C4f. Revenue around the case 4 optimum, two levers at a time with the other two held at the optimum:
    (a) ad price x premium price, (b) annual discount x Hulu upcharge. Outlined = within 5% of the best line-up."""
    from matplotlib.colors import Normalize
    ta = _slice(jg, jb, "p_premium", "p_ads", ["annual_discount", "bundle_upcharge"])
    tb = _slice(jg, jb, "bundle_upcharge", "annual_discount", ["p_ads", "p_premium"])
    lo = np.nanmin([np.nanmin(ta.to_numpy()), np.nanmin(tb.to_numpy())])
    norm = Normalize(vmin=lo, vmax=jb.revenue)
    near = (1 - tol) * jb.revenue
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1.35, 1]})
    usd = lambda v: f"\\${v:.2f}"
    _heat(a1, ta, (jb.p_premium, jb.p_ads), near, usd, usd, norm)
    a1.set_xlabel("Basic with ads, monthly price", color=INK, fontsize=9)
    a1.set_ylabel("Premium, monthly price", color=INK, fontsize=9)
    a1.set_title(f"(a) Prices, with annual {jb.annual_discount:.0%} off and Hulu +\\${jb.bundle_upcharge:.0f}",
                 loc="left", fontsize=9.5, color=INK)
    im = _heat(a2, tb, (jb.bundle_upcharge, jb.annual_discount), near, lambda d: f"{d:.0%}", lambda x: f"+\\${x:.0f}", norm)
    a2.set_xlabel("Annual discount", color=INK, fontsize=9)
    a2.set_ylabel("Hulu upcharge", color=INK, fontsize=9)
    a2.set_title(f"(b) Annual and Hulu, with ads \\${jb.p_ads:.2f} and premium \\${jb.p_premium:.2f}",
                 loc="left", fontsize=9.5, color=INK)
    cb = fig.colorbar(im, ax=[a1, a2], fraction=0.025, pad=0.02)
    cb.set_label("Revenue per 100 / year (\\$k)", color=INK, fontsize=8.5)
    cb.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v / 1000:.1f}"))
    cb.ax.tick_params(labelsize=7.5, colors=INK)
    cb.outline.set_visible(False)
    r = near_table.set_index("lever")
    fig.suptitle(f"Revenue peaks on a ridge: ads at \\${jb.p_ads:.2f} and Hulu +\\${jb.bundle_upcharge:.0f} matter most; "
                 "premium and the annual discount can move with little loss", x=0.01, ha="left", fontsize=11, color=INK)
    fig.text(0.01, -0.02,
             f"Preliminary, n = 19. Each cell = one line-up from the case 4 grid (\\$1 steps, 5% discount steps), Hulu on "
             f"{'both tiers' if jb.hulu_on_ads else 'premium only'}; value = revenue per 100 respondents a year in \\$k. "
             f"Star = best line-up (\\${jb.revenue:,.0f}); outlined = within 5%. Grey = not allowed (premium must cost "
             f"more than ads; plans stay within \\$9.99-\\$21.99). On a finer grid (\\$0.25, 2.5%) the line-ups within 5% "
             f"of the best span ads \\${r.loc['p_ads', 'low']:.2f}-\\${r.loc['p_ads', 'high']:.2f}, premium "
             f"\\${r.loc['p_premium', 'low']:.2f}-\\${r.loc['p_premium', 'high']:.2f}, annual "
             f"{r.loc['annual_discount', 'low']:.1%}-{r.loc['annual_discount', 'high']:.1%} off, Hulu "
             f"+\\${r.loc['bundle_upcharge', 'low']:.2f}-\\${r.loc['bundle_upcharge', 'high']:.2f}.",
             ha="left", va="top", fontsize=7.5, color=MUTED, wrap=True)
    if path:
        fig.savefig(path, dpi=200, bbox_inches="tight")
    return fig


def revenue_bars_3d(jg, jb, path=None):
    """C4g (appendix). Same slice as C4f (a) as 3D bars: one bar per line-up, height = revenue. Bars, not a smooth
    surface, because with n respondents revenue moves in steps."""
    from matplotlib.colors import Normalize
    t = _slice(jg, jb, "p_premium", "p_ads", ["annual_discount", "bundle_upcharge"])
    fig = plt.figure(figsize=(8, 5.6))
    ax = fig.add_subplot(projection="3d")
    norm = Normalize(vmin=np.nanmin(t.to_numpy()), vmax=jb.revenue)
    cmap = plt.get_cmap("Blues")
    xs, ys, zs = [], [], []
    for (i, j), v in np.ndenumerate(t.to_numpy()):
        if not np.isnan(v):
            xs.append(j), ys.append(i), zs.append(v)
    xs, ys, zs = map(np.array, (xs, ys, zs))
    cols = [("#f2a600" if np.isclose(z, jb.revenue) else cmap(0.25 + 0.75 * norm(z))) for z in zs]
    floor = np.floor(zs.min() / 1000) - 1                                  # $k; bars start here so the steps show
    ax.bar3d(xs - 0.4, ys - 0.4, np.full_like(zs, floor), 0.8, 0.8, zs / 1000 - floor, color=cols, edgecolor="white",
             linewidth=0.3, shade=True)
    ax.set_zlim(floor, np.ceil(zs.max() / 1000))
    ax.set_xticks(range(len(t.columns)), [f"\\${c:.2f}" for c in t.columns], fontsize=7)
    ax.set_yticks(range(len(t.index)), [f"\\${r:.2f}" for r in t.index], fontsize=7)
    ax.set_xlabel("Basic with ads price", fontsize=8.5, color=INK, labelpad=8)
    ax.set_ylabel("Premium price", fontsize=8.5, color=INK, labelpad=8)
    ax.set_zlabel("Revenue per 100 / year (\\$k)", fontsize=8.5, color=INK)
    ax.tick_params(labelsize=7, colors=INK)
    ax.view_init(elev=32, azim=-55)
    return _finish(fig, "Appendix: the revenue landscape is a bumpy plateau, not a smooth hill",
                   f"Preliminary, n = 19. Same line-ups as heatmap (a): annual {jb.annual_discount:.0%} off, Hulu "
                   f"+\\${jb.bundle_upcharge:.0f} on {'both tiers' if jb.hulu_on_ads else 'premium'}. Yellow = best line-up. "
                   "Bars, not a surface: with 19 people revenue jumps each time one of them changes plan. Vertical axis does not "
                   "start at 0.", path)
