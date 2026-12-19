"""Paired station diagnostics with equal weight for each qualifying station."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .download import ROOT, VARIABLES
from .metrics import annual
from .process import stations, land


def paired(year):
    sites = stations(year)
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
    df = pd.read_csv(ROOT/f"knmi/{year}.txt", comment="#", skipinitialspace=True,
                     names=["station", "date", *VARIABLES])
    df["date"] = pd.to_datetime(df.date.astype(str), format="%Y%m%d")
    index = pd.MultiIndex.from_product([dates, sites.station], names=["date", "station"])
    obs = df.set_index(["date", "station"]).reindex(index) / 10
    obs.loc[obs.pr == -.1, "pr"] = 0
    with np.load(ROOT/f"annual/{year}.npz") as f:
        np.testing.assert_array_equal(sites.station.values, f["station"])
        for v in VARIABLES:
            a = obs[v].to_numpy().reshape(len(dates), -1)
            b = f[v].astype(float)
            yield v, a, b


def scores(obs, model):
    valid = np.isfinite(obs) & np.isfinite(model)
    a, b = obs[valid], model[valid]
    diff = b-a
    varying = a.std() > 0 and b.std() > 0
    return dict(n=len(a), observed=a.mean(), modelled=b.mean(), bias=diff.mean(),
                mae=np.abs(diff).mean(), rmse=np.sqrt(np.mean(diff**2)),
                pearson=np.corrcoef(a, b)[0, 1] if varying else np.nan,
                spearman=spearmanr(a, b).statistic if varying else np.nan,
                sd_ratio=b.std()/a.std() if a.std() else np.nan,
                q05_delta=np.quantile(b, .05)-np.quantile(a, .05),
                q95_delta=np.quantile(b, .95)-np.quantile(a, .95))


def validate(years, folder):
    sites = stations(years[-1])
    sites["land"] = land()[sites.r, sites.c]
    minimum = 20 if len(years) >= 20 else len(years)
    records, daily, yearly = [], {}, {}
    for year in years:
        other = stations(year)
        pd.testing.assert_frame_equal(sites[["station", "r", "c"]], other[["station", "r", "c"]])
        for v, a, b in paired(year):
            daily.setdefault(v, []).append(np.stack([a, b]))
            obs, model = annual(a, v), annual(b, v)
            for k in obs:
                yearly.setdefault(k, []).append(np.stack([obs[k], model[k]]))
    for scale, values in (("daily", daily), ("annual", yearly)):
        for k, entries in values.items():
            x = np.concatenate(entries, axis=1) if scale == "daily" else np.stack(entries, axis=1)
            for i, site in sites.iterrows():
                a, b = x[:, :, i]
                count = (np.isfinite(a) & np.isfinite(b)).sum()
                if count < minimum * (365 if scale == "daily" else 1):
                    continue
                records.append(dict(station=site.station, name=site["name"], lon=site.lon,
                                    lat=site.lat, land=site.land, scale=scale, metric=k,
                                    **scores(a, b)))
    folder.mkdir(exist_ok=True, parents=True)
    table = pd.DataFrame(records)
    table.to_csv(folder/"stations.csv", index=False, float_format="%.6f")
    selected = table[table.land].groupby(["scale", "metric"])
    stats = selected[list(records[0])[7:]].median()
    stats.insert(0, "stations", selected.size())
    stats.to_csv(folder/"validation.csv", float_format="%.6f")
    print(stats[["stations", "bias", "mae", "pearson", "sd_ratio"]].round(3))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=1990)
    args = p.parse_args()
    validate(list(range(args.start, 2020)), Path(f"results/{args.start}-2019"))
