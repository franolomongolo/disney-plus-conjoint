"""Block C: k-means on importances, then one pooled regression per segment (Krishna S5, slide 57)."""
import numpy as np
import pandas as pd

from .config import K_RANGE, KMEANS_SEEDS, MIN_SEGMENT, TERMS
from .model import add_derived, ols


def kmeans(X, k, seed):
    rng = np.random.default_rng(seed)
    C = X[[rng.integers(len(X))]]
    while len(C) < k:                                          # k-means++ init
        d2 = ((X[:, None] - C[None]) ** 2).sum(-1).min(1)
        C = np.vstack([C, X[rng.choice(len(X), p=d2 / d2.sum())]])
    for _ in range(100):
        lab = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        newC = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        if np.allclose(newC, C):
            break
        C = newC
    return lab, ((X - C[lab]) ** 2).sum()


def silhouette(X, lab):
    D = np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1))
    s = []
    for i in range(len(X)):
        same = lab == lab[i]
        if same.sum() <= 1:
            s.append(0.0)
            continue
        a = D[i, same].sum() / (same.sum() - 1)
        b = min(D[i, lab == j].mean() for j in set(lab) if j != lab[i])
        s.append((b - a) / max(a, b))
    return float(np.mean(s))


def segments(ok, long):
    feats = ok[["imp_Price", "imp_Ads", "imp_Hulu"]].copy()
    feats["imp_Commitment_signed"] = ok["imp_Commitment"] * np.sign(ok["annual"])   # keeps whether they like annual
    X = ((feats - feats.mean()) / feats.std(ddof=0).replace(0, 1)).to_numpy()
    sel, best = [], None
    for k in K_RANGE:
        if k >= len(X):
            continue
        lab, inertia = min((kmeans(X, k, s) for s in range(KMEANS_SEEDS)), key=lambda r: r[1])
        sizes = np.bincount(lab, minlength=k)
        sil = silhouette(X, lab)
        sel.append(dict(k=k, inertia=inertia, silhouette=sil, smallest_segment=int(sizes.min())))
        if sizes.min() >= MIN_SEGMENT and (best is None or sil > best[1]):
            best = (k, sil, lab)
    sel = pd.DataFrame(sel)
    if best is None:                                           # fall back to k=2 and say so
        k, lab = 2, min((kmeans(X, 2, s) for s in range(KMEANS_SEEDS)), key=lambda r: r[1])[0]
        note = f"no k gives segments of >= {MIN_SEGMENT} people; showing k=2 (too few responses)"
    else:
        k, _, lab = best
        note = f"k={k} chosen (highest silhouette with every segment >= {MIN_SEGMENT} people)"
    # Name each segment by its most important attribute (centroid)
    cent = ok.assign(seg=lab).groupby("seg")[["imp_Price", "imp_Ads", "imp_Hulu", "imp_Commitment"]].mean()
    names = {s: f"S{s + 1} {row.idxmax().replace('imp_', '')}-driven" for s, row in cent.iterrows()}
    seg = pd.Series(lab, index=ok.index).map(names)

    # One pooled regression per segment (Krishna S5, slide 57)
    rows = []
    for name, ids in ok.groupby(seg)["rid"]:
        beta, r2 = ols(long[long["rid"].isin(ids)].dropna(subset=["rating"]))
        rows.append({"segment": name, "n": len(ids), "r2": r2, **dict(zip(["a"] + TERMS, beta))})
    seg_pw, _ = add_derived(pd.DataFrame(rows))
    return seg, sel, seg_pw, note
