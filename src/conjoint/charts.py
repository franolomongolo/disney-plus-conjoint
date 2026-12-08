"""Charts for the deck. Each function returns the matplotlib figure and can save it as a PNG."""
import matplotlib.pyplot as plt
import numpy as np

from .config import PRICE_LEVELS

INK, MUTED, GRID = "#333333", "#8a8a8a", "#ececec"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#cfcfcf"
SAMPLE_N = None   # usable respondents; set by load_study() so every footnote shows the real sample size


def _n():
    return SAMPLE_N if SAMPLE_N is not None else "?"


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
    fig.text(0.01, -0.02, f"n = {len(ok)}. Each grey line = one respondent's price part-worths at the 4 tested prices "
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


def _count_heat(ax, t, norm, highlight=()):
    """Heatmap of a count table: count in each cell (blank if 0), optional outline on the cells that carry the insight."""
    from matplotlib.patches import Rectangle
    v = t.to_numpy(dtype=float)
    ax.imshow(v, cmap="Blues", norm=norm, aspect="auto")
    for (i, j), n in np.ndenumerate(v):
        ax.text(j, i, f"{int(n)}" if n else "–", ha="center", va="center", fontsize=10,
                color="white" if norm(n) > 0.55 else (INK if n else MUTED))
    for i, j in highlight:
        ax.add_patch(Rectangle((j - 0.45, i - 0.45), 0.9, 0.9, fill=False, edgecolor=INK, lw=2, zorder=5))
    ax.set_xticks(range(t.shape[1]), t.columns, fontsize=8.5)
    ax.set_yticks(range(t.shape[0]), t.index, fontsize=8.5)
    ax.set_xticks(np.arange(t.shape[1] + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(t.shape[0] + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="both", length=0, colors=INK)
    for s_ in ax.spines.values():
        s_.set_visible(False)


def sample_profile(pw, path=None):
    """Q1. Who answered, as two count heatmaps: students vs not by Disney+ status, and by the plan they say they have."""
    import pandas as pd
    from matplotlib.colors import Normalize
    df = pw[pw["flag"] == "ok"].copy()
    df["who"] = np.where(df["student"] == "Yes", "Students", "Not students")
    rows = [f"Students ({int((df.who == 'Students').sum())})", f"Not students ({int((df.who == 'Not students').sum())})"]
    df["who"] = df["who"].map({"Students": rows[0], "Not students": rows[1]})
    status = {"Subscribe now": "Subscribe\nnow", "Used to subscribe but canceled": "Used to,\ncanceled",
              "Have never subscribed": "Never\nsubscribed"}
    t1 = pd.crosstab(df["who"], df["status"]).reindex(index=rows, columns=list(status), fill_value=0)
    t1.columns = list(status.values())
    short = {"A bundle that includes ESPN or HBO Max": "Bundle with\nESPN or HBO Max",
             "Disney+ and Hulu bundle, with ads": "Disney+ & Hulu\nwith ads",
             "Disney+ and Hulu bundle, no ads": "Disney+ & Hulu\nno ads"}
    has = df[~df["current_plan"].str.startswith("I do not")]
    t2 = pd.crosstab(has["who"], has["current_plan"]).reindex(index=rows, fill_value=0)
    t2 = t2[t2.sum().sort_values(ascending=False).index]
    t2.columns = [short.get(c, c) for c in t2.columns]
    norm = Normalize(vmin=0, vmax=max(t1.to_numpy().max(), t2.to_numpy().max()))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 3.2), gridspec_kw={"width_ratios": [3, t2.shape[1]]})
    _count_heat(a1, t1, norm)
    a1.set_title("Disney+ status", loc="left", fontsize=9.5, color=INK)
    _count_heat(a2, t2, norm)
    a2.set_yticklabels([])
    a2.set_title(f"Current plan, self-reported ({int(t2.to_numpy().sum())} answered)", loc="left", fontsize=9.5, color=INK)
    n_st = int((df["student"] == "Yes").sum())
    return _finish(fig, f"Mostly students ({n_st} of {len(df)}), and most don't have Disney+ today",
                   f"n = {len(df)} usable responses; each cell = number of respondents. Status and plan are "
                   "self-reported; only the Disney+ & Hulu plans are plans the conjoint covers.", path)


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
                   f"n = {len(ok)}. Base plan: Disney+ only, with ads, monthly, \\$21.99. "
                   "Box = middle 50% of respondents, line = median, diamond = mean, dots = each respondent.", path)


