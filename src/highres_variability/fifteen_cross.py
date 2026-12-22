"""Dutch and Swiss stations with similar averages. Extension of Session 15."""

import numpy as np
import pandas as pd

from .fifteen import (CACHE, MEASURES, boot, differences, disjoint, full_length, holm, match, mirrored_rank, origin,
                      pair_weights, pvalue, resolved, save, support)
from .fifteen_explore import load
from .fifteen_scores import BLOCK, COUNTRY, HEIGHT, PARITY, XY, evaluate, label
from .fourteen_scores import FLAGGED
from .product_scores import NAMES, SITES
from .ten import FIELDS

SEASONS = ["djf", "mam", "jja", "son"]


def find(z, **k):
    """Dutch-Swiss pairs, ordered so that a is Swiss and b is Dutch."""
    q = match(z, COUNTRY, HEIGHT, XY, across=True, **k)
    swap = COUNTRY[q.a.to_numpy(int)] == "NLD" if len(q) else []
    q.loc[swap, ["a", "b"]] = q.loc[swap, ["b", "a"]].to_numpy()
    q.loc[swap, ["dtemp", "drain_pct"]] *= -1
    return q


def assess(z, pairs, tag, years=None, halves=0):
    a, b = [], []
    if len(pairs) < 5:
        return [dict(rule=tag, pairs=len(pairs))], []
    for name in MEASURES:
        real, rows = evaluate(z, name, pairs, BLOCK, np.ones(len(SITES), bool), True, years=years, halves=halves)
        a.append(dict(rule=tag, **real))
        b += [dict(rule=tag, **r) for r in rows]
    a = pd.DataFrame(a)
    if not b:
        return a, []
    a["p_holm"] = holm(a.p)
    b = pd.DataFrame(b)
    for k in ("p_none", "p_averages"):
        b[k + "_holm"] = b.groupby("product")[k].transform(lambda v: holm(v))
    b = b.merge(a[["measure", "separate", "full_repeatability", "p_holm"]], on="measure")
    b["label"] = [label(r.pairs, r.separate, r.full_repeatability, r.p_holm, r.skill_none, r.skill_averages,
                        r.p_none_holm, r.p_averages_holm) for r in b.itertuples()]
    return a.to_dict("records"), b.to_dict("records")


def remainder(z, pairs, tag):
    """Split each difference into the mean over pairs and what remains between pairs."""
    rows = []
    for name in MEASURES:
        d = differences(z, name, pairs)
        e, o = [differences(z, name, pairs, h) for h in (PARITY, ~PARITY)]
        ok = np.isfinite(d).all(1) & np.isfinite(e).all(1) & np.isfinite(o).all(1)
        q, d, e, o = pairs[ok], d[ok], e[ok], o[ok]
        if len(q) < 5:
            continue
        w = pair_weights(q)
        w = w[w.sum(1) > 0]
        # Means are removed again in every draw, because they are estimated from the same pairs.
        n = w.sum(1)
        x, y, xy = [(w @ v) / n for v in (e[:, 0], o[:, 0], e[:, 0] * o[:, 0])]
        cross = xy - x * y
        u, v = e[:, 0] - e[:, 0].mean(), o[:, 0] - o[:, 0].mean()
        base = dict(rule=tag, measure=name, pairs=len(q))
        half = origin(u, v)
        for j, product in enumerate(NAMES):
            m = (w @ d[:, j]) / n
            r = dict(**base, product=product, mean=d[:, j].mean(), low=np.quantile(m, 0.025), high=np.quantile(m, 0.975),
                     same_sign=np.mean(np.sign(d[:, j]) == np.sign(d[:, 0].mean())))
            if not j:
                r.update(share=d[:, 0].mean() ** 2 / (d[:, 0] ** 2).mean(), rest_half_r=half,
                         rest_repeatability=float(full_length(half)), rest_p=pvalue(cross))
            else:
                g = (w @ (d[:, j] - d[:, 0])) / n
                c, t = d[:, j] - d[:, j].mean(), d[:, 0] - d[:, 0].mean()
                r.update(error=d[:, j].mean() - d[:, 0].mean(), error_low=np.quantile(g, 0.025), error_high=np.quantile(g, 0.975),
                         rest_rank=pd.Series(c).corr(pd.Series(t), method="spearman"),
                         rest_skill=1 - ((c - t) ** 2).mean() / (t**2).mean())
            rows.append(r)
    t = pd.DataFrame(rows)
    first = t["product"] == "Station"
    t.loc[first, "rest_p_holm"] = holm(t.loc[first, "rest_p"])
    return t


def seasons(z, pairs):
    """Seasonal means of the paired stations on their shared years."""
    years = np.load(CACHE.parent / "s10/station-years.npy", mmap_mode="r")
    ok = support(z, "temp")
    col = {k: i for i, k in enumerate(FIELDS)}
    rows = []
    for w in SEASONS:
        for key in ("temp", "rain"):
            v = np.asarray(years[..., col[w, key], :], float).reshape(len(SITES), len(NAMES), 30)
            for j, product in enumerate(NAMES):
                s = []
                for a, b in zip(pairs.a, pairs.b):
                    m = ok[a] & ok[b] & np.isfinite(v[[a, b], j]).all(0)
                    s.append([v[a, j, m].mean(), v[b, j, m].mean()])
                s = np.array(s)
                rows.append(dict(season=w, variable=key, product=product, swiss=s[:, 0].mean(), dutch=s[:, 1].mean(),
                                 difference=(s[:, 0] - s[:, 1]).mean()))
    save("cross-country-seasons", rows)


def main():
    z, _ = load()
    pairs = find(z)
    names = SITES.station.astype(str).values
    table = pairs.assign(separate=disjoint(pairs), height_a=HEIGHT[pairs.a], a=names[pairs.a], b=names[pairs.b])
    save("cross-country-pairs", table.rename(columns={"a": "swiss", "b": "dutch", "height_a": "swiss_height"}).drop(columns="country"))
    print(len(pairs), "pairs", pairs.a.nunique(), "Swiss", pairs.b.nunique(), "Dutch", table.separate.sum(), "separate")
    detail = []
    for name in MEASURES:
        d = differences(z, name, pairs)
        detail.append(pd.DataFrame(dict(swiss=table.a, dutch=table.b, measure=name, distinct=resolved(z, name, pairs),
                                        **{n: d[:, j] for j, n in enumerate(NAMES)})))
    save("cross-country-differences", pd.concat(detail))
    a, b = assess(z, pairs, "main", halves=200)
    omit = np.ones(30, bool)
    omit[FLAGGED] = False
    for tag, q, years in [("strict", find(z, temp=0.25, rain=0.03), None), ("loose", find(z, temp=1, rain=0.1), None),
                          ("spring", find(z, season="_mam"), None), ("summer", find(z, season="_jja"), None),
                          ("omit flagged years", pairs, omit)]:
        print(tag, len(q), q.a.nunique(), "Swiss", q.b.nunique(), "Dutch", disjoint(q).sum() if len(q) else 0, "separate")
        r, s = assess(z, q, tag, years=years)
        a, b = a + r, b + s
    save("cross-country-real", a)
    save("cross-country-scores", b)
    save("cross-country-split", pd.concat([remainder(z, pairs, "main"), remainder(z, find(z, temp=1, rain=0.1), "loose")]))
    seasons(z, pairs)


if __name__ == "__main__":
    main()
