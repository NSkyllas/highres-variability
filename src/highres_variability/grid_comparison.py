"""Publish paired summaries, geography and observation checks for exact grid cells."""

from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy.stats import spearmanr

from .contrast_scores import evaluate
from .download import ROOT
from .grid_daily import WORK, YEARS
from .maps import grid, units
from .network import cell
from .process import TRANSFORM, land
from .session_two import summarise

OUT = Path("results/session-3/grid")
METRICS = ("temp", "cold", "hot", "frost", "summer", "rain", "rx1", "rx5", "dry", "last")


def aligned(a, b):
    valid = np.isfinite(a) & np.isfinite(b)
    n = valid.sum(axis=0)

    def stats(x):
        mean = np.where(valid, x, 0.0).sum(axis=0) / np.maximum(n, 1)
        sd = np.sqrt(np.where(valid, (x - mean) ** 2, 0.0).sum(axis=0) / np.maximum(n - 1, 1))
        return np.where(n >= 20, mean, np.nan), np.where(n >= 20, sd, np.nan)

    return stats(a), stats(b), n


def write(mask, key, unit, arrays):
    folder = OUT / "layers"
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / f"{key}.tif"
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=mask.shape[0],
        width=mask.shape[1],
        count=len(arrays),
        dtype="float32",
        nodata=np.nan,
        compress="deflate",
        predictor=3,
        crs="EPSG:4326",
        transform=TRANSFORM,
    ) as dst:
        dst.update_tags(
            period="1990-2019", metric=key, reference_day="ERA5 00 UTC, CHELSA as published"
        )
        for i, (name, x) in enumerate(arrays.items(), 1):
            dst.set_band_description(i, name)
            dst.set_band_unit(i, unit)
            dst.write(grid(mask, x), i)
    with rasterio.open(path) as ds:
        assert ds.transform == TRANSFORM and ds.crs.to_epsg() == 4326
        for i, x in enumerate(arrays.values(), 1):
            np.testing.assert_array_equal(ds.read(i), grid(mask, x))


def pair_layers(mask, key, unit, c, e):
    d = c - e
    write(mask, key, unit, dict(CHELSA=c, ERA5_bilinear=e, CHELSA_minus_ERA5=d))
    return d


def stack():
    c, e = {}, {}
    for year in YEARS:
        with np.load(ROOT / f"annual/{year}.npz") as orig, np.load(WORK / f"{year}.npz") as era:
            for k in METRICS:
                c.setdefault(k, []).append(era["chelsa_last"] if k == "last" else orig[k])
                e.setdefault(k, []).append(era[k])
    return {k: (np.array(c[k], float), np.array(e[k], float)) for k in METRICS}


