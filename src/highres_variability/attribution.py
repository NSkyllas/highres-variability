"""Triple-matched ERA5, CHELSA and KNMI comparisons on complete station-years."""
import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

from .download import ROOT
from .era5 import LAT, LON, jobs, request_info
from .metrics import annual
from .process import land, stations
from .validate import paired

CODES = {"tasmin": "MN2T", "tasmax": "MX2T", "tas": "VAR_2T", "pr": "MTPR"}


def aggregate(hourly, v):
    if v == "pr":
        return hourly.sum(axis=1, dtype=float)*3600
    operation = {"tas": np.mean, "tasmin": np.min, "tasmax": np.max}[v]
    return operation(hourly.astype(float), axis=1)-273.15


def files(year, field):
    folder = Path(os.environ.get("HIGHRES_ERA5_WINDOWS", ROOT/"era5"))
    paths = []
    for job in jobs([year]):
        if job[3] == field:
            start, _, _ = request_info(*job)
            paths.append(folder/f"{year}/{start}_{field}.npz")
    return paths


def sample(daily, sites, method):
    interp = RegularGridInterpolator((LAT, LON), daily.transpose(1, 2, 0), method=method)
    return interp(sites[["lat", "lon"]].to_numpy()).T


def differences(obs, era, chelsa):
    e, c = era-obs, chelsa-obs
    return dict(era_bias=e.mean(), increment=(chelsa-era).mean(), chelsa_bias=c.mean(),
                era_mae=np.abs(e).mean(), chelsa_mae=np.abs(c).mean(),
                delta_mae=np.abs(c).mean()-np.abs(e).mean(),
                era_rmse=np.sqrt(np.mean(e**2)), chelsa_rmse=np.sqrt(np.mean(c**2)))


def windows(year, v, paths):
    chunks = []
    for path in paths:
        with np.load(path) as f:
            chunks.append(f["hourly"])
    x = np.concatenate(chunks)
    if v == "tas":
        yield 0, aggregate(x, v)
        return
    yield 6, aggregate(x, v)
    previous = files(year-1, CODES[v])[-1]
    if previous.exists():
        with np.load(previous) as f:
            previous_day = f["hourly"][-1]
        flat = x.reshape(-1, *x.shape[2:])
        for start in (0, -1):
            n = 6-start
            shifted = np.concatenate([previous_day[-n:], flat[:-n]]).reshape(x.shape)
            yield start, aggregate(shifted, v)


def records(year, mask, minimum_only=False):
    sites = stations(year)
    inside = mask[sites.r, sites.c]
    for v, obs, chelsa in paired(year):
        if minimum_only and v != "tasmin":
            continue
        paths = files(year, CODES[v])
        if not all(p.is_file() for p in paths):
            continue
        for start, daily in windows(year, v, paths):
            if daily.shape[0] != len(obs):
                raise ValueError(f"Incomplete ERA5 series for {year}, {v}")
            for method in ("nearest", "linear"):
                era = sample(daily, sites, method)
                valid = inside & np.isfinite(obs+chelsa+era).all(axis=0)
                series = [annual(x, v) for x in (obs, era, chelsa)]
                for i in np.flatnonzero(valid):
                    base = dict(start_utc=start, station=sites.station.iloc[i], year=year, method=method)
                    yield dict(**base, metric=v, **differences(obs[:, i], era[:, i], chelsa[:, i]))
                    for k in series[0]:
                        yield dict(**base, metric=k, **differences(*(a[k][i:i+1] for a in series)))


def report(years, folder, minimum_only=False):
    mask = land()
    table = pd.DataFrame(r for y in years for r in records(y, mask, minimum_only))
    if table.empty:
        raise ValueError("No complete ERA5 station-years")
    np.testing.assert_allclose(table.era_bias+table.increment, table.chelsa_bias, atol=1e-10)
    folder.mkdir(exist_ok=True, parents=True)
    table.to_csv(folder/"matched.csv", index=False, float_format="%.6f")
    coast = pd.read_csv("results/1990-2019/coast_distance.csv")
    table = table.merge(coast[["station", "km"]], how="left", on="station", validate="many_to_one")
    if table.km.isna().any():
        raise ValueError("Missing station distance. Rerun the coast module.")
    table["region"] = np.where(table.km <= 20, "coastal", "inland")
    result = []
    for (start, method, k), group in table.groupby(["start_utc", "method", "metric"]):
        for region, g in [("all", group), *group.groupby("region")]:
            values = g.groupby("station")[["era_bias", "increment", "chelsa_bias", "era_mae",
                                           "chelsa_mae", "delta_mae"]].mean()
            result.append(dict(start_utc=start, method=method, metric=k, region=region, stations=len(values),
                               station_years=len(g), years=" ".join(map(str, sorted(g.year.unique()))),
                               improved=int((values.delta_mae < 0).sum()), **values.mean()))
    out = pd.DataFrame(result)
    out.to_csv(folder/"comparison.csv", index=False, float_format="%.6f")
    print(out[(out.region == "all") & (out.method == "linear")].drop(columns="years").round(3))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--years", type=int, nargs="+", default=range(1990, 2020))
    p.add_argument("--output", type=Path, default=Path("results/era5"))
    p.add_argument("--minimum-only", action="store_true")
    args = p.parse_args()
    report(args.years, args.output, args.minimum_only)
