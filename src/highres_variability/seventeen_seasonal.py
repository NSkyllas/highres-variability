"""A fairer yearly test: eight seasonal values against daily data that get the same help. Exploratory."""

import numpy as np
import pandas as pd

from .seventeen import NOT_YEARLY, measures, panel, save
from .seventeen_monthly import LENGTH, monthly, ridge
from .sixteen import ALL, draws, stations, statistic

SEASONS = [[11, 0, 1], [2, 3, 4], [5, 6, 7], [8, 9, 10]]  # Within the calendar year, like the measures
FOLD = np.arange(30) // 3


def seasons(q):
    """(tmin, tmax, rain) site x 3 x year x month to site x year x 8: temperature, then rain, of four seasons."""
    w = LENGTH.reshape(30, 12)
    t = (q[:, 0] + q[:, 1]) / 2
    warm = [(t[..., m] * w[:, m]).sum(-1) / w[:, m].sum(-1) for m in SEASONS]
    return np.stack(warm + [q[:, 2][..., m].sum(-1) for m in SEASONS], -1)


def slope(x, y, test):
    """One slope through zero, because both are departures."""
    return test * (x @ y) / (x @ x)


def score(c, s):
    a, good = monthly(c, s)
    z, g = panel(c, s), s[s.country == c].reset_index(drop=True)
    w = draws(g.block.to_numpy())
    v = draws(np.arange(10), seed=43)
    rows = []
    for name in measures(c):
        if name in NOT_YEARLY:
            continue
        # Same stations and years as the first test
        k = np.isfinite(statistic(z, name)[:, 0]) & (good.sum(1) >= 20)
        ok = np.isfinite(z[name][:, :6]).all(1) & good & k[:, None]
        i, y = np.nonzero(ok)
        fold = FOLD[y]

        def anomaly(q):
            q = np.where(ok.reshape(ok.shape + (1,) * (q.ndim - 2)), q, np.nan)
            return (q - np.nanmean(q, 1, keepdims=True))[i, y]

        def months(j):
            q = a[:, j].transpose(0, 2, 1, 3)
            return anomaly(q.reshape(*q.shape[:2], 36))

        o, daily = anomaly(z[name][:, 0]), anomaly(z[name][:, 1])
        eight, all36 = [anomaly(seasons(a[:, j])) for j in (0, 1)], [months(j) for j in (0, 1)]
        pred = {n: np.empty(len(o)) for n in ("station_36", "station_seasons", "chelsa_36", "chelsa_seasons", "daily_helped")}
        for f in range(10):
            t = fold == f
            for n, x, q in (("station_36", all36[0], all36[0]), ("station_seasons", eight[0], eight[0]), ("chelsa_36", all36[0], all36[1]), ("chelsa_seasons", eight[0], eight[1])):
                pred[n][t] = ridge(x[~t], o[~t], q[t])
            pred["daily_helped"][t] = slope(daily[~t], o[~t], daily[t])
        pred["daily"] = daily
        base = np.zeros((len(g), 10))
        np.add.at(base, (i, fold), o**2)
        err = {}
        for n, p in pred.items():
            err[n] = np.zeros_like(base)
            np.add.at(err[n], (i, fold), (o - p) ** 2)

        def joint(e):
            return np.einsum("ni,ij,nj->n", w, e, v, optimize=True)

        rec = dict(region=c, measure=name, stations=k.sum(), **{n: 1 - e.sum() / base.sum() for n, e in err.items()})
        for label, worse, better in (("daily_gain", "chelsa_seasons", "daily_helped"), ("daily_gain_36", "chelsa_36", "daily_helped"), ("fewer_gain", "station_36", "station_seasons")):
            d = err[worse] - err[better]
            rec[label] = d.sum() / base.sum()
            rec[label + "_low"], rec[label + "_high"] = np.nanquantile(joint(d) / joint(base), [0.025, 0.975])
        rec["reading"] = "daily better" if rec["daily_gain_low"] > 0 else "monthly better" if rec["daily_gain_high"] < 0 else "no clear difference"
        rows.append(rec)
    return rows


def main():
    s = stations()
    rows = [r for c in ALL for r in score(c, s)]
    save("monthly-seasonal", rows)
    print(pd.DataFrame(rows).round(2).to_string())


if __name__ == "__main__":
    main()
