"""Descriptive spatial contrasts, with geographically blocked checks of mean-climate associations."""

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr
from .ten import CACHE, OUT, STATS, grid
from .ten_export import layers, cv
from .product_archive import SITES

CORE = "temp_mean rain_mean temp_sd rain_sd rain_cv hot_mean cold_mean frost_mean frost_sd dry_mean dry_sd wet_pct_mean intensity_mean rx1_mean rx5_mean gdd5_mean gdd250_mean gdd250_sd last_mean last_sd ffp_mean length_mean daily_change_mean lag1_mean anomaly_sd_mean warm_run_mean frost_run_mean".split()


def table(c):
    mask, tr = grid(c)
    y, x = np.where(mask)
    lon, lat = tr @ (x + 0.5, y + 0.5)
    z = np.load(CACHE / c / "summary.npy", mmap_mode="r")
    fields = {}
    for r in layers():
        if r["window"] != "annual":
            continue
        name = r["name"][7:]
        if name not in CORE:
            continue
        a = z[r["index"]]
        fields[name] = cv(a[1], a[0]) if r["stat"] == "cv" else a[STATS.index(r["stat"])]
    return pd.DataFrame(fields, dtype=float)[CORE], lon, lat


def match(df, lon, lat):
    coords = df[["temp_mean", "rain_mean"]].to_numpy() / [0.2, 25]
    rng = np.random.default_rng(103)
    tree = cKDTree(coords)
    sample = rng.choice(len(df), min(5000, len(df)), replace=False)
    pairs = []
    for i in sample:
        ix = np.array(tree.query_ball_point(coords[i], 1, p=np.inf))
        km = 111.195 * np.hypot(
            (lon[i] - lon[ix]) * np.cos(np.deg2rad((lat[i] + lat[ix]) / 2)), lat[i] - lat[ix]
        )
        eligible = np.flatnonzero(km >= 25)
        if len(eligible):
            k = rng.choice(eligible)
            j = ix[k]
            pairs.append((i, j, lon[i], lat[i], lon[j], lat[j], km[k]))
    return pd.DataFrame(pairs, columns=["i", "j", "lon1", "lat1", "lon2", "lat2", "km"])


def r2(x, y, fold):
    valid = np.isfinite(y)
    if valid.sum() < 100 or np.var(y[valid]) < 1e-14:
        return np.nan
    pred = np.full(len(y), np.nan)
    for k in np.unique(fold):
        test = (fold == k) & valid
        train = (fold != k) & valid
        if train.sum() < 10:
            return np.nan
        pred[test] = x[test] @ np.linalg.lstsq(x[train], y[train], rcond=None)[0]
    return 1 - np.sum((y[valid] - pred[valid]) ** 2) / np.sum((y[valid] - y[valid].mean()) ** 2)


def build():
    rows = []
    terrain = []
    for c in ["CHE", "NLD"]:
        df, lon, lat = table(c)
        pair = match(df, lon, lat)
        a = df.iloc[pair.i].reset_index(drop=True)
        b = df.iloc[pair.j].reset_index(drop=True)
        for k in [
            "temp_mean",
            "rain_mean",
            "dry_mean",
            "frost_sd",
            "temp_sd",
            "rain_cv",
            "gdd250_mean",
        ]:
            pair[k + "_1"] = a[k]
            pair[k + "_2"] = b[k]
        pair.to_csv(OUT / f"{c}-pairs.csv", index=False, float_format="%.6f")
        corr = df.corr(method="spearman", min_periods=100)
        corr.to_csv(OUT / f"{c}-correlation.csv", float_format="%.5f")
        dist = 1 - abs(corr.fillna(0).to_numpy())
        np.fill_diagonal(dist, 0)
        clusters = fcluster(
            linkage(squareform(dist, checks=False), method="complete"), t=0.15, criterion="distance"
        )
        t, p = ((df.iloc[:, :2] - df.iloc[:, :2].mean()) / df.iloc[:, :2].std()).values.T
        design = np.column_stack([np.ones(len(t)), t, p, t * t, p * p, t * p])
        block = (
            np.floor(lon * 111.195 * np.cos(np.deg2rad(lat.mean())) / 50) * 10000
            + np.floor(lat * 111.195 / 50)
        ).astype(int)
        unique, ids = np.unique(block, return_inverse=True)
        folds = (np.random.default_rng(10).permutation(len(unique)) % 5)[ids]
        mask, tr = grid(c)
        index = np.full(mask.shape, -1)
        index[mask] = np.arange(mask.sum())
        g = SITES.query("country==@c")
        x, y = (~tr) @ (g.lon.values, g.lat.values)
        loc = index[y.astype(int), x.astype(int)]
        for j, k in enumerate(CORE):
            d = (a[k] - b[k]).abs().dropna()
            rows.append(
                dict(
                    country=c,
                    metric=k,
                    cluster=clusters[j],
                    pixels=df[k].count(),
                    matched=len(d),
                    median=d.median(),
                    p90=d.quantile(0.9),
                    rho_temp=corr.loc[k, "temp_mean"],
                    rho_rain=corr.loc[k, "rain_mean"],
                    blocked_r2=r2(design, df[k].values, folds),
                )
            )
            for key in ["height", "sd5"]:
                z = df[k].values[loc]
                ok = (loc >= 0) & np.isfinite(z) & np.isfinite(g[key].values)
                if ok.sum() >= 10:
                    terrain.append(
                        dict(
                            country=c,
                            metric=k,
                            predictor=key,
                            sites=ok.sum(),
                            rho=spearmanr(z[ok], g[key].values[ok]).statistic,
                        )
                    )
    pd.DataFrame(rows).to_csv(OUT / "contrasts.csv", index=False, float_format="%.6f")
    pd.DataFrame(terrain).to_csv(OUT / "terrain.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    build()
