"""Whose error is it, CHELSA's or ERA5's?"""

import numpy as np
import pandas as pd

from .seventeen import CI, NOT_YEARLY, SMALL, SOURCES, measures, panel as part_a, save
from .sixteen import ALL, draws, stations, statistic



def errors(z, name, use):
    """Station x source errors, the usable stations, and the observed value."""
    v = statistic(z, name)
    k = np.isfinite(v).all(1)
    if use == "amount":
        return v[k] - v[k][:, :1], k, v[k, 0].mean()
    a = np.where(np.isfinite(z[name]).all(1)[:, None], z[name], np.nan)[k]
    a = a - np.nanmean(a, 2, keepdims=True)
    return np.nanmean(abs(a - a[:, :1]), 2), k, np.nanmean(abs(a[:, 0]))


def interval(x, w):
    return np.quantile((w @ x) / w.sum(1), CI)


def assign(low, high, ratio=np.nan, bias=None, half=0):
    """Whose error remains in `new` (CHELSA) after starting from `old` (ERA5)?"""
    if ratio <= SMALL:
        return "small error"
    flipped = bias is not None and np.sign(bias[0]) != np.sign(bias[1]) and abs(bias[1]) > half
    if low > 0 or flipped:
        return "added by CHELSA"
    return "ERA5's, partly repaired" if high < 0 else "ERA5's, passed on"


def main():
    s, owners = stations(), []
    sizes = pd.read_csv("results/session-17/amount.csv").set_index(["region", "measure", "product"]).ratio
    for c in ALL:
        a = part_a(c, s)
        block = s[s.country == c].block.to_numpy()
        for use in ("amount", "years"):
            for name in measures(c):
                if use == "years" and name in NOT_YEARLY:
                    continue
                d, k, o = errors(a, name, use)
                w = draws(block[k])
                w = w[w.sum(1) > 0]
                e, h = [d[:, SOURCES.index(p)] for p in ("ERA5", "CHELSA")]
                lo, hi = interval(abs(h) - abs(e), w)
                bias = (e.mean(), h.mean()) if use == "amount" else None
                ratio = sizes.get((c, name, "CHELSA"), np.nan) if use == "amount" else np.nan
                half = np.ptp(interval(statistic(a, name)[k, 0], w)) / 2
                owners.append(dict(region=c, measure=name, use=use, stations=k.sum(), observed=o, era5_error=abs(e).mean(), chelsa_error=abs(h).mean(),
                                   change=(abs(h) - abs(e)).mean(), low=lo, high=hi, era5_bias=e.mean() if bias else np.nan, chelsa_bias=h.mean() if bias else np.nan, sampling=half if bias else np.nan,
                                   ratio=ratio, label=assign(lo, hi, ratio, bias, half)))
    save("error-owner", owners)
    t = pd.DataFrame(owners)
    print(t.groupby(["use", "label"]).size().to_string())


if __name__ == "__main__":
    main()
