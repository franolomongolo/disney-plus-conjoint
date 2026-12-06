"""Charts for the deck. Each function returns the matplotlib figure and can save it as a PNG."""
import matplotlib.pyplot as plt
import numpy as np

from .config import PRICE_LEVELS

INK, MUTED, GRID = "#333333", "#8a8a8a", "#ececec"
BLUE, ORANGE, GREY = "#1f5aa6", "#d9822b", "#cfcfcf"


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
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=200, bbox_inches="tight")
    return fig
