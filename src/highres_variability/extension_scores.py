"""Monthly and annual comparisons with common complete dates at each station."""

import numpy as np
import pandas as pd
from .extension_archive import CACHE, OUT
from .product_archive import SITES
from .product_scores import load, stats, overlap, intervals
from .metrics import cv
from scipy.stats import rankdata
from .product_scores import corr
from .swiss_spread import spread

YEARS = np.arange(1990, 2020)
MONTHS = pd.date_range("1990-01-01", "2019-12-01", freq="MS")
PRODUCTS = ["CHELSA", "ERA5", "WorldClim", "TerraClimate"]


def monthly(daily, precip=False):
    return np.stack(
        [
            (np.sum if precip else np.mean)(a, 0, dtype=float)
            for a in np.split(daily, np.cumsum(MONTHS.days_in_month)[:-1])
        ]
    )


def reduce_months(a, precip=False, spring=False):
    m = slice(2, 5) if spring else slice(None)
    z = a.reshape(30, 12, *a.shape[1:])[:, m]
    if precip:
        return z.sum(1)
    w = MONTHS.days_in_month.to_numpy().reshape(30, 12)[:, m]
    w = w.reshape(*w.shape, *([1] * (z.ndim - 2)))
    return (z * w).sum(1) / w.sum(1)


def indices(product, lon, lat):
    if product == "WorldClim":
        return np.floor((54 - lat) * 24).astype(int), np.floor((lon - 3) * 24).astype(int)
    with np.load(CACHE / "TerraClimate_tmin_1990.npz") as f:
        return abs(f["y"][:, None] - lat).argmin(0), abs(f["x"][:, None] - lon).argmin(0)


def source(product, v, lon, lat):
    r, c = indices(product, lon, lat)
    parts = []
    if product == "WorldClim":
        for y in YEARS[::10]:
            with np.load(CACHE / f"wc2.1_cruts4.09_2.5m_{v}_{y}-{y + 9}.npz") as f:
                parts.append(f["data"][:, r, c])
    else:
        key = "ppt" if v == "prec" else v
        with np.load(CACHE / "TerraClimate_tmin_1990.npz") as f:
            x, y0 = f["x"], f["y"]
        for y in YEARS:
            with np.load(CACHE / f"TerraClimate_{key}_{y}.npz") as f:
                assert np.array_equal(f["x"], x) and np.array_equal(f["y"], y0)
                assert np.array_equal(
                    pd.to_datetime(f["time"], unit="D", origin="1900-01-01").to_period("M"),
                    MONTHS[MONTHS.year == y].to_period("M"),
                )
                parts.append(f["data"][:, r, c])
    return np.concatenate(parts).astype(float)


def panel(v):
    raw = monthly(
        load(dict(tmin="tasmin", tmax="tasmax", prec="pr")[v], True)[:, :, :3], v == "prec"
    )
    return np.dstack(
        [raw] + [source(p, v, SITES.lon.values, SITES.lat.values) for p in PRODUCTS[2:]]
    )


def fields():
    low, high = panel("tmin"), panel("tmax")
    mid = (low + high) / 2
    pr = panel("prec")
    for key, a in [("mid", mid), ("prec", pr), ("tmin", low), ("tmax", high)]:
        yield key, reduce_months(a, key == "prec")
        yield "spring_" + key, reduce_months(a, key == "prec", True)
    yield "wettest_month", pr.reshape(30, 12, len(SITES), -1).max(1)
    yield "warmest_month", mid.reshape(30, 12, len(SITES), -1).max(1)
    yield "coldest_month", mid.reshape(30, 12, len(SITES), -1).min(1)
    measured = reduce_months(monthly(load("tas", True)[:, :, :2]))
    proxy = reduce_months(mid)
    rounded = reduce_months((np.rint(low[:, :, 1]) + np.rint(high[:, :, 1])) / 2)
    return_proxy = []
    for i, s in SITES.iterrows():
        a = np.column_stack([measured[:, i], proxy[:, i, :2], rounded[:, i]])
        a = a[np.isfinite(a).all(1) & np.isfinite(proxy[:, i]).all(1)]
        if len(a) < 20:
            continue
        row = dict(station=s.station, band=s.band, years=len(a))
        for name, j, k in [("station_mid", 2, 0), ("CHELSA_mid", 3, 1), ("rounding", 4, 3)]:
            row[name + "_bias"] = (a[:, j] - a[:, k]).mean()
            row[name + "_sd_change"] = a[:, j].std(ddof=1) - a[:, k].std(ddof=1)
        return_proxy.append(row)
    save("controls", pd.DataFrame(return_proxy))


