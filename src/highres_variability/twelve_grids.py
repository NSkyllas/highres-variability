"""Recompute the original atlas from yearly values and add empirical tails."""

import numpy as np
import pandas as pd
import rasterio
from .ten import WINDOWS
from .ten_export import DEFS, write, layers
from .twelve import OLD, CACHE, FIELDS, read, grid, save, THRESHOLDS

LIMITS = dict(THRESHOLDS, dry14=100, any_frost=100)


def summary(x, k):
    good = np.isfinite(x)
    n = good.sum(1)
    a = np.where(good, x, 0.0).astype(float)
    t = np.arange(x.shape[1])
    N = n.clip(1)
    m = a.sum(1) / N
    tc = (good * t).sum(1) / N
    delta = np.where(good, a - m[:, None], 0)
    cov = (delta * t).sum(1)
    var = (good * (t - tc[:, None]) ** 2).sum(1)
    slope = cov / np.where(var > 0, var, 1)
    ss = (delta**2).sum(1)
    sd = np.sqrt(ss / (N - 1).clip(1))
    v = np.sort(x, axis=1)
    i = np.arange(len(v))

    def q(p):
        j = p * (N - 1)
        l = j.astype(int)
        return v[i, l].astype(float) * (1 - (j - l)) + v[i, np.ceil(j).astype(int)] * (j - l)

    z = dict(
        mean=m,
        sd=sd,
        residual_sd=np.sqrt((ss - slope * cov).clip(0) / (N - 2).clip(1)),
        trend=10 * slope,
        iqr=q(0.75) - q(0.25),
        minimum=q(0),
        maximum=q(1),
        span=q(1) - q(0),
    )
    if k == "rain":
        z["cv"] = 100 * sd / np.where(m > 0, m, np.nan)
    for p in (10, 25, 50, 75, 90):
        z[f"p{p}"] = q(p / 100)
    if k in LIMITS:
        count = (x >= LIMITS[k]).sum(1)
        z["probability"] = 100 * count / N
    z = {key: np.where(n >= 20, v, np.nan) for key, v in z.items()}
    z["years"] = n
    if k in LIMITS:
        z["count"] = count
    return z


def run(c):
    mask, tr = grid(c)
    folder = CACHE / c / "atlas"
    folder.mkdir(exist_ok=True)
    pairs = pd.read_csv(f"results/session-10/{c}-pairs.csv")
    audit = []
    catalog = []
    stats = []
    matches = []
    for w in WINDOWS:
        items = []
        for i, (window, k) in enumerate(FIELDS):
            if w != window:
                continue
            unit, desc = DEFS[k]
            keys = ["years"]
            if k not in ("dry14", "any_frost"):
                keys += ["minimum", "p10", "p25", "p50", "p75", "p90", "maximum", "span"]
            if k in LIMITS:
                keys += ["count", "probability"]
            for stat in keys:
                items.append(
                    dict(
                        window=w,
                        band=len(items) + 1,
                        index=i,
                        metric=k,
                        stat=stat,
                        name=f"{w}_{k}_{stat}",
                        unit={"years": "years", "probability": "%", "count": "years"}.get(
                            stat, unit
                        ),
                        definition=desc,
                        threshold=LIMITS.get(k),
                    )
                )
        catalog += items

        def values():
            last = -1
            with rasterio.open(OLD / c / "atlas" / f"{w}.tif") as old:
                for row in items:
                    i = row["index"]
                    k = row["metric"]
                    if i != last:
                        x = read(c, i)
                        z = summary(x, k)
                        for layer in layers():
                            if layer["index"] != i:
                                continue
                            orig = old.read(layer["band"], masked=True).filled(np.nan)[mask]
                            new = z[layer["stat"]].astype("f4")
                            np.testing.assert_allclose(new, orig, rtol=2e-6, atol=1e-5)
                            audit.append(
                                dict(
                                    name=layer["name"],
                                    cells=len(new),
                                    valid=np.isfinite(new).sum(),
                                    max_error=np.nanmax(abs(new - orig), initial=0),
                                )
                            )
                        last = i
                    v = z[row["stat"]]
                    valid = v[np.isfinite(v)]
                    stats.append(
                        dict(
                            name=row["name"],
                            cells=len(valid),
                            median=np.median(valid) if len(valid) else np.nan,
                        )
                    )
                    if w == "annual" and row["stat"] in ("p10", "p50", "p90", "probability"):
                        d = np.abs(v[pairs.i] - v[pairs.j])
                        ok = (z["years"][pairs.i] == 30) & (z["years"][pairs.j] == 30)
                        if ok.any():
                            matches.append(
                                dict(
                                    name=row["name"],
                                    pairs=ok.sum(),
                                    median_abs=np.median(d[ok]),
                                    p90_abs=np.quantile(d[ok], 0.9),
                                )
                            )
                    yield v

        path = folder / f"{w}.tif"
        write(path, mask, tr, items, values())
        with rasterio.open(path) as f:
            assert f.descriptions == tuple(r["name"] for r in items)
            for row, rec in zip(items, stats[-len(items) :]):
                a = f.read(row["band"], masked=True)
                assert a.count() == rec["cells"] and a[~mask].count() == 0
        print(c, w, len(audit), flush=True)
    for key, rows in [("maps", stats), ("audit", audit), ("pairs", matches)]:
        save(c + "-" + key, rows)
    if c == "CHE":
        save("catalogue", catalog)


def verify(c):
    import netCDF4 as nc

    nc.set_chunk_cache(300000, 31, 0.5)
    mask, tr = grid(c)
    with nc.Dataset(CACHE / c / "exposure.nc") as f:
        f.set_auto_mask(False)
        np.testing.assert_equal(f["land"][:], mask)
        for i, (w, k) in enumerate(FIELDS):
            x = read(c, i)
            v = f[w + "_" + k][:]
            np.testing.assert_equal(v[:, mask].T, np.where(np.isfinite(x), x, -9999))
            assert (v[:, ~mask] == -9999).all()
    print(c, "verified", len(FIELDS))


if __name__ == "__main__":
    import sys

    with rasterio.Env(GDAL_CACHEMAX=24000000):
        (verify if "verify" in sys.argv else run)(sys.argv[1])
