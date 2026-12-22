"""Whose error is it, CHELSA's or ERA5's, and would another reanalysis underneath help?"""

import numpy as np
import pandas as pd

from .seventeen import CI, MEASURES, NOT_YEARLY, SOURCES, measures, panel as part_a, save
from .seventeen_reanalysis import BASES, LIST, TAG, column, panel
from .sixteen import ALL, draws, stations, statistic

LIMIT = 0.10
FIXED = ["rain", "rain_sd"]  # The rebuilt series takes monthly rain totals from CHELSA.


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


def assign(old, new, low, high, observed, temperature, bias=None, half=0):
    """Whose error remains in `new` (CHELSA) after starting from `old` (ERA5)?"""
    if bias is not None and new <= (0.5 if temperature else LIMIT * abs(observed)):
        return "small error"
    flipped = bias is not None and np.sign(bias[0]) != np.sign(bias[1]) and abs(bias[1]) > half
    if low > 0 or flipped:
        return "added by CHELSA"
    return "ERA5's, partly repaired" if high < 0 else "ERA5's, passed on"


def verdict(old, new, low, high):
    if new <= old * (1 - LIMIT) and high < 0:
        return "better"
    if new >= old * (1 + LIMIT) and low > 0:
        return "worse"
    return "no clear difference"


def main():
    s, owners, swaps = stations(), [], []
    for c in ALL:
        a, z = part_a(c, s), panel(c, s)
        block = s[s.country == c].block.to_numpy()
        for use in ("amount", "years"):
            for name in measures(c):
                if use == "years" and name in NOT_YEARLY:
                    continue
                d, k, o = errors(a, name, use)
                w = draws(block[k])
                w = w[w.sum(1) > 0]
                e, h, r = [d[:, SOURCES.index(p)] for p in ("ERA5", "CHELSA", "Step")]
                lo, hi = interval(abs(h) - abs(e), w)
                bias = (e.mean(), h.mean()) if use == "amount" else None
                half = np.ptp(interval(statistic(a, name)[k, 0], w)) / 2
                owners.append(dict(region=c, measure=name, use=use, stations=k.sum(), observed=o, era5_error=abs(e).mean(), chelsa_error=abs(h).mean(), rebuilt_error=abs(r).mean(),
                                   change=(abs(h) - abs(e)).mean(), low=lo, high=hi, era5_bias=e.mean() if bias else np.nan, chelsa_bias=h.mean() if bias else np.nan, sampling=half if bias else np.nan,
                                   label=assign(abs(e).mean(), abs(h).mean(), lo, hi, o, name == "midpoint", bias, half)))
                if name not in LIST or name in FIXED:
                    continue
                d, k, o = errors(z, name, use)
                w = draws(block[k])
                w = w[w.sum(1) > 0]
                e = abs(d[:, column("ERA5", "foundation")])
                for b in BASES[1:]:
                    q = abs(d[:, column(b, "foundation")])
                    lo, hi = interval(q - e, w)
                    swaps.append(dict(region=c, measure=name, use=use, foundation=b, stations=k.sum(), observed=o, on_era5=e.mean(), on_other=q.mean(), change=(q - e).mean(), low=lo, high=hi,
                                      verdict=verdict(e.mean(), q.mean(), lo, hi)))
    save("error-owner", owners)
    save(f"other-foundation{TAG}", swaps)
    for t, col in ((pd.DataFrame(owners), "label"), (pd.DataFrame(swaps), "verdict")):
        print(t.groupby(["use", col]).size().to_string())
        for u, q in t.groupby("use"):
            print(u, q.pivot_table(index="measure", columns=["region"] if col == "label" else ["foundation", "region"], values=col, aggfunc="first", sort=False).to_string())


if __name__ == "__main__":
    main()
