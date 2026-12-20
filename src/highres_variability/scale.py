"""Station checks across spatial supports and temporal blocks."""

import numpy as np
import pandas as pd
from rasterio.warp import transform
from scipy.sparse import csr_matrix
from .exposure import DATA, OUT, YEARS, WORK, VARIABLES
from .contrast_scores import year_weights

SCALES = (1, 2, 5, 10, 20, 25)


def xy(lon, lat):
    return np.array(transform(4326, 28992, np.asarray(lon), np.asarray(lat))).T / 1000


def blocks(points, k):
    x, y = np.floor(points / k).astype(int).T
    return x * 10000 + y


def operators(sites):
    with np.load(WORK / "grid.npz") as g:
        p = xy(g["lon"], g["lat"])
        mask = g["mask"]
        area = np.cos(np.deg2rad(g["lat"]))
    lookup = np.full(mask.shape, -1, int)
    lookup[mask] = np.arange(mask.sum())
    index = lookup[sites.r, sites.c]
    assert index.min() >= 0
    yield (
        0,
        csr_matrix(
            (np.ones(len(index)), (np.arange(len(index)), index)), shape=(len(index), len(p))
        ),
    )
    for k in SCALES:
        ids = blocks(p, k)
        target = blocks(xy(sites.lon, sites.lat), k)
        rows, cols = np.where(target[:, None] == ids)
        yield k, csr_matrix((area[cols], (rows, cols)), shape=(len(index), len(p)))


def aggregate(w, x):
    n = (w @ np.isfinite(x).astype(float).T).T
    return np.divide((w @ np.nan_to_num(x).T).T, n, out=np.full_like(n, np.nan), where=n > 0)


def stack(source, v, key):
    rows = []
    for year in YEARS:
        with np.load(DATA / f"{source}-{v}-{year}.npz") as f:
            if key in f:
                rows.append(f[key])
    return np.array(rows, dtype=float)


def stats(x, t):
    slope = ((t - t.mean()) @ x) / np.sum((t - t.mean()) ** 2)
    return np.array([x.mean(), x.std(ddof=1), (x - slope * t).std(ddof=2)])


def interval(gain, groups):
    # Three-year circular blocks and whole 50 km spatial blocks.
    mask = np.isfinite(gain)
    keep = mask.sum(0) >= 20
    if not keep.any():
        return (np.nan,) * 5
    x = gain[:, keep]
    counts = year_weights(n=1000)[:, -len(x) :]
    n = counts @ np.isfinite(x).astype(float)
    means = np.divide(counts @ np.nan_to_num(x), n, out=np.zeros_like(n), where=n > 0)
    _, ix = np.unique(groups[keep], return_inverse=True)
    b = ix.max() + 1
    w = np.random.default_rng(42).multinomial(b, np.ones(b) / b, 1000)[:, ix]
    z = np.nanmean(x, axis=0)

    def limits(a):
        return np.nanquantile(a, [0.025, 0.975])

    w = w / np.maximum(w.sum(1, keepdims=True), 1)
    return z.mean(), *limits(means.mean(1)), *limits((means * w).sum(1))


def run(v):
    sites = pd.read_csv(DATA / "sites.csv")
    ops = list(operators(sites))
    groups = blocks(xy(sites.lon, sites.lat), 50)
    records = []
    scores = []
    with np.load(DATA / f"station-{v}-2019.npz") as f:
        keys = f.files
    for key in keys:
        period, metric = (
            key.split("_", 1) if not key.startswith("apr_sep_") else ("apr_sep", key[8:])
        )
        obs = stack("station", v, key)
        native = stack("native", v, key)
        c, e = [stack(s, v, key) for s in ("chelsa", "era")]
        years = np.array(list(YEARS))[-len(obs) :]
        for k, w in ops:
            a, b = aggregate(w, c), aggregate(w, e)
            for omit in (False, True):
                good = np.isfinite(obs + a + b + native)
                if omit:
                    good[years == 2007] = False
                    if period == "djf":
                        good[years == 2008] = False
                n = good.sum(0)
                shared = dict(period=period, metric=metric, km=k, omit2007=omit)
                gain = np.where(good, abs(b - obs) - abs(a - obs), np.nan)
                av, lo, hi, jlo, jhi = interval(gain, groups)
                for name, x in [("chelsa", a), ("era", b), ("native", native)]:
                    details = []
                    for i in np.where(n >= 20)[0]:
                        ok = good[:, i]
                        o, y, t = obs[ok, i], x[ok, i], years[ok]
                        diff = y - o
                        r = np.corrcoef(y, o)[0, 1] if y.std() * o.std() > 0 else np.nan
                        mo, so, do = stats(o, t)
                        my, sy, dy = stats(y, t)
                        row = dict(
                            station=sites.station.iloc[i],
                            years=len(o),
                            obs_mean=mo,
                            mean=my,
                            obs_sd=so,
                            sd=sy,
                            obs_resid=do,
                            resid=dy,
                            bias=diff.mean(),
                            mae=abs(diff).mean(),
                            rmse=np.sqrt(np.mean(diff**2)),
                            r=r,
                            mean_error=abs(my - mo),
                            sd_error=abs(sy - so),
                            resid_error=abs(dy - do),
                        )
                        if metric == "rain":
                            row.update(
                                obs_cv=100 * so / mo,
                                cv=100 * sy / my,
                                cv_error=100 * abs(so / mo - sy / my),
                            )
                        details.append(row)
                        if k == 0:
                            records.append(dict(**shared, model=name, **row))
                    if not details:
                        continue
                    frame = pd.DataFrame(details)
                    cols = frame.drop(columns=["station", "years"]).median().to_dict()
                    scores.append(
                        dict(
                            **shared,
                            model=name,
                            sites=len(frame),
                            **cols,
                            av=av,
                            time_low=lo,
                            time_high=hi,
                            joint_low=jlo,
                            joint_high=jhi,
                        )
                    )
        print(key, flush=True)
    OUT.mkdir(exist_ok=True, parents=True)
    for name, rows in [("scale", scores), ("stations", records)]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}-{v}.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    import sys

    for v in sys.argv[1:] or VARIABLES:
        run(v)