def importance_box(ok, path=None):
    """A2. Importance of each attribute per respondent (share of their rating range it explains)."""
    cols = [("imp_Price", "Price"), ("imp_Ads", "Ads"), ("imp_Hulu", "Hulu"), ("imp_Commitment", "Commitment")]
    fig, ax = plt.subplots(figsize=(7, 4.4))
    _box_dots(ax, [100 * ok[c].to_numpy() for c, _ in cols], [l for _, l in cols], S1, lambda v: f"{v:.0f}%")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Importance (% of the person's decision)", color=INK, fontsize=9)
    return _finish(fig, "Price drives half of every decision; ads and Hulu about a fifth each",
                   f"n = {len(ok)}. Importance = range of an attribute's part-worths ÷ sum of ranges, per person. "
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
                   f"n = {_n()}. Each plan on its own (no other plan on the menu), monthly; "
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
                   f"n = {_n()}. Simulated market share at today's Disney+ prices (Sept 2026); "
                   f"revenue \\${rev:,.0f} per 100 respondents a year. 0%: {', '.join(zero) or 'none'}.", path)


def annual_revenue_by_discount(c2, path=None):
    """C2. Yearly revenue per 100 for today's full line-up at each annual discount (only the discount moves), one bar
    per discount, with the number of people on the annual plan above each bar."""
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
    base = c2["no_annual_revenue_per_100"].iloc[0]
    ax.axhline(base, color=INK, lw=1, ls="--", zorder=4)
    ax.text(-0.4, base + y.max() * 0.015, "no annual plan (rest of today's line-up)", va="bottom", ha="left", fontsize=8,
            color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=1.5, alpha=0.9), zorder=5)
    t, b = c2.iloc[t_i], c2.iloc[b_i]
    ax.annotate(f"today: \\${t.revenue_per_100:,.0f}\n{int(t.n_annual)} on annual", xy=(t_i, t.revenue_per_100),
                xytext=(t_i + 1.2, y.max() * 1.13), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    if b_i != t_i:
        ax.annotate(f"best tested: \\${b.revenue_per_100:,.0f}\n{int(b.n_annual)} on annual", xy=(b_i, b.revenue_per_100),
                    xytext=(b_i + 0.6, y.max() * 1.2), fontsize=8.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    ax.set_xticks(xs, [f"{100 * d:.1f}".rstrip("0").rstrip(".") + ("\ntoday" if i == t_i else "")
                       for i, d in enumerate(c2["discount"])], fontsize=8)
    ax.set_xlabel(f"Annual discount vs \\$21.49 monthly (%)  ·  number above each bar = people on the annual plan (of {_n()})",
                  color=INK, fontsize=9)
    ax.set_ylabel("Revenue per 100 respondents / year (\\$)", color=INK, fontsize=9)
    ax.set_ylim(0, y.max() * 1.35)
    ax.set_xlim(-0.6, len(c2) - 0.4)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    _style(ax)
    lo, hi = int(c2["n_annual"].min()), int(c2["n_annual"].max())
    if (y.max() - y.min()) / y.max() < 0.10:
        title = (f"In today's line-up the annual discount barely moves revenue: \\${y.min():,.0f}-\\${y.max():,.0f} "
                 f"at any discount from 0% to {100 * c2['discount'].max():.0f}%")
    else:
        title = (f"In today's line-up the annual discount moves revenue from \\${y.min():,.0f} to \\${y.max():,.0f}; "
                 f"best tested {100 * b.discount:.1f}".rstrip("0").rstrip(".") + "% off")
    return _finish(fig, title,
                   f"n = {_n()}. Today's line-up at today's prices (Basic with ads \\$12.49, Premium \\$21.49, Disney+ & "
                   "Hulu +\\$0.50 on both tiers); only the annual price moves: \\$21.49 × (1 − discount). Annual pays 12 months; "
                   "monthly plans the months each person would watch. Price-first viewers are already on the \\$12.99 Disney+ & "
                   f"Hulu with ads, so the discount only moves {lo}-{hi} people.", path)


def hulu_demand_and_revenue(c3, path=None):
    """C3. Aggregate demand for the Hulu add-on (people still willing at each upcharge) and the revenue it brings."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.9), sharex=True)
    x, n, r = c3["upcharge"].to_numpy(), c3["n_willing"].to_numpy(), c3["revenue_per_100_month"].to_numpy()
    a1.step(x, n, where="post", color=S1, lw=2)
    a1.fill_between(x, n, step="post", color=S1, alpha=0.12)
    a1.set_ylabel(f"People who'd pay it (of {_n()})", color=INK, fontsize=9)
    a1.set_title("Aggregate demand: each person's reservation price, sorted", loc="left", fontsize=9.5, color=INK)
    a1.set_ylim(0, n.max() * 1.15)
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
    a1.text(t.upcharge + 0.15, n.max() * 1.05, f"today +\\${t.upcharge:.2f}: {int(t.n_willing)} pay", fontsize=8.5, color=INK)
    a1.text(b.upcharge + 0.15, n.max() * 0.65, f"best +\\${b.upcharge:.2f}:\n{int(b.n_willing)} pay", fontsize=8.5, color=INK)
    a2.text(t.upcharge + 0.15, r.max() * 1.18, f"today: \\${t.revenue_per_100_month:,.0f}", fontsize=8.5, color=INK)
    a2.annotate(f"max: \\${b.revenue_per_100_month:,.0f}\n(bundle \\${b.bundle_price:.2f})", xy=(b.upcharge, b.revenue_per_100_month),
                xytext=(b.upcharge - 4.2, b.revenue_per_100_month * 1.12), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    return _finish(fig, f"Counting the add-on alone, Hulu would peak at +\\${b.upcharge:.0f}, paid by only "
                        f"{int(b.n_willing)} people (the full menu says +\\$1.50-2)",
                   f"n = {_n()}. Reservation price = the most a person would pay for Hulu on top of Disney+ with ads "
                   "at \\$12.49, read off their own price curve; the bundle stays ≤ \\$21.99 (top tested price). Revenue only, "
                   "Hulu add-on alone (case 4 weighs the rest of the menu).", path)


_AD = ("Ads monthly", "Bundle with ads")
_ORDER = ("Premium monthly", "Premium annual", "Bundle monthly", "Ads monthly", "Bundle with ads", "none")


def ad_tier_switch(people, menus, path=None):
    """C1a. What each person picks in today's line-up without its ad plans (rows) and in today's full line-up
    (columns), as a count heatmap. Outlined: the people who end up on an ad plan."""
    import pandas as pd
    from matplotlib.colors import Normalize
    A, B = people["choice_without_ad_plans"], people["choice_today"]
    rows = [k for k in _ORDER if (A == k).any()]
    cols = [k for k in _ORDER if (B == k).any()]
    t = pd.crosstab(A, B).reindex(index=rows, columns=cols, fill_value=0)
    hi = [(i, j) for i in range(len(rows)) for j, c in enumerate(cols) if c in _AD and t.iloc[i, j] > 0]
    short = {"Bundle monthly": "Disney+ & Hulu\nno ads", "Bundle with ads": "Disney+ & Hulu\nwith ads",
             "Ads monthly": "Basic\nwith ads", "Premium annual": "Premium\nannual", "Premium monthly": "Premium\nmonthly",
             "none": "No\nsubscription"}
    t.index = [short[k].replace("\n", " ") for k in rows]
    t.columns = [short[k] for k in cols]
    fig, ax = plt.subplots(figsize=(7.4, 1.3 + 0.75 * len(rows)))
    _count_heat(ax, t, Normalize(vmin=0, vmax=t.to_numpy().max()), highlight=hi)
    ax.set_ylabel("Without the ad plans", color=INK, fontsize=9)
    ax.set_xlabel("Today's line-up (with the ad plans)", color=INK, fontsize=9, labelpad=8)
    ax.xaxis.set_label_position("top")
    ax.xaxis.tick_top()
    n_new = int(((A == "none") & B.isin(_AD)).sum())
    n_down = int(((A != "none") & B.isin(_AD)).sum())
    m = menus.iloc[1]
    return _finish(fig, f"The ad plans win {n_new} new subscribers and pull {n_down} down from plans without ads",
                   f"n = {len(A)}; each cell = number of respondents. Today's prices: Basic with ads "
                   f"\\${m.p_ads:.2f}, Disney+ & Hulu with ads \\${m.p_ads + m.hulu_upcharge:.2f}, Premium \\${m.p_premium:.2f} "
                   f"(\\${m.p_annual:.2f}/mo annual), Disney+ & Hulu no ads \\${m.p_premium + m.hulu_upcharge:.2f}. "
                   "Without the ad plans = the same line-up minus Basic with ads and Disney+ & Hulu with ads. "
                   "Outlined = people who end up on an ad plan.", path)


SUB_C, ADS_C, TOT_C = "#257de0", "#f2a600", "#5a5a5a"   # subscription money, ad money, totals


def ad_tier_waterfall(menus, gain, path=None):
    """C1b. Where the ad plans' revenue comes from, split into subscription and ad money for each group:
    without -> acquired (subscription, ads) -> cannibalised (subscription lost, ads gained) -> today."""
    from matplotlib.patches import Patch
    a, b = menus.revenue_per_100.iloc[0], menus.revenue_per_100.iloc[1]
    na, nc = int(gain.n_acquired), int(gain.n_cannibalized)
    steps = [("Without\nthe ad plans", a, "total", TOT_C),
             ("Subscription", gain.acquisition_subscription, "step", SUB_C), ("Ads", gain.acquisition_ads, "step", ADS_C),
             ("Subscription\n(pay less)", gain.price_lost, "step", SUB_C), ("Ads", gain.ads_recovered, "step", ADS_C),
             ("Today's\nline-up", b, "total", TOT_C)]
    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    run = 0
    for i, (lab, v, kind, col) in enumerate(steps):
        if kind == "total":
            ax.bar(i, v, color=col, width=0.6)
            ax.text(i, v + b * 0.02, f"\\${v:,.0f}", ha="center", va="bottom", fontsize=9, color=INK)
            run = v
        else:
            lo, hi = sorted([run, run + v])
            ax.bar(i, hi - lo, bottom=lo, color=col, width=0.6)
            ax.text(i, hi + b * 0.02, f"{'+' if v >= 0 else '−'}\\${abs(v):,.0f}", ha="center", va="bottom", fontsize=9, color=INK)
            ax.plot([i - 1 + 0.3, i - 0.3], [run, run], color=MUTED, lw=0.8)
            run += v
    ax.plot([len(steps) - 2 + 0.3, len(steps) - 1 - 0.3], [run, run], color=MUTED, lw=0.8)
    top = b * 1.22
    net_c = gain.price_lost + gain.ads_recovered
    for (x0, x1), lab in (((1, 2), f"{na} acquired: +\\${gain.acquisition:,.0f}"),
                          ((3, 4), f"{nc} cannibalised: {'+' if net_c >= 0 else '−'}\\${abs(net_c):,.0f}")):
        ax.plot([x0 - 0.3, x0 - 0.3, x1 + 0.3, x1 + 0.3], [top * 0.95, top * 0.97, top * 0.97, top * 0.95], color=MUTED, lw=0.8)
        ax.text((x0 + x1) / 2, top * 0.985, lab, ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(range(len(steps)), [s_[0] for s_ in steps], fontsize=8.5)
    ax.set_ylabel("Revenue per 100 respondents / year (\\$)", color=INK, fontsize=9)
    ax.set_ylim(0, top * 1.06)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.legend(handles=[Patch(color=SUB_C, label="subscription money"), Patch(color=ADS_C, label="ad money")],
              frameon=False, fontsize=8.5, loc="upper left")
    _style(ax)
    return _finish(fig, f"The ad plans add +\\${gain.delta:,.0f} per 100 a year: the {na} new subscribers bring far more "
                        f"than the {nc} who move down cost",
                   f"n = {_n()}. Acquired = no plan without the ad plans, an ad plan with them. Cannibalised = would pay for a plan "
                   "without ads, move to one with ads: they pay less in subscription, and their viewing earns ad money "
                   "(\\$0.24 per viewing hour, while they watch).", path)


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
    fig.suptitle(f"Revenue around the best line-up (ads \\${jb.p_ads:.2f}, premium \\${jb.p_premium:.2f}, "
                 f"annual {jb.annual_discount:.0%} off, Hulu +\\${jb.bundle_upcharge:.0f}): darker = more revenue",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.text(0.01, -0.02,
             f"n = {_n()}. Each cell = one line-up from the case 4 grid (\\$1 steps, 5% discount steps), Hulu on "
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


def revenue_surface_3d(jg, jb, path=None):
    """C4g (appendix). Same slice as C4f (a) as a 3D surface over ad price x premium price. The surface joins the grid
    points with triangles; real revenue moves in steps between them (the heatmap shows the exact values)."""
    t = _slice(jg, jb, "p_premium", "p_ads", ["annual_discount", "bundle_upcharge"])
    xs, ys, zs = [], [], []
    for (i, j), v in np.ndenumerate(t.to_numpy()):
        if not np.isnan(v):
            xs.append(t.columns[j]), ys.append(t.index[i]), zs.append(v / 1000)
    xs, ys, zs = map(np.array, (xs, ys, zs))
    fig = plt.figure(figsize=(8, 5.8))
    ax = fig.add_subplot(projection="3d")
    ax.plot_trisurf(xs, ys, zs, cmap="Blues", vmin=zs.min() - 0.3 * (zs.max() - zs.min()), vmax=zs.max(),
                    edgecolor="white", linewidth=0.25, antialiased=True, alpha=0.95)
    ax.scatter([jb.p_ads], [jb.p_premium], [jb.revenue / 1000 + 0.05], marker="*", s=160, color="#f2a600",
               edgecolor=INK, linewidths=0.6, depthshade=False, zorder=10)
    ax.text(jb.p_ads, jb.p_premium, jb.revenue / 1000 + 0.45,
            f"best: \\${jb.p_ads:.2f} / \\${jb.p_premium:.2f}\n\\${jb.revenue:,.0f}", fontsize=8, color=INK, ha="center")
    ax.set_xticks(t.columns[::2], [f"\\${c:.2f}" for c in t.columns[::2]], fontsize=7)
    ax.set_yticks(t.index, [f"\\${r:.2f}" for r in t.index], fontsize=7)
    ax.set_xlabel("Basic with ads price", fontsize=8.5, color=INK, labelpad=6)
    ax.set_ylabel("Premium price", fontsize=8.5, color=INK, labelpad=6)
    ax.set_zlabel("Revenue per 100 / year (\\$k)", fontsize=8.5, color=INK)
    ax.tick_params(labelsize=7, colors=INK)
    ax.view_init(elev=30, azim=-60)
    return _finish(fig, f"Appendix: revenue over the ad and premium prices; the peak is at ads \\${jb.p_ads:.2f}, "
                        f"premium \\${jb.p_premium:.2f}",
                   f"n = {_n()}. Same line-ups as heatmap (a): annual {jb.annual_discount:.0%} off, Hulu "
                   f"+\\${jb.bundle_upcharge:.0f} on {'both tiers' if jb.hulu_on_ads else 'premium'}. Star = best line-up. "
                   f"The surface joins the \\$1 grid points; with {_n()} people real revenue moves in steps between them "
                   "(exact values in the heatmap). Vertical axis does not start at 0.", path)


# -----------------------------------------------------------------------------
# Added 8 Dec 2026: importance headline, flow (Sankey) charts, Hulu on the full menu, Q4 zones and scenarios
# -----------------------------------------------------------------------------
GROUP_COLOR = {"acquired": "#00b894", "new subscriber": "#00b894", "cannibalised": "#f2a600", "switches": "#257de0",
               "stays": "#cfcfcf", "leaves": "#ec4647", "no subscription either way": "#ececec"}
SCEN_COLOR = {"A. Fine-tune": "#8a8a8a", "B. Annual lock-in": "#257de0", "C. Cheap ads": "#f47230"}
_SHORT = {"Premium monthly": "Premium monthly", "Premium annual": "Premium annual", "Bundle monthly": "Disney+ & Hulu, no ads",
          "Ads monthly": "Basic with ads", "Bundle with ads": "Disney+ & Hulu with ads", "none": "No subscription"}


IMP_COLOR = {"Price": "#257de0", "Ads": "#f2a600", "Hulu": "#00b894", "Commitment": "#ec4647"}


def importance_headline(imp, ok, path=None):
    """A2 (headline). One 100% bar per respondent: how each person splits the decision between price, ads, Hulu and
    commitment. People are grouped by the attribute that weighs most for them, price-first sorted by price weight."""
    from matplotlib.patches import Patch
    from .blocks import ATTRIBUTES
    names = [a for a, _ in ATTRIBUTES]
    W = 100 * ok[[c for _, c in ATTRIBUTES]].to_numpy()
    top = W.argmax(axis=1)
    order = sorted(range(len(W)), key=lambda i: (top[i], -W[i, top[i]]))
    W, top, rid = W[order], top[order], ok["rid"].to_numpy()[order]
    mean = dict(zip(imp["attribute"], 100 * imp["mean"]))
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    x = np.arange(len(W))
    bottom = np.zeros(len(W))
    for k, a in enumerate(names):
        ax.bar(x, W[:, k], bottom=bottom, width=0.86, color=IMP_COLOR[a], edgecolor="white", linewidth=1.0)
        bottom += W[:, k]
    ax.axhline(50, color=INK, lw=0.8, ls=(0, (3, 3)), zorder=5)
    ax.text(len(W) - 0.3, 50, " half", ha="left", va="center", fontsize=8, color=INK, clip_on=False)
    # brackets under the bars: who is in each group
    y0 = -16
    for k, a in enumerate(names):
        idx = np.where(top == k)[0]
        if not len(idx):
            continue
        x0, x1 = idx[0] - 0.4, idx[-1] + 0.4
        ax.plot([x0, x0, x1, x1], [y0 + 3, y0, y0, y0 + 3], color=MUTED, lw=0.8, clip_on=False)
        short = {"Commitment": "Commit."}.get(a, a)
        lab = (f"{a} weighs most: {len(idx)} people" if len(idx) > 3 else
               f"{a}: {len(idx)}" if len(idx) > 1 else f"{short}\n{len(idx)}")
        # one-person groups sit side by side at the end: push their labels outwards so they don't overlap
        xt, ha = ((x1, "right") if k < len(names) - 1 else (x0, "left")) if len(idx) == 1 else ((x0 + x1) / 2, "center")
        ax.text(xt, y0 - 2, lab, ha=ha, va="top", fontsize=8.5, color=INK, linespacing=1.1)
    ax.set_xticks(x, rid, fontsize=6.5, rotation=90)
    ax.tick_params(axis="x", length=0, pad=2)
    ax.set_ylim(0, 100)
    ax.set_xlim(-0.6, len(W) - 0.4)
    ax.set_ylabel("Share of each person's decision (%)", color=INK, fontsize=9)
    ax.legend(handles=[Patch(color=IMP_COLOR[a], label=f"{a} (avg {mean[a]:.0f}%)") for a in names],
              frameon=False, fontsize=8.5, ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0))
    _style(ax, None)
    return _finish(fig, f"Price is the biggest part of the decision for {int(imp.n_top_attribute.iloc[0])} of {len(ok)} "
                        f"people, about half on average; a few care most about ads or Hulu",
                   f"n = {len(ok)}. One bar per respondent. Importance = range of an attribute's part-worths ÷ sum of the four "
                   "ranges. Grouped by the attribute that weighs most; the box plot of the same data is in the notebook "
                   "appendix, bootstrap 95% intervals of the means in the notebook table.", path)


def _band(ax, x0, x1, y0a, y0b, y1a, y1b, color):
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath
    xm = (x0 + x1) / 2
    verts = [(x0, y0a), (xm, y0a), (xm, y1a), (x1, y1a), (x1, y1b), (xm, y1b), (xm, y0b), (x0, y0b), (x0, y0a)]
    codes = [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.LINETO, MPath.CURVE4, MPath.CURVE4,
             MPath.CURVE4, MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), facecolor=color, edgecolor="white", lw=0.6, alpha=0.85))


def flow_sankey(before, after, group, legend, left_title, right_title, title, note, path=None):
    """Flow chart between two menus: one band per (plan before, plan after), width = people, colour = group
    (e.g. acquired / cannibalised / stays). legend: {group: label with people and money}."""
    import pandas as pd
    from matplotlib.patches import Patch
    before, after, group = map(np.asarray, (before, after, group))
    L = [k for k in _ORDER if (before == k).any()]
    R = [k for k in _ORDER if (after == k).any()]
    gap, w = 0.7, 0.035
    fig, ax = plt.subplots(figsize=(9.2, 6.6))

    def tops(nodes, arr):
        y, out = 0.0, {}
        for k in nodes:
            out[k] = y
            y += (arr == k).sum() + gap
        return out
    ly, ry = tops(L, before), tops(R, after)
    lcur, rcur = dict(ly), dict(ry)
    pairs = pd.DataFrame({"b": before, "a": after, "g": group}).value_counts().reset_index(name="n")
    pairs["bi"], pairs["ai"] = pairs.b.map(L.index), pairs.a.map(R.index)
    right_slot = {}
    for r in pairs.sort_values(["ai", "bi"]).itertuples():           # incoming order on the right
        right_slot[(r.b, r.a, r.g)] = rcur[r.a]
        rcur[r.a] += r.n
    for r in pairs.sort_values(["bi", "ai"]).itertuples():
        y0 = lcur[r.b]
        y1 = right_slot[(r.b, r.a, r.g)]
        _band(ax, w, 1 - w, y0, y0 + r.n, y1, y1 + r.n, GROUP_COLOR[r.g])
        lcur[r.b] += r.n
    for nodes, ys, arr, x, ha, dx in ((L, ly, before, 0, "right", -0.012), (R, ry, after, 1 - w, "left", w + 0.012)):
        for k in nodes:
            n = int((arr == k).sum())
            ax.add_patch(plt.Rectangle((x, ys[k]), w, n, color="#5a5a5a"))
            ax.text(x + dx, ys[k] + n / 2, f"{_SHORT[k]} · {n}", ha=ha, va="center", fontsize=8.8, color=INK)
    H = max(ly[L[-1]] + (before == L[-1]).sum(), ry[R[-1]] + (after == R[-1]).sum())
    ax.set_xlim(-0.42, 1.42)
    ax.set_ylim(H + 0.5, -1.6)
    ax.text(w / 2, -0.8, left_title, ha="center", fontsize=9.5, color=INK, weight="bold")
    ax.text(1 - w / 2, -0.8, right_title, ha="center", fontsize=9.5, color=INK, weight="bold")
    ax.axis("off")
    ax.legend(handles=[Patch(color=GROUP_COLOR[g], label=lab) for g, lab in legend.items()], frameon=False, fontsize=8.5,
              loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2)
    return _finish(fig, title, note, path)


def ad_tier_flow(people, gain, path=None):
    """C1 (flow). Today's line-up without its ad plans -> today's line-up: who is acquired, cannibalised or stays."""
    b, a = people["choice_without_ad_plans"].to_numpy(), people["choice_today"].to_numpy()
    on_ads = np.isin(a, _AD)
    grp = np.where(on_ads & (b == "none"), "acquired", np.where(on_ads, "cannibalised",
                   np.where(b == "none", "no subscription either way", "stays")))
    net_c = gain.price_lost + gain.ads_recovered
    legend = {"acquired": f"acquired: {int(gain.n_acquired)} people, +\\${gain.acquisition:,.0f}",
              "cannibalised": f"cannibalised: {int(gain.n_cannibalized)} people, {'+' if net_c >= 0 else '−'}\\${abs(net_c):,.0f}",
              "stays": f"stay on their plan: {int(gain.n_stay)} people, \\$0",
              "no subscription either way": f"no subscription either way: {int((grp == 'no subscription either way').sum())}"}
    return flow_sankey(b, a, grp, legend, "Without the ad plans", "Today's line-up",
                       f"The ad plans bring in {int(gain.n_acquired)} new subscribers and pull only {int(gain.n_cannibalized)} "
                       f"down: +\\${gain.delta:,.0f} per 100 a year",
                       f"n = {len(b)}; band width = people. Money = revenue per 100 respondents a year (subscription + ads at "
                       "\\$0.24 per viewing hour). Today's prices in both menus; 'without' = the same line-up minus Basic with "
                       "ads and Disney+ & Hulu with ads.", path)


def scenario_flow(people, moves, scenario, path=None):
    """Q4 (flow). Today's line-up -> a scenario: who joins, switches, stays (and pays more or less) or leaves."""
    grp = np.where(people.plan_before == people.plan_after, np.where(people.plan_before == "none",
                   "no subscription either way", "stays"),
                   np.where(people.plan_before == "none", "new subscriber",
                            np.where(people.plan_after == "none", "leaves", "switches")))
    legend = {}
    for g_, lab in (("new subscriber", "new subscribers"), ("switches", "switch plan"), ("stays", "stay (price changes)"),
                    ("leaves", "leave"), ("no subscription either way", "no subscription either way")):
        sel = grp == g_
        if sel.any():
            money = people.change[sel].sum() * 100 / len(people)
            legend[g_] = f"{lab}: {int(sel.sum())} people" + ("" if g_ == "no subscription either way" else
                                                               f", {'+' if money >= 0 else '−'}\\${abs(money):,.0f}")
    total = people.change.sum() * 100 / len(people)
    return flow_sankey(people.plan_before, people.plan_after, grp, legend, "Today's line-up", scenario,
                       f"{scenario}: {'+' if total >= 0 else '−'}\\${abs(total):,.0f} per 100 a year vs today, "
                       "and where it comes from",
                       f"n = {len(people)}; band width = people. Money = change in revenue per 100 respondents a year "
                       "(subscription + ads).", path)


def hulu_full_menu(c3full, c3, path=None):
    """C3 (full menu). The add-on revenue alone (case 3 cascade) next to the whole menu's yearly revenue,
    as the Hulu upcharge on the ad plan rises."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.9), sharex=True)
    a1.plot(c3.upcharge, c3.revenue_per_100_month, color=MUTED, lw=2, marker="o", ms=3)
    a1.set_title("Add-on money only (cascade)", loc="left", fontsize=9.5, color=INK)
    a1.set_ylabel("Hulu add-on revenue per 100 / month (\\$)", color=INK, fontsize=9)
    b3 = c3.loc[c3.revenue_per_100_month.idxmax()]
    a1.set_ylim(0, c3.revenue_per_100_month.max() * 1.2)
    a1.annotate(f"peaks at +\\${b3.upcharge:.0f}\n({int(b3.n_willing)} pay)", xy=(b3.upcharge, b3.revenue_per_100_month),
                xytext=(b3.upcharge - 1.5, b3.revenue_per_100_month * 0.45), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    a2.plot(c3full.upcharge_on_ads, c3full.revenue_per_100, color=S1, lw=2, marker="o", ms=3)
    a2.set_title("The whole menu (what Disney earns)", loc="left", fontsize=9.5, color=INK)
    a2.set_ylabel("Revenue per 100 / year, all plans (\\$)", color=INK, fontsize=9)
    bf, tf = c3full.loc[c3full.revenue_per_100.idxmax()], c3full[c3full.is_today].iloc[0]
    a2.annotate(f"best +\\${bf.upcharge_on_ads:.2f}: \\${bf.revenue_per_100:,.0f}", xy=(bf.upcharge_on_ads, bf.revenue_per_100),
                xytext=(bf.upcharge_on_ads + 1.2, bf.revenue_per_100 * 1.01), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    a2.text(tf.upcharge_on_ads + 0.2, tf.revenue_per_100 * 0.965, f"today +\\$0.50: \\${tf.revenue_per_100:,.0f}", fontsize=8.5, color=INK)
    a2.set_ylim(c3full.revenue_per_100.min() * 0.9, bf.revenue_per_100 * 1.06)
    a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    for ax in (a1, a2):
        ax.axvline(0.5, color=MUTED, lw=0.9, ls="--")
        ax.set_xlabel("Hulu upcharge on the \\$12.49 ad plan (\\$)", color=INK, fontsize=9)
        _style(ax)
    return _finish(fig, f"On the whole menu, Hulu on the ad plan pays most at +\\${bf.upcharge_on_ads:.2f}; above +\\$2 "
                        "people leave Disney+ and revenue falls",
                   f"n = {_n()}. Left: case 3 cascade, upcharge × people still willing (ignores what the others do). Right: "
                   "today's other prices, every person picks their best plan or none; the premium bundle stays at +\\$0.50 "
                   "(premium \\$21.49 + \\$0.50 = \\$21.99, the top tested price). Dashed line = today.", path)


def zone_map(grid, card, path=None):
    """Q4. Every line-up on the zone grid: revenue (x) vs how often it is near the best across bootstrap resamples (y).
    The two stable zones in colour, today and the three scenarios marked."""
    from .scenarios import MIN_FREQ
    fig, ax = plt.subplots(figsize=(9, 4.8))
    lo = 8000
    rest = grid[(grid.zone == "") & (grid.revenue_base >= lo)]
    ax.scatter(rest.revenue_base, 100 * rest.share_near_best, s=5, color=GREY, alpha=0.5, linewidths=0, rasterized=True)
    for z, c, lab in (("Z1", S1, "Z1 annual lock-in"), ("Z2", S2, "Z2 cheap ads")):
        t = grid[grid.zone == z]
        ax.scatter(t.revenue_base, 100 * t.share_near_best, s=26, color=c, linewidths=0, label=f"{lab} ({len(t)} line-ups)", zorder=3)
    ax.axhline(100 * MIN_FREQ, color=MUTED, lw=0.8, ls="--")
    ax.text(grid.revenue_base.max() + 200, 100 * MIN_FREQ - 0.8, "stable zone: near the best\nin ≥ 25% of resamples",
            fontsize=8, color=MUTED, ha="right", va="top")
    top = 100 * grid.share_near_best.max()
    for r in card.itertuples():
        if r.scenario in ("Today", "A. Fine-tune"):
            ax.axvline(r.revenue_per_100, color=INK if r.scenario == "Today" else MUTED, lw=0.9, ls=":")
            ax.text(r.revenue_per_100 - 40, top * 0.6, f"{r.scenario}: \\${r.revenue_per_100:,.0f}", ha="right", va="top", rotation=90,
                    fontsize=8.5, color=INK)
    for r in card[card.scenario.str.startswith(("B", "C"))].itertuples():
        g = grid[(np.isclose(grid.p_ads, r.p_ads)) & (np.isclose(grid.p_premium, r.p_premium))
                 & (np.isclose(grid.annual_discount, r.annual_discount))
                 & (np.isclose(grid.p_premium + grid.hulu_upcharge, r.p_bundle_no_ads))].iloc[0]
        ax.annotate(f"{r.scenario}\n\\${r.revenue_per_100:,.0f}", xy=(g.revenue_base, 100 * g.share_near_best),
                    xytext=(g.revenue_base - 1500, 100 * g.share_near_best + (6 if r.scenario.startswith("B") else -2)), fontsize=8.5, color=INK, ha="right",
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
    ax.set_ylim(0, top * 1.25)
    ax.set_xlim(lo, grid.revenue_base.max() + 250)
    ax.set_xlabel("Revenue per 100 respondents / year (\\$)", color=INK, fontsize=9)
    ax.set_ylabel("Resamples where it is within 5% of the best (%)", color=INK, fontsize=9)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    _style(ax)
    return _finish(fig, "No single line-up wins often, but two zones stay near the best across resamples",
                   f"n = {_n()}. Each dot = one line-up (\\$0.50 price steps, 5-point annual discount steps, Hulu on both tiers). "
                   "1,000 bootstrap resamples of the respondents; in each, line-ups within 5% of that resample's best count as "
                   "near the best. Z2 = ads at \\$9.99, the lowest tested price. Line-ups under \\$8,000 not shown.", path)


def scenario_scorecard(card, path=None):
    """Q4. Gain vs today of each scenario: base (bar), bootstrap middle 80% (line), and the same gain under each stress."""
    from matplotlib.lines import Line2D
    c = card[card.scenario != "Today"].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 3.9))
    marks = [("gain_threshold_70", "D", "bar at 70 instead of 50"), ("gain_ads_0.12", "v", "ads worth \\$0.12 / h"),
             ("gain_ads_0.45", "^", "ads worth \\$0.45 / h"), ("worst_neighbour_gain", "x", "worst one-step neighbour")]
    for i, (_, r) in enumerate(c.iterrows()):
        y = len(c) - 1 - i
        ax.barh(y, r.gain_vs_today, height=0.5, color=SCEN_COLOR.get(r.scenario, S1), alpha=0.35)
        ax.plot([r.gain_p10, r.gain_p90], [y, y], color=INK, lw=1.4)
        ax.text(r.gain_vs_today, y + 0.3, f"+\\${r.gain_vs_today:,.0f} (+{r.gain_pct:.0%}) · beats today in "
                f"{r.share_beats_today:.0%} of resamples", fontsize=8.5, color=INK, va="bottom",
                ha="left" if r.gain_vs_today < 1500 else "right")
        for col, m, _ in marks:
            ax.scatter(r[col], y, marker=m, s=34, color=INK, zorder=4, linewidths=1.2)
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_yticks(range(len(c)), list(c.scenario)[::-1], fontsize=9.5)
    ax.set_xlabel("Gain vs today's line-up, revenue per 100 / year (\\$)", color=INK, fontsize=9)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.legend(handles=[Line2D([], [], color=INK, lw=1.4, label="bootstrap 10th-90th percentile")]
              + [Line2D([], [], marker=m, ls="", color=INK, label=l) for _, m, l in marks],
              frameon=False, fontsize=8, loc="lower right", ncol=1)
    _style(ax, "x")
    return _finish(fig, "B adds the most and keeps it under every stress; A is the safe floor; C leans on ad revenue",
                   f"n = {_n()}. Bar = gain at base assumptions (bar 50, ads \\$0.24 per viewing hour). Every marker is the "
                   "gain vs today's line-up under the same assumption. Worst neighbour = one \\$0.50 or 5-point step on one lever.",
                   path)