def save(name, frame):
    OUT.mkdir(exist_ok=True, parents=True)
    frame.to_csv(OUT / f"{name}.csv", index=False, float_format="%.6f")


def parent(v):
    def series(key):
        return np.concatenate(
            [np.load(CACHE / f"cru-{key}-{y}.npy") for y in range(1981, 2020, 10)]
        )[108:468]

    if v == "mid":
        return reduce_months((series("tmn") + series("tmx")) / 2)
    return reduce_months(series("pre"), True)


def pairs(metric, a):
    cru = parent(metric)
    for p, k, base, ref in [
        ("CHELSA", 1, "ERA5", a[:, :, 2]),
        ("TerraClimate", 4, "ERA5", a[:, :, 2]),
        ("WorldClim", 3, "CRU", cru),
    ]:
        for band, g in SITES.groupby("band"):
            z = np.stack([a[:, :, 0], a[:, :, k], ref], axis=-1)[:, g.index]
            z[~np.isfinite(z).all(2)] = np.nan
            q = spread(z, g.block.values)
            if q is None:
                continue
            errors = abs(z[:, :, 1:] - z[:, :, :1])
            gains = errors[:, :, 1] - errors[:, :, 0]
            lo, hi = intervals(gains, g.block.values)
            keep = np.isfinite(gains).sum(0) >= 20
            yield dict(
                metric=metric,
                band=band,
                product=p,
                reference=base,
                sites=q["sites"],
                blocks=q["blocks"],
                mae_gain=np.nanmean(gains[:, keep], 0).mean(),
                mae_low=lo,
                mae_high=hi,
                sd_gain=q["gain"],
                sd_low=q["low"],
                sd_high=q["high"],
                product_sd=q["chelsa"],
                reference_sd=q["era"],
                observed_sd=q["observed"],
            )


def build():
    records = []
    scores = []
    spreads = []
    contrasts = []
    for metric, a in fields():
        if metric in ("mid", "prec"):
            contrasts.extend(pairs(metric, a))
        for band, g in SITES.groupby("band"):
            data = a[:, g.index]
            ok = np.isfinite(data).all(2)
            keep = ok.sum(0) >= 20
            if not keep.any():
                continue
            err = np.where(ok[:, :, None], abs(data[:, :, 1:] - data[:, :, :1]), np.nan)
            rows = []
            for j, i in enumerate(g.index):
                if not keep[j]:
                    continue
                x = data[ok[:, j], j]
                vals = stats(x, YEARS[ok[:, j]])
                vals.update(
                    rank=corr(rankdata(x, axis=0)),
                    top=overlap(x),
                    bottom=overlap(-x),
                    resid_error=abs(vals["resid_sd"] - vals["resid_obs"]),
                    trend_error=abs(vals["trend"] - vals["trend_obs"]),
                )
                if "prec" in metric or "wettest" in metric:
                    ratios = cv(x.std(0, ddof=1), x.mean(0))
                    vals.update(
                        cv_obs=ratios[0], cv=ratios[1:], cv_error=abs(ratios[1:] - ratios[0])
                    )
                base = dict(metric=metric, band=band, station=SITES.at[i, "station"], years=len(x))
                spreads.append(
                    dict(
                        **base,
                        mean_range=np.ptp(vals["mean"]),
                        sd_range=np.ptp(vals["sd"]),
                        median_year_range=np.median(np.ptp(x[:, 1:], axis=1)),
                    )
                )
                for k, p in enumerate(PRODUCTS):
                    rows.append(
                        dict(
                            **base,
                            product=p,
                            **{name: np.broadcast_to(z, (4,))[k] for name, z in vals.items()},
                        )
                    )
            records.extend(rows)
            for k, p in enumerate(PRODUCTS):
                t = pd.DataFrame(rows).query("product==@p").mean(numeric_only=True).to_dict()
                lo, hi = intervals(err[:, :, 0] - err[:, :, k], g.block.values)
                triple = data[:, :, [0, k + 1, 1]].copy()
                triple[~ok] = np.nan
                ci = spread(triple, g.block.values)
                scores.append(
                    dict(
                        sd_gain=ci["gain"],
                        sd_gain_low=ci["low"],
                        sd_gain_high=ci["high"],
                        metric=metric,
                        band=band,
                        product=p,
                        sites=int(keep.sum()),
                        blocks=g.block[keep].nunique(),
                        gain_low=lo,
                        gain_high=hi,
                        **t,
                    )
                )
    save("parents", pd.DataFrame(contrasts))
    save("sites", pd.DataFrame(records))
    save("scores", pd.DataFrame(scores))
    save("spread", pd.DataFrame(spreads))


if __name__ == "__main__":
    build()
