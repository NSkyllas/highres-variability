"""Are monthly data enough? Which products share ERA5's weather? Session 17 tests on monthly products."""

import numpy as np
import pandas as pd

from .seventeen import FAULT, MEASURES, MONTH, NEEDS_MEAN, NOT_YEARLY, SOURCES, YM, daily, measures, month_sums, panel, save
from .seventeen_archive import CACHE
from .sixteen import ALL, NAMES, draws, stations, statistic

PRODUCTS = ["WorldClim", "TerraClimate"]
YEARS = np.array([y for y in range(30) if y != FAULT])
LENGTH = np.bincount(YM)


def ridge(x, y, test, penalty=0.1):
    """Ridge with predictors standardised on training rows. The penalty grows with the number of rows."""
    m, d = x.mean(0), x.std(0)
    d = np.where(d > 0, d, 1)
    a = (x - m) / d
    b = np.linalg.solve(a.T @ a + penalty * len(a) * np.eye(a.shape[1]), a.T @ (y - y.mean(0)))
    return y.mean(0) + (test - m) / d @ b


def monthly(c, s):
    """Station and product months: site x source x (tmin, tmax, rain) x 30 x 12."""
    x = daily(c, s)[:, :6]
    a = np.stack([month_sums(x[:, :, i].astype(float)) for i in (1, 2, 3)], 2)
    a[:, :, :2] /= LENGTH
    k = (s.country == c).to_numpy()
    more = np.stack([np.stack([np.load(CACHE / f"{p}-{v}.npy")[:, k].T for v in ("tmin", "tmax", "prec")], 1) for p in PRODUCTS], 1).astype(float)
    a = np.concatenate([a, more], 1)
    a[np.broadcast_to(~np.isfinite(a).all((1, 2))[:, None, None], a.shape)] = np.nan
    a = a.reshape(*a.shape[:3], 30, 12)
    good = np.isfinite(a).all((1, 2, 4))
    a[np.broadcast_to(~good[:, None, None, :, None], a.shape)] = np.nan
    return a, good


def summaries(q):
    """Long-term station predictors from (tmin, tmax, rain) x year x month."""
    clim = np.nanmean(q, 1)
    t = (q[0] + q[1]) / 2
    return np.array([np.nanmean(t), np.nansum(clim[2]), clim[0].min(), clim[1].max(), clim[2, 3:9].sum(), clim[2].max(), np.nanstd(t - np.nanmean(t, 0), ddof=1)])


def explained(o, p):
    return 1 - ((o - p) ** 2).sum() / ((o - o.mean()) ** 2).sum()


