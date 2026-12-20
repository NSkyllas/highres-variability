"""Paired grid comparisons. Separate official KNMI and exploratory IDW outputs."""

import sys
from .memory import wait_for_ram
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
from .grid_check import geometry, write, geography
from .scale import stack, blocks, SCALES, aggregate, xy
from .exposure import DATA, OUT, YEARS, VARIABLES, WORK
from .gauges import locations


def summary(x, ok, t):
    n = ok.sum(0)
    x = np.where(ok, x, 0.0)
    mean = x.sum(0) / np.maximum(n, 1)
    dev = np.where(ok, x - mean, 0)
    ss = (dev**2).sum(0)
    year = np.where(ok, t[:, None] - (ok * t[:, None]).sum(0) / np.maximum(n, 1), 0)
    explained = (year * dev).sum(0) ** 2 / np.maximum((year**2).sum(0), 1)
    return dict(
        mean=mean,
        sd=np.sqrt(ss / np.maximum(n - 1, 1)),
        resid=np.sqrt(np.maximum(0, ss - explained) / np.maximum(n - 2, 1)),
    )


def compare(o, c, e, t):
    ok = np.isfinite(o + c + e)
    n = ok.sum(0)
    base = summary(o, ok, t)
    fields = {"years": n}
    for model, x in [("chelsa", c), ("era", e)]:
        stats = summary(x, ok, t)
        delta = np.where(ok, x - o, 0)
        denom = np.maximum(n, 1)
        cov = np.where(ok, (o - base["mean"]) * (x - stats["mean"]), 0).sum(0)
        scale = base["sd"] * stats["sd"] * (n - 1)
        fields.update(
            {
                model + "_bias": delta.sum(0) / denom,
                model + "_mae": abs(delta).sum(0) / denom,
                model + "_rmse": np.sqrt((delta**2).sum(0) / denom),
                model + "_r": np.divide(cov, scale, out=np.full_like(cov, np.nan), where=scale > 0),
            }
        )
        for k, y in stats.items():
            fields[model + "_" + k] = y
            fields["obs_" + k] = base[k]
    for k in base:
        fields["av_" + k] = abs(fields["era_" + k] - base[k]) - abs(fields["chelsa_" + k] - base[k])
    fields["av_mae"] = fields["era_mae"] - fields["chelsa_mae"]
    return {k: np.where(n >= 20, x, np.nan) if k != "years" else x for k, x in fields.items()}


def weights(p):
    with np.load(WORK / "grid.npz") as g:
        area = np.cos(np.deg2rad(g["lat"]))
    for k in SCALES:
        _, ix = np.unique(blocks(p, k), return_inverse=True)
        yield k, csr_matrix((area, (ix, np.arange(len(ix)))), shape=(ix.max() + 1, len(ix)))


def run(reference, variables):
    mask, p = geometry()
    sites = pd.read_csv(DATA / "sites.csv")
    geo = geography(mask, p, xy(sites.lon, sites.lat))
    gauges = locations().loc[pd.read_csv("results/session-3/gauges.csv").station]
    rain_dist = cKDTree(xy(gauges.lon, gauges.lat)).query(p)[0]
    ops = list(weights(p))
    for v in variables:
        records = []
        if v == "pr":
            geo["station_km"] = rain_dist
        with np.load(DATA / f"{reference}-{v}-2019.npz") as f:
            keys = f.files
        for key in keys:
            wait_for_ram(2048)
            o, c, e = [stack(s, v, key) for s in (reference, "chelsa", "era")]
            years = np.array(list(YEARS))[-len(o) :]
            assert len(years) == (29 if key.startswith("djf") else 30)
            ok = np.isfinite(o + c + e)
            raw = [np.where(ok, x, np.nan) for x in (o, c, e)]
            for k, w in [(0, None)] + (ops if key.startswith("annual") else []):
                a, b, d = raw if k == 0 else [aggregate(w, x) for x in raw]
                for omit in (False, True) if k == 0 else (False,):
                    keep = (
                        ~np.isin(years, [2007, 2008] if key.startswith("djf") else [2007])
                        if omit
                        else np.ones(len(years), bool)
                    )
                    result = compare(a[keep], b[keep], d[keep], years[keep])
                    if key.endswith("_rain"):
                        for source in ("obs", "chelsa", "era"):
                            result[source + "_cv"] = (
                                100 * result[source + "_sd"] / result[source + "_mean"]
                            )
                        result["av_cv"] = abs(result["era_cv"] - result["obs_cv"]) - abs(
                            result["chelsa_cv"] - result["obs_cv"]
                        )
                    good = result["years"] >= 20
                    row = dict(
                        reference=reference, quantity=key, km=k, omit2007=omit, cells=good.sum()
                    )
                    for label, x in result.items():
                        row[label] = np.nanmedian(x) if np.isfinite(x).any() else np.nan
                    row["pct_better"] = 100 * np.mean(result["av_mae"][good] > 0)
                    for name in ("obs", "chelsa", "era"):
                        row[name + "_spatial_sd"] = np.nanstd(result[name + "_mean"], ddof=1)
                    if k == 0 and not omit and key.startswith("annual"):
                        for label, x in geo.items():
                            row[label + "_rho"] = spearmanr(
                                x[good], result["av_mae"][good]
                            ).statistic
                        write(
                            f"{reference}-{key}",
                            mask,
                            {
                                name: result[name]
                                for name in (
                                    "av_mean",
                                    "av_sd",
                                    "av_resid",
                                    "av_mae",
                                    "years",
                                    "av_cv",
                                )
                                if name in result
                            },
                        )
                    records.append(row)
                    if k == 0 and not omit:
                        np.savez(DATA / f"{reference}-{key}-statistics.npz", **result)
            print(reference, key, flush=True)
        pd.DataFrame(records).to_csv(OUT / f"{reference}-{v}.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:] or VARIABLES)