def layers(values, mask):
    with np.load(WORK / "geography.npz") as f, np.load(WORK / "grid.npz") as geo:
        np.testing.assert_array_equal(geo["mask"], mask)
        elev, coast = f["elevation"], f["coast"]
        lat, lon = geo["lat"], geo["lon"]
    write(mask, "elevation", "m", dict(GLO90_surface=elev))
    write(mask, "coast", "km", dict(distance_to_coast=coast))
    blocks = cell(lat) * 1000 + cell(lon)
    summary = []

    def record(key, unit, c, e):
        d = pair_layers(mask, key, unit, c, e)
        ok = np.isfinite(d)
        row = dict(
            metric=key,
            unit=unit,
            cells=ok.sum(),
            chelsa=np.nanmedian(c),
            era5=np.nanmedian(e),
            median=np.nanmedian(d),
            abs_median=np.nanmedian(abs(d)),
            p05=np.nanpercentile(d, 5),
            p95=np.nanpercentile(d, 95),
        )
        for name, x in [("coast", coast), ("elevation", elev)]:
            row[name + "_rho"] = spearmanr(x[ok], d[ok]).statistic
            z = pd.DataFrame(dict(x=x[ok], d=d[ok]))
            residual = z - z.groupby(blocks[ok]).transform("mean")
            row[name + "_within_rho"] = spearmanr(residual.x, residual.d).statistic
        for label, subset in [
            ("coastal", coast <= 20),
            ("inland", coast > 20),
            ("below10", elev < 10),
            ("above50", elev >= 50),
        ]:
            row[label] = np.nanmedian(d[subset])
            row[label + "_n"] = (ok & subset).sum()
        summary.append(row)

    for k, (a, b) in values.items():
        (c, cs), (e, es), n = aligned(a, b)
        u = "days" if k == "last" else units(k)
        record(k, u, c, e)
        record(k + "_sd", u, cs, es)
        if k == "last":
            write(
                mask,
                "last_support",
                "years",
                dict(
                    paired=n,
                    only_chelsa=(np.isfinite(a) & ~np.isfinite(b)).sum(axis=0),
                    only_era5=(np.isfinite(b) & ~np.isfinite(a)).sum(axis=0),
                ),
            )
        if k == "rain":
            record("rain_cv", "%", 100 * cs / c, 100 * es / e)
        if k in ("cold", "frost", "last", "hot"):
            keep = np.array(list(YEARS)) != 2007
            (c, cs), (e, es), _ = aligned(a[keep], b[keep])
            record(k + "_without_2007", u, c, e)
            record(k + "_sd_without_2007", u, cs, es)
    pd.DataFrame(summary).to_csv(OUT / "summary.csv", index=False, float_format="%.7f")


def validate(values, mask):
    lookup = np.full(mask.shape, -1, dtype=int)
    lookup[mask] = np.arange(mask.sum())
    coords = pd.read_csv(OUT.parent / "automatic.csv", index_col="station")
    ix = pd.Series(lookup[coords.r, coords.c], index=coords.index)
    if (ix < 0).any():
        raise ValueError("Non-land station")
    base = pd.read_csv("results/session-2/annual.csv")
    f = pd.read_csv("results/era5/earthhub/frost_years.csv").query(
        "method=='linear' and start_utc==0"
    )
    base = pd.concat(
        [base, f.rename(columns={"era": "era5"}).assign(metric="last")[base.columns]],
        ignore_index=True,
    )
    base = base.dropna().copy()
    for k, g in base.groupby("metric"):
        indices = (g.year.to_numpy() - 1990, g.station.map(ix).to_numpy())
        np.testing.assert_allclose(values[k][0][indices], g.chelsa, atol=1e-5)
        base.loc[g.index, "era5"] = values[k][1][indices]
    base = base.dropna()
    stats, summary = summarise(base)
    stats.to_csv(OUT / "stations.csv", index=False, float_format="%.7f")
    summary.to_csv(OUT / "station_summary.csv", index=False, float_format="%.7f")
    pairs = pd.read_csv(OUT.parent / "contrasts.csv")
    report = []
    for (net, k), g in pairs.groupby(["network", "metric"]):
        sites = pd.read_csv(
            OUT.parent / ("automatic.csv" if net == "auto" else "gauges.csv"), index_col="station"
        )
        ids = pd.Series(lookup[sites.r, sites.c], index=sites.index)
        g = g.copy()
        t = g.year.to_numpy() - 1990
        left, right = g.a.map(ids).to_numpy(), g.b.map(ids).to_numpy()
        if min(left.min(), right.min()) < 0:
            raise ValueError("Non-land pair")
        c, e = values[k]
        np.testing.assert_allclose(c[t, left] - c[t, right], g.chelsa, atol=1e-4)
        g["pixel"] = e[t, left] - e[t, right]
        g["point"] = g.linear_utc if net == "gauge" else g.linear
        result, _ = evaluate(
            g, "common_grid", models=("nearest", "point", "pixel", "chelsa"), bootstrap=True
        )
        report.extend(result)
    pd.DataFrame(report).to_csv(OUT / "pair_summary.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    data = stack()
    mask = land()
    layers(data, mask)
    validate(data, mask)