def score(c, s):
    a, good = monthly(c, s)
    z, g = panel(c, s), s[s.country == c].reset_index(drop=True)
    block, rows, practical = g.block.to_numpy(), [], []
    names = [*NAMES, *PRODUCTS]
    for name in measures(c):
        v = statistic(z, name)[:, 0]
        k = np.isfinite(v) & (good.sum(1) >= 20)
        x = np.array([summaries(a[i, 0]) for i in np.flatnonzero(k)])
        o, b = v[k], block[k]
        rec = dict(region=c, measure=name, stations=k.sum())
        for label, cols in (("averages", slice(0, 2)), ("monthly", slice(None))):
            p = np.empty(len(o))
            for u in np.unique(b):
                t = b == u
                p[t] = ridge(x[~t][:, cols], o[~t], x[t][:, cols])
            rec[f"places_{label}"] = explained(o, p)
        if name in NOT_YEARLY:
            rows.append(rec)
            continue
        ok = np.isfinite(z[name][:, :6]).all(1) & good & k[:, None]
        i, y = np.nonzero(ok)

        def anomaly(q):
            q = np.where(ok.reshape(ok.shape + (1,) * (q.ndim - 2)), q, np.nan)
            return (q - np.nanmean(q, 1, keepdims=True))[i, y]

        def predictors(j, kind):
            q = a[:, j].transpose(0, 2, 1, 3)  # site, year, variable, month
            if kind == "annual":
                w = LENGTH.reshape(30, 12)[None]
                t = ((q[:, :, 0] + q[:, :, 1]) / 2 * w).sum(2) / w.sum(2)
                return anomaly(np.stack([t, q[:, :, 2].sum(2)], 2))
            return anomaly(q.reshape(*q.shape[:2], 36))

        target = anomaly(z[name][:, 0])
        base = (target**2).sum()
        for label, kind in (("annual", "annual"), ("months", "all")):
            x = predictors(0, kind)
            p = np.empty(len(target))
            for f in range(10):
                t = y // 3 == f
                p[t] = ridge(x[~t], target[~t], x[t])
            rec[f"years_{label}"] = 1 - ((target - p) ** 2).sum() / base
        rows.append(rec)
        x = predictors(0, "all")
        w = draws(block)
        own = np.zeros(len(g))
        np.add.at(own, i, abs(target))
        out, err = {}, {}
        for p in ("Station", "CHELSA", *PRODUCTS):
            q, pred = predictors(names.index(p), "all"), np.empty(len(target))
            for f in range(10):
                t = y // 3 == f
                pred[t] = ridge(x[~t], target[~t], q[t])
            out[p + " months"] = pred
        out["CHELSA daily"] = anomaly(z[name][:, 1])
        for label, pred in out.items():
            e = np.zeros(len(g))
            np.add.at(e, i, abs(target - pred))
            err[label] = e
            boot = 1 - (w @ e) / (w @ own)
            lo, hi = np.nanquantile(boot, [0.025, 0.975])
            practical.append(dict(region=c, measure=name, data=label, skill=1 - e.sum() / own.sum(), low=lo, high=hi, explained=1 - ((target - pred) ** 2).sum() / base,
                                  better_than_daily=np.nan))
        for r, label in zip(practical[-5:], out):
            d = (w @ (err["CHELSA daily"] - err[label])) / (w @ own)
            r["gain_low"], r["gain_high"] = np.nanquantile(d, [0.025, 0.975])
            r.pop("better_than_daily")
    return rows, practical, products(c, a, good)


def products(c, a, good):
    """Monthly products on averages, SD and yearly departures, and their link with ERA5."""
    names, rows = [*NAMES, *PRODUCTS], []
    k = good.sum(1) >= 20
    a, w = a[k], LENGTH.reshape(30, 12)
    t = ((a[:, :, 0] + a[:, :, 1]) / 2 * w).sum(3) / w.sum(1)
    r = a[:, :, 2].sum(3)
    for name, q in (("temperature", t), ("rain", r)):
        d = q - np.nanmean(q, 2, keepdims=True)

        def corr(i, j):
            return np.nanmean([np.corrcoef(d[n, i][f], d[n, j][f])[0, 1] for n in range(len(d)) for f in [np.isfinite(d[n, 0])]])

        for j, p in enumerate(names[1:], 1):
            m, sd = np.nanmean(q[:, j] - q[:, 0], 1), np.nanstd(q[:, j], 1, ddof=1) - np.nanstd(q[:, 0], 1, ddof=1)
            rows.append(dict(region=c, quantity=name, product=p, stations=len(a), bias=m.mean(), error=abs(m).mean(), sd_bias=sd.mean(), sd_error=abs(sd).mean(),
                             r_station=corr(j, 0), r_era5=corr(j, 2)))
    return rows


def wet_days(c, s):
    x = daily(c, s)
    e, land = x[:, 2, 3], x[:, 3, 3]
    ok = np.isfinite(e) & np.isfinite(land)
    return dict(region=c, agreement=((e >= 1) == (land >= 1))[ok].mean(), r=np.corrcoef(e[ok], land[ok])[0, 1], annual_ratio=land[ok].sum() / e[ok].sum())


def main():
    s, parts = stations(), [[], [], [], []]
    for c in ALL:
        for p, r in zip(parts, (*score(c, s), [wet_days(c, s)])):
            p.extend(r)
        print(c, flush=True)
    for name, p in zip(("monthly-enough", "monthly-practical", "monthly-products", "era5-land-rain"), parts):
        save(name, p)
        t = pd.DataFrame(p)
        if name == "monthly-practical":
            t = t.pivot(index=["region", "measure"], columns="data", values="skill").reset_index()
        print(t.round(3).to_string())


if __name__ == "__main__":
    main()
