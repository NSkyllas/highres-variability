"""Checks added after the main Session 15 scores were seen. Exploratory, outside the labels."""

import numpy as np
import pandas as pd

from .fifteen import (CACHE, MEASURES, boot, differences, from_averages, holm, mirrored_rank, origin, pair_weights,
                      pvalue, save)
from .fourteen_scores import GROUPS
from .product_scores import NAMES, SITES


def load():
    with np.load(CACHE / "stations.npz") as f:
        z = {k: f[k] for k in f.files if k not in ("station", "products", "years")}
    where = {k: i for i, k in enumerate(SITES.station.astype(str))}
    pairs = pd.read_csv("results/session-15/pairs.csv", dtype={"a": str, "b": str})
    pairs["a"], pairs["b"] = pairs.a.map(where), pairs.b.map(where)
    return z, pairs


def calibration(pairs, repeats=1000):
    """How often stations without lasting differences pass the repeatability test."""
    rng = np.random.default_rng(99)
    rows = []
    for c in GROUPS:
        q = pairs[pairs.country == c]
        w = pair_weights(q)
        p = []
        for _ in range(repeats):
            e, o = rng.normal(size=(2, len(SITES)))
            p.append(pvalue(boot(w, (e[q.a] - e[q.b]) * (o[q.a] - o[q.b]))[0]))
        rows.append(dict(country=c, repeats=repeats, passed_05=np.mean(np.array(p) < 0.05), passed_adjusted=np.mean(np.array(p) < 0.05 / 12)))
    save("exploratory-calibration", rows)


def reasons(z, pairs):
    """Error in the hidden difference against error in the product's own temperature difference."""
    rows, gains = [], []
    for c in GROUPS:
        q = pairs[pairs.country == c].reset_index(drop=True)
        z["annual_temp"] = z["temp"]
        MEASURES["annual_temp"] = ("", "", "", "mean")
        t = differences(z, "annual_temp", q)
        del MEASURES["annual_temp"]
        for name in MEASURES:
            d = differences(z, name, q)
            ok = np.isfinite(d).all(1)
            w = pair_weights(q[ok])
            loss = (d[ok] - d[ok, :1]) ** 2
            for j, p in enumerate(NAMES[1:], 1):
                e, u = (d[:, j] - d[:, 0])[ok], (t[:, j] - t[:, 0])[ok]
                rows.append(dict(country=c, measure=name, product=p, pairs=ok.sum(), r=origin(e, u), shared=origin(e, u) ** 2))
            a, b = boot(w, loss[:, 1], loss[:, 2])
            k = b > 0
            gains.append(dict(country=c, measure=name, pairs=ok.sum(), chelsa_error=np.sqrt(loss[:, 1].mean()), era5_error=np.sqrt(loss[:, 2].mean()),
                              reduction=1 - loss[:, 1].mean() / loss[:, 2].mean(), low=np.quantile(1 - a[k] / b[k], 0.025),
                              high=np.quantile(1 - a[k] / b[k], 0.975), p_better=pvalue(b - a), p_worse=pvalue(a - b)))
    save("exploratory-average-error", rows)
    g = pd.DataFrame(gains)
    for k in ("p_better", "p_worse"):
        g[k + "_holm"] = g.groupby("country")[k].transform(lambda v: holm(v))
    save("exploratory-chelsa-era5", g)


def leave_one_out(z, pairs):
    """Does one station carry the CHELSA result? Drop each station and all its pairs."""
    rows = []
    for c, g in GROUPS.items():
        q = pairs[pairs.country == c].reset_index(drop=True)
        for name in MEASURES:
            d, avg = differences(z, name, q), from_averages(z, name, q, SITES.block.values, g.values, c == "CHE")
            fine = np.isfinite(d).all(1) & np.isfinite(avg)

            def result(use):
                o, p, a = d[use, 0], d[use, 1], avg[use]
                w = pair_weights(q[use])
                bp, bo, ba = boot(w, (p - o) ** 2, o**2, (a - o) ** 2)
                return dict(pairs=use.sum(), median=np.median(abs(o)), rank=mirrored_rank(p, o),
                            skill_none=1 - ((p - o) ** 2).mean() / (o**2).mean(),
                            skill_averages=1 - ((p - o) ** 2).mean() / ((a - o) ** 2).mean(),
                            p_none=pvalue(bo - bp), p_averages=pvalue(ba - bp))

            for i in [None] + sorted(set(q.a) | set(q.b)):
                use = fine if i is None else fine & (q.a != i).to_numpy() & (q.b != i).to_numpy()
                if use.sum() >= 5:
                    rows.append(dict(country=c, measure=name, dropped="none" if i is None else SITES.station.astype(str)[i], **result(use)))
    save("exploratory-leave-one-out", rows)


def main():
    z, pairs = load()
    leave_one_out(z, pairs)
    calibration(pairs)
    reasons(z, pairs)


if __name__ == "__main__":
    main()
